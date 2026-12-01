---
name: mutation-test
description: Mutation-test code to check whether its tests catch real bugs, and which tests add nothing. Default scope is the current branch's changes; `scan` lists weak spots across the codebase without mutating; `all` mutates the whole codebase.
disable-model-invocation: true
---

# mutation-test

Plant small bugs, run the tests, report the ones no test catches and the tests that catch nothing another test doesn't. Mutate in a throwaway worktree, never the user's checkout.

## Scope (from the argument)

- *(none)*: files changed vs the branch's base (`git diff --name-only $(git merge-base HEAD <default-branch>)`).
- a path: that file or folder.
- `scan`: no mutation. Read code and tests; list the riskiest untested branches, boundaries and assertion-free tests (max 10, `file:line` + one-line reason). Ask which to mutate, then continue at step 2 with those.
- `all`: whole codebase. Show the cost per area from the doc (or warn it's slow) and offer one folder at a time. An area the doc marks impractical gets folders only, never a whole run. Without a tool, sample ~3 mutants per file in the riskiest 10 files.

## Steps

1. **Preflight.** No changes to tracked files (`git status --porcelain --untracked-files=no` is empty; only committed code is tested; ask the user to commit or stash, never do it for them), and tests green. Untracked tool folders such as `.claude/worktrees/` don't count. Remove any leftover `mutation-*` worktree from `git worktree list`.
2. **Worktree.** `git worktree add --detach <temp-dir>/mutation-<repo> HEAD`, then run the doc's "Worktree prep" for each area in scope (or the project's normal install). If prep fails, ask: fall back to the checkout (in place: restore after every run) or stop.
3. **Mutate**, inside the worktree:
   - **Tool:** if `docs/agents/mutation-testing.md` exists, group the scope's files by the doc's areas (one section per area, matched by path; a doc without sections is one area). For each area with a tool, run its command, narrowed per its "Narrow tests" line, and read survivors from the output, plus which tests killed each mutant where its "Killed by" line says how. Heed its gotchas. An area with no tool is mutated by hand.
   - **By hand** (≤15 mutants unless `all`): changes a real bug would make: flip a comparison or boolean, shift a boundary (`<`→`<=`, ±1), remove a call, swap a return value, empty a collection. Skip logs, messages, dead code. Per mutant: apply, run the area's narrow tests to the end (no fail-fast), record caught/survived and every test that failed, `git checkout -- <file>`. Never mutate tests.
   - A **kill** is a mutant a test assertion caught. Collection or import errors, coverage gates, timeouts and fixture crashes are not kills: count those mutants as `errored`, not caught. Open killed mutants until one shows an assertion failure; if none do, the test command is broken, so stop and report that.
4. **Clean up**, even after an interruption: `git worktree remove --force <path>`. If run in place, `git restore` any changed source.
5. **Report.** `Caught X / Y (E errored).` Then one checklist line per survivor:
   `- [ ] file:line — <original> → <mutant>: <what's untested>. Test: <the case to add>.`
   Mark a survivor `(equivalent)` instead if it can't change behaviour.
   **Redundant tests**, only when the kill data is **complete** (every test that failed per mutant: by hand, or a "Killed by" line marked complete): a test that ran against the scope and killed no mutant some other test didn't also kill. One line each:
   `- [ ] test file:line test-name — kills only <mutants>, all also killed by <tests>. Candidate to delete or merge.`
   These are candidates, judged only against this run's mutants: keep a test that documents a spec requirement or covers code outside the scope. Under ~15 mutants, say the evidence is thin. Kill data first-only or unavailable: say so and skip the section; first-only data makes every test that runs second look redundant.
6. **Ask:** fix, log, or done?
   - **fix**: write the missing tests in the user's checkout. Prove each: apply its mutant, run the new test, `git restore` that source file. Delete or merge only the redundant tests the user picks, and suggest a commit message naming this run as the reason, so `test-integrity` reads the deletion as justified. Leave the changes uncommitted.
   - **log**: one issue titled `Mutation test gaps: <scope>` with the checklist as its body. If `docs/agents/issue-tracker.md` exists, file it as that file says, labelled with the `needs-triage` string from `docs/agents/triage-labels.md` (if present). Otherwise print the issue for the user to paste.
   - **done**: stop.
