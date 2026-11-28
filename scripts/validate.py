#!/usr/bin/env python3
"""Check the repo's structure: the meiskills plugin, its marketplace and every skill.

Run from anywhere: python3 scripts/validate.py
Exits non-zero if anything is wrong. Standard library only.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?$")
RESERVED = ("claude", "anthropic")

errors: list[str] = []
warnings: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        err(f"{rel(path)}: missing")
    except json.JSONDecodeError as e:
        err(f"{rel(path)}: invalid JSON ({e})")
    return None


def frontmatter(path: Path) -> dict:
    """Parse simple YAML frontmatter (key: value lines, optional quotes)."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        err(f"{rel(path)}: no frontmatter (must start with --- ... ---)")
        return {}
    data = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.startswith((" ", "\t", "#")):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        data[key.strip()] = value
    if not text[m.end():].strip():
        err(f"{rel(path)}: no instructions after the frontmatter")
    return data


def check_name(kind: str, name: str, where: str) -> None:
    if not NAME_RE.match(name or ""):
        err(f"{where}: {kind} name '{name}' must be lowercase kebab-case")
    if len(name or "") > 64:
        err(f"{where}: {kind} name '{name}' is longer than 64 characters")
    if any(r in (name or "") for r in RESERVED):
        err(f"{where}: {kind} name '{name}' must not contain 'claude' or 'anthropic'")


def check_skill(skill_dir: Path, seen: dict) -> None:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        err(f"{rel(skill_dir)}: missing SKILL.md")
        return
    fm = frontmatter(skill_md)
    name = fm.get("name", "")
    desc = fm.get("description", "")
    check_name("skill", name, rel(skill_md))
    if name != skill_dir.name:
        err(f"{rel(skill_md)}: name '{name}' must match its folder '{skill_dir.name}'")
    if not desc:
        err(f"{rel(skill_md)}: missing description")
    elif len(desc) > 1024:
        err(f"{rel(skill_md)}: description is {len(desc)} characters (max 1024)")
    elif "<" in desc or ">" in desc:
        err(f"{rel(skill_md)}: description must not contain angle brackets")
    if name in seen:
        err(f"{rel(skill_md)}: skill name '{name}' is also used by {seen[name]}")
    seen[name] = rel(skill_md)


def main() -> int:
    # The whole repo is one plugin, "meiskills", so every skill shares the
    # /meiskills: namespace. The marketplace lists just that plugin at "./".
    market = load_json(ROOT / ".claude-plugin" / "marketplace.json")
    manifest = load_json(ROOT / ".claude-plugin" / "plugin.json")
    plugin_name = (manifest or {}).get("name", "")

    if manifest is not None:
        check_name("plugin", plugin_name, ".claude-plugin/plugin.json")
        if not SEMVER_RE.match(manifest.get("version", "")):
            err(".claude-plugin/plugin.json: needs a semver 'version' (e.g. 1.0.0)")
        if not manifest.get("description"):
            err(".claude-plugin/plugin.json: needs a 'description'")

    if market is not None:
        for field in ("name", "owner", "plugins"):
            if field not in market:
                err(f".claude-plugin/marketplace.json: missing '{field}'")
        check_name("marketplace", market.get("name", ""), ".claude-plugin/marketplace.json")
        entries = market.get("plugins", [])
        if len(entries) != 1:
            err(".claude-plugin/marketplace.json: should list exactly one plugin (this repo)")
        for i, entry in enumerate(entries):
            where = f".claude-plugin/marketplace.json plugins[{i}]"
            if entry.get("name") != plugin_name:
                err(f"{where}: name '{entry.get('name')}' must match plugin.json name '{plugin_name}'")
            if entry.get("source") not in ("./", "."):
                err(f"{where}: source must be \"./\" (the repo root is the plugin)")
            if not entry.get("description"):
                warn(f"{where}: no description (shown when browsing /plugin)")

    seen_skills: dict = {}
    skills = ROOT / "skills"
    skill_dirs = sorted(s for s in skills.iterdir() if s.is_dir()) if skills.is_dir() else []
    if not skill_dirs:
        err("skills/: no skills found")
    for skill_dir in skill_dirs:
        check_skill(skill_dir, seen_skills)

    readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").is_file() else ""
    for name in seen_skills:
        if f"`{name}`" not in readme:
            warn(f"README.md: skill '{name}' is not in the catalog")

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error:   {e}")
    print(f"plugin '{plugin_name}', {len(seen_skills)} skill(s): "
          f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
