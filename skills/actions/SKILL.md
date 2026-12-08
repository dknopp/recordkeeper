---
name: actions
description: List, filter and close action items recorded in meeting notes and work logs in Basic Memory. Use when the user asks "what are my open action items", "what does Dana owe", "what's overdue", "mark the API spec action done", or runs /recordkeeper:actions.
argument-hint: (optional: an owner, a workstream, "overdue", or "done <item>")
---

# Action items

Action items are observations in this form, in meeting notes and work logs:

```markdown
- [action] Dana: send the API spec to the partner team (due 2026-12-15) #open
```

Closing one changes `#open` to `#done`. That is the whole state model.

Resolve `project` from `.recordkeeper.json` (repository root), then
`~/.recordkeeper/config.json`, and pass it on every Basic Memory call when set.
If the user says "everywhere" or "all projects", pass `all_projects=true` (or
`--all-projects` on the CLI) instead.

## List

1. `bm_search(query="#open", categories=["action"], items=["observation"], page_size=50)`.
   Page through until no results remain. Skip hits in `schemas/`; those are examples.
2. Filter as asked:
   - by owner: the text before the first `:`
   - by workstream: `filters={"workstream": "<name>"}`, or read the note's frontmatter
   - overdue: a `(due YYYY-MM-DD)` before today
3. Present a table sorted by due date (no date last): owner, task, due, source note path.
   Mark overdue items. If nothing is open, say so in one line.

## Close

1. Find the item: search as above, with words from the item as the query.
   If more than one item matches, list them and ask which.
2. `bm_edit(identifier=<note>, command="find_replace", find_text="<the exact action line>",
   content="<the same line with #open replaced by #done>", expected_replacements=1)`.
3. Confirm with the line as it now reads and the note's path.

## Add

To add an action item after the meeting, put it in that meeting's note:
`bm_edit(identifier=<note>, command="find_replace")` to insert the new line right
after the last `- [action]` line, or `command="append"` if the note has none. For
work that is not tied to a meeting, record it as a `[next]` in today's work log
with the `worklog` skill. Never invent owners or due dates.
