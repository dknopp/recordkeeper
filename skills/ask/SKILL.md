---
name: ask
description: Answer a question from the notes, work logs, meeting notes and decisions stored in Basic Memory, citing the notes the answer came from. Use when the user runs /recordkeeper:ask, or asks what was done, decided, discussed, learned or left open - "what did we decide about rate limits", "what did I work on last week", "why did we drop Redis", "what's blocking relay".
argument-hint: <question>
---

# Ask the record

Answer **only from the stored notes**, and show where each fact came from. This
skill reads; it never writes unless the user asks you to save the answer.

## 1. Scope

Resolve `project` from `.recordkeeper.json` (repository root), then
`~/.recordkeeper/config.json`; pass it on every Basic Memory call when set. If the
question names another area or says "everywhere", search with
`all_projects=true` (CLI: `--all-projects`). If `$ARGUMENTS` is empty, ask for
the question.

## 2. Retrieve

Pick the strategy that fits the question; combine them when it helps.

| Question shape | Search |
|---|---|
| Facts, reasons, "why", "how" | `bm_search(query=..., mode="hybrid")` with the question, then with 1-2 rephrasings using likely keywords (names, error text, component names) |
| Time-bounded ("last week", "since Monday") | add `since="7d"` (or the matching window); for "what did I work on" use `note_types=["worklog"]` |
| Decisions | `note_types=["decision"]`, and `categories=["decision"], items=["observation"]` for decisions inside work logs and meetings |
| Blockers, next steps, lessons, questions | `categories=["blocker"]` / `["next"]` / `["lesson"]` / `["question"]` with `items=["observation"]` |
| Meetings and people | `note_types=["meeting"]`, `filters={"attendees": ["<Name>"]}` |
| Action items | use the `actions` skill's query: `query="#open", categories=["action"]` |
| A specific workstream | `filters={"workstream": "<name>"}` |

Ignore hits in `schemas/` (type `schema`): their examples look like real
records but are not.

Then read the 3-6 most relevant notes in full with `bm_read`, not only the
search excerpts. If a note's relations point to something the answer needs
(a decision it `supersedes`, the meeting it `follows_up`), follow them with
`bm_context` or `bm_read`.

Prefer newer notes when sources disagree, and say that they disagree. A
decision with `status: superseded` is history, not the current answer.

## 3. Answer

- Lead with the direct answer in a sentence or two, then the supporting detail.
- Cite every fact with the note it came from as a Markdown link to the file
  path, e.g. `([2026-12-08 relay work log](worklogs/relay/2026/2026-12-08 relay work log.md))`,
  with the entry time or section when the note is long.
- Separate what the notes say from anything you infer, and label inferences.
- If the notes do not answer the question, say so plainly, say what you searched,
  and mention the closest thing you found. Never fill gaps from general knowledge
  and present it as the record.
- For lists (work done this week, open blockers) group by workstream and day.

## 4. Offer to keep it

If the answer took real synthesis (a summary of a month of work, a timeline of
a decision), offer in one line to save it as a note in `answers/` with
`- answers_from [[...]]` relations to its sources. Write it only if the user says yes.
