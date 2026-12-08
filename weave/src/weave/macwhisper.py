"""Import MacWhisper's completed local SQLite sessions into the daily vault."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import sys
import tempfile
import unicodedata
from contextlib import closing
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from weave.layout import MEETING_NOTES_DIRNAME, TRANSCRIPTIONS_DIRNAME, VaultLayout

MACWHISPER_DB = Path.home() / "Library/Application Support/MacWhisper/Database/main.sqlite"
MACWHISPER_INTERVAL = 1800
MACWHISPER_SOURCE = "macwhisper"

_READY = """
    s.dateDeleted IS NULL AND s.transcriptionDidSucceed = 1
    AND coalesce(s.isTransient, 0) = 0 AND coalesce(s.isBeingRetranscribed, 0) = 0
    AND EXISTS (SELECT 1 FROM transcriptline l WHERE l.sessionId = s.id
                AND length(trim(l.text)) > 0)
"""
SESSIONS = f"""
WITH meetings AS (
    SELECT m.id AS meeting_id, m.date AS stamp, s.id AS session_id,
           coalesce(nullif(trim(m.matchedCalendarTitle), ''),
                    nullif(trim(s.userChosenTitle), ''), m.title) AS title,
           s.aiSummaryShort AS short_summary, s.aiSummary AS long_summary,
           row_number() OVER (PARTITION BY m.id ORDER BY
                              coalesce(s.dateUpdated, s.dateCreated) DESC, s.id DESC) AS rank
    FROM recordedmeeting m JOIN session s ON s.recordedMeetingID = m.id
    WHERE m.date >= :lower AND m.dateDeleted IS NULL AND {_READY}
)
SELECT meeting_id, stamp, session_id, title, short_summary, long_summary
FROM meetings WHERE rank = 1
UNION ALL
SELECT NULL, s.dateCreated, s.id, coalesce(nullif(trim(s.userChosenTitle), ''),
       s.originalFilename), s.aiSummaryShort, s.aiSummary
