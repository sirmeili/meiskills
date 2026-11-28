"""Shared SKILL.md frontmatter rules for validate.py and package.py."""
import re

# Fields the Agent Skills standard allows: claude.ai uploads and the Skills API
# reject anything else with a hard error.
STANDARD_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}

# Claude Code extensions we know about. Kept in the repo (Claude Code reads
# them), stripped from claude.ai zips.
CLAUDE_CODE_FIELDS = {
    "disable-model-invocation", "user-invocable", "when_to_use", "argument-hint",
    "arguments", "context", "agent", "hooks", "paths", "model", "effort", "shell",
}

FM_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.S)


def top_level_keys(block: str) -> list[str]:
    keys = []
    for line in block.splitlines():
        if line and not line[0].isspace() and not line.startswith("#") and ":" in line:
            keys.append(line.split(":", 1)[0].strip())
    return keys


def strip_to_standard(text: str) -> str:
    """Return SKILL.md text with non-standard top-level frontmatter keys removed
    (including their indented continuation lines)."""
    m = FM_RE.match(text)
    if not m:
        return text
    kept, keep = [], True
    for line in m.group(1).splitlines():
        if line and not line[0].isspace() and not line.startswith("#") and ":" in line:
            keep = line.split(":", 1)[0].strip() in STANDARD_FIELDS
        if keep:
            kept.append(line)
    return "---\n" + "\n".join(kept) + "\n---\n" + text[m.end():]
