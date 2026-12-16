---
name: setup-test-checks
description: Set up a repo for this plugin's test checks - add test-integrity and red-check to its pre-PR rules, and optionally install a mutation-testing tool per area. Run once per repo.
disable-model-invocation: true
---

# setup-test-checks

Wire this plugin's test checks into one repo, with the user's approval at every write. Two sections: **A**, the pre-PR gate (add `test-integrity` and `red-check` to the rules agents follow before a PR); **B**, an optional mutation tool per area for `mutation-test`. Explore, present, confirm, then write: nothing is written before the user approves the drafts.

## 1. Explore

Read what exists; record each finding as `file:line`:

- **Instruction file**: `AGENTS.md` and `CLAUDE.md` at the root. An `## Agent skills` block or `docs/agents/issue-tracker.md` means Matt Pocock's skills are set up: follow their layout.
- **PR rules**: anything that governs work before a PR: sections on pull requests, testing or review in the instruction file, `CONTRIBUTING.md`, `CODING_STANDARDS.md`, `.github/pull_request_template.md`, and the test steps in CI workflows. Note the repo's own names for its gates ("final gate", "ticket gate"…) and when each runs.
- **Branch rules**: whether the default branch changes only through PRs.
- **Overlaps**: rules that already check what a skill checks. `test-integrity`: tests removed, skipped or edited, expected values or thresholds changed. `red-check`: tests must fail first, break the behaviour and see a test fail.
- **Areas**: each manifest root (`pyproject.toml`, `package.json`, `build.gradle*`, `Cargo.toml`, `go.mod`, `*.csproj`…) is an area, with its own language, package manager and test runner. Most repos have one. Also note the OS.
- **Mutation setup**: whether `docs/agents/mutation-testing.md` exists.

## 2. Present and ask

Summarise what you found, then take the sections in order, one answer each. Lead with the recommended answer. If the current branch is the default branch and the repo's rules send changes through PRs, first offer a new branch, before anything is installed or written.

**Section A: pre-PR gate.** Recommend adding it. Draft one rule in the repo's own voice and gate names. It must say:

- **when**: after the repo's last pre-PR gate (its "final gate" or equivalent), once per PR. Under `implement-spec` that is once, on the integration branch, never per ticket.
- **what**: run the `meiskills-agentic-engineering:test-integrity` and `meiskills-agentic-engineering:red-check` skills with `gate`.
- **on failure**: fix the test, or report each failure to the user before the PR.

Then:

- **Placement**: beside the gate it follows, in the same list. No such gate: a `### Pre-PR checks` entry in the `## Agent skills` block, creating the block if needed. No instruction file: ask the user which of `AGENTS.md` / `CLAUDE.md` to create.
- **Cost**: tell the user what the rule adds per PR: `test-integrity` reads the diff; `red-check` runs one worktree prep (for the areas the branch touches) plus the branch's new and changed tests.
- **Overlaps**: show each overlapping rule beside the skill that covers it, and ask per rule: replace it with a pointer to the skill (recommended when the skill covers all of it), keep both, or keep the rule alone. Rules the skills don't cover (report formats, coverage, what may change in tests) stay as they are.
- **CI**: these are agent checks, not CI checks. If the repo's only PR rules live in CI, say so: the gate covers agent-written PRs only.

**Section B: mutation tools.** Optional: `mutation-test` mutates by hand without one. Ask per area, recommending yes where that area's suite runs in minutes; a skipped area still gets a doc section (Tool: none) so the other skills can prep and narrow its tests. If the doc exists, show it and ask whether to redo it. On yes:

