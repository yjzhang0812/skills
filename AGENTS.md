# Agent notes for this repository

This repository publishes agent skills. Read this before changing anything in it.

## What lives where

| Path | What it is |
| --- | --- |
| `skills/<name>/SKILL.md` | A skill written here. The frontmatter `name` always matches the folder. |
| `template/` | The folder a new skill is copied from. Never installed: its `internal: true` keeps it out. |
| `.claude-plugin/plugin.json` | The skills written here, as one Claude Code plugin. Lists every folder under `skills/`. |
| `.claude-plugin/marketplace.json` | That plugin plus every upstream skill, as `git-subdir` sources. The installer reads it. |
| `bin/install.mjs` | What `npx -y github:yjzhang0812/skills` runs. Node, no dependencies: it runs before anything is installed. |
| `scripts/validate_skills.py` | The check CI runs. python3, no dependencies. |

## Rules

- **Never copy an upstream skill into `skills/`.** Upstream skills are marketplace entries fetched
  from their own repositories. Copying one forks it silently and it stops getting upstream fixes.
- **Three registrations per skill:** the folder, the `plugin.json` entry, the README line. The
  validator fails on any one missing. `/skill-scaffold` keeps them together.
- **Run `python3 scripts/validate_skills.py` before committing.** It is the same command CI runs,
  and it takes no setup.
- **Keep `bin/install.mjs` dependency-free.** It executes through `npx` on a machine that has
  installed nothing yet, so anything beyond the Node standard library breaks the install.
- **Say which skills a change affects** when reporting, and name the install path
  (`~/.agents/skills/<name>`) when an already-installed copy will not update itself.

## Adding a skill

See [CONTRIBUTING.md](./CONTRIBUTING.md), or run `/skill-scaffold`.
