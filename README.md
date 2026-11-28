# meiskills

A growing catalog of [Agent Skills](https://agentskills.io) I've built while learning agentic engineering. Each skill packages a workflow that worked well in practice: the steps, the checks and the lessons learned, so Claude can repeat it.

The repo works three ways:

- **A catalog** you can browse on GitHub.
- **A Claude Code plugin**: one install gives you every skill, all under the `/meiskills:` namespace.
- **Upload-ready zips** for claude.ai (Settings → Capabilities → Skills).

## Catalog

### 3D printing

| Skill | What it does |
|---|---|
| [`3d-model`](skills/3d-model/SKILL.md) | Designs a printable, parametric OpenSCAD model with you and publishes it to your models repo: brief, concept images, CAD, printability review, test coupons, docs, PR. |
| [`3d-model-setup`](skills/3d-model-setup/SKILL.md) | Sets up a git repo for OpenSCAD models: structure, templates, workflow doc, `3d-models.json` config, optional [3D Mockup Viewer](https://github.com/sirmeili/3d-mockup-viewer), GitHub and branch protection. Run it once per repo; `3d-model` reads the config it writes. |

These came out of designing a [Gridfinity shim bin](https://github.com/sirmeili/3d-models/tree/main/models/gridfinity-shim-bin). The printability checks in `3d-model` (overhangs in print orientation, flex direction vs layer lines, double-slope detents) come straight from that work. They need OpenSCAD on your PATH to render and check parts, plus `git` and `gh`.

## Install

### Claude Code (recommended)

```text
/plugin marketplace add sirmeili/meiskills
/plugin install meiskills@meiskills
```

Every skill is then available as `/meiskills:<skill>`, e.g. `/meiskills:3d-model`. Claude also picks them up automatically when a task matches. To get new skills and updates: `/plugin marketplace update meiskills`.

### Claude Code, a single skill

Copy one skill folder into your personal skills directory. It then runs without the namespace, as `/3d-model`:

```sh
cp -r skills/3d-model ~/.claude/skills/
```

### claude.ai

Download the skill's zip from [Releases](../../releases), or build them yourself:

```sh
python3 scripts/package.py      # writes dist/<skill>.zip for every skill
```

Then in claude.ai go to **Settings → Capabilities → Skills → Upload skill**. Skills enabled in your account also sync into Claude Code when you sign in with the same account.

## Layout

```
.claude-plugin/
  marketplace.json                lists the one plugin, meiskills (this repo)
  plugin.json                     name, version, description
skills/
  <skill>/
    SKILL.md                      the skill (frontmatter + instructions)
    ...                           optional scripts/, references/, assets/
templates/skill/                  starting point for a new skill
scripts/
  validate.py                     checks structure, frontmatter and the plugin files
  package.py                      zips each skill for claude.ai
.github/workflows/                validate on push/PR; release zips on version tags
```

The whole repo is a single plugin, so every skill shares the `meiskills` namespace. Skills are grouped by area only in the catalog above.

## Adding a skill

1. Copy `templates/skill/` to `skills/<skill-name>/` and write the `SKILL.md`.
2. Add it to the catalog above, under its area's heading. Add a new heading for a new area.
3. Bump `version` in `.claude-plugin/plugin.json`, so installed copies update.
4. Run `python3 scripts/validate.py`, then open a PR.

### Conventions

- **Names:** lowercase kebab-case. The skill's folder name matches its `name:` in the frontmatter, and never contains "claude" or "anthropic". All skills share one namespace, so make each name specific enough to stand on its own (`3d-model`, not `setup`).
- **Description:** one sentence on *when* to use the skill (it decides when Claude loads it), under 1024 characters, no angle brackets.
- **Generic:** no personal paths, repo names or secrets. Anything user-specific is read from a config file or asked for.
- **Origin:** keep skills grounded in real work. Each one comes from a workflow that was actually done, and its lessons are written in as checks.
- **Versioning:** semver for the plugin. Patch for wording, minor for new steps or skills, major for changes that break existing setups (renaming or removing a skill).

## License

[MIT](LICENSE)
