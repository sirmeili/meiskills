---
name: red-check
description: Check that a branch's new and changed tests fail without its source changes, so each one proves the change. Use before opening a PR when the repo's AGENTS.md or CLAUDE.md lists it as a pre-PR check, or when the user asks whether new tests actually test the change.
metadata:
  invocation: model
---

# red-check

A test that passes with or without the change proves nothing about the change. Put the branch's source back to its base, keep its tests, and run them: each new or changed test must go **red**, for the right reason. Run in a throwaway worktree, never the user's checkout.

## Scope (from the argument)

- *(none)*: the branch's committed changes vs `$(git merge-base HEAD <default-branch>)`.
- a ref: use that commit, branch or tag as the base instead.
- a path: only the tests under that file or folder.
- `gate`: the pre-PR check. Also the mode whenever you started this skill yourself rather than the user asking for it. Same checks, ending in a verdict instead of a question (step 9).

## Steps

1. **Preflight.** Uncommitted changes are left out: say so, and let the user commit first if they want them checked. Remove any leftover `red-check-*` worktree from `git worktree list`.
2. **Sort the diff** (`git diff --name-status <base>...HEAD`) into test files and source files, and list the new or changed test cases (by name) in the test files. Stop with a one-line report when:
   - no test cases were added or changed: nothing to check.
   - no source changed: the tests cover existing behaviour, so green is expected.
   - the spec or commits call the branch a pure refactor: tests are meant to stay green; suggest `test-integrity` instead.
3. **Worktree.** `git worktree add --detach <temp-dir>/red-check-<repo> HEAD`, then run the "Worktree prep" from `docs/agents/mutation-testing.md` for each area the branch touches (matched by path; a doc without sections is one area), or the project's normal install for those areas only. If prep fails, stop and report: this skill never reverts source in the user's checkout.
4. **Baseline.** Run the listed tests in the worktree as-is. Each must pass. A test red here is broken, not evidence: report it and leave it out of the check.
5. **Revert the source**, in the worktree: `git checkout <base> -- <changed source files>`, and delete source files the branch added. Leave every test file, fixture and snapshot at HEAD.
6. **Run the listed tests** and classify each:
   - **red**: fails on an assertion about the changed behaviour. The test proves the change.
   - **red, wrong reason**: fails on an import, a missing symbol, a compile error or a fixture crash. It proves only that the new code exists. Normal for a brand-new module; `mutation-test` is the check that tells whether those tests are any good.
   - **green**: passes without the change. Read the test and the spec: either it covers behaviour that already existed (fine when that was the intent, e.g. a regression test added alongside), or it never exercises the change.
7. **Clean up**, even after an interruption: `git worktree remove --force <path>`.
8. **Report.** `Red R / N new or changed tests (W wrong reason, G green).` Then one checklist line per green and wrong-reason test, green first:
   `- [ ] file:line test-name — <green | red, wrong reason: the error>: <what the test misses about the change>. Fix: <the assertion to add>.`
   Every test red for the right reason: say so in one line.
9. **Gate verdict**, in `gate` mode only, then stop:
   - `Gate: pass` when no test is green without a reason and none failed the baseline. Wrong-reason reds pass, listed as notes; so does an early stop in step 2.
   - `Gate: fail (G green, B broken)` otherwise. Fixing is the caller's job, under the repo's rules.
   - `Gate: not run (<reason>)` when worktree prep failed. Never report that as a pass.
10. **Ask:** fix, log, or done?
   - **fix**: in the user's checkout, strengthen each listed test so it asserts the changed behaviour. Prove each in a fresh worktree as in steps 3 to 7: green at HEAD, red with the source reverted. Leave the tests uncommitted.
   - **log**: one issue titled `Red check gaps: <branch>` with the checklist as its body, filed per `docs/agents/issue-tracker.md` and labelled with the `needs-triage` string from `docs/agents/triage-labels.md` when those exist. Otherwise print the issue for the user to paste.
   - **done**: stop.
