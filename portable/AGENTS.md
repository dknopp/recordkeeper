# Record keeping (recordkeeper)

Paste this section into a repository's `AGENTS.md` (Codex, Cursor, Antigravity
and others read it), or into your agent's global rules. It assumes the Basic
Memory MCP server is connected (command `basic-memory`, args `["mcp"]`).

The full procedures are the skills in recordkeeper's `skills/` folder
(`worklog`, `meeting`, `actions`, `ask`). They are standard `SKILL.md` files: if
your agent supports skills, copy those folders into its skills directory.

## Rules

- **Work log.** When you finish a meaningful stretch of work, append an entry to
  today's work log in Basic Memory. The note is
  `worklogs/<workstream>/<YYYY>/<YYYY-MM-DD> <workstream> work log` (type `worklog`;
  frontmatter `date`, `workstream`, `agents`). Create it with `bm_write` if it does
  not exist, otherwise `bm_edit` with `command: append`. `<workstream>` is the
  repository folder's name unless `.recordkeeper.json` says otherwise.
- **Entry format.**

  ```markdown
  ## HH:MM · <your agent name> · <short topic>
  <Two to five sentences: goal, what was done, how it ended up, why it matters.>

  - [done] ...
  - [decision] ... - <why>
  - [blocker] ...
  - [lesson] ...
  - [next] <the next concrete action>
  ```

- **Meetings.** Meeting notes go in `meetings/<YYYY>/<YYYY-MM-DD> <title>` (type
  `meeting`; frontmatter `date`, `attendees`, `meeting_type`, `source`), with
  `## Summary`, `## Discussion`, and `## Outcomes` holding `- [decision] ...` and
  `- [action] Owner: task (due YYYY-MM-DD) #open`. Never invent owners or dates.
- **Recall first.** Before answering questions about past work, decisions or
  meetings, search Basic Memory (`bm_search`, mode `hybrid`) and cite the notes'
  file paths. Say so when the notes do not answer the question.
- **Never record secrets** (keys, tokens, passwords, credentials) or sensitive
  personal details.
- Config: `.recordkeeper.json` at the repository root, then
  `~/.recordkeeper/config.json` (`project`, `workstream`, `worklogFolder`, `meetingFolder`).
