---
name: implement-idea
description: Take an idea straight to working code on main, without skipping a step. Grills the idea, cuts the MVP, writes the epic and tickets to work/, then builds, reviews, fixes, and pushes every ticket, following the project's rules. Use when the user has an idea or a feature and wants it built now, says just build it, idea to implementation, plan and build, or do the whole thing.
argument-hint: "[idea]"
compatibility: Requires git, subagents, and the spkstack plan-implementation, implement-todo, and review skills. Run from the main checkout of a git repository with an origin remote.
---

# implement-idea

`/spkstack:plan-implementation` followed by `/spkstack:implement-todo` on the epic it wrote, in one session, with one approval at the point where both are known. Nothing is skipped: the grilling, the MVP cut, the evidence per ticket, the review by a fresh agent, the push gate, and the one final check of everything at the end all run as they do in those skills.

Idea (may be empty): $ARGUMENTS

## Hard limits

- Every hard limit of `../plan-implementation/SKILL.md` and `../implement-todo/SKILL.md` (relative to this skill's base directory) holds here.
- Do not push anything before the approval in step 2.
- Write concisely. No em dashes. No emoji.

## 1. Plan

Read `../plan-implementation/SKILL.md` and follow its steps 1 to 5 with the idea. Run them in the main session: they need the user.

## 2. Approve once

At plan-implementation's step 5, show the spec draft and the ticket table as it says, and add under the table what approval covers here: the files are written and pushed to `<base>` in one `work:` commit, then every ticket is built in its own worktree, reviewed by a fresh agent, fixed when the review fails (after fix round 2, when only rare findings are left, the user is asked once whether to push and file them as a ticket, and when it still fails after round 3, what to do with it), and pushed to `<base>` once its push gate passes, as implement-todo's step 3 lists, tests limited to each ticket's slice until the final check and a ticket filed without asking for a flaky test, a bug found on the way, or an idea for later included, and the queue not growing by itself. Include its main checkout line in full, with the two answers: this approval settles it for step 4. Ask once. Apply edits and ask again until the user approves.

## 3. Write

Follow plan-implementation's step 6. Skip its step 7.

## 4. Implement

Read `../implement-todo/SKILL.md` and follow it from step 1 with the new epic's id. Its step 3 is already approved, with the answer about the main checkout the user gave in step 2: show the queue under the status line, without asking, and go straight to step 4. Every ticket that is `needs-info` is grilled there, while the rest are built.

## 5. Report

implement-todo's step 6 is the report: the status line first, what only the user can do, then the epic (`W<id>` and its file) and the rest. It ends with that step's one question about the run's lessons, if there are any. Do not add another.
