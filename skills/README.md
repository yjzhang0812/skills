# Skills

One folder per skill, each with a `SKILL.md` that is the whole workflow. Everything else in the
folder is optional: `references/` for material the skill loads on demand, `scripts/` for anything it
runs, and `.codex-plugin/` with `agents/` for display metadata in Codex.

To add one, run `/skill-scaffold` or follow
[skill-scaffold/SKILL.md](./skill-scaffold/SKILL.md) by hand. The upstream skills this repository
installs alongside these are not copied here; they live in
[`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json) and are fetched from their
own repositories at install time.
