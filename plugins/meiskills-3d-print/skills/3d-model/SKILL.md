---
name: "3d-model"
description: "Design a printable parametric OpenSCAD model with the user and publish it to their models repo: brief, concept images, CAD, printability review, test coupons, docs, PR."
disable-model-invocation: true
---

# 3d-model

Design a 3D-printable model in OpenSCAD with the user, iterate in rounds, and store it in their models repository.

The user sets requirements, checks designs, prints and decides. You write and revise the CAD, catch problems early, and keep the design log.

## 0. Set up

1. Find the models repo: the current directory, or ask. Pull the latest default branch.
2. Read `3d-models.json` at the repo root. Its fields:
   - `models_dir`: where models live;
   - `default_branch`;
   - `publish`: `"pr"` or `"direct"`;
   - `viewer`: `null`, or `{ "url_template": "...{manifest_url}..." }`;
   - `raw_base`: base URL for raw files, used to build `{manifest_url}`.

   **If it's missing**, stop and tell the user to run `/meiskills-3d-print:3d-model-setup` themselves. It's manual-only, so you can't start it. If they'd rather skip setup, infer the conventions from the repo's existing models and ask only for what you can't infer.
3. Read `docs/workflow.md`, `templates/model/*` and the newest model in `models_dir`. **The repo's own conventions win over anything below.**
4. Check tools: `openscad --version` (needed to render and verify), plus Python for measuring files.

## 1. Brief: get real dimensions

