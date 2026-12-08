---
title: Work Log
type: schema
entity: Worklog
version: 1
schema:
  done?(array): string, what was completed in an entry
  next?(array): string, the next concrete action left for whoever picks this up
  blocker?(array): string, what is stuck and why
  decision?(array): string, choices made while working (durable ones also get a decision note)
  lesson?(array): string, something future work should know or avoid
  question?(array): string, open questions nobody has answered yet
  worked_on?(array): Entity, notes, specs, tasks or components this work touched
settings:
  validation: warn
  frontmatter:
    date: string, the day this log covers (YYYY-MM-DD)
    workstream: string, what the work is about - a repository name, client, team or area
    repository?: string, stable repository identifier such as owner/name, for code work
    agents?(array): string, who wrote entries - claude-code, antigravity, codex, human
---

# Work Log

A **Worklog** is one note per workstream per day. Every work session, by any
agent or by a human, appends a timestamped entry to it, so the note reads as a
journal of the day and stays readable on its own.

Each entry is a `## HH:MM · <agent> · <topic>` heading, a few sentences of
plain prose saying what happened and why, then observations:

```markdown
## 14:05 · claude-code · Fix retry loop in uploader
Uploads failed silently after the third retry because the backoff counter was
never reset. Reset it after each successful chunk and added a regression test.

- [done] Reset the backoff counter after a successful chunk upload
- [next] Add a test for the 5xx retry path
- [lesson] The S3 client already retries; our wrapper doubled the retries
- worked_on [[Uploader]]
```

Find work logs by structured recall:

- `bm_search(note_types=["worklog"], filters={"workstream": "relay"})`
- `bm_search(query="retry", note_types=["worklog"], since="7d")`
- `bm_search(categories=["next"], items=["observation"], since="3d")`
- `bm_search(categories=["blocker"], items=["observation"])`

Work logs complement session checkpoints: a checkpoint is a resume cursor for
one session, a work log is the running record of the day.
