---
name: setup
description: One-time setup for recordkeeper - checks Basic Memory is connected, picks or creates the Basic Memory project, seeds the worklog and meeting schemas, and writes the recordkeeper config. Use when the user runs /recordkeeper:setup or asks to set up recordkeeper, work logs or meeting notes.
argument-hint: (no arguments - runs a short interview)
---

# Set up recordkeeper

Keep it short: skip any question whose answer is already obvious.

## 1. Check Basic Memory

Call `bm_project_list()`. If the tool does not exist, Basic Memory's MCP server
is not connected: tell the user to run

```
uv tool install basic-memory
claude mcp add basic-memory -s user -- basic-memory mcp
```

(other agents: add an MCP server with command `basic-memory`, args `["mcp"]`),
restart the agent, and run setup again. Stop here.

## 2. Interview

1. **Project.** Show the projects from `bm_project_list()`. Ask which one holds the
   records, or offer to create one (`bm_project_create`, default name `records`,
   default path `~/records`). One project for all work keeps `/ask` simple; use
   separate projects only for things that must stay apart (e.g. a client's work).
2. **Scope of this config.** User-level (`~/.recordkeeper/config.json`, every
   repository) or this repository (`.recordkeeper.json` at the repository root)?
   Default: user-level, plus a repository file only when this repository needs a
   different project or workstream name.
3. **Workstream** (repository config only): default is the repository folder's name.
4. **Stop-hook nudge** (Claude Code): after enough file edits, the agent is asked
   to write a work log before it finishes. Options: `block` (the agent writes the log
   itself - default), `remind` (you see a reminder), `off`. And the edit threshold
   (default 5).

## 3. Write the config

```json
{
  "project": "<project name>",
  "workstream": "<only in a repository file>",
  "worklogFolder": "worklogs",
  "meetingFolder": "meetings",
  "nudge": "block",
  "nudgeAfterEdits": 5
}
```

Merge into an existing file instead of overwriting it; show the user the result.

## 4. Seed the schemas

The schema files are in this plugin at `schemas/worklog.md` and `schemas/meeting.md`
(two directories up from this skill, then `schemas/`). For each:

1. Skip it if the project already has it: `bm_search(note_types=["schema"], query="<Work Log|Meeting>")`
   or `bm_read("schemas/<Work Log|Meeting>")`. Never overwrite a schema the user may have edited.
2. Otherwise `bm_write` with `directory="schemas"`, `note_type="schema"`,
   `title` = the schema's title, `content` = the Markdown **after** the frontmatter,
   and `metadata` = the frontmatter's `entity`, `version`, `schema` and `settings`
   as a nested object (enum values as JSON arrays). Do not put the frontmatter in `content`.
3. Check one with `bm_read(..., output_format="json", include_frontmatter=true)`:
   `schema` and `settings` must come back as objects, not strings.

## 5. Recommend the rest

Tell the user, in a few lines:

- The official Basic Memory plugin adds session briefings, checkpoints before
  compaction, and decision and task notes; recordkeeper is built to sit beside it:
  `bm install claude-code`.
- The project folder is plain Markdown: putting it under git (`git init` in the
  project folder, commit regularly) gives history and backup. Obsidian can open it
  as a vault.
- Try it: `/recordkeeper:worklog`, `/recordkeeper:meeting`, `/recordkeeper:ask <question>`.
