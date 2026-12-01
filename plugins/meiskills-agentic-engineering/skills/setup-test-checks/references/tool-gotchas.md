# Mutation tool gotchas

Problems seen in real setups, each with the tool version it was seen on. Check the tool's current docs before applying a fix: a newer version may behave differently. Add new entries in the same shape.

## Stryker (JS / TS)

- **Sandbox breaks absolute setup paths** (Stryker 10.1, Vitest runner). Plugins that inject setup files by absolute path, e.g. `svelteTesting()` from `@testing-library/svelte`, fail in Stryker's sandbox copy with `Cannot find module '/@fs/<abs path>/...'`. Fix: `inPlace: true` (safe inside `mutation-test`'s throwaway worktree; record "In place: yes").
- **Can't parse TypeScript in `.svelte` files** (Stryker 10.1). `<script lang="ts">` fails with a Babel "Missing semicolon". Limit `mutate` to `.ts` / `.js` files and say in the doc that components aren't mutated.
- **First-only kills by default.** `killedBy` lists the first failing test; `disableBail: true` makes it complete, at extra cost. `killedBy` holds test IDs; map them to names through the report's `testFiles`.

## cosmic-ray (Python, native Windows)

- **No path argument** (cosmic-ray 8.9). A one-file or changed-files run needs its own config; `module-path` accepts a list. Generate one-off `cr-*.toml` configs and git-ignore them with their `cr-*.sqlite` session files.
- **Coverage gates in `addopts` kill every mutant** (cosmic-ray 8.9, pytest-cov). A narrow `test-command` fails the project's coverage threshold, so every mutant reads as killed. Put `--no-cov` in `test-command`.
- **No killed-by field.** With `-x`, the `FAILED` line in `--show-output` names the first failing test only: record "first only".
- **Import-time kills.** Mutants in module-level code can kill through a collection `ImportError`; look past those for an assertion failure when proving.

## PIT (Java / Kotlin, Gradle)

- **Child JVMs miss the test task's system properties** (PIT 1.30 via `pl.droidsonroids.gradle:gradle-pitest-plugin` 0.3.0, Android). Tests that read a `-D` property set only on the Gradle `Test` task fail with "tests did not pass without mutation". The plugin sets `childProcessJvmArgs` from the extension's `jvmArgs` at configuration time, overwriting earlier additions, and `add` on an unset property leaves it unset. Fix: set `jvmArgs = []` in the extension, then add the per-variant values in a `gradle.taskGraph.whenReady` hook.
- **Complete kill lists** need `fullMutationMatrix = true`; `mutations.xml` then lists every killing test in `<killingTests>`.
- **Narrow runs**: expose target classes as a property (e.g. `-PpitestTargetClasses=<patterns>`), and mirror coverage excludes in `excludedClasses`.
