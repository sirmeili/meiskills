---
name: release
description: Start or resume a release, from scoping through release candidates and the manual checklist to the final tag. Pass a release record (issue number or link) to resume it, or "setup" to set a project up for releases or check it still conforms.
disable-model-invocation: true
---

# Release

You drive the release; the humans are the **testers**, doing the steps that need hands or hardware. The one running this session is the **tester at hand**.

This skill sets how a release runs and how it is recorded: the **conventions** below. A project adopts them; its **release doc** supplies only what differs between projects. A project's pipeline may enforce the conventions (for example, refusing a final tag without a sign-off), so they are a contract: a change here is a change to every project that adopted them.

Three kinds of action wait for the tester at hand's explicit yes, every time: signing off a release, publishing anything (a tag, a release, a store upload) and waiving a checklist step or a release bug (which also needs whoever the release doc says may waive). An OK given earlier covers only the action it was given for.

## Conventions

**Release candidates.** Every release ships through at least one release candidate, versioned `<version>-rc.<n>` from `rc.1`, published so testers can install it and everyday users aren't offered it. The final release is published from the commit of the latest candidate, unchanged.

**The release record** is one issue in the project's issue tracker, holding the release's whole state, so any session, yours or another tester's, picks up from the record alone.

- Title: `<target> release <version>`, for example `App release 1.3.0`.
- Label `release-check` from the start; label `release-approved` added at sign-off, never before, and removed when a newer candidate is published, so the label always means the latest candidate is signed off.
- Body: the version, the changes since the last release, and each step in scope as a task item: `- [ ] <step id>: <step text> (<devices or variants>)`. It ends with how another tester records a result (the line below).
- One comment per release candidate, on a line of its own: `Candidate: <tag> <40-character commit>`.
- One comment line per result, on a line of its own: `Result: <step id> <pass|fail|waived> <candidate tag> <device or variant>: <what the tester saw, or the waiver's reason>`. A result's author is its tester. A tester without the skill writes the same line by hand.
- The sign-off comment: the summary, then on a line of its own `Signed off: <40-character commit> (<candidate tag>)`. The newest sign-off counts.
- A **release bug** is any bug found while testing a candidate, on a checklist step or off it. It is a sub-issue of the record (where the tracker has no sub-issues, its body says `Part of #<record>`), and its body starts, on a line of its own, with `Found in: <candidate tag> (#<record>)`. A fail's `Result:` line names its bug.
- A release bug blocks the release until it is closed or waived. A waiver is a comment on the record, on a line of its own: `Waived: #<bug>: <reason>`. A waived bug stays open, as a known issue.
- When a candidate ships fixes, each release bug closed since the previous candidate gets a comment, on a line of its own: `Fixed in: <candidate tag>`.
- The record stays open until the final release is out, then closes with a link to the release.

**The release doc** is `docs/releasing.md`, or the file `AGENTS.md`, `CLAUDE.md` or the README names as the release procedure. It states that the project follows these conventions, and gives, for each release target:

