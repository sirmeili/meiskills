---
name: mutation-test
description: Mutation-test code to check whether its tests catch real bugs. Default scope is the current branch's changes; `scan` lists weak spots across the codebase without mutating; `all` mutates the whole codebase.
disable-model-invocation: true
---

# mutation-test

Plant small bugs, run the tests, report the ones no test catches. Mutate in a throwaway worktree, never the user's checkout.

## Scope (from the argument)

- *(none)*: files changed vs the branch's base (`git diff --name-only $(git merge-base HEAD <default-branch>)`).
- a path: that file or folder.
- `scan`: no mutation. Read code and tests; list the riskiest untested branches, boundaries and assertion-free tests (max 10, `file:line` + one-line reason). Ask which to mutate, then continue at step 2 with those.
- `all`: whole codebase. Show the cost from the doc (or warn it's slow) and offer one folder at a time. Without a tool, sample ~3 mutants per file in the riskiest 10 files.

## Steps

1. **Preflight.** Tree clean (only committed code is tested; ask the user to commit or stash, never do it for them) and tests green. Remove any leftover `mutation-*` worktree from `git worktree list`.
2. **Worktree.** `git worktree add --detach <temp-dir>/mutation-<repo> HEAD`, then run the doc's "Worktree prep" (or the project's normal install). If prep fails, ask: fall back to the checkout (in place: restore after every run) or stop.
3. **Mutate**, inside the worktree:
   - **Tool:** if `docs/agents/mutation-testing.md` exists, run its command for the scope and read survivors from its output. Heed its gotchas.
   - **By hand** (≤15 mutants unless `all`): changes a real bug would make: flip a comparison or boolean, shift a boundary (`<`→`<=`, ±1), remove a call, swap a return value, empty a collection. Skip logs, messages, dead code. Per mutant: apply, run only the relevant tests, record caught/survived, `git checkout -- <file>`. Never mutate tests.
   - If every mutant is killed, check one killed mutant's output: a broken test command kills everything.
4. **Clean up**, even after an interruption: `git worktree remove --force <path>`. If run in place, `git restore` any changed source.
5. **Report.** `Caught X / Y.` Then one checklist line per survivor:
   `- [ ] file:line — <original> → <mutant>: <what's untested>. Test: <the case to add>.`
   Mark a survivor `(equivalent)` instead if it can't change behaviour.
6. **Ask:** fix, log, or done?
   - **fix**: write the missing tests in the user's checkout. Prove each: apply its mutant, run the new test, `git restore` that source file. Leave the tests uncommitted.
   - **log**: one issue titled `Mutation test gaps: <scope>` with the checklist as its body. If `docs/agents/issue-tracker.md` exists, file it as that file says, labelled with the `needs-triage` string from `docs/agents/triage-labels.md` (if present). Otherwise print the issue for the user to paste.
   - **done**: stop.