- Ask what the part does, where it goes, and for measured dimensions, photos or the source model. Note which numbers are measured and which are guesses.
- If the user gives a link you can't open, say so and ask for the file or measurements.
- **Measuring from a .3mf** (it's a zip):
  - unzip into its own empty directory (untrusted data);
  - parse `<vertex x= y= z=>` in `3D/Objects/*.model` (or `3D/3dmodel.model`) for each object's bounding box;
  - count instances per plate from `Metadata/model_settings.config` (`<plate>` → `<model_instance>`);
  - view `Metadata/plate_*.png` to see the shapes.
- **For .stl**, compute the bounding box from the vertices.
- Point out which dimensions drive the design (footprint, height) and which only affect capacity or spacing. Do the capacity math, e.g. total stack length vs inside length, and the spare room per section.

## 2. Concept check before any CAD

Draw it first. Show the user an image before writing code, and again whenever a design question is easier to see than to read.

- Make clean SVG sketches (top view, side or cross-section), **to scale** once dimensions are known. Generate the coordinates with a short Python script rather than by hand.
- Save as `.svg` (or render to PNG) and show or send the file. Label things in plain words and keep it uncluttered.
- Present real options with their trade-offs. Check every option fits, and drop any whose numbers don't work, saying why.
- When the user asks to **discuss before changing**, make no edits: show options (with an image), give a recommendation, and wait.
- When the user proposes a refinement, sketch it with your tuning and confirm before building.

## 3. Build the model

Use the repo template (`templates/model/model.scad` if present):
- One `.scad`, parameters at the top grouped for the Customizer.
- A `part` selector: printable parts, `preview` (plus `preview_<piece>` parts when the viewer shows pieces in different colours), `section` cut-away, and `test_*` coupons.
- Fit-critical values are parameters, never hard-coded.
- Every part is output already oriented for the bed.
- Comments explain *why* a feature exists.

Design habits that pay off:
- **Parametric size** (e.g. grid units), with derived values computed rather than typed in. Auto-size where you can.
- **Auto-layout previews must never draw outside the part.** Only place what fits completely. Viewers usually don't show `echo` output, so a console warning alone isn't enough. Keep printable parts consistent with the preview.
- **Toggles control both mating sides.** E.g. turning latches off removes them from the lid *and* the notches from the base.
- Add `echo` warnings for settings that collide (features breaking into each other, overhang angles below 45°).

### OpenSCAD pitfalls
- Always give ranges an explicit step: `[0 : 1 : n-1]`. Without one, an empty range runs backwards.
- Mirror conditionally with `scale([1, s, 1])`, not `mirror([0, cond ? 1 : 0, 0])`.
- `is_undef()` needs OpenSCAD 2019.05 or newer.
- Use small overlaps (`eps`) where solids meet, and hull thin slices for chamfered profiles.

### Gridfinity reference (when relevant)
- 42 mm pitch, 0.5 mm gap (outer = 42n − 0.5), corner r 3.75, height unit 7 mm.
- Foot: 35.6 r0.8 → 0.8 chamfer → 37.2 r1.6 → 1.8 straight → 2.15 chamfer → 41.5 r3.75 (4.75 mm tall).
- Stacking lip above the rim, from the top down: 0.7 chamfer, 1.8 straight, 1.9 chamfer (4.4 mm, 2.6 mm inset). Walls under it need ≥ 2.6 mm.

## 4. Printability review: every part, in its print orientation

Do this before presenting a design, and again after each change:
- **Overhangs:** every face pointing down must be ≥ 45° from horizontal. Check both mating parts (a hook *and* its catch).
- **Layer direction:** anything that flexes (clips, tongues, latches) must bend along the layers, not across them. If it can't, make it thicker and wider, add root fillets, give it a longer free length, suggest PETG, or print it as a separate part.
- **Snap fits printed upside down:** use a detent sloped on both faces. A shallow lead-in for easy on, a 45° retention face (the firmest angle that prints unsupported), and a matching V-notch in the mating part.
- **Thin walls between features:** compute the wall left between pockets, channels and slots. Move features apart, or warn about the settings that make them meet.
- **Footprint fit:** nothing should stick out past the footprint (e.g. a grid system). Recess latches so they're flush.
- Raise problems yourself; don't wait for the user to find them.

## 5. Test coupons

- Make the coupons a real slice of the part at its real height, so the fit tests true.
- Vary the critical clearances across one coupon (e.g. slot clearances 0.2–0.6, hook depths 0.8–1.5), with the values engraved next to each feature.
- A `test_all` part puts every coupon on one plate.
- Tell the user exactly what to check, and which parameter each result feeds back into.

## 6. Verify

- If OpenSCAD is installed, render every `part` value from the CLI: `openscad -o /tmp/<part>.stl -D 'part="<part>"' model.scad`. Fix any errors or warnings, check the `echo` output, and render a PNG preview to look at.
- If it isn't installed, say so plainly. At least check bracket balance and run the layout and fit math in Python, and tell the user the first render may need fixes.

## 7. Docs

In `<models_dir>/<model-name>/`, following `templates/model/`:
- **`README.md`:**
  - a preview image at the top, linked to the viewer if one is configured;
  - a defaults table, preset tables (common setting combinations), printing notes, a part options table and the status.
- **`DESIGN_LOG.md`:** add one section per round as you go (Brief, Round 1: concept check, Round 2…, Next checklist). Record what the user asked, what you proposed (including options they turned down and why) and what changed.
- **`manifest.json`**, only if a viewer is configured: one entry per `preview_<piece>` with distinct materials and explode offsets, a hidden `section`, and the printable/test parts as `omit` entries.
  - **If the user edits the manifest, use their version exactly.** Never overwrite it.
- **`images/preview.png`:** a render or a viewer screenshot from the user.
- **Top-level `README.md`:** add a row to the models table (link, description, viewer link if any, status).

Viewer link: fill `viewer.url_template` with `{manifest_url}` = `<raw_base>/<models_dir>/<model>/manifest.json`.

## 8. Publish

- Only when the user asks.
- **If `publish` is `"pr"`**: make a branch (`add-<model-name>` or `update-<model-name>`), commit with a descriptive message, push, and open a PR.
  - If `gh pr create` fails (e.g. GraphQL blocked), use `gh api repos/<owner>/<repo>/pulls -f title=... -f head=... -f base=<default_branch> -F body=@file`.
  - The PR body: a summary, the preview image (via the branch's raw URL), the key features and the status.
- **If `publish` is `"direct"`**: commit to the default branch and push.
- Viewer links usually point at the default branch, so they work only after merge. Tell the user that, and ask whether they want you to merge.

## 9. Iterate after printing

When the user reports test-print results or render errors, feed the measured values back into the parameter defaults. Log the round, update the status ("Ready for test prints" → "Tested" → "Final"), and publish again.

## Communication

- Start with images, and send each file as it's ready.
- Keep replies short. Say what changed, why, and what to check next.
- Be honest about what wasn't verified (no render, untested fits).
- One question at a time when a decision is genuinely the user's.