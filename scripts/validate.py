#!/usr/bin/env python3
"""Check the repo's structure: marketplace, plugins and skills.

Run from anywhere: python3 scripts/validate.py
Exits non-zero if anything is wrong. Standard library only.
"""
import json
import re
import sys
from pathlib import Path

from frontmatter import CLAUDE_CODE_FIELDS, FM_RE, STANDARD_FIELDS, top_level_keys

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
    m = FM_RE.match(skill_md.read_text(encoding="utf-8"))
    for key in top_level_keys(m.group(1)) if m else []:
        if key not in STANDARD_FIELDS | CLAUDE_CODE_FIELDS:
            warn(f"{rel(skill_md)}: unknown frontmatter field '{key}' (it will be stripped from the claude.ai zip)")
    # Agent-invokable on purpose: metadata.invocation: model (survives the claude.ai zip)
    model_invoked = bool(m and re.search(r"^metadata:\s*\n(?:[ \t]+.*\n?)*?[ \t]+invocation:\s*model\s*$", m.group(1), re.M))
    if fm.get("disable-model-invocation", "").lower() != "true" and not model_invoked:
        warn(f"{rel(skill_md)}: not manual-only (no 'disable-model-invocation: true' or 'metadata: invocation: model'); make sure that's intended")
    if name in seen:
        err(f"{rel(skill_md)}: skill name '{name}' is also used by {seen[name]}")
    seen[name] = rel(skill_md)


def main() -> int:
    market = load_json(ROOT / ".claude-plugin" / "marketplace.json")
    listed = {}
    if market is not None:
        for field in ("name", "owner", "plugins"):
            if field not in market:
                err(f".claude-plugin/marketplace.json: missing '{field}'")
        check_name("marketplace", market.get("name", ""), ".claude-plugin/marketplace.json")
        for i, entry in enumerate(market.get("plugins", [])):
            where = f".claude-plugin/marketplace.json plugins[{i}]"
            name, source = entry.get("name"), entry.get("source")
            if not name or not source:
                err(f"{where}: needs 'name' and 'source'")
                continue
            if name in listed:
                err(f"{where}: plugin '{name}' is listed twice")
            if isinstance(source, str):
                if ".." in source:
                    err(f"{where}: source must not contain '..'")
                path = (ROOT / source).resolve()
                if not path.is_dir():
                    err(f"{where}: source '{source}' does not exist")
                listed[name] = path
            if not entry.get("description"):
                warn(f"{where}: no description (shown when browsing /plugin)")

    seen_skills: dict = {}
    plugins_dir = ROOT / "plugins"
    for plugin in sorted(p for p in plugins_dir.iterdir() if p.is_dir()) if plugins_dir.is_dir() else []:
        manifest = load_json(plugin / ".claude-plugin" / "plugin.json")
        if manifest is not None:
            name = manifest.get("name", "")
            check_name("plugin", name, rel(plugin / ".claude-plugin" / "plugin.json"))
            if name != plugin.name:
                err(f"{rel(plugin)}: plugin.json name '{name}' must match its folder")
            # every plugin is meiskills-<area>, so skills run as /meiskills-<area>:<skill>
            prefix = (market or {}).get("name", "meiskills") + "-"
            if not name.startswith(prefix) or name == prefix:
                err(f"{rel(plugin)}: plugin name '{name}' must be '{prefix}<area>'")
            if name not in listed:
                err(f"{rel(plugin)}: not listed in .claude-plugin/marketplace.json")
            elif listed[name] != plugin.resolve():
                err(f"{rel(plugin)}: marketplace source points somewhere else")
            if not SEMVER_RE.match(manifest.get("version", "")):
                err(f"{rel(plugin)}: plugin.json needs a semver 'version' (e.g. 1.0.0)")
            if not manifest.get("description"):
                err(f"{rel(plugin)}: plugin.json needs a 'description'")
        if not (plugin / "README.md").is_file():
            warn(f"{rel(plugin)}: no README.md")
        skills = plugin / "skills"
        skill_dirs = sorted(s for s in skills.iterdir() if s.is_dir()) if skills.is_dir() else []
        if not skill_dirs:
            err(f"{rel(plugin)}: no skills in skills/")
        for skill_dir in skill_dirs:
            check_skill(skill_dir, seen_skills)

    readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").is_file() else ""
    for name in seen_skills:
        if f"`{name}`" not in readme:
            warn(f"README.md: skill '{name}' is not in the catalog table")

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error:   {e}")
    print(f"{len(listed)} plugin(s), {len(seen_skills)} skill(s): "
          f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
