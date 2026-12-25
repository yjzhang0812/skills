#!/usr/bin/env python3
"""Hold the skills and the manifests to each other.

Run it before every commit; CI runs the same command. It needs python3 and nothing else.

Checks, in order of what breaks when they fail:
  - every skills/<name>/ has a SKILL.md whose frontmatter carries name and description
  - that name matches the folder, so /<name> and the install name agree
  - no published skill is marked internal (the skills CLI silently drops it)
  - .claude-plugin/plugin.json lists exactly the skill folders that exist
  - .claude-plugin/marketplace.json parses, its entry names are unique, no upstream entry
    shadows a local skill, and every git-subdir source names a url and a path
  - README.md mentions every local skill and every upstream entry
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

problems: list[str] = []


def fail(where: str, message: str) -> None:
    problems.append(f"{where}: {message}")


def frontmatter(path: Path) -> dict[str, str]:
    """The top-level scalar keys of a SKILL.md's YAML frontmatter, plus nested keys as parent.child.

    A line-based reader, not a YAML parser: it handles the keys a SKILL.md actually carries
    (scalars and a one-level metadata map) and ignores the rest.
    """
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail(rel(path), "no YAML frontmatter: the file must start with a --- line")
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        fail(rel(path), "frontmatter is never closed by a --- line")
        return {}
    keys: dict[str, str] = {}
    parent = ""
    for line in text[4:end].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indented = line[0] in " \t"
        match = re.match(r"^\s*([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not match:
            continue
        key, value = match.group(1), match.group(2).strip()
        value = value[1:-1] if len(value) > 1 and value[0] == value[-1] in "\"'" else value
        if indented and parent:
            keys[f"{parent}.{key}"] = value
        else:
            parent = key if value == "" else ""
            keys[key] = value
    return keys


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def load_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(rel(path), "missing")
    except json.JSONDecodeError as error:
        fail(rel(path), f"invalid JSON: {error}")
    return None


skill_dirs = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()) if (ROOT / "skills").is_dir() else []
found: list[str] = []

for folder in skill_dirs:
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        fail(f"skills/{folder.name}", "no SKILL.md")
        continue
    found.append(folder.name)
    keys = frontmatter(skill_md)
    if not keys:
        continue
    name = keys.get("name", "")
    description = keys.get("description", "")
    if not name:
        fail(rel(skill_md), "frontmatter has no name")
    elif name != folder.name:
        fail(rel(skill_md), f"name '{name}' does not match its folder '{folder.name}'")
    elif not NAME_RE.match(name):
        fail(rel(skill_md), f"name '{name}' is not lowercase kebab-case")
    if not description:
        fail(rel(skill_md), "frontmatter has no description")
    elif len(description) > 1024:
        fail(rel(skill_md), f"description is {len(description)} characters; keep it under 1024")
    if keys.get("metadata.internal") == "true":
        fail(rel(skill_md), "metadata.internal: true on a published skill; the skills CLI would drop it")

plugin = load_json(ROOT / ".claude-plugin" / "plugin.json")
if plugin is not None:
    listed = plugin.get("skills", [])
    if not isinstance(listed, list):
        fail(".claude-plugin/plugin.json", "skills must be an array of paths")
        listed = []
    listed_names = [str(entry).removeprefix("./").removeprefix("skills/").rstrip("/") for entry in listed]
    for name in sorted(set(found) - set(listed_names)):
        fail(".claude-plugin/plugin.json", f"skills/{name} exists but is not listed; add \"./skills/{name}\"")
    for name in sorted(set(listed_names) - set(found)):
        fail(".claude-plugin/plugin.json", f"lists '{name}', which has no folder under skills/")
    if listed_names != sorted(listed_names):
        fail(".claude-plugin/plugin.json", "skills is not in alphabetical order")

upstream_names: list[str] = []
marketplace = load_json(ROOT / ".claude-plugin" / "marketplace.json")
if marketplace is not None:
    entries = marketplace.get("plugins", [])
    if not isinstance(entries, list) or not entries:
        fail(".claude-plugin/marketplace.json", "plugins must be a non-empty array")
        entries = []
    seen: set[str] = set()
    for entry in entries:
        name = entry.get("name", "")
        if not name:
            fail(".claude-plugin/marketplace.json", "an entry has no name")
            continue
        if name in seen:
            fail(".claude-plugin/marketplace.json", f"duplicate entry name '{name}'")
        seen.add(name)
        source = entry.get("source")
        if isinstance(source, str):
            continue  # this repository's own catalog
        if not isinstance(source, dict):
            fail(".claude-plugin/marketplace.json", f"{name}: source must be a path string or an object")
            continue
        upstream_names.append(name)
        if name in found:
            fail(".claude-plugin/marketplace.json", f"upstream entry '{name}' shadows the local skills/{name}")
        if source.get("source") == "git-subdir":
            for key in ("url", "path"):
                if not source.get(key):
                    fail(".claude-plugin/marketplace.json", f"{name}: git-subdir source has no {key}")

readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").is_file() else ""
if not readme:
    fail("README.md", "missing")
else:
    for name in found + upstream_names:
        if f"/{name}" not in readme:
            fail("README.md", f"does not mention /{name}")

if problems:
    print(f"validate-skills: {len(problems)} problem(s)", file=sys.stderr)
    for problem in problems:
        print(f"  {problem}", file=sys.stderr)
    sys.exit(1)

print(f"validate-skills: ok - {len(found)} local skill(s), {len(upstream_names)} upstream entr(ies)")
