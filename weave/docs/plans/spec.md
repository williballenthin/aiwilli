Weave specification

Status: draft
Last updated: 2026-03-12

1. Purpose

Weave imports outside activity into an Obsidian vault. The implemented sources are routed IMAP email, Google Calendar meeting notes/chats, Claude Code and Pi agent session logs, and GitHub activity.

2. Invocation

Commands:
- `weave monitor [<vault_root>] [options]`
- `weave sync [<vault_root>] [options]`
- `weave import email [<vault_root>] [options]`
- `weave import calendar [<vault_root>] [options] [--days N]`
- `weave import agent-sessions [<vault_root>] [options]`
- `weave import github [<vault_root>] [options]`
- `weave import vault-activity [<vault_root>] [options] [--days N]`
- `weave rebuild daily [<vault_root>] [--verbose] [--quiet]`

Shared option behavior:
- vault root resolution order is positional `<vault_root>`, then `WEAVE_VAULT_ROOT`, then `OBSIDIAN_VAULT_ROOT`
- the resolved vault root must exist
- `--verbose` enables debug logging
- `--quiet` reduces logging to errors only

Command behavior:
- `monitor` runs the long-lived IMAP/maintenance daemon
- `sync` runs one email batch, one calendar import pass, one agent-session import pass, one GitHub import pass, one daily-note rebuild pass, then exits
- `import email` processes one email batch only
- `import calendar` imports calendar notes/chats and supports backfill via `--days` (default: 7)
- `import agent-sessions` imports session JSONL files from `--agent-sessions` or `WEAVE_AGENT_SESSIONS_DIR`; `--days N` limits to files modified within the last N days
- `import github` imports finalized GitHub activity and stores a per-day snapshot file
- `import vault-activity` scans the vault for markdown files created/modified per day and stores a per-day snapshot file
- `rebuild daily` regenerates Weave daily notes and personal-note embed regions from imported notes plus GitHub and vault-activity snapshot files

3. Required runtime environment

Email-monitoring commands (`monitor`, `sync`, `import email`) require:
- `IMAP_HOST`
- `IMAP_USER`
- `IMAP_PASSWORD`
- `WEAVE_BASE_EMAIL`
- `WEAVE_ALLOWED_SENDERS`
- a vault root provided by CLI or env

Calendar import also requires:
- Google OAuth token at `$XDG_CONFIG_HOME/wballenthin/weave/token.json`
- Google OAuth client credentials at `$XDG_CONFIG_HOME/wballenthin/weave/credentials.json`

Agent-session import also requires:
- `WEAVE_AGENT_SESSIONS_DIR` or `--agent-sessions` pointing to a directory with `claude/` and/or `pi/` JSONL files

Note summaries also require:
- a ChatGPT login for the Codex CLI on the host (`codex login`, ChatGPT option), stored in `~/.codex/auth.json`
- summaries use `openai-codex/gpt-6-luna` through the `llm-openai-via-codex` plugin, so they count against the ChatGPT subscription instead of a prepaid API key; Luna is OpenAI's low-cost model for short summarization work
- each host needs its own `codex login`, because refresh tokens rotate and a copied `auth.json` stops working on one of the hosts
- when a summary call fails, the note gets an empty summary and the import continues
- text longer than 200,000 characters is summarized from its start and its end; the middle is not sent to the model
- note summaries leave out base64 images and everything from a top-level `# … Transcript` heading on, so a Gemini meeting doc is summarized from Gemini's own notes and not from the verbatim transcript
- after a failed summary call, the daily-note rebuild waits one hour before it tries that note again

GitHub import also requires:
- `gh` CLI installed and authenticated
- optional `WEAVE_GITHUB_USER` / `--github-user`
- optional `WEAVE_GITHUB_TIMEZONE` / `--github-timezone`

Vault-activity import accepts:
- optional `WEAVE_VAULT_TIMEZONE` (falls back to `WEAVE_GITHUB_TIMEZONE`, then UTC)
- optional `WEAVE_VAULT_WINDOW_DAYS` / `--days` (default: 7)

4. Routing behavior

