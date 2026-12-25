# Skills

[![CI](https://github.com/yjzhang0812/skills/actions/workflows/ci.yml/badge.svg)](https://github.com/yjzhang0812/skills/actions/workflows/ci.yml)

Skills for AI coding agents, installable with one command. Skills written here live in
[`skills/`](./skills); the upstream skills this setup runs with are fetched from their own
repositories at install time, so nothing of them is copied here and an install is always upstream's
latest.

## Install

Two lines. The first puts one copy under `~/.agents/skills`, the directory Codex, GitHub Copilot,
OpenCode, and most other agents read. The second installs the same copy and adds a symlink for
Claude Code:

```bash
npx -y github:yjzhang0812/skills -g
npx -y github:yjzhang0812/skills -g -a claude-code universal
```

`universal` is that one `~/.agents/skills` directory: a named agent gets a symlink into it rather
than a copy of its own, so `-a claude-code universal` leaves one copy on disk with Claude Code
pointing at it. Leave `universal` out of an agent list and the installer adds it back, so the second
line spells out what runs either way.

Each call underneath is `npx -y skills add <target> <your flags>`, unattended, so nothing prompts
and an existing copy is overwritten. Your flags pass through to every call: `-g` for your user
instead of the current project, `-a <agents>` for the agents that get a symlink, `--copy` to copy
instead of symlinking. Two flags are added unless you set them yourself: `-y`, because the CLI's
overwrite prompt would stall an unattended run, and `-a universal`, because without an agent list
the CLI installs to every agent it has heard of.

One entry at a time, with `--only` (repeatable; `self` means the skills written here):

```bash
npx -y github:yjzhang0812/skills -g --only unslop
npx -y github:yjzhang0812/skills -g --only self rubber-duck-review
```

`--help` prints the calls and runs none of them. A call that fails does not stop the rest: the run
ends with the failures listed and exits 1.

Or as a Claude Code plugin. [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json)
publishes the skills written here as one plugin and each upstream skill under its own name
(`/plugin install unslop@yjzhang0812-skills`):

```text
/plugin marketplace add yjzhang0812/skills
/plugin install yjzhang0812-skills@yjzhang0812-skills
```

## Skills written here

- [/skill-scaffold](./skills/skill-scaffold/SKILL.md) - Add, rename, or remove a skill in this
  repository with its manifests, validator, and README kept in step

## Upstream skills

Skills written in other repositories, listed here so one install command brings the whole working
set. Each is fetched from its upstream's default branch, with upstream's own frontmatter and
triggers.

| Skill | What it does | From |
| --- | --- | --- |
| [/unslop](https://github.com/cursor/plugins/tree/HEAD/pstack/skills/unslop) | Cuts AI tells from any writing | [cursor/plugins](https://github.com/cursor/plugins) |
| [/code-standards](https://github.com/Vivswan/skills/tree/HEAD/skills/code-standards) | Maintainability standards for code changes, folded into reviews | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/craft-skills-and-memories](https://github.com/Vivswan/skills/tree/HEAD/skills/craft-skills-and-memories) | Create and repair skills and memories at their canonical source | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/natural-writing](https://github.com/Vivswan/skills/tree/HEAD/skills/natural-writing) | Prose without AI writing tells | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/never-twice](https://github.com/Vivswan/skills/tree/HEAD/skills/never-twice) | Climb a repeated failure to the most durable fix, and remove no guard without a successor | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/no-invalid-states](https://github.com/Vivswan/skills/tree/HEAD/skills/no-invalid-states) | Invariants out of scattered runtime checks and into the strongest mechanism the language provides | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/rubber-duck-review](https://github.com/Vivswan/skills/tree/HEAD/skills/rubber-duck-review) | Cross-model, read-only second opinion on code changes or a document | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/think-in-trees](https://github.com/Vivswan/skills/tree/HEAD/skills/think-in-trees) | Place a thing in the whole tree before deciding where it belongs | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/understanding-text](https://github.com/Vivswan/skills/tree/HEAD/skills/understanding-text) | Text a reader studies to understand or decide: proposals, reports, tutorials, write-ups | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/verify-with-controls](https://github.com/Vivswan/skills/tree/HEAD/skills/verify-with-controls) | Controls and evidence before a zero, alarm, success claim, or stillness becomes a conclusion | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/working-text](https://github.com/Vivswan/skills/tree/HEAD/skills/working-text) | Working text a colleague scans to get work done, from a README to a PR or a diagram | [Vivswan/skills](https://github.com/Vivswan/skills) |
| [/writing-loop](https://github.com/Vivswan/skills/tree/HEAD/skills/writing-loop) | Revision passes over text that already exists, each changing only what it owns | [Vivswan/skills](https://github.com/Vivswan/skills) |

Each one alone, through the skills CLI, without this repository:

```bash
npx skills add cursor/plugins/pstack/skills/unslop -g
npx skills add Vivswan/skills/skills/rubber-duck-review -g
```

Upstream skills keep their own licenses: [cursor/plugins](https://github.com/cursor/plugins) and
[Vivswan/skills](https://github.com/Vivswan/skills) each state theirs, and the MIT license here
covers only what this repository contains.

## Writing a skill

A skill is one folder under `skills/` with a `SKILL.md` that holds the whole workflow. Everything
else is optional: `references/` for material loaded on demand, `scripts/` for anything it runs,
`.codex-plugin/` and `agents/` for display metadata in Codex.

Run `/skill-scaffold` and it writes the folder from [`template/`](./template) and registers it, or
do it by hand and follow [CONTRIBUTING.md](./CONTRIBUTING.md). Either way, before committing:

```bash
python3 scripts/validate_skills.py
```

It holds the skills and the manifests to each other, and CI runs the same command on every push.

## Layout

```text
skills/<name>/SKILL.md        a skill written here
template/                     the folder /skill-scaffold copies
bin/install.mjs               what `npx -y github:yjzhang0812/skills` runs
scripts/validate_skills.py    the check CI runs
.claude-plugin/plugin.json    the skills written here, as a Claude Code plugin
.claude-plugin/marketplace.json  that plugin plus every upstream skill
```

## License

[MIT](./LICENSE).