- its name (the `<target>` in the record's title), tag format, and the paths that count as a change to it;
- how to pick the next version;
- how to publish a release candidate and a final release, and what to check after each;
- how a tester installs a release candidate;
- where the checklist lives, how it is scoped (which changes trigger which section, what an unmapped file does, the steps every release candidate runs, when the full checklist runs), and the step ids;
- who may waive a step or a release bug, when it isn't any tester.

## 0. Setup

When the tester passed `setup`, read [`SETUP.md`](SETUP.md) and follow it instead of the steps below.

## 1. Read the release doc

Read it in full, and every file it points to for the checklist and the publishing steps.

When there is no release doc, or it leaves out an item above, stop: say what's missing, and that `/meiskills-agentic-engineering:release setup` fills it in.

Done when you can name each item above, for every target, from the doc.

## 2. Start or resume

Find the release record:

- The tester named one (an issue number or link): use it.
- Otherwise, list the open issues labelled `release-check`. One: confirm it with the tester and use it. Several: ask which. None: this is a new release; go to step 3.

Read the record and everything added since: comments (including other testers' `Result:` lines), ticked items, `Waived:` lines, and the release bugs (its sub-issues) with their state. Tell the tester at hand where the release stands: the version, the latest candidate, steps passed, failed, waived and still open, release bugs open, waived and closed, and fixes merged since the latest candidate. Then go to the step that state calls for:

- No candidate yet, or fixes merged since the latest one: step 5.
- Steps still open on the latest candidate: step 6.
- Every step has a result on the latest candidate: step 7.
- Signed off, but the final release isn't out (a failed publish): step 7's Publish.

## 3. Scope

Ask which target this release is for, when the project has more than one and the tester hasn't named it. Find the target's last final release (candidates excluded), and list every merged change since it that touches the target's paths. Map each changed file to the checklist sections it triggers, following the doc's scoping rules.

Done when every changed file is mapped to a section or listed as **unmapped**, and the doc's full-run triggers are checked. An unmapped file is a gap in the scoping rules: list it in the record, and apply the doc's rule for unmapped files (for example, a full run); with no rule, the tester picks the sections it needs.

Show the tester the changes, the sections in scope with their step count, and any full-run trigger that fired. Propose the next version by the doc's rule, with the reason. The tester confirms the version and the scope.

## 4. Open the record

Create the release record as the conventions describe, with every step in scope.

## 5. Publish a release candidate

When the record already has a candidate, first scope the changes since it (as in step 3) and add any newly triggered steps to the record.

Pick the next candidate number from the existing tags. Show the tester the exact publish command, and run it on their yes. Watch the pipeline to the end, then confirm the candidate is published as the conventions require, with every artefact attached. When the pipeline fails, show the failing step's output and stop.

Post the `Candidate:` line, with the commit read from the candidate's tag in the repository, and remove `release-approved` if the record carries it. Post `Fixed in:` on each release bug closed since the previous candidate. For a candidate after the first, scope the changes since the previous candidate (as in step 3): the steps of every section they trigger reopen, as do the steps the doc says every candidate runs. The tester may reopen more steps, never fewer. Every other step's result carries over: post it again as a `Result:` line for the new candidate.

Tell the tester how to install it, as the doc says.

## 6. Walk the checklist

Ask the tester at hand which open steps they're doing now; the rest stay open for later or for other testers.

One step at a time: give the step exactly as the checklist words it, with the device or variant it needs, and wait for the result. Post each result as a `Result:` line as it comes in, and tick the step's item on a pass or a waiver.

On a fail, file a release bug as the conventions describe, with the step and what the tester saw, then ask whether to continue or stop for a fix.

Anything else the tester notices on the candidate, off the checklist, becomes a release bug the same way, with what they did and what they saw. Ask whether it blocks the release: when it doesn't, it is waived (with the yes a waiver needs) and stays open as a known issue.

The session can end at any step. Before it does, make sure the record holds every result from this session, and tell the tester what's left and that `/meiskills-agentic-engineering:release <record>` resumes it.

## 7. Publish the final release

Ready when every step in scope has a pass or a waiver on the latest candidate, every release bug is closed or waived, and no fix has merged since that candidate. Show the tester the summary (passes by tester, waived steps and bugs with reasons, release bugs fixed and in which candidate) and the latest candidate's commit.

**Sign off**, on the tester's yes: post the sign-off comment, with the commit read from the candidate's tag in the repository, and add the `release-approved` label.

**Publish**: show the exact publish command for the signed-off commit, and run it on the tester's yes. Watch the pipeline to the end. When it fails, show the failing step's output and stop: the record stays open and signed off, and a later run resumes here, checking first that no newer candidate has been published since the sign-off.

Check the doc's after-release items, then close the record with a link to the release.
