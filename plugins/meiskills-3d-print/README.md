# meiskills-3d-print

Skills for designing 3D-printable parts in OpenSCAD with Claude as a design partner, and keeping them in a git repo with docs, test coupons and an optional in-browser 3D viewer.

Installs as `meiskills-3d-print@meiskills`. Both skills are **manual-only** in Claude Code: they run when you type `/meiskills-3d-print:<skill>`, never on their own.

| Skill | Use it when |
|---|---|
| [`3d-model-setup`](skills/3d-model-setup/SKILL.md) | You're starting a models repo, or adding the `3d-models.json` config to an existing one. Run once per repo. |
| [`3d-model`](skills/3d-model/SKILL.md) | You're designing or revising a model. The loop: brief → concept images → parametric CAD → printability review → test coupons → docs → PR. |

## How they fit together

`3d-model-setup` writes a `3d-models.json` config at the repo root (models folder, default branch, PR vs direct commits, viewer link pattern). `3d-model` reads it, so the design skill stays generic and works with any repo set up this way.

## Origin

Built from a real session designing a [Gridfinity shim bin](https://github.com/sirmeili/3d-models/tree/main/models/gridfinity-shim-bin): to-scale concept sketches, parametric length, removable dividers, and a snap-on lid whose latches had to be redesigned to print without supports. The printability checks in `3d-model` (overhangs in print orientation, flex direction vs layer lines, double-slope detents) come straight from that work.

## Requirements

- OpenSCAD on your PATH, so Claude can render and check each part. Without it, the skill says so and falls back to checking the math.
- `git`, plus `gh` for opening PRs and creating repos.
