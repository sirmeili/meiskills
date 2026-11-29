---
name: mutation-test
description: Mutation-test code to check whether its tests catch real bugs. Default scope is the current branch's changes; `scan` lists weak spots across the codebase without mutating; `all` mutates the whole codebase.
disable-model-invocation: true
---

# mutation-test

Plant small bugs, run the tests, report the ones no test catches.

## Scope (from the argument)

- *(none)*: files changed vs the branch's base (`git diff --name-only $(git merge-base HEAD <default-branch>)`), plus uncommitted changes.
- a path: that file or folder.
- `scan`: no mutation. Read code and tests; list the riskiest untested branches, boundaries and assertion-free tests (max 10, `file:line` + one-line reason). Ask which to mutate, then continue at step 3 with those.
- `all`: whole codebase. Without a tool, warn about cost and sample ~3 mutants per file in the riskiest 10 files.

## Steps

1. **Preflight.** The working tree must be clean (ask the user to commit or stash; never do it for them) and tests green. If not, stop and say why. The clean tree is what makes every later restore safe.
2. **Tool?** If `docs/agents/mutation-testing.md` exists, run its command for the scope, read survivors from its output, and skip to step 4. Otherwise mutate by hand.
3. **By hand** (≤15 mutants unless `all`). Pick changes a real bug would make: flip a comparison or boolean, shift a boundary (`<`→`<=`, ±1), remove a call or statement, swap a return value, empty a collection. Skip logs, messages and dead code. For each: apply one mutant, run only the relevant tests, record caught/survived, `git checkout -- <file>`. Never mutate tests. Never commit.
4. **Confirm clean.** After every run (tool or hand, finished or interrupted), `git status`. Any changed source file is a leftover mutant: `git restore` it.
5. **Report.** `Caught X / Y.` Then one checklist line per survivor:
   `- [ ] file:line — <original> → <mutant>: <what's untested>. Test: <the case to add>.`
   Mark a survivor `(equivalent)` instead if it can't change behaviour.
6. **Ask:** fix, log, or done?
   - **fix**: write the missing tests, re-run that mutant to prove it's now caught, leave changes uncommitted.
   - **log**: one issue titled `Mutation test gaps: <scope>` with the checklist as its body. If `docs/agents/issue-tracker.md` exists, file it as that file says, labelled with the `needs-triage` string from `docs/agents/triage-labels.md` (if present). Otherwise print the issue for the user to paste.
   - **done**: stop.
