---
name: meeting
description: Turn meeting notes, a transcript, or the user's recollection into a structured meeting note in Basic Memory - summary, discussion, decisions, owned action items and open questions. Use when the user pastes or points to meeting notes or a transcript, says "save these meeting notes", "write up the meeting", or runs /recordkeeper:meeting.
argument-hint: (optional meeting title, or a path to notes or a transcript)
---

# Save a meeting note

One note per meeting. The value is in **decisions** and **action items with
owners**, so get those right and keep the rest short.

## 1. Resolve config

Read `.recordkeeper.json` at the repository root (or working directory), then
`~/.recordkeeper/config.json`; the repository file wins. Keys: `project` (Basic
Memory project; default: the default project), `meetingFolder` (default
`meetings`), `workstream` (optional default for the meeting's workstream).
Pass `project` on every Basic Memory call when it is set.

## 2. Get the source

- Pasted text or a file path: read it all. A transcript is `source: transcript`;
  typed notes are `live_notes`; a summary from a recording tool is `recording_summary`.
- Nothing given: ask the user to paste notes or tell you what happened
  (`source: recollection`), in one message, not field by field.

Ask at most one follow-up, and only for what you cannot infer: usually the date
(if it is not today) or the owner of an action item.

## 3. Extract

- **Date**, **attendees** (names as written), **meeting_type**
  (`standup, planning, review, design, retro, one_on_one, client, interview, other`),
  **workstream** if obvious.
- **Summary**: two or three sentences - why the meeting happened and what came out of it.
- **Discussion**: a short `###` subsection per topic: options weighed and where it landed.
  Summarize; do not reproduce the transcript.
- **Decisions**: `- [decision] <what was decided>`
- **Action items**: `- [action] <Owner>: <task> (due YYYY-MM-DD) #open`.
  Use `Unassigned` if no owner was named; drop `(due ...)` if no date was given.
  Never invent owners or due dates.
- **Open questions**: `- [question] ...`; **risks**: `- [risk] ...`
- **Relations**: `- discussed [[<Exact Title>]]` only for notes that exist
  (check with `bm_search`). Search for the workstream's recent notes and earlier
  meetings on the same topic; link a previous meeting as `- follows_up [[<Title>]]`.

**Never record secrets** (keys, passwords, tokens, credentials) or sensitive
personal details (health, compensation, performance feedback) unless the user
explicitly asks you to keep them.

## 4. Write it

`bm_write` with:

- `title`: `<YYYY-MM-DD> <short title>` (3-6 words, e.g. `2026-12-08 API rate limit design`)
- `directory`: `<meetingFolder>/<YYYY>`
- `note_type`: `meeting`
- `tags`: `["meeting", "<workstream>"]` (omit the workstream tag if there is none)
- `metadata`: `{"date": "...", "attendees": [...], "meeting_type": "...", "source": "...", "workstream": "..."}`
- `content`:

```markdown
# <title>

## Summary
...

## Discussion
### <topic>
...

## Outcomes
- [decision] ...
- [action] Owner: task (due YYYY-MM-DD) #open
- [question] ...

## Relations
- discussed [[...]]
```

If the user wants the raw transcript kept, write it as a second note titled
`<title> transcript` in `<meetingFolder>/<YYYY>/transcripts` and link it with
`- transcript [[<title> transcript]]`.

## 5. Confirm

Reply with the note's path, the decisions, and the action items as a short list
(owner, task, due), so the user can catch a wrong owner right away.
