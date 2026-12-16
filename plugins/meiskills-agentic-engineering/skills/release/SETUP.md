# Release setup

Gets a project onto the `/release` conventions (in `SKILL.md`), or checks that it still matches them. Run in a project already set up, it is an **audit**: it changes nothing that already conforms, and reports the drift.

Nothing changes without the human's yes. Files go on a branch and through the project's usual review (its `AGENTS.md`, `CLAUDE.md` or contributing guide says how). Issue-tracker settings, such as labels, are changed directly, on a yes.

## 1. Survey

Read the project and find, for each item, what exists:

- **Release targets**: what the project ships (an app, an image, a package, firmware) and how: release workflows, packaging config, existing tags and their formats, the latest releases.
- **Release doc**: `docs/releasing.md`, or the release procedure `AGENTS.md`, `CLAUDE.md` or the README names.
- **Checklists**: any manual test checklist, where it lives, and whether its steps have ids, sections, and rules for which changes trigger which section.
- **Issue tracker**: where issues live, and how this project works with it (its agent docs often say); whether `release-check` and `release-approved` labels exist; whether there's a release record template.
- **Release candidates**: whether the pipeline can publish `<version>-rc.<n>`, and whether that publish is kept from everyday users (a prerelease, a beta channel, a non-default tag).
- **Gate** (optional): whether the pipeline refuses a final release unless it's on the latest candidate's commit, with a sign-off naming that commit.

Done when each item is marked **found** (with where), **partial** (with what's missing) or **missing**.

## 2. Fill the gaps in what you know

Ask the human, one question at a time, only what the survey couldn't settle: which targets go through `/meiskills-agentic-engineering:release`, each target's name for record titles, the versioning rule, how a tester installs a candidate, which checklist covers which target, which changes trigger which section, and which steps every candidate runs. Offer what the survey suggests as the default answer.

Done when every item the release doc must give (`SKILL.md`, Conventions) has an answer for each target.

## 3. Report

Show a table: each convention and release doc item, its state, and what setup will do about it:

- **Setup does it** (on a yes): the labels, the release record template, the release doc, the pointer to it, step ids added to an existing checklist.
- **An issue**: pipeline changes (release candidates kept from everyday users, the optional gate), and checklist scoping rules that need the project's own judgment. These are project code: setup files them, it doesn't write them.
- **Conforms**: nothing to do.

In an audit, list each difference from the current conventions as drift, with the fix.

## 4. Make the changes

On the human's yes, for each **setup does it** item:

- **Labels**: create `release-check` and `release-approved` in the issue tracker.
- **Release record template**: an issue template that produces a record as the conventions describe: the title `<target> release <version>`, the `release-check` label, and a body with sections for the version, the changes, the steps (in the conventions' task-item format), and how another tester posts a `Result:` line.
- **Release doc**: state that the project follows the `/release` conventions, then give every item the conventions ask for, per target, from step 2's answers. Point to the checklist and the publish workflow rather than copying them.
- **Pointer**: one line in `AGENTS.md` (or `CLAUDE.md`, or the README when neither exists) naming the release doc, worded so it fires when releasing.

Put the file changes on one branch, and open the review as the project does. When the current branch is already the work that adopts these conventions (its issue says so), commit them there instead, as fixes within that issue.

## 5. File the issues

For each **an issue** item, file an issue in the project's tracker, with the convention it serves, what's there now, and what's needed. Link them from the setup review, and say which ones block the first `/meiskills-agentic-engineering:release`: a target can't release until its candidates can be published without reaching everyday users.

Done when every row in the report is either conforming, changed on the branch, or filed as an issue. Tell the human what's left before the first `/meiskills-agentic-engineering:release`.
