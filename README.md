# recordkeeper

Work logs, meeting notes, action items and `/ask` for AI agents, stored as plain,
human-readable Markdown in [Basic Memory](https://github.com/basicmachines-co/basic-memory),
which indexes everything for hybrid full-text and vector search.

recordkeeper is a **companion** to Basic Memory, not a replacement. Basic Memory
owns storage, the MCP server, the index and search. Its official Claude Code
plugin covers session briefings, checkpoints before compaction, and decision and
task notes. recordkeeper adds what those leave out:

| Piece | What it does |
|---|---|
| `worklog` skill | Appends a timestamped entry to one note per workstream per day: what was done, decisions, blockers, lessons, next action. |
| `meeting` skill | Turns notes or a transcript into a meeting note with decisions and owned action items. |
| `actions` skill | Lists open action items (by owner, workstream, overdue) and closes them. |
| `ask` skill | Answers questions from the stored notes, citing the files the answer came from. |
| `setup` skill | Picks the Basic Memory project, seeds the schemas, writes the config. |
| Stop hook | After N file edits without a work log, asks the agent to write one before it stops. |
| `schemas/` | Basic Memory schemas for `worklog` and `meeting` notes, so they can be queried by field. |
| `templates/` | The same note shapes for people writing by hand (works as Obsidian templates). |
| `portable/AGENTS.md` | The rules for agents that are not Claude Code: Antigravity, Codex, Cursor. |

## How notes are laid out

```
<basic memory project>/
  worklogs/<workstream>/<YYYY>/<YYYY-MM-DD> <workstream> work log.md
  meetings/<YYYY>/<YYYY-MM-DD> <title>.md
  schemas/Work Log.md, Meeting.md
  ... plus whatever else you and Basic Memory put there (decisions/, sessions/, notes)
```

A work log entry:

```markdown
## 14:05 · claude-code · Fix retry loop in uploader
Uploads failed silently after the third retry because the backoff counter was
never reset. Reset it after each successful chunk and added a regression test.

- [done] Reset the backoff counter after a successful chunk upload
- [next] Add a test for the 5xx retry path
- [lesson] The S3 client already retries; our wrapper doubled the retries
```

Action items in meeting notes: `- [action] Dana: send the API spec (due 2026-12-15) #open`,
changed to `#done` when finished.

## Install

1. Basic Memory and its MCP server (needs [uv](https://docs.astral.sh/uv/)):

   ```powershell
   uv tool install "basic-memory[milvus]"
   claude mcp add basic-memory -s user -- basic-memory mcp
   ```

   The `[milvus]` extra only matters for a Postgres backend with Milvus vectors;
   the default local SQLite index uses `sqlite-vec` and needs no extra setup.

2. recordkeeper, as a Claude Code plugin (or pass a local checkout's path instead of `dknopp/recordkeeper`):

   ```powershell
   claude plugin marketplace add dknopp/recordkeeper
   claude plugin install recordkeeper@recordkeeper
   ```

3. Optional, recommended: the official Basic Memory plugin for briefings and checkpoints:
   `bm install claude-code`.

4. Restart Claude Code and run `/recordkeeper:setup`.

**Other agents** (Antigravity, Codex, Cursor): connect the Basic Memory MCP server
(command `basic-memory`, args `["mcp"]`), copy `skills/*` into the agent's skills
folder if it supports skills, and paste `portable/AGENTS.md` into the repository's
`AGENTS.md` or the agent's global rules. The Stop hook is Claude Code only.

## Config

`~/.recordkeeper/config.json` (user-level), overridden per key by
`.recordkeeper.json` at a repository's root:

```json
{
  "project": "records",
  "workstream": "relay",
  "worklogFolder": "worklogs",
  "meetingFolder": "meetings",
  "nudge": "block",
  "nudgeAfterEdits": 5
}
```

| Key | Default | Meaning |
|---|---|---|
| `project` | Basic Memory's default project | where notes are written and searched |
| `workstream` | the repository folder's name | groups work logs; set it in a repository file |
| `worklogFolder` / `meetingFolder` | `worklogs` / `meetings` | top-level folders |
| `nudge` | `block` | Stop hook: `block` (the agent writes the log), `remind` (you see a message), `off` |
| `nudgeAfterEdits` | `5` | file edits since the last work log before the hook fires |

## Using it

- `/recordkeeper:worklog` (or "log this") at the end of a piece of work. The Stop
  hook asks for it if you forget.
- `/recordkeeper:meeting` and paste notes or a transcript, or give a file path.
- `/recordkeeper:actions`, `/recordkeeper:actions Dana`, `/recordkeeper:actions overdue`,
  `/recordkeeper:actions done <item>`.
- `/recordkeeper:ask what did we decide about rate limits?`

Management (backup, cleanup, reindex) is Basic Memory's: put the project folder
under git for history and backup, and use `basic-memory doctor`, `basic-memory reindex`,
`basic-memory tool schema-validate --note-type worklog`.

## Development

```powershell
uv run --no-project --with pyyaml python -m unittest discover -s tests -v
claude plugin validate .
```

## License

[AGPL-3.0](LICENSE).
