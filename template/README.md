# Template Skill

The starting point for a new skill. Copy the folder, then replace the placeholders:

```bash
cp -R template skills/<your-skill-name>
```

| File | Needed? | What to change |
| --- | --- | --- |
| `SKILL.md` | Yes | Everything, and delete `internal: true` from the frontmatter. |
| `README.md` | No | This file. Delete it, or rewrite it as the skill's own page. |
| `.codex-plugin/plugin.json` | No | Display metadata for Codex. Name, description, homepage. |
| `agents/openai.yaml` | No | Codex display name, kept identical to the `SKILL.md` H1. |
| `references/` | No | Material the skill loads on demand. Delete if it has none. |

Then register the skill in `.claude-plugin/plugin.json` and the root README, and run
`python3 scripts/validate_skills.py`. `/skill-scaffold` does all of this for you.
