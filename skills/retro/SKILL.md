---
name: retro
description: Turn lessons from a spkstack run into tickets that move each correction as high up the constraint pyramid as it can go (an API change, a lint or test, a verification step, or last, a line of prose), filed as files in work/ on the project repo or the spkstack repo and pushed to main. Use when the user wants a retro, wants to capture what went wrong or was awkward in a run, says an agent keeps making the same mistake, says a skill should have handled something better, or wants to improve spkstack or the project from what just happened.
argument-hint: "[W<epic>]"
compatibility: Requires git. Run from the project repo the run happened in, or from the spkstack checkout.
---

# retro

Collect what a run taught, and file each lesson as a ticket that fixes the environment rather than repeating a correction in chat. A lesson about the project's code becomes a ticket in the project's `work/`. A lesson about a spkstack skill becomes a ticket in the spkstack repo's `work/`. The fixes happen later, through `/spkstack:ticket-to-main`. No GitHub issues or pull requests.

Read `../../docs/constraints.md` (relative to this skill's base directory) before step 2: it says where each kind of lesson belongs. Tickets follow `../../docs/ticket-contract.md` (same base). Read it before step 4.

Epic argument (may be empty): $ARGUMENTS

## Hard limits

- Edit nothing but new ticket files under `work/` in the two repos. Fixes are tickets, not side effects.
- File nothing before the user approves the table in step 3. Do not create an epic for a retro.
- Every lesson cites evidence: a ticket's Log or Review line, a commit, a file and line, or a quoted line from this session. No evidence, no row.
- Push only `work:` commits, to each repo's base branch. No branches, issues, or pull requests. Never force-push.
- Write concisely. No em dashes. No emoji.

## 1. Find the repos

1. The project repo: the current checkout, if it is not spkstack itself. Note its base branch and its `work/` on `origin/<base>`.
2. The spkstack repo: if the current checkout is spkstack (its `.claude-plugin/plugin.json` has `"name": "spkstack"`), use it. Otherwise read `../../.claude-plugin/plugin.json`, relative to this skill's base directory, for its `repository` URL, and ask the user for the path to a local clone. If they have none, offer to clone it to a temporary folder in step 4.
3. The epic (optional): the id given, in the project repo. None: the most recently changed epic under the project's `work/`, saying which. No epic: use the session only.

## 2. Gather lessons

Read, when they exist:

- **This session**: what the user corrected (and how often), steps that were skipped or done twice, questions a skill should have answered itself, workarounds, and anything a skill said that turned out wrong.
- **The epic and its tickets**: their Log lines (run reports, parked reasons, needs-info questions, late spec edits), Review tables (repeated `not met` rows, `(could be a check)` findings, tautological tests), and Adjustments (what the user had to ask for by hand).
- **The commits**: for a bad change, find the example the agent copied (the `Copy:` hint, or the closest similar code it read). A copied suppression or workaround is a lesson about that example, not about the ticket.

For each candidate, decide:

- **Where**: the project (its code, checks, `CLAUDE.md`, `work/verify.md`) or spkstack (a skill or doc that was wrong, missing, ambiguous, or left manual work).
- **Level**, as `constraints.md` describes, as high as it can go: `codebase` (change an API, type, or structure, or fix the copied example), `check` (a lint rule, type, or test, with the existing violations fixed and old suppressions removed), `verification` (an evidence item, a `work/verify.md` row, a model), or `prose` (one line in `CLAUDE.md` or a skill). Prose only when nothing above fits, and say why.
- **Prune**: a prose rule this run showed is stale, contradicted, or ignored without harm. That is a lesson too: a ticket to delete or replace it.

Keep a candidate only if a change would have prevented it. Merge duplicates. Drop one-offs that no change would fix.

Check the target repo's `work/` for tickets that are not `done` or `dropped`. Drop a lesson one already covers; mention it instead. A `done` ticket that covered it means the fix did not hold: keep the lesson and name the old ticket.

## 3. Approve the table

| Row | Lesson | Evidence | Where | Level | Change | Ticket title | Type, priority, size |
|---|---|---|---|---|---|---|---|
| 1 | agents keep adding try/catch around fetch | W12 Review, W14 Review | project | check | lint rule banning bare catch in `src/api/`, fix 6 existing | Lint bare catch in api | engineering, p2, s |
| 2 | next asked approval again mid-pass | this session | spkstack | prose | `skills/next/SKILL.md` step 2 | next: resume an approved pass | feature, p2, s |

Ask once. The user can drop, merge, or reword rows, or change the level. Show the table again after edits and ask again. If no rows are left, go to step 5.

## 4. File

For each repo with approved rows:

1. Use its main checkout when it is clean, on the base branch, and not behind `origin/<base>` (`git pull --ff-only` when only behind). Otherwise stop for that repo and say why. For spkstack with no local clone, `git clone <repository URL> "$(mktemp -d)/spkstack"` after the user says yes.
2. Assign ids after the highest in its `work/` on `origin/<base>`. Write each ticket in the contract's ticket format, `status: ready`, `epic: none` unless an open epic there clearly covers it:
   - Goal: what is true when done, naming the level (for example, "a lint rule fails on bare catch in `src/api/`").
   - Acceptance criteria: checkable statements. A `check` ticket includes "every existing violation is fixed" and "no new suppression is added". A `prose` ticket names the file and section.
   - Evidence: the check failing on the bad shape and passing on the fixed code, or the skill run that shows the new behavior.
   - Hints: the evidence links, the exact file and step to change, and the example that was copied, if any.
   - Log: `- <date> retro: filed from <project repo> W<epic>` (or the session).
3. If `work/README.md` is missing, write it as the contract says. Commit `work: retro lessons from <project> W<epic>`, `git fetch origin`, rebase if it moved, and `git push origin <base>`. If the push is rejected twice, stop and report the local commit.

## 5. Report

Tell the user, briefly:

- The tickets filed, each with its repo, `W<id>`, and level.
- Lessons dropped because an open ticket covers them, with that ticket.
- Prose rules to prune, if any were filed.
- Next: `/spkstack:ticket-to-main W<id>` in that repo's checkout.
