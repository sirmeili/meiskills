# meiskills-agentic-engineering

Skills for checking and improving what AI coding agents produce.

Installs as `meiskills-agentic-engineering@meiskills`. Both skills are **manual-only** in Claude Code: they run when you type `/meiskills-agentic-engineering:<skill>`, never on their own.

| Skill | Use it when |
|---|---|
| [`mutation-test-setup`](skills/mutation-test-setup/SKILL.md) | You want a real mutation tool (Stryker, mutmut, cosmic-ray, PIT, cargo-mutants…) in a repo. Run once per repo. Optional. |
| [`mutation-test`](skills/mutation-test/SKILL.md) | You want to know whether your tests would actually catch bugs. Default: the current branch's changes. `scan` lists weak spots across the codebase; `all` mutates everything. |

## How they fit together

Mutation testing plants small bugs (flip a `>=`, drop a call, change a return value) and checks a test fails for each. A bug no test catches is a gap in the tests. This matters most when an agent wrote both the code and its tests.

`mutation-test-setup` installs a tool and writes `docs/agents/mutation-testing.md` with the run commands, worktree prep, cost estimate and gotchas. `mutation-test` uses those commands if the file exists, and mutates by hand if it doesn't.

`mutation-test` mutates in a throwaway `git worktree` of your last commit, so your checkout, your uncommitted work and any sibling sessions are never touched, and an interrupted run can't leave a mutant on your branch. Commit what you want tested first.

Both follow the conventions of [Matt Pocock's skills](https://github.com/mattpocock/skills) when they're set up in the repo, and work without them:

- Config lives in `docs/agents/`, next to his `issue-tracker.md` and `triage-labels.md`.
- When you choose to log the gaps, `mutation-test` files one issue in your tracker per `docs/agents/issue-tracker.md`, labelled with the `needs-triage` mapping. Without those files it prints the issue text for you to paste.

## Origin

Designed while learning agentic engineering: agent-written tests that pass are not proof the code is checked. The skills are deliberately short and will grow from real use.

## Requirements

- `git` and a passing test suite.
- Optional: a mutation tool for your language (the setup skill installs one).
