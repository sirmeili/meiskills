# meiskills

A growing catalog of [Agent Skills](https://agentskills.io) I've built while learning agentic engineering. Each skill packages a workflow that worked well in practice: the steps, the checks and the lessons learned, so Claude can repeat it.

The repo works three ways:

- **A catalog** you can browse on GitHub.
- **A Claude Code plugin marketplace**: install with `/plugin`.
- **Upload-ready zips** for claude.ai (Settings → Capabilities → Skills).

## Catalog

| Plugin | Skill | What it does |
|---|---|---|
| [meiskills-3d-print](plugins/meiskills-3d-print/) | [`3d-model`](plugins/meiskills-3d-print/skills/3d-model/SKILL.md) | Designs a printable, parametric OpenSCAD model with you and publishes it to your models repo: brief, concept images, CAD, printability review, test coupons, docs, PR. |
| | [`3d-model-setup`](plugins/meiskills-3d-print/skills/3d-model-setup/SKILL.md) | Sets up a git repo for OpenSCAD models: structure, templates, workflow doc, `3d-models.json` config, optional [3D Mockup Viewer](https://github.com/sirmeili/3d-mockup-viewer), GitHub and branch protection. |
| [meiskills-agentic-engineering](plugins/meiskills-agentic-engineering/) | [`mutation-test`](plugins/meiskills-agentic-engineering/skills/mutation-test/SKILL.md) | Plants small bugs and reports the ones your tests miss. Scope: the branch's changes, a `scan` of weak spots, or `all`. Then fix the gaps, log them as one issue, or stop. |
| | [`mutation-test-setup`](plugins/meiskills-agentic-engineering/skills/mutation-test-setup/SKILL.md) | Optional, once per repo: installs a mutation tool for your language and writes `docs/agents/mutation-testing.md` with the run commands. |
| | [`test-integrity`](plugins/meiskills-agentic-engineering/skills/test-integrity/SKILL.md) | Reads the branch's diff for tests weakened to get to green (skipped, deleted, loosened, goalposts moved, failures swallowed, config relaxed), judges each against the spec, then fix, log as one issue, or stop. |

Skills are grouped into **plugins** by area, so you can install just the ones you need. Every plugin is named `meiskills-<area>`, so its skills run as `/meiskills-<area>:<skill>`.

## Install

### Claude Code (recommended)

```text
/plugin marketplace add sirmeili/meiskills
/plugin install meiskills-3d-print@meiskills
```

Plugin skills are namespaced by their plugin, e.g. `/meiskills-3d-print:3d-model`. Skills here are **manual-only** by default: they run when you type the command, never on their own (see [Invocation](#invocation)). To get updates: `/plugin marketplace update meiskills`.

### Claude Code, a single skill

Copy one skill folder into your personal skills directory:

```sh
cp -r plugins/meiskills-3d-print/skills/3d-model ~/.claude/skills/
```

### claude.ai

Download the skill's zip from [Releases](../../releases), or build them yourself:

```sh
python3 scripts/package.py      # writes dist/<skill>.zip for every skill
```

Then in claude.ai go to **Settings → Capabilities → Skills → Upload skill**. Skills enabled in your account also sync into Claude Code when you sign in with the same account.

Note: claude.ai has no manual-only setting, so uploaded skills can trigger automatically there. The zips leave out Claude Code-only frontmatter, which claude.ai rejects.

## Layout

```
.claude-plugin/marketplace.json     lists every plugin (meiskills-<area>)
plugins/
  meiskills-<area>/
    .claude-plugin/plugin.json      name, version, description
    README.md                       what the plugin covers
    skills/
      <skill>/
        SKILL.md                    the skill (frontmatter + instructions)
        ...                         optional scripts/, references/, assets/
templates/                          starting points for a new plugin or skill
scripts/
  validate.py                       checks structure, frontmatter and the marketplace
  package.py                        zips each skill for claude.ai
.github/workflows/validate.yml      runs validate.py on every push and PR
```

## Adding a skill

1. Pick the plugin it belongs to. For a new area, copy `templates/plugin/` to `plugins/meiskills-<area>/`, set the same name in its `plugin.json`, and add it to `.claude-plugin/marketplace.json`.
2. Copy `templates/skill/` to `plugins/<area>/skills/<skill-name>/` and write the `SKILL.md`.
3. Keep `disable-model-invocation: true` from the template unless the skill should trigger automatically.
4. Bump the plugin's `version` in `plugin.json`, so installed copies update.
5. Add a row to the catalog above and to the plugin's README.
6. Run `python3 scripts/validate.py`, then open a PR.

### Invocation

Skills are **manual-only** unless there's a good reason otherwise. Their frontmatter sets `disable-model-invocation: true`, so in Claude Code they run only when you type `/meiskills-<area>:<skill>`. Claude never starts them on its own, not even when another skill asks. A skill that depends on another (like `3d-model` on `3d-model-setup`) tells you which command to run.

That field is a Claude Code extension. claude.ai and the Skills API only accept the standard fields (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`), so `scripts/package.py` strips everything else when it builds the zips.

### Conventions

- **Names:** lowercase kebab-case, never containing "claude" or "anthropic". Plugins are `meiskills-<area>` (short area: `3d-print`, not `3d-printing-and-cad`), and the folder name matches the name in `plugin.json`. A skill's folder name matches its `name:` in the frontmatter.
- **Description:** one sentence on *when* to use the skill (it decides when Claude loads it), under 1024 characters, no angle brackets.
- **Generic:** no personal paths, repo names or secrets. Anything user-specific is read from a config file or asked for.
- **Origin:** keep skills grounded in real work. Each one comes from a workflow that was actually done, and its lessons are written in as checks.
- **Versioning:** semver per plugin. Patch for wording, minor for new steps or skills, major for changes that break existing setups.

## License

[MIT](LICENSE)
