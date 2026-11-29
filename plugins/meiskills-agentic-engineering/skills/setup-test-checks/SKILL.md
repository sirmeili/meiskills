---
name: setup-test-checks
description: Set up a repo for this plugin's test checks - add test-integrity and red-check to its pre-PR rules, and optionally install a mutation-testing tool. Run once per repo.
disable-model-invocation: true
---

# setup-test-checks

Wire this plugin's test checks into one repo, with the user's approval at every write. Two sections: **A**, the pre-PR gate (add `test-integrity` and `red-check` to the rules agents follow before a PR); **B**, an optional mutation tool for `mutation-test`. Explore, present, confirm, then write: nothing is written before the user approves the drafts.

## 1. Explore

Read what exists; record each finding as `file:line`:

- **Instruction file**: `AGENTS.md` and `CLAUDE.md` at the root. An `## Agent skills` block or `docs/agents/issue-tracker.md` means Matt Pocock's skills are set up: follow their layout.
- **PR rules**: anything that governs work before a PR: sections on pull requests, testing or review in the instruction file, `CONTRIBUTING.md`, `CODING_STANDARDS.md`, `.github/pull_request_template.md`, and the test steps in CI workflows.
- **Overlaps**: rules that already check what a skill checks. `test-integrity`: tests removed, skipped or edited, expected values or thresholds changed. `red-check`: tests must fail first, break the behaviour and see a test fail.
- **Mutation setup**: whether `docs/agents/mutation-testing.md` exists; the languages, OS, package manager and test runner from the manifests.

## 2. Present and ask

Summarise what you found, then take the sections in order, one answer each. Lead with the recommended answer.

**Section A: pre-PR gate.** Recommend adding it. The rule to add:

> Before opening a PR, run the `meiskills-agentic-engineering:test-integrity` and `meiskills-agentic-engineering:red-check` skills with `gate`. For each failure, fix the test, or report it to the user before the PR.

- **Placement**: beside the repo's existing pre-PR rule (its final gate or PR section), worded to match it. No such rule: a `### Pre-PR checks` entry in the `## Agent skills` block, creating the block if needed. No instruction file: ask the user which of `AGENTS.md` / `CLAUDE.md` to create.
- **Overlaps**: show each overlapping rule beside the skill that covers it, and ask per rule: replace it with a pointer to the skill (recommended when the skill covers all of it), keep both, or keep the rule alone. Rules the skills don't cover (report formats, coverage, what may change in tests) stay as they are.
- **Matt's skills**: `implement` and `implement-spec` read the instruction file, so the rule reaches them. Under `implement-spec` the gate runs once, on the integration branch before its PR.
- **CI**: these are agent checks, not CI checks. If the repo's only PR rules live in CI, say so: the gate covers agent-written PRs only.

**Section B: mutation tool.** Optional: `mutation-test` mutates by hand without one. Recommend yes when the suite runs in minutes. If the doc exists, show it and ask whether to redo it. On yes:

1. **Clean tree.** `git status` must show no changes; some tools edit source in place. If dirty, ask the user to commit or stash, and skip this section until they have.
2. **Recommend** one tool and wait for a yes:

   | Language | Tool |
   |---|---|
   | JS / TS | Stryker (`@stryker-mutator/core` + runner plugin) |
   | C# | Stryker.NET (`dotnet-stryker`) |
   | Python | mutmut (Linux, macOS, WSL); cosmic-ray on native Windows |
   | Java / Kotlin | PIT (`pitest`, Maven or Gradle plugin) |
   | Rust | cargo-mutants |
   | Go | gremlins |

   Other language: search for its standard mutation tool, or tell the user `mutation-test` will mutate by hand.
3. **Install** it as a dev dependency or local tool, with minimal config (tests only, no CI). Check the real flags with the tool's `--help` or docs. Run tests through the project's runner (`uv run`, `npx`, `poetry run`…), never a bare interpreter. Then run the project's dependency audit; report new advisories and ask before adding overrides.
4. **Prove it** on one small file:
   - It must report at least one killed mutant. If **every** mutant is killed, suspect a broken test command: open one killed mutant's output and confirm a test assertion failed, not the test run itself.
   - Find where it reports which tests killed each mutant (a flag or report field), or confirm it can't.
   - Then `git status`: if source files changed, `git restore` them (safe: the tree was clean) and note the tool runs in place.
   - Estimate a whole-codebase run: mutant count × seconds per mutant.
5. **Draft `docs/agents/mutation-testing.md`**:

   ```markdown
   # Mutation testing
   Tool: <name + version>
   - One file or folder: `<command with <path>>`
   - Changed files: `<command, or "pass each changed file to the one-file command">`
   - Whole codebase: `<command>`
   - Survivors: <where/how the output lists survived mutants>
   - Killed by: <the flag or report field listing which tests killed each mutant, or "not available">
   - Worktree prep: `<install command for a fresh checkout, e.g. npm ci, uv sync>`
   - Cost: ~<N> mutants × ~<S>s; whole run ≈ <time>
   - In place: <yes/no>
   - Gotchas: <anything that silently breaks runs>
   ```

   Its "Worktree prep" line is also read by `red-check` and `suite-health`.

## 3. Confirm

Show every draft together: the instruction-file edits (with the overlapping rules as they would read after), and `docs/agents/mutation-testing.md` if Section B ran. Let the user edit. Write only after a yes.

## 4. Write

- Edit the instruction file in place: update an existing `### Pre-PR checks` entry rather than adding a second, and leave surrounding sections untouched.
- When Section B ran, write the doc and add to the `## Agent skills` block: `- Mutation testing: see docs/agents/mutation-testing.md`.
- **Finish**: list the changed files, uncommitted. Say to commit them before running `red-check`, `mutation-test` or `suite-health`, which test committed code.
