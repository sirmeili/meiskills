---
name: "3d-model-setup"
description: "Set up a git repo for parametric OpenSCAD models (structure, templates, workflow doc, 3d-models.json config, optional 3D viewer, GitHub, branch protection) for the 3d-model skill."
disable-model-invocation: true
---

# 3d-model-setup

Create, or retrofit, a repository that stores 3D-printable OpenSCAD models designed with an AI agent. The `3d-model` skill reads the config this writes.

## 1. Ask first (one short round)

- **New or existing repo?**
  - New: ask for the name and local path.
  - Existing: inspect it first and keep everything already there.
- **License:** e.g. CC BY-NC 4.0, CC BY 4.0, MIT. Models are usually CC, not MIT.
- **Web 3D viewer** (lets anyone open a model in the browser from the README). Offer three choices:
  1. **3D Mockup Viewer (recommended)**, see below;
  2. the user's own viewer: get its URL template with a `{manifest_url}` placeholder, and an example manifest;
  3. none: `viewer: null`, and no manifests.
- **Publishing:** pull requests (recommended) or direct commits to the default branch.
- **GitHub:** create the remote? Public or private?

For anything the user leaves open, use the defaults and say so.

## The 3D Mockup Viewer option

[sirmeili/3d-mockup-viewer](https://github.com/sirmeili/3d-mockup-viewer) is a free, public viewer on GitHub Pages:
- It runs entirely in the reader's browser. Models are fetched and rendered locally and nothing is uploaded.
- Its OpenSCAD edition renders `.scad` files in the browser and turns top-level parameters into editable fields, so readers can change values and re-render without installing anything.
- It offers assembled, exploded and see-inside views, section cuts, finishes and a spec sheet.

Config:
```json
"viewer": {
  "name": "3D Mockup Viewer",
  "url_template": "https://sirmeili.github.io/3d-mockup-viewer/openscad/viewer.html?manifest={manifest_url}",
  "manifest_docs": "https://github.com/sirmeili/3d-mockup-viewer/blob/main/docs/manifest.md"
}
```

Things to tell the user:
- **The repo must be public.** The page fetches `manifest.json` and the `.scad` from `raw.githubusercontent.com`, which can't reach a private repo. For private repos, set `viewer: null` or skip the README links. Models can still be shared one at a time with `npx mockup link <manifest.json>`, which packs the sources into the link itself (anyone with the link can read the source).
- **README preview images:** a README can't run scripts. In the viewer, press **Screenshot** (it saves a 1600 × 1000 PNG), commit it as `images/preview.png`, and link it to the live viewer.
- **Manifest format** is in its `docs/manifest.md`. The fields that matter most for models here:
  - parts: `id`, `name`, `group`, `material` (`finish` or `#rrggbb`), `scad: { file, defines: { part } }`, `hidden`, `omit`;
  - groups: `label`, `explode: [x, y, z]`, `inside` (`hide` / `ghost` / `none`);
  - optional: `finishes`, `views`, `spec`.
- **Arrange → Copy manifest** in the viewer is the easy way to tune groups, explode offsets and materials visually.

## 2. Write the structure

```
3d-models.json          config read by the 3d-model skill
README.md               intro, models table, layout, how to use a model
LICENSE
.gitignore              *.stl, *.3mf exports, OS/editor files (keep images/)
docs/workflow.md        the design loop and conventions
templates/model/
  model.scad            skeleton
  README.md
  DESIGN_LOG.md
  manifest.json         only if a viewer is configured
models/                 (models_dir), with a .gitkeep
```

### `3d-models.json`
```json
{
  "models_dir": "models",
  "default_branch": "main",
  "publish": "pr",
  "license": "CC-BY-NC-4.0",
  "raw_base": "https://raw.githubusercontent.com/<owner>/<repo>/refs/heads/main",
  "viewer": { "url_template": "...{manifest_url}..." }
}
```
With no viewer, use `"viewer": null`.

### `docs/workflow.md`
Describe the loop in the user's voice:
1. **Brief** with measured dimensions; note which values are guesses.
2. **Concept sketch before CAD**, corrected before any code exists.
3. **Constraints up front:** OpenSCAD, FDM, no supports, test prints.
4. **Fully parametric first model.**
5. **Review and iterate.** Ask *why* a feature exists.
6. **Test coupons** before the full print; feed measured values back into the parameters.
7. **Log every round** in `DESIGN_LOG.md`.

Then the conventions:
- single `.scad`, parameters at the top grouped for the Customizer;
- a `part` selector (printable parts, `preview`, `section`, `test_*`);
- fit-critical dimensions are parameters;
- parts output in print orientation;
- comments explain *why*;
- a manifest per model if there's a viewer, with a link to the viewer.

### `templates/model/model.scad`
A header comment block covering:
- what it is;
- the coordinate frame (X/Y/Z and their origin);
- print orientation and why.

Then:
- `/* [What to render] */ part = "preview"; // [part_a, preview, section, test_all]`
- grouped parameter sections, using `// [min:step:max]` ranges, `// [a, b]` dropdowns and trailing comments as hints, which both the OpenSCAD Customizer and the viewer turn into fields;
- a `/* [Hidden] */` block (`$fn`, `eps`, `big`) and helper modules;
- an output `if / else if` chain on `part`.

### `templates/model/README.md`
- title;
- preview image (linked to the viewer if configured);
- one-paragraph description and a "View in 3D" link (viewer only);
- tables: default dimensions (parameter, default, notes) and part options (`part` → output);
- printing notes (orientation, supports, test prints first);
- status, with a link to the design log.

### `templates/model/DESIGN_LOG.md`
- Brief
- Round 1: concept check
- Round 2: first model
- Next, as a checklist: test prints, final print and photos

### `templates/model/manifest.json` (viewer only)
For the 3D Mockup Viewer:
```json
{
  "name": "<Model name>",
  "up": "z",
  "parts": [
    { "id": "preview", "name": "Preview", "group": "preview", "material": "finish",
      "scad": { "file": "<model>.scad", "defines": { "part": "preview" } } }
  ],
  "groups": { "preview": { "label": "Preview", "explode": [0, 0, 0] } }
}
```
For another viewer, copy the user's example format exactly.

### Top-level `README.md`
- what the repo is;
- a models table (Model | Description | 3D view | Status);
- a "View in 3D" section naming the viewer and noting that models render in the reader's browser (viewer only);
- the repo layout;
- how to use a model: install OpenSCAD, open the Customizer, print the test coupons first, then render and export;
- a link to `docs/workflow.md`.

## 3. Git and GitHub

1. Run `git init` if needed, then make the first commit on the default branch.
2. If asked, create the remote with `gh repo create <owner>/<name> --public|--private --source . --push`. If the 3D Mockup Viewer is chosen and the user wants a private repo, point out the public-repo requirement first.
3. **Protect the default branch** (recommended): a ruleset that blocks deletion and force pushes. If `publish` is `"pr"`, also require a pull request with 0 approvals and the repository admin role on the bypass list.
   - Try `gh api -X POST repos/<owner>/<repo>/rulesets --input ruleset.json`.
   - If the API is refused, don't retry other routes. Give the user the UI steps: Settings → Rules → Rulesets → New branch ruleset, Active, bypass = Repository admin, target = default branch, restrict deletions, block force pushes, require a pull request (0 approvals).
   - Mention that the admin bypass also lets tools acting with the user's full access skip the PR rule.

## 4. Existing repos

- Don't overwrite. Add only what's missing (most often `3d-models.json`).
- Fill in the config from what's there: the models folder, the viewer URL already used in READMEs (e.g. a `sirmeili.github.io/3d-mockup-viewer` link means the 3D Mockup Viewer), the default branch.
- Show the user a short list of what you added.

## 5. Finish

Tell the user:
- what was created and the remote URL;
- which viewer is configured, and its README-link format;
- whether branch protection is on, or the steps if they need to do it themselves.

Then suggest starting the first model by running `/meiskills-3d-print:3d-model`. It is manual-only, so the user starts it.