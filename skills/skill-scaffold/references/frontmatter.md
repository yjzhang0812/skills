# SKILL.md Frontmatter

Load this when a skill needs a key beyond `name` and `description`.

## Read by Claude Code

| Key | Type | What it does |
| --- | --- | --- |
| `name` | string | The slash command and the install name. Defaults to the folder name; set it anyway, and keep the two identical. |
| `description` | string | The only text an agent reads when deciding to load the skill. Start with "Use when". |
| `when_to_use` | string | Appended to `description` in the listing. Prefer one well-written `description`. |
| `disable-model-invocation` | boolean | `true` means the skill loads only when the user types `/<name>`. |
| `user-invocable` | boolean | `false` hides the skill from the `/` menu. Rare: a skill the model alone fires. |
| `allowed-tools` / `disallowed-tools` | string or list | Narrows the tools available while the skill runs. |
| `argument-hint`, `arguments` | string or list | Argument help for the slash command. |
| `model`, `effort`, `context`, `agent`, `background` | string | Run the skill on a different model, effort, or in a forked context or subagent. |
| `paths` | list | Limits the skill to matching paths. |
| `license`, `metadata`, `compatibility` | string / map / string | Carried, not acted on. `compatibility` caps at 500 characters. |

The combined `description` and `when_to_use` text is truncated at 1,536 characters in the listing.
A name cannot contain control characters, unusual blanks, or `<` and `>`.

## Travels outside Claude Code

Uploaded to claude.ai or through the Skills API, only `name`, `description`, `license`,
`compatibility`, `metadata`, and `allowed-tools` are accepted. Any other key is a hard error there,
so a skill meant to travel keeps to those six.

## Codex and other agents

Codex reads the same `SKILL.md`. The optional `.codex-plugin/plugin.json` and `agents/openai.yaml`
beside it only add display metadata; nothing breaks without them. Keep the display name in those
files identical to the `SKILL.md` H1, or the skill shows two different names in two places.
