---
name: suite-health
description: Find the tests that cost more than they're worth - flaky, order-dependent, slow, or long-skipped - by running the suite repeatedly in shuffled order. Default scope is the whole suite; run it periodically, not per PR.
disable-model-invocation: true
---

# suite-health

A flaky test teaches everyone to rerun until green, and a slow one taxes every run. Run the suite several times in shuffled order, time it, and report the tests that cost the most trust and time. Run in a throwaway worktree, so the user's checkout stays free while it runs.

## Scope (from the argument)

- *(none)*: the whole suite, 5 runs.
- a path: only the tests under that file or folder.
- a number: that many runs instead of 5. More runs catch rarer flakes.

## Steps

1. **Preflight.** Uncommitted changes are left out: say so. Remove any leftover `suite-health-*` worktree from `git worktree list`.
2. **Worktree.** `git worktree add --detach <temp-dir>/suite-health-<repo> HEAD`, then run the "Worktree prep" from `docs/agents/mutation-testing.md` for each area in scope (matched by path; a doc without sections is one area), or the project's normal install. If prep fails, stop and report.
3. **Find the runner's options** with its `--help` or docs: per-test durations (`pytest --durations=0`, a JSON or JUnit reporter), shuffle with a printed seed (`pytest-randomly`, `vitest --sequence.shuffle`, `jest --randomize`, `go test -shuffle=on`), and retries off. No shuffle option: run in default order and say order-dependence wasn't checked.
4. **First run**, in default order with durations. It must be green: a test that fails every time is broken, not flaky; list it and leave it out. Estimate the rest (run time × runs). Over ~10 minutes: show the estimate and ask before going on.
5. **Repeat runs**, shuffled, retries off, recording each run's seed, the failing tests and the durations. In a repo with several areas, run one area at a time, never alongside another suite or an install: parallel suites compete for CPU, ports and shared folders, and their failures read as flakes.
6. **Isolate** each test that failed in any run: run it alone 3 times, then rerun the failing seed. Classify:
   - **flaky**: fails alone sometimes. Timing, real clock, randomness, network, or concurrency.
   - **order-dependent**: passes alone, fails under some seed. Shared state leaking between tests; name the test that ran before it under that seed.
   - **contention**: failed only while something else ran at the same time (another suite, an install, a build), and passes alone and under its seed. Name what was running.
7. **Read the suite** for what the runs can't show, `file:line` each:
   - flakiness waiting to happen: real sleeps and wall-clock waits, unseeded randomness, `now()` without a fake clock, calls to real network hosts, fixed ports, shared temp paths.
   - **dormant** tests: `skip`, `xfail`, `@Disabled` and the like. Use `git blame` for their age; flag anything skipped over ~3 months.
   - **retries** in test config: each one may hide a flaky test; name the tests it covers.
   - **gate cost**: read the gates in `AGENTS.md`/`CLAUDE.md` (final gate, ticket gate, per-commit checks…). For each, multiply the measured time of the suites it runs by how often it runs (per PR, per ticket, per commit), and flag a full suite run more often than once per PR, especially where tickets run in parallel.
8. **Clean up**, even after an interruption: `git worktree remove --force <path>`.
9. **Report.** One summary line: `<runs> runs, <total tests>: F flaky, O order-dependent, C contention, B broken; areas run <serially | in parallel>; suite <median time>; slowest 10 = <share>% of run time.` Then a checklist per section, worst first, each line `- [ ] file:line test-name — <evidence>. Likely cause: <cause>. Fix: <one line>.`:
   - **Flaky**: failure rate (`2/5 runs`) and the failure message.
   - **Order-dependent**: the seed and the test that ran before it.
   - **Contention**: what was running alongside it.
   - **Slow**: the 10 slowest, with median time; flag those far above the median of their kind (unit vs integration). Fixes: test at a lower seam, fake clock instead of sleep, share an expensive fixture.
   - **Dormant**, **retries** and **gate cost**: from step 7.
   Clean section: one line saying so.
10. **Ask:** fix, log, or done?
    - **fix**: the user picks items; fix one at a time in their checkout. Prove a flaky or order-dependent fix by running that test (or seed) at least as many times as this run did, all green. Prove a slow fix with the before and after time. Leave changes uncommitted.
    - **log**: one issue titled `Suite health: <date>` with the report as its body, filed per `docs/agents/issue-tracker.md` and labelled with the `needs-triage` string from `docs/agents/triage-labels.md` when those exist. Otherwise print the issue for the user to paste.
    - **done**: stop.
