from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from datetime import date
from pathlib import Path

import pytest
from click.testing import CliRunner

from weave.app import DailyNoteWriter
from weave.cli import main
from weave.layout import VaultLayout
from weave.macwhisper import import_macwhisper

SINCE = date(2026, 7, 2)


@pytest.fixture
def db(tmp_path: Path) -> Iterator[Path]:
    database = tmp_path / "main.sqlite"
    with closing(sqlite3.connect(database)) as con:
        con.executescript("""
        CREATE TABLE recordedmeeting(id, date, title, matchedCalendarTitle, dateDeleted);
        CREATE TABLE session(
            id, recordedMeetingID, userChosenTitle, originalFilename, dateCreated,
            dateUpdated, dateDeleted, transcriptionDidSucceed, isTransient, isBeingRetranscribed,
            aiSummaryShort, aiSummary);
        CREATE TABLE transcriptline(id, sessionId, speakerID, start, orderIndex, text);
        CREATE TABLE speaker(id, name);
        INSERT INTO speaker VALUES (1, 'Alex');
        INSERT INTO recordedmeeting VALUES (
            x'01', '2026-07-01 23:10:00', 'call', 'Weekly planning', NULL);
        INSERT INTO session VALUES
          (x'10', x'01', NULL, NULL, '2026-07-01 23:10:00', '2026-07-02', NULL, 1, 0, 0,
            'Agreed the dates.', NULL),
          (x'11', x'01', NULL, NULL, '2026-07-01 23:10:00', '2026-07-01', NULL, 1, 0, 0,
            NULL, NULL),
          (x'20', NULL, NULL, 'Diary memo', '2026-07-01 23:10:00', NULL, NULL, 1, 0, 0,
            NULL, NULL),
          (x'21', NULL, NULL, 'Another memo', '2026-07-01 23:10:00', NULL, NULL, 1, 0, 0,
            NULL, NULL),
          (x'22', NULL, NULL, 'Incomplete', '2026-07-01 23:10:00', NULL, NULL, 0, 0, 0,
            NULL, NULL),
          (x'23', NULL, NULL, 'Re-running', '2026-07-01 23:10:00', NULL, NULL, 1, 0, 1,
            NULL, NULL),
          (x'24', NULL, NULL, 'Too early', '2026-07-01 22:59:00', NULL, NULL, 1, 0, 0,
            NULL, NULL);
        INSERT INTO transcriptline VALUES
          (1, x'10', 1, 41000, 1, 'Later segment'),
          (2, x'10', 1, 1000, 0, 'First segment'),
          (3, x'11', 1, 10, 0, 'Old version'),
          (4, x'20', NULL, 60, 0, 'Private raw text'),
          (5, x'21', NULL, 60, 0, 'Second memo [[not a real link]]'),
          (6, x'22', NULL, 60, 0, 'Incomplete'),
          (7, x'23', NULL, 60, 0, 'Re-running'),
          (8, x'24', NULL, 60, 0, 'Too early');
        """)
        con.commit()
        yield database


def test_cli_import_dry_run_and_repeat(db: Path, tmp_path: Path) -> None:
    root = tmp_path / "vault"
    root.mkdir()
    runner = CliRunner()
    args = ["import", "macwhisper", str(root), "--db", str(db), "--since", SINCE.isoformat()]
    original = db.read_bytes()
    result = runner.invoke(main, [*args, "--dry-run"])
    assert result.exit_code == 0, result.output
    assert "would import 3" in result.output
    assert not list(root.iterdir())
    result = runner.invoke(main, args, env={"WEAVE_MACWHISPER_SUMMARIZE": "0"})
    assert result.exit_code == 0, result.output
    assert "imported 3" in result.output
    day = root / "daily/2026/07/02"
    [meeting] = list((day / "meeting notes").glob("*.md"))
    transcriptions = list((day / "transcriptions").glob("*.md"))
    assert len(transcriptions) == 2
    assert all(p.name.startswith("2026-07-02 001000 - ")
               for p in [meeting, *transcriptions])
    raw = meeting.read_text()
    assert raw.index("[00:00:01] Alex: First") < raw.index("[00:00:41] Alex: Later")
    assert "Old version" not in raw
    daily = (day / "2026-07-02 weave.md").read_text()
    assert "Weekly planning" in daily and "Agreed the dates." in daily
    assert "Diary memo" in daily and "Another memo" in daily
    assert "Private raw text" not in result.output
    personal = root / "2026-07-02.md"
    assert "2026-07-02 weave.md" in personal.read_text()
    meeting.write_text(raw + "\nUser edit\n")
    result = runner.invoke(main, args, env={"WEAVE_MACWHISPER_SUMMARIZE": "0"})
    assert result.exit_code == 0, result.output
    assert "imported 0; already imported 3" in result.output
    assert meeting.read_text().endswith("User edit\n")
    assert db.read_bytes() == original


def test_summary_requires_opt_in(db: Path, tmp_path: Path,
                                 monkeypatch: pytest.MonkeyPatch) -> None:
    root = tmp_path / "vault"
    root.mkdir()
    import_macwhisper(VaultLayout(root), db=db, since=SINCE)
    submitted: list[str] = []

    class FakeSummarizer:
        def summarize(self, content: str) -> str:
            submitted.append(content)
            return "Example summary."

    monkeypatch.setenv("WEAVE_MACWHISPER_SUMMARIZE", "0")
    writer = DailyNoteWriter(root, summarizer=FakeSummarizer())
    writer.sync_day(SINCE)
    assert not submitted
    monkeypatch.setenv("WEAVE_MACWHISPER_SUMMARIZE", "1")
    writer.sync_day(SINCE)
    assert len(submitted) == 2
    assert any("Private raw text" in text for text in submitted)


def test_default_db_absent_is_noop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("weave.macwhisper.MACWHISPER_DB", tmp_path / "missing.sqlite")
    result = CliRunner().invoke(main, ["import", "macwhisper", str(tmp_path)])
    assert result.exit_code == 0
    assert "not found" in result.output
    assert not list(tmp_path.iterdir())
