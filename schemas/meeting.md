---
title: Meeting
type: schema
entity: Meeting
version: 1
schema:
  summary?: string, two or three sentences on what the meeting was for and what came out of it
  decision?(array): string, what was decided
  action?(array): string, an owned task with optional due date, tagged open until done (format in the note body)
  question?(array): string, questions raised and left open
  risk?(array): string, risks or concerns raised
  discussed?(array): Entity, notes, projects or specs the meeting was about
settings:
  validation: warn
  frontmatter:
    date: string, when the meeting happened (YYYY-MM-DD)
    attendees?(array): string, who was there
    workstream?: string, the repository, client, team or area the meeting belongs to
    meeting_type?(enum, kind of meeting): [standup, planning, review, design, retro, one_on_one, client, interview, other]
    source?(enum, where the notes came from): [live_notes, transcript, recording_summary, recollection]
---

# Meeting

A **Meeting** note records what was decided and who owes what. One note per
meeting, named `<YYYY-MM-DD> <short title>`.

Action items are observations in a fixed form, so they can be found and closed
later:

```markdown
- [action] Dana: send the API spec to the partner team (due 2026-12-15) #open
- [action] Sam: benchmark the token bucket #done
```

Useful queries:

- open action items: `bm_search(query="#open", categories=["action"], items=["observation"])`
- meetings with someone: `bm_search(note_types=["meeting"], filters={"attendees": ["Dana"]})`
- decisions from meetings: `bm_search(note_types=["meeting"], categories=["decision"], items=["observation"])`
