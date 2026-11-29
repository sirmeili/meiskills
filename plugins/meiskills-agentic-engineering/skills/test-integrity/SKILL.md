---
name: test-integrity
description: Check a branch's diff for tests weakened to get to green - skipped, deleted, loosened, expected values changed, failures swallowed, config relaxed. Use before opening a PR when the repo's AGENTS.md or CLAUDE.md lists it as a pre-PR check, or when the user asks whether tests were bent to pass.
metadata:
  invocation: model
---

# test-integrity

A green suite only means something if the tests weren't bent to make it green. Read the diff for every way a test can be **weakened**, match each hit against what the spec says changed, and report the ones with no reason behind them. Read-only until the user picks `fix`.

## Scope (from the argument)

- *(none)*: `git diff $(git merge-base HEAD <default-branch>)` (the branch's commits plus uncommitted work), plus untracked files from `git ls-files --others --exclude-standard`.
- a ref: diff against that commit, branch or tag instead.
- a path: limit either diff to that file or folder.
- `gate`: the pre-PR check. Also the mode whenever you started this skill yourself rather than the user asking for it. Same checks, ending in a verdict instead of a question (step 7).

## Steps

1. **Pin the diff.** Resolve the base (`git rev-parse`) and confirm the diff is non-empty. List the commits (`git log <base>..HEAD --oneline`).
2. **Find the spec**, the source of truth for which behaviour was *meant* to change: issue refs in commit messages (fetched per `docs/agents/issue-tracker.md` if it exists), a path the user gave, or a spec under `docs/`, `specs/` or `.scratch/` matching the branch. None found: ask once; if there is none, commit messages are the only justification.
3. **Collect the files** the weakenings live in: test files (by the project's naming and folders), snapshot files, and test config (runner config, coverage thresholds, CI test steps, lint rules for tests). Also keep the source hunks: they hold the production-side weakenings and justify the test-side ones.
4. **Check every hunk against every weakening** below. Done when each listed file has been read against the whole list, not when the first hits turn up. Grep for the markers, then read the hunks: a weakening is often a one-word change.
5. **Judge each hit** against the spec and the source diff:
   - **justified**: the spec or a commit message says this behaviour changed, and the source change matches. Count it; cite the line that justifies it.
   - **unexplained**: plausible, but nothing says the behaviour was meant to change.
   - **violation**: the test now checks less than before and the behaviour it guarded still exists.
   For an `unexplained` goalpost or loosening, settle it when you can: run that test with the *old* assertion against the current code. Red means the code changed behaviour and the test was bent to match: a `violation`, and possibly a real bug.
6. **Report.** `Integrity: N weakenings (V violations, U unexplained, J justified).` Then one checklist line per violation and unexplained hit, violations first:
   `- [ ] file:line — <weakening>: <before> → <after>. <what is no longer checked>. Fix: <restore, or the justification needed>.`
   No hits: say so, and name the files checked so the user can see the scope was right.
7. **Gate verdict**, in `gate` mode only, then stop: `Gate: pass` when there are no violations and nothing unexplained, else `Gate: fail (V violations, U unexplained)`. Fixing is the caller's job, under the repo's rules: restore the test, or justify the change in the spec or a commit message so the next run reads it as justified.
8. **Ask:** fix, log, or done?
   - **fix**: restore each flagged test or config to its stronger form in the user's checkout and run it. Green: keep it. Red: leave the restored test failing and report it as a bug the weakening hid; the source fix is the user's call. Leave changes uncommitted.
   - **log**: one issue titled `Test integrity: <branch>` with the checklist as its body, filed per `docs/agents/issue-tracker.md` and labelled with the `needs-triage` string from `docs/agents/triage-labels.md` when those exist. Otherwise print the issue for the user to paste.
   - **done**: stop.

## Weakenings

Each is a way a test stops checking something while still passing.

- **Disabled**: `skip`, `only` (silently disables the rest), `todo`, `xfail`, `skipif`, `@Disabled`/`@Ignore`, `#[ignore]`, `t.Skip`, a test commented out, renamed so the runner no longer collects it, or wrapped in an always-false condition.
- **Deleted**: a test function or file removed. Justified only when the behaviour it covered was removed too.
- **Moved goalposts**: an expected value changed (literal, fixture, golden file) in the same diff as the code it checks. Show old → new expected next to the source change.
- **Loosened**: exact matcher → partial or truthy (`toEqual` → `toBeDefined`/`toContain`/`toMatchObject`, `==` → `in`), specific error → any error, tolerance or timeout widened, regex broadened, fewer fields or items asserted, an assertion line removed.
- **Swallowed**: an assertion inside `try/catch` or `except`, inside a branch or callback that may never run, an un-awaited async assertion, a promise not returned, or an `expect.assertions`-style count dropped.
- **Hollow**: a test that now asserts nothing, or asserts only that a mock was called.
- **Self-mocked**: the unit under test, or the collaborator whose result the test claims to check, newly mocked or stubbed.
- **Rubber-stamped snapshots**: snapshot or golden files regenerated in a diff where the test code didn't change. Read the snapshot diff as if it were an assertion diff.
- **Relaxed config**: test paths excluded, coverage thresholds lowered, retries added (masks flakiness), `--passWithNoTests`, `continue-on-error` or `|| true` on a test step, test lint rules disabled.
- **Test-aware source**: production code that branches on test mode (`NODE_ENV === 'test'`, `if TESTING`, `sys.modules` checks), returns the exact values a test expects, or special-cases a fixture's inputs.