1. **Clean tree.** No changes to tracked files (`git status --porcelain --untracked-files=no` is empty); some tools edit source in place. Untracked files matter only under the paths a tool mutates or tests; untracked tool folders elsewhere (`.claude/worktrees/`, editor caches) don't block. If they clutter `git status`, offer to list them in `.git/info/exclude`, and add them only on a yes. Tracked changes: ask the user to commit or stash, and skip this section until they have.
2. **Recommend** one tool per area and wait for a yes:

   | Language | Tool |
   |---|---|
   | JS / TS | Stryker (`@stryker-mutator/core` + runner plugin) |
   | C# | Stryker.NET (`dotnet-stryker`) |
   | Python | mutmut (Linux, macOS, WSL); cosmic-ray on native Windows |
   | Java / Kotlin | PIT (`pitest`, Maven or Gradle plugin) |
   | Rust | cargo-mutants |
   | Go | gremlins |

   Other language: search for its standard mutation tool, or tell the user `mutation-test` will mutate that area by hand.
3. **Install** it as a dev dependency or local tool, with minimal config (tests only, no CI). Check the real flags with the tool's `--help` or docs. Run tests through the project's runner (`uv run`, `npx`, `poetry run`…), never a bare interpreter. Then run the project's dependency audit and report new advisories. Before adding an override, explain it plainly: which package pins the vulnerable one, to which exact version (an exact pin is why the package manager can't upgrade it on its own), the version the override forces, and the risk (the pinning package wasn't tested with it). Add it only on a yes.
4. **Narrow the tests.** A mutant only needs the tests for the code it changed. Find how this tool runs a narrowed test command per mutant (a test filter, a per-run config), and turn off whole-suite gates that fail narrow runs (coverage thresholds in `addopts` or config). This is the main cost lever.
5. **Prove it** on one small file:
   - It must report at least one **kill**: a mutant a test assertion caught. Open killed mutants until one shows an assertion failure. Collection or import errors, coverage gates, timeouts and fixture crashes are not kills; if many kills look like that, fix the test command or record it as a gotcha. A run where every mutant is killed is suspect until you've seen this.
   - Find where it reports which tests killed each mutant, and whether that list is **complete** (every test that failed) or **first only** (the run stopped at the first failure). Complete lists cost more; say how to get them (PIT `fullMutationMatrix`, Stryker `disableBail`) and let the user choose.
   - Then `git status`: if source files changed, `git restore` them (safe: tracked files were clean) and note the tool runs in place.
   - The tool runs tests differently from the project's runner: sandbox copies (absolute paths break), child processes (system properties and env set on the test task don't arrive), its own command line (config in `addopts` still applies). When the proof run fails, or kills look wrong, check those three first, then read [tool-gotchas.md](references/tool-gotchas.md).
   - **Estimate** a whole-area run: mutant count × seconds per mutant. Over a working day, mark the whole run **impractical** and steer the doc to narrow runs.
6. **Draft `docs/agents/mutation-testing.md`**, one section per area:

   ```markdown
   # Mutation testing

   ## <area> (`<path>/`)
   Tool: <name + version, or "none: mutation-test mutates by hand">
   - One file or folder: `<command with <path>>`
   - Changed files: `<command, or "pass each changed file to the one-file command">`
   - Whole area: `<command>`, or "impractical (≈ <time>): use narrow runs"
   - Narrow tests: <how each mutant runs only the tests for its code>
   - Survivors: <where/how the output lists survived mutants>
   - Killed by: <the flag or report field>; <complete | first only | not available>
   - Worktree prep: `<install command for a fresh checkout of this area, e.g. npm ci, uv sync>`
   - Cost: ~<N> mutants × ~<S>s; whole area ≈ <time>
   - In place: <yes/no>
   - Gotchas: <anything that silently breaks runs>
   ```

   Its "Worktree prep" and "Narrow tests" lines are also read by `red-check` and `suite-health`.

## 3. Confirm

Show every draft together: the instruction-file edits (with the overlapping rules as they would read after), and `docs/agents/mutation-testing.md` if Section B ran. Let the user edit. Write only after a yes.

## 4. Write

- Edit the instruction file in place: update an existing pre-PR checks entry rather than adding a second, and leave surrounding sections untouched.
- When Section B ran, write the doc and add to the `## Agent skills` block: `- Mutation testing: see docs/agents/mutation-testing.md`.
- **Finish**: list the changed files, uncommitted. Say to commit them before running `red-check`, `mutation-test` or `suite-health`, which test committed code.