Routes are hardcoded in code. Allowed senders come from `WEAVE_ALLOWED_SENDERS`.

4.1 Voice route
- to-address: `<WEAVE_BASE_EMAIL local-part>+vnote@<WEAVE_BASE_EMAIL domain>`
- writes into `daily/YYYY/MM/DD/transcriptions/`

4.2 reMarkable route
- to-address: `<WEAVE_BASE_EMAIL local-part>+rm2@<WEAVE_BASE_EMAIL domain>`
- writes into `daily/YYYY/MM/DD/scans/`
- stores attachments in `daily/YYYY/MM/DD/_attachments/`

4.3 TODO route
- to-address: `<WEAVE_BASE_EMAIL local-part>+todo@<WEAVE_BASE_EMAIL domain>`
- writes into `daily/YYYY/MM/DD/todo/`
- stores attachments in `daily/YYYY/MM/DD/_attachments/`

5. Storage model

All generated/imported Weave content lives under `daily/YYYY/MM/DD/`.

Per-day layout:
- `_attachments/`
- `_weave/github activity.md`
- `_weave/vault activity.md`
- `YYYY-MM-DD weave.md`
- `agent sessions/`
- `meeting notes/`
- `transcriptions/`
- `scans/`
- `todo/`

The human-owned personal daily note path is controlled by `.obsidian/daily-notes.json`. The recommended Obsidian configuration is:
- `folder: daily`
- `format: YYYY/MM/DD/YYYY-MM-DD`

6. Imported/generated note behavior

6.1 Voice handler output
- note path: `daily/YYYY/MM/DD/transcriptions/<HHMM> - transcription.md`
- attachment path: `daily/YYYY/MM/DD/_attachments/<HHMM> - <filename>`
- the note includes frontmatter `type: transcript` and `summary`
- attachment embeds are written as relative links from `transcriptions/` to `_attachments/`

6.2 reMarkable handler output
- pdf path: `daily/YYYY/MM/DD/_attachments/<HHMM> - <stem>.pdf`
- note path: `daily/YYYY/MM/DD/scans/<HHMM> - <stem>.md`
- the note includes frontmatter `type: handwriting`, `summary`, and `attachment`, and its body embeds the PDF
- Weave does not transcribe the PDF; the handwriting stays an image in the vault, and no LLM is called for this route

6.3 TODO handler output
- note path: `daily/YYYY/MM/DD/todo/<HHMM> - <sanitized-subject>.md`
- attachment path: `daily/YYYY/MM/DD/_attachments/<HHMM> - <filename>`
- the note includes frontmatter `type: todo` and `summary`, plus a `## <subject>` heading

6.4 Calendar scraper output
- note path: `daily/YYYY/MM/DD/meeting notes/<HHMM> - <sanitized-event-name>.md`
- Gemini variants use `(<Gemini>)` suffix as before
- chat transcripts use `(chat)` suffix as before
- frontmatter includes `summary`, `source`, `type`, calendar/event metadata, and attendees
- `import calendar --days N` controls the backfill window
- file existence still acts as the cache key
- base64-embedded images in the exported doc are replaced with `*(image omitted)*`; Google Docs exports embed slides and screenshots as base64 PNGs, which made single notes several megabytes

6.5 Agent session scraper output
- note path: `daily/YYYY/MM/DD/agent sessions/<session-id>.md`
- frontmatter: `type`, compact `summary`, `agent`, `project`, `session_id`, `session_sha256`
- the body summary lives inside a managed `weave:summary` region
- the note body also includes metrics and the full conversation rendered as callouts
- the conversation shows user messages, assistant text, and the names of the tools each assistant reply called, with repeats counted (`tools: Bash ×3, Read`); it omits tool arguments, tool results, and thinking
- a context compaction shows as a `[!info] Compaction · HH:MM:SS` callout; the compaction summary text is not shown and is not sent to the summary model, because it repeats earlier conversation and can be most of a long session's text
- the `User turns` and `Messages` metrics do not count compactions
- frontmatter `summary` is intended for dense daily-note rendering and targets about 12 words
- sync state is tracked in `$XDG_CACHE_HOME/wballenthin/weave/agent-session-manifest.json`

