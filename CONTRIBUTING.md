# Contributing

## Adding a skill

`/skill-scaffold` does all of this; the steps are here so they can be done by hand and reviewed.

1. `cp -R template skills/<name>`. The name is lowercase kebab-case, is the folder, the frontmatter
   `name`, and the slash command, and must not collide with an upstream entry in
   [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json).
2. Write `skills/<name>/SKILL.md`. Delete the `internal: true` line from the copied frontmatter.
3. Add `"./skills/<name>"` to `skills` in
   [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json), alphabetically.
4. Add a line for it to the README under **Skills written here**.
5. `python3 scripts/validate_skills.py`, then commit.

## What a SKILL.md owes its reader

The reader is an agent in the middle of a task, deciding in one line whether to load the page.

- **The description is the trigger.** Start it with "Use when" and name the situations, not the
  contents. "Use when adding a skill to this repository" fires; "A helper for skills" does not.
- **The body is a workflow, not an essay.** Numbered steps, real commands, the order they run in.
- **Say what not to do** where a wrong move is likely, and say what the skill does not cover.
- **Push the rest into `references/`.** A skill the agent loads often should stay short; material
  needed once in ten runs belongs in a linked file.
- **Name the sibling skills** a step hands off to, so the set composes instead of overlapping.

## Adding an upstream skill

Upstream skills are never copied here. Add an entry to `plugins` in
[`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json):

```json
{
  "name": "<install name>",
  "description": "<one line>",
  "source": { "source": "git-subdir", "url": "<owner>/<repo>", "path": "<path/to/skill>" },
  "skills": ["./"]
}
```

`path` points at the folder holding that skill's `SKILL.md`. Add a row to the README's upstream
table, and check the upstream's license while you are there: this repository's MIT license covers
only what it contains.

`bin/install.mjs` reads that file, so a new entry is installed by the same one-line command with
nothing else to change.

## Removing a skill

Delete the folder, its `plugin.json` entry, and its README line. An install that already copied it
keeps its copy at `~/.agents/skills/<name>`; say so when reporting the removal.

## Before every commit

```bash
python3 scripts/validate_skills.py   # skills and manifests agree
node bin/install.mjs --help          # the install calls still resolve
```

CI runs both on every push and pull request.
