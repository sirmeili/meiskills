# meiskills-agentic-engineering

Skills for agentic engineering, all the way from development to delivery: building with AI coding agents, checking the code and tests they write, and taking the result through tested releases. Today's skills cover checking and releasing; development skills are planned.

Installs as `meiskills-agentic-engineering@meiskills`. Skills run as `/meiskills-agentic-engineering:<skill>`.

| Skill | Use it when |
|---|---|
| [`setup-test-checks`](skills/setup-test-checks/SKILL.md) | Once per repo: you want agents to run `test-integrity` and `red-check` before every PR, and optionally a real mutation tool per area (Stryker, mutmut, cosmic-ray, PIT, cargo-mutants…) for `mutation-test`. |
| [`test-integrity`](skills/test-integrity/SKILL.md) | You want to know whether tests were weakened to get to green: skipped, deleted, loosened, expected values changed, failures swallowed, config relaxed. Default: the current branch's changes, uncommitted work included. |
| [`red-check`](skills/red-check/SKILL.md) | You want to know whether the branch's new and changed tests fail without its source changes, i.e. whether each one proves the change. Default: the current branch's committed changes. |
| [`mutation-test`](skills/mutation-test/SKILL.md) | You want to know whether your tests would actually catch bugs, and which tests add nothing. Default: the current branch's changes. `scan` lists weak spots across the codebase; `all` mutates everything. |
| [`suite-health`](skills/suite-health/SKILL.md) | You want to find flaky, order-dependent, slow or long-skipped tests. Runs the suite several times in shuffled order. |
| [`release`](skills/release/SKILL.md) | You're shipping a release: scope it, publish release candidates, walk the manual checklist with your testers, sign off and publish the final tag, with the whole state kept in one issue. Pass a record (issue number or link) to resume; `setup` sets a project up for releases or audits it. |

## Test checks

### How they fit together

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

### The pre-PR gate

You shouldn't have to remember the two every-PR checks. `setup-test-checks` reads the repo's existing PR rules (`AGENTS.md`/`CLAUDE.md`, `CONTRIBUTING.md`, PR template, CI) and drafts a rule beside them: before a PR, run both checks with `gate`. Where a repo rule already covers the same ground (say, "list every test removed or skipped"), it asks whether to replace that rule with a pointer, keep both, or leave it. Nothing is written until you approve the draft.

In `gate` mode the checks report and end with `Gate: pass` or `Gate: fail`. They never fix tests, file issues or touch your checkout; fixing is up to the agent under your repo's rules.

**Invocation.** `test-integrity` and `red-check` are the only agent-invokable skills here, so an agent (or Matt Pocock's `implement` / `implement-spec`) can run them when the repo's rules say to. Their descriptions limit that to repos whose `AGENTS.md`/`CLAUDE.md` lists them as pre-PR checks, or to when you ask. The cost is their two one-line descriptions in context. `setup-test-checks`, `mutation-test`, `suite-health` and `release` are **manual-only**: they run only when you type them.

### Matt Pocock's skills

The test-check skills follow the conventions of [Matt Pocock's skills](https://github.com/mattpocock/skills) when they're set up in the repo, and work without them:

- The gate rule goes into the `## Agent skills` block of `AGENTS.md`/`CLAUDE.md` when there's no better place, and config lives in `docs/agents/`, next to his `issue-tracker.md` and `triage-labels.md`. The "Worktree prep" line in `mutation-testing.md` is reused by every skill that runs tests.
- Each skill run by hand ends with fix, log or done. Log files one issue in your tracker per `docs/agents/issue-tracker.md`, labelled with the `needs-triage` mapping. Without those files it prints the issue text for you to paste.

## Releases

`release` drives a release from scoping to the final tag. The agent does the bookkeeping; the humans are the **testers**, doing the checklist steps that need hands or hardware. Every release ships through at least one release candidate (`<version>-rc.<n>`), and the final release is published from the latest candidate's commit, unchanged.

The whole state lives in one **release record**: an issue in your tracker, labelled `release-check`, holding the steps in scope, a `Candidate:` line per release candidate, a `Result:` line per step and tester, release bugs as sub-issues, and the sign-off. Any session, yours or another tester's, resumes from the record alone: `/meiskills-agentic-engineering:release <issue>`. A tester without the skill writes the same lines by hand.

A project adopts these conventions through its **release doc** (`docs/releasing.md`, or whatever `AGENTS.md`/`CLAUDE.md`/the README names), which supplies only what differs between projects: targets, tag formats, versioning, how to publish and install a candidate, and how the checklist is scoped. `/meiskills-agentic-engineering:release setup` writes it, along with the labels and a record template, and files issues for pipeline work it shouldn't write itself. Run again on a project already set up, it audits it and reports drift.

**Setup is a mode, not a separate skill.** The other setups here are their own skills (`setup-test-checks`, `3d-model-setup`). `release` keeps setup as a mode because setup must read the conventions in the skill's own `SKILL.md`, and a separate skill couldn't reach that file once each skill is zipped on its own for claude.ai.

**The record formats are a contract.** A project's pipeline may enforce them, for example refusing a final tag without a `Signed off:` line naming the candidate's commit. So any change to a record line format or label is a **major** version bump of this plugin, even though the test-check skills share that version; the upgrade notes name the skill that changed. Wording changes that leave the formats alone are patches.

Requires an issue tracker the agent can read and write (GitHub with `gh`, or a tracker your agent docs describe), and a pipeline that can publish release candidates without offering them to everyday users.

## Origin

Designed while learning agentic engineering. The test checks came from finding that agent-written tests that pass are not proof the code is checked. `release` was developed and tested on [RollCall](https://github.com/sirmeili/rollcall). The skills are deliberately short and will grow from real use.

## Requirements

- `git`, and for `red-check`, `mutation-test` and `suite-health` a passing test suite.
- Optional: a mutation tool for your language (`setup-test-checks` installs one).
- For `release`: see [Releases](#releases).

## Upgrading

### From 2.1

Adds `release`. Nothing existing changes.

### From 2.0

A single-tool `docs/agents/mutation-testing.md` still works as one area. Rerun `setup-test-checks` to split it per area and add the "Narrow tests" line and whether "Killed by" is complete; the redundant-test report needs complete kill data.

### From 1.x

`mutation-test-setup` is now Section B of `setup-test-checks`. An existing `docs/agents/mutation-testing.md` keeps working; rerun setup to add its new "Killed by" line.