6.6 GitHub activity import
- GitHub import writes a snapshot file at `daily/YYYY/MM/DD/_weave/github activity.md`
- `YYYY-MM-DD weave.md` copies that snapshot verbatim into the managed `## GitHub activity` section
- the imported body is the compact repository-summary format
- Weave never imports the current local day
- Weave only imports a completed day after the 6-hour stabilization window in the configured local timezone
- once imported, the day is tracked in `$XDG_CACHE_HOME/wballenthin/weave/github-activity-manifest.json`
- import is still best-effort and limited by the recent GitHub user-events feed window

6.7 Vault activity import
- scans markdown (`.md`) files anywhere under the vault, skipping `daily/`, `sink/`, `_weave/`, `_attachments/`, and any hidden/dotfile directories (`.obsidian/`, `.trash/`, `.git/`, ...)
- for each file, reads filesystem birthtime (when available, falling back to `ctime`) and mtime
- a file appears in a day's section as `created` on its creation day and as `modified` on any subsequent edit day inside the window
- writes a snapshot file at `daily/YYYY/MM/DD/_weave/vault activity.md`
- `YYYY-MM-DD weave.md` copies that snapshot verbatim into the managed `## Vault activity` section
- entries are rendered as `- created: [[<path>|<label>]] — <summary>` (label and summary read from frontmatter `title`/`summary` when present); created entries first, then modified, each block sorted by path
- today is omitted; a day finalizes after a 6-hour stabilization window in the configured local timezone
- finalized days are tracked in `$XDG_CACHE_HOME/wballenthin/weave/vault-activity-manifest.json` and skipped on subsequent runs

7. Daily note integration

- Weave-generated daily note path is fixed at `daily/YYYY/MM/DD/YYYY-MM-DD weave.md`
- the personal daily note contains only a managed embed region:
  - `<!-- weave:daily-embed:start -->`
  - `![[daily/YYYY/MM/DD/YYYY-MM-DD weave.md]]`
  - `<!-- weave:daily-embed:end -->`
- Weave-generated daily notes render sections in this order when non-empty:
  - `## TODOs`
  - `## Meetings`
  - `## Capture`
  - `## Agent sessions`
  - `## GitHub activity`
  - `## Vault activity`
- each generated section is wrapped in deterministic HTML comment markers
- standard note sections render compact bullets with aliased wiki-links and optional summaries
- agent sessions render as nested project groups with compact summaries and message counts
- Weave rebuilds daily notes from imported notes plus `_weave/github activity.md`
- as a compatibility measure during migration, daily rebuild also reads legacy `sink/YYYY/MM/DD/*.md` files when they still exist
- daily rebuild removes legacy inline `#weave` lines and legacy managed GitHub sections from the personal daily note while preserving all non-Weave content

8. Message visibility behavior

- a successfully handled routed message is marked `\Seen` after imported note writing and daily-note regeneration succeed
- unrouted messages are left unread
- routed messages with disallowed senders are left unread
- reMarkable-routed messages without PDF attachments are left unread

9. Future extension contract

New email workflows should be added as new handler keys plus new hardcoded routes.

## MacWhisper

On macOS, `monitor` imports finished MacWhisper sessions at startup and every 30 minutes. `sync` checks once and `weave import macwhisper [<vault_root>] [--since YYYY-MM-DD] [--dry-run]` runs without email or calendar credentials. A missing installation is a no-op. Imports default to today and yesterday in Europe/London, overridable with `WEAVE_MACWHISPER_SINCE` and `WEAVE_MACWHISPER_TIMEZONE`; `WEAVE_MACWHISPER_SOURCE_TIMEZONE` overrides the UTC interpretation for naive database timestamps.

Meeting recording start or standalone session creation time determines the daily folder and filename (with a stable ID suffix). Meetings appear under Meetings; standalone transcriptions appear under Capture. Weave does not overwrite existing notes or import suspected duplicates. The daily index uses summaries already saved by MacWhisper; generating a new summary with the configured Weave model requires `WEAVE_MACWHISPER_SUMMARIZE=1`.
