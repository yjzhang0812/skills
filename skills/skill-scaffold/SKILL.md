---
name: skill-scaffold
description: "Use when adding a skill to this repository, renaming one, or removing one: it writes the folder from the template and keeps the manifests, the validator, and the README in step."
license: MIT
metadata:
  author: yjzhang0812
---

# Skill Scaffold

Adding a skill here is four files and three registrations. Miss one registration and the skill
installs from `npx skills add` but never appears as a Claude Code plugin, or appears and fails
validation in CI. This skill does the whole set.

## When to Use

- "add a skill called X to my skills repo"
- "rename the X skill"
- "delete the X skill"
- a new `skills/<name>/` folder exists but `plugin.json` or the README does not mention it

## Add a Skill

1. **Pick the name.** Lowercase, kebab-case, a verb or a noun phrase an agent would recognize in a
   prompt. It is the folder name, the `name:` in frontmatter, and the slash command (`/<name>`).
   It must not collide with an upstream entry in `.claude-plugin/marketplace.json`.

2. **Copy the template:**

   ```bash
   cp -R template skills/<name>
   ```

3. **Write `skills/<name>/SKILL.md`.** Replace every placeholder. The frontmatter is the whole
   trigger surface, so spend the effort there:

   - `name` matches the folder exactly.
   - `description` starts with "Use when" and names the situations that should fire it, not what
     the skill contains. An agent reads only this line when deciding whether to load the skill.
   - `disable-model-invocation: true` if the skill should load only when you type `/<name>`.
   - Drop the `metadata.internal` line the template carries; it keeps `template/` out of installs
     and the validator rejects it on a published skill.

   The body is the workflow: what to do, in order, with the commands spelled out. Put anything the
   agent needs only sometimes in `references/` and link it, so the skill itself stays short.

4. **Register it in `.claude-plugin/plugin.json`** by adding `"./skills/<name>"` to `skills`, in
   alphabetical order.

5. **List it in the README** under Automatic (the agent fires it on its own) or Invoked by you
   (it carries `disable-model-invocation: true`), with the same one-line summary as the frontmatter.

6. **Validate and commit:**

   ```bash
   python3 scripts/validate_skills.py
   git add -A && git commit -m "Add /<name> skill"
   ```

## Rename a Skill

`git mv skills/<old> skills/<new>`, then the `name:` in its frontmatter, the `plugin.json` entry,
the README line, and every `/<old>` mention in other skills. The validator catches the first three;
`grep -rn '<old>' .` catches the rest.

## Remove a Skill

Delete the folder, its `plugin.json` entry, and its README line. An install that already copied it
keeps its copy: say so when you report the removal, and name the path
(`~/.agents/skills/<name>`) so it can be deleted by hand.

## What the Validator Checks

`scripts/validate_skills.py` fails on a skill whose `SKILL.md` is missing, whose frontmatter has no
`name` or `description`, whose `name` does not match its folder, which is marked `internal: true`,
or which is not listed in `plugin.json` — and on a `plugin.json` entry with no folder behind it. CI
runs it on every push; run it before committing and the push stays green.

## References

- [references/frontmatter.md](./references/frontmatter.md) - every frontmatter key Claude Code reads,
  and the three that travel outside it.
