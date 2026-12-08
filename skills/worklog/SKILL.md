---
name: worklog
description: Append an entry to today's work log in Basic Memory - what was done, why, decisions, blockers, lessons and the next action - as human-readable Markdown. Use when a stretch of work is finished, when the user says "log this", "write a work log", "add to my log", or when a hook asks you to save a work log. Works for code and non-code work.
argument-hint: (optional short topic for the entry)
---

# Write a work log entry

A work log is **one note per workstream per day**. Each session appends a
timestamped entry, so the note reads as a journal of the day. Write for a
person (or agent) reading it weeks from now with no other context.

## 1. Resolve config

Read `.recordkeeper.json` at the repository root (or the working directory),
then `~/.recordkeeper/config.json`; values in the repository file win.

| Key | Default |
|-----|---------|
| `project` | the Basic Memory default project (`bm_project_list`) |
| `workstream` | the git repository's folder name (`git rev-parse --show-toplevel`), else the working directory's name. For non-code work with no obvious workstream, ask in one short question. |
| `worklogFolder` | `worklogs` |
| `agent` | your harness name: `claude-code`, `antigravity`, `codex`, `cursor`, or `human` when the user dictates |

Pass `project` on every Basic Memory call when it is set.

## 2. Gather

From the conversation and, for code work, from git:

- the goal and why it mattered
- what was done, and how it ended up (working, partial, abandoned)
- checks actually run and their results; never claim a test passed that you did not run
- decisions made, with the reason in a few words
- blockers and failed approaches
- the next concrete action
- a lesson worth keeping, if there is one
- for code work: `git rev-parse --abbrev-ref HEAD`, `git rev-parse --short HEAD`, and the
  stable repository id (`owner/name` from `git remote get-url origin`) when there is a remote

If the session did nothing worth recording (a question answered, a trivial
edit), say so and stop; do not write an empty entry.

## 3. Compose the entry

```markdown
## HH:MM · <agent> · <short topic>
<Two to five sentences of plain prose: the goal, what was done, how it ended
up, why it matters. Mention branch and short SHA for code work.>

- [done] <each concrete outcome>
- [decision] <choice made> - <why>
- [blocker] <what is stuck, and on what>
- [lesson] <what future work should know or avoid>
- [question] <an open question>
- [next] <the next concrete action>
- worked_on [[<Exact Title Of An Existing Note>]]
```

Rules:

- Use local time for `HH:MM`.
- Include at least one `[done]` or `[blocker]`, and at least one `[next]` unless the work is finished.
- Omit categories that have nothing in them; never write "None".
- Only add `worked_on [[...]]` relations to notes that exist (check with `bm_search` by title).
- **Never record secrets**: API keys, tokens, passwords, connection strings with
  credentials, private keys, or personal data beyond people's names. Describe them
  ("rotated the staging DB password") instead.
- No diffs, no long logs, no code blocks over ~10 lines. Link to files by path instead.
- If a decision is durable and the Basic Memory plugin's `bm-decide` skill is available,
  also offer to record it as a decision note.

## 4. Write it

Title: `<YYYY-MM-DD> <workstream> work log`.
Directory: `<worklogFolder>/<workstream>/<YYYY>`.

1. Look for today's note: `bm_read` the identifier
   `<worklogFolder>/<workstream>/<YYYY>/<YYYY-MM-DD> <workstream> work log`.
2. **If it does not exist**, create it with `bm_write`:
   - `title`, `directory` as above, `note_type`: `worklog`
   - `tags`: `["worklog", "<workstream>"]`
   - `metadata`: `{"date": "<YYYY-MM-DD>", "workstream": "<workstream>", "agents": ["<agent>"]}`,
     plus `"repository": "<owner/name>"` for code work with a remote
   - `content`: `# <title>` followed by a blank line and the entry
3. **If it exists**, append the entry with `bm_edit` (`command`: `append`),
   with a blank line before the heading. If `<agent>` is not yet in the note's
   `agents` list, add it with `set_metadata`.

No MCP server? The same calls work from a shell:
`basic-memory tool write --title ... --directory ... --note-type worklog --metadata '{...}' < entry.md`
and `basic-memory tool edit <identifier> --command append --content "..."`.

## 5. Confirm

Reply in one or two lines: the note's path and the `[next]` action you recorded.
