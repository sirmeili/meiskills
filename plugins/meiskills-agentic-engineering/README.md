# meiskills-agentic-engineering

Skills for checking and improving what AI coding agents produce.

Installs as `meiskills-agentic-engineering@meiskills`. Skills run as `/meiskills-agentic-engineering:<skill>`.

| Skill | Use it when |
|---|---|
| [`setup-test-checks`](skills/setup-test-checks/SKILL.md) | Once per repo: you want agents to run `test-integrity` and `red-check` before every PR, and optionally a real mutation tool per area (Stryker, mutmut, cosmic-ray, PIT, cargo-mutants…) for `mutation-test`. |
| [`test-integrity`](skills/test-integrity/SKILL.md) | You want to know whether tests were weakened to get to green: skipped, deleted, loosened, expected values changed, failures swallowed, config relaxed. Default: the current branch's changes, uncommitted work included. |
| [`red-check`](skills/red-check/SKILL.md) | You want to know whether the branch's new and changed tests fail without its source changes, i.e. whether each one proves the change. Default: the current branch's committed changes. |
| [`mutation-test`](skills/mutation-test/SKILL.md) | You want to know whether your tests would actually catch bugs, and which tests add nothing. Default: the current branch's changes. `scan` lists weak spots across the codebase; `all` mutates everything. |
| [`suite-health`](skills/suite-health/SKILL.md) | You want to find flaky, order-dependent, slow or long-skipped tests. Runs the suite several times in shuffled order. |

## How they fit together

Each skill answers one question, on its own cadence:

| When | Skill | Question |
|---|---|---|
| Every PR | `test-integrity` | Were existing tests weakened to get to green? |
| Every PR | `red-check` | Do the new tests fail without the change? |
| Occasionally | `mutation-test` | Can the tests catch bugs, and which tests are redundant? |
| Periodically | `suite-health` | Which tests cost more trust or time than they're worth? |

`test-integrity` only reads the diff, so it's the cheapest. `red-check` reverts the branch's source and runs its new tests: a test that stays green proves nothing about the change. Neither says whether a test would catch a *bug*; that's mutation testing.

Mutation testing plants small bugs (flip a `>=`, drop a call, change a return value) and checks a test fails for each. A bug no test catches is a gap in the tests. The same run shows which tests catch nothing another test doesn't: candidates to delete. With a tool set up, `mutation-test` uses the commands in `docs/agents/mutation-testing.md`, one section per area of the repo; an area without one is mutated by hand. A mutant counts as caught only when a test assertion fails: import errors, coverage gates and timeouts are reported as errored, not caught.

`red-check`, `mutation-test` and `suite-health` run in a throwaway `git worktree` of your last commit, so your checkout, your uncommitted work and any sibling sessions are never touched, and an interrupted run can't leave a change on your branch. Commit what you want checked first.

## The pre-PR gate

You shouldn't have to remember the two every-PR checks. `setup-test-checks` reads the repo's existing PR rules (`AGENTS.md`/`CLAUDE.md`, `CONTRIBUTING.md`, PR template, CI) and drafts a rule beside them: before a PR, run both checks with `gate`. Where a repo rule already covers the same ground (say, "list every test removed or skipped"), it asks whether to replace that rule with a pointer, keep both, or leave it. Nothing is written until you approve the draft.

In `gate` mode the checks report and end with `Gate: pass` or `Gate: fail`. They never fix tests, file issues or touch your checkout; fixing is up to the agent under your repo's rules.

**Invocation.** `test-integrity` and `red-check` are the only agent-invokable skills here, so an agent (or Matt Pocock's `implement` / `implement-spec`) can run them when the repo's rules say to. Their descriptions limit that to repos whose `AGENTS.md`/`CLAUDE.md` lists them as pre-PR checks, or to when you ask. The cost is their two one-line descriptions in context. `setup-test-checks`, `mutation-test` and `suite-health` are **manual-only**: they run only when you type them.

## Matt Pocock's skills

All follow the conventions of [Matt Pocock's skills](https://github.com/mattpocock/skills) when they're set up in the repo, and work without them:

- The gate rule goes into the `## Agent skills` block of `AGENTS.md`/`CLAUDE.md` when there's no better place, and config lives in `docs/agents/`, next to his `issue-tracker.md` and `triage-labels.md`. The "Worktree prep" line in `mutation-testing.md` is reused by every skill that runs tests.
- Each skill run by hand ends with fix, log or done. Log files one issue in your tracker per `docs/agents/issue-tracker.md`, labelled with the `needs-triage` mapping. Without those files it prints the issue text for you to paste.

## Origin

Designed while learning agentic engineering: agent-written tests that pass are not proof the code is checked. The skills are deliberately short and will grow from real use.

## Requirements

- `git`, and for every skill but `test-integrity` a passing test suite.
- Optional: a mutation tool for your language (`setup-test-checks` installs one).

## Upgrading

From 2.0: a single-tool `docs/agents/mutation-testing.md` still works as one area. Rerun `setup-test-checks` to split it per area and add the "Narrow tests" line and whether "Killed by" is complete; the redundant-test report needs complete kill data.

### From 1.x

`mutation-test-setup` is now Section B of `setup-test-checks`. An existing `docs/agents/mutation-testing.md` keeps working; rerun setup to add its new "Killed by" line.
