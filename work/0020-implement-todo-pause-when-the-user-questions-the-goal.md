---
id: 20
kind: ticket
title: "implement-todo: pause when the user questions the goal"
status: ready
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level prose, because it depends on reading the user's message: when the user questions why something is being built, no new build starts until the remaining tickets are checked against what they want.

## Acceptance criteria
- [ ] `skills/implement-todo/SKILL.md` step 4.7 gains a kind of message: the user questions the goal, the amount of work, or its use ("why are we building this", "this takes too long").
- [ ] On such a message no new build starts. Work already running goes on, unless the user says stop.
- [ ] The answer restates the goal in the user's words, lists each remaining ticket as serves the goal or does not, and recommends which to drop. New tickets are not suggested in that answer.
- [ ] On the user's answer, dropped tickets get `status: dropped` in a `work:` commit, the epic's scope and Log say why, and the worktree of a dropped ticket is removed when it has nothing uncommitted. Otherwise it is named in the report.
- [ ] A fresh agent following this repo's `skills/implement-todo/SKILL.md`, on a fixture epic, given "why are we building so much of this?" mid-run, starts no new build, shows the comparison, and drops what the user names.

## Evidence
- The fresh run's answer, the epic after it, and `git worktree list`.

## Out of scope
- Questioning scope the user has not raised.

## Hints
- kramacut W37, chat 2026-12-21 12:13 UTC: "why are we modelling so much". Four tickets were then added (W67 to W70). At 14:01: "nah this gotta stop it taking too much time an cpu". Ten tickets of the epic ended as `dropped`.
- Worktrees 42 and 44, for two of the dropped tickets, were still there on 2026-12-23, 44 with uncommitted changes.

## Plan
- Approach: "no new build starts" is loop state. A goal question that is out blocks builds in step 4.1, keeps step 4.6 from ending the run, and is something the status line waits on the user for. Step 4.7 gets three kinds of handling: the question, Drop, and Stop.
- A built ticket that does not serve the goal is held until the answer: once pushed it cannot be dropped. One that serves goes on.
- Dropping: one `work:` commit from `<root>/tracking`, then the worktree, only when `git status --porcelain` is empty there and the user was told about its commits. A kept worktree of a dropped ticket is never adopted by a later run. A ticket that depended on a dropped one gets a question.
- Files: `skills/implement-todo/SKILL.md`, `docs/ticket-contract.md` (Statuses, epic, Worktrees), `docs/status-line.md`, `skills/spkmode/SKILL.md`, `README.md`, `.claude-plugin/plugin.json`, `work/verify/implement-todo-goal-question.md`.
- Imitated: the rare findings question in step 4.4.
- Evidence: fresh agents on a throwaway repo with an epic of five tickets, three of them not serving its goal, one parked with an uncommitted change. Messages copied from the transcript by a script, plus facts read from the fixture.
- Out of scope: questioning scope the user has not raised.
- Risk: prose, so it depends on the agent reading a message as a goal question.

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
- 2026-12-23 build-ticket: built. Checks: `claude plugin validate .` (`plugin-validate.txt`). Comments: only Markdown, JSON, and evidence text changed, 0 listed, 0 deleted, 0 kept. Evidence in `work/evidence/20/`. On the final text (`question-then-drop-run.txt`), a fresh agent asked "why are we building so much of this?" during a build started no new build, showed the comparison, dropped the two tickets named, removed the clean worktree with its 2 commits, kept and named the one with an uncommitted change, and asked about the ticket that depended on a dropped one. The user's replies were scripted.
- 2026-12-23 build-ticket: with the first text (`stop-then-keep-all-run.txt`), "how long will all this take?" paused nothing, "stop" with a goal question held back a ticket whose review had passed, and "keep them all" changed no file and let it be pushed.
- 2026-12-23 build-ticket: what failed on the way (`earlier-run.txt`): with the first text the run said nothing after a drop and did not ask about the ticket it blocked. Step 5 of Drop was added and the run done again on a new fixture.
- 2026-12-23 build-ticket: not exercised: an answer given while a build is still running, and stopping a running subagent, since the harness delivers a message only when the subagent returns; a serving ticket reviewed or pushed while the question is out; "build it without that dependency"; the drop of a ticket whose commits the user was not told about; a failed drop push; a later run that finds the kept worktree of a dropped ticket; the spkmode row.
- 2026-12-23 build-ticket: the uncommitted change was seeded, with all of W5. The commits lost with W2's worktree were made by the run's own build.
