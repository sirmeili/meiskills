---
name: mutation-test-setup
description: Set up a mutation-testing tool for a repo (Stryker, mutmut, cosmic-ray, PIT, cargo-mutants and similar) and write docs/agents/mutation-testing.md so the mutation-test skill uses it. Run once per repo.
disable-model-invocation: true
---

# mutation-test-setup

Install a mutation tool and record how to run it. Optional: `mutation-test` mutates by hand without it.

## Steps

0. **Clean tree.** `git status` must show no changes; some tools edit source in place. If dirty, ask the user to commit or stash, then stop.
1. **Detect** the language(s), OS, package manager and test runner from the repo's manifests. If `docs/agents/mutation-testing.md` exists, show it and ask whether to redo it.
2. **Matt Pocock skills.** If `docs/agents/issue-tracker.md` exists, say this repo already uses them and that `mutation-test` will log to that tracker. If it doesn't, but the `setup-matt-pocock-skills` skill is available, suggest running it first so logging can reach a tracker; carry on if the user skips it.
3. **Recommend** one tool and wait for a yes:

   | Language | Tool |
   |---|---|
   | JS / TS | Stryker (`@stryker-mutator/core` + runner plugin) |
   | C# | Stryker.NET (`dotnet-stryker`) |
   | Python | mutmut (Linux, macOS, WSL); cosmic-ray on native Windows |
   | Java / Kotlin | PIT (`pitest`, Maven or Gradle plugin) |
   | Rust | cargo-mutants |
   | Go | gremlins |

   Other language: search for its standard mutation tool, or stop and tell the user `mutation-test` will mutate by hand.
4. **Install** it as a dev dependency or local tool, with minimal config (tests only, no CI). Check the real flags with the tool's `--help` or docs; don't guess. Run tests through the project's runner (`uv run`, `npx`, `poetry run`…), never a bare interpreter. Then run the project's dependency audit; report new advisories and ask before adding overrides.
5. **Prove it** on one small file:
   - It must report at least one killed mutant. If **every** mutant is killed, suspect a broken test command: open one killed mutant's output and confirm a test assertion failed, not the test run itself.
   - Then `git status`: if source files changed, `git restore` them (safe: the tree was clean) and note the tool runs in place.
   - Estimate a whole-codebase run: mutant count × seconds per mutant.
6. **Write `docs/agents/mutation-testing.md`**:

   ```markdown
   # Mutation testing
   Tool: <name + version>
   - One file or folder: `<command with <path>>`
   - Changed files: `<command, or "pass each changed file to the one-file command">`
   - Whole codebase: `<command>`
   - Survivors: <where/how the output lists survived mutants>
   - Worktree prep: `<install command for a fresh checkout, e.g. npm ci, uv sync>`
   - Cost: ~<N> mutants × ~<S>s; whole run ≈ <time>
   - In place: <yes/no>
   - Gotchas: <anything that silently breaks runs>
   ```

7. **Link it.** If `CLAUDE.md` (or `AGENTS.md`) has an `## Agent skills` block, add: `- Mutation testing: see docs/agents/mutation-testing.md`.
8. **Finish**: list changed files (uncommitted). Say to commit them before `/meiskills-agentic-engineering:mutation-test`, which runs from committed code.