FROM session s
WHERE s.recordedMeetingID IS NULL AND s.dateCreated >= :lower AND {_READY}
"""
SEGMENTS = """
SELECT l.start, l.text, sp.name
FROM transcriptline l LEFT JOIN speaker sp ON l.speakerID = sp.id
WHERE l.sessionId = ?
ORDER BY l.orderIndex, l.start, l.id
"""


@dataclass
class ImportReport:
    available: bool
    imported: int = 0
    review: int = 0
    existing: int = 0
    days: set[date] = field(default_factory=set)


def _id_string(value: bytes | str) -> str:
    return value.hex() if isinstance(value, bytes) else value


def _one_line(value: str | None) -> str:
    return " ".join((value or "").split())


def _label(value: str | None) -> str:
    # Labels also appear in Obsidian wikilink aliases and daily Markdown.
    return re.sub(r"[<>\[\]|]", "", _one_line(value))[:180]


def _normalize(value: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value).casefold()))


def _anchors(lines: list[str]) -> list[str]:
    words = [_normalize(line).split() for line in lines]
    samples = [" ".join(w[:8]) for w in words if len(w) >= 8]
    if not samples:
        return []
    return list(dict.fromkeys(samples[round(i * (len(samples) - 1) / 8)] for i in range(9)))


def _existing(folders: list[Path], identifiers: dict[str, str], anchors: list[str]) -> str:
    possible = False
    for folder in folders:
        for path in folder.glob("*.md"):
            if path.is_symlink() or not path.is_file() or path.stat().st_size > 8_000_000:
                continue
            content = path.read_text(encoding="utf-8", errors="replace")
            fields = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", content, re.S)
            if fields and any(
                re.search(
                    rf"^{key}:[ \t]*['\"]?{re.escape(val)}['\"]?[ \t]*$",
                    fields[1],
                    re.M,
                )
                for key, val in identifiers.items()
            ):
                return "existing"
            if len(anchors) >= 4 and not possible:
                words = f" {_normalize(content)} "
                possible = sum(f" {s} " in words for s in anchors) >= max(
                    4, (len(anchors) + 1) // 2
                )
    return "review" if possible else "new"


def _timecode(milliseconds: int) -> str:
    mins, secs = divmod(max(0, milliseconds) // 1000, 60)
    hours, mins = divmod(mins, 60)
    return f"{hours:02}:{mins:02}:{secs:02}"


def _markdown(
    *,
    meeting: bool,
    stamp: datetime,
    title: str,
    summary: str,
    identifiers: dict[str, str],
    segments: list[sqlite3.Row],
) -> str:
    body = "\n\n".join(
        f"[{_timecode(ms)}] " + (f"{_one_line(name)}: " if name else "") + line.strip()
        for ms, line, name in segments
        if line.strip()
    )
    # Fence the raw speech as inert text, including any Markdown or embeds it contains.
    fence = chr(96) * max(3, 1 + max((len(m) for m in re.findall(chr(96) + "+", body)), default=0))
    metadata = {
        "type": "meeting_notes" if meeting else "transcript",
        "source": MACWHISPER_SOURCE,
        "subject": title,
        "summary": summary,
        "received": stamp.isoformat(),
        "timestamp_basis": "meeting-start" if meeting else "session-created",
        **identifiers,
    }
    front = "\n".join(f"{key}: {json.dumps(value, ensure_ascii=False)}"
                      for key, value in metadata.items())
    return f"---\n{front}\n---\n\n## Transcript\n\n{fence}text\n{body}\n{fence}\n"


def _create(path: Path, content: str) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".macwhisper-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
        try:
            os.link(name, path)  # publish a complete file, never replacing existing notes
        except FileExistsError:
            return False
        return True
    finally:
        os.unlink(name)


def import_macwhisper(
    layout: VaultLayout,
    *,
    since: date | None = None,
    db: Path | None = None,
    timezone_name: str = "Europe/London",
    source_timezone: str = "UTC",
    dry_run: bool = False,
) -> ImportReport:
    if db is None:
        if sys.platform != "darwin" or not MACWHISPER_DB.is_file():
            return ImportReport(available=False)
        db = MACWHISPER_DB
    zone, source_zone = ZoneInfo(timezone_name), ZoneInfo(source_timezone)
    since = since or (datetime.now(zone).date() - timedelta(days=1))
    lower = (since - timedelta(days=2)).isoformat()
    base = layout.vault_root.resolve(strict=True)
    if not base.is_dir():
        raise ValueError("MacWhisper import needs an existing vault directory")
    layout = VaultLayout(base)
    report = ImportReport(available=True)
    with closing(sqlite3.connect(db.resolve(strict=True).as_uri() + "?mode=ro",
                                 uri=True, timeout=2)) as con:
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA query_only = ON")
        con.execute("BEGIN")
        for row in con.execute(SESSIONS, {"lower": lower}):
            started = datetime.fromisoformat(row["stamp"])
            stamp = (started if started.tzinfo is not None else
                     started.replace(tzinfo=source_zone)).astimezone(zone)
            day = stamp.date()
            if day < since:
                continue
            meeting = row["meeting_id"] is not None
            session_id = _id_string(row["session_id"])
            identifiers = {"macwhisper_session_id": session_id}
            identity = "transcription:" + session_id
            if meeting:
                meeting_id = _id_string(row["meeting_id"])
                identifiers["macwhisper_meeting_id"] = meeting_id
                identity = "meeting:" + meeting_id
            suffix = hashlib.sha256(identity.encode()).hexdigest()[:10]
            folders = [layout.get_day_dir(day) / name
                       for name in (MEETING_NOTES_DIRNAME, TRANSCRIPTIONS_DIRNAME)]
            if any(folder.resolve() != folder for folder in folders):
                raise ValueError("MacWhisper import refused a symlinked destination")
            target = folders[0 if meeting else 1] / f"{stamp:%Y-%m-%d %H%M%S} - {suffix}.md"
            segments = list(con.execute(SEGMENTS, (row["session_id"],)))
            state = _existing(folders, identifiers, _anchors([s[1] for s in segments]))
            if state == "existing":
                report.existing += 1
                report.days.add(day)
            elif state == "review" or target.exists() or target.is_symlink():
                report.review += 1
            elif dry_run or _create(target, _markdown(
                meeting=meeting,
                stamp=stamp,
                title=_label(row["title"]) or ("MacWhisper meeting" if meeting else
                                               "MacWhisper transcription"),
                summary=_label(row["short_summary"]) or _label(row["long_summary"]),
                identifiers=identifiers,
                segments=segments,
            )):
                report.imported += 1
                report.days.add(day)
            else:
                report.review += 1
    return report
