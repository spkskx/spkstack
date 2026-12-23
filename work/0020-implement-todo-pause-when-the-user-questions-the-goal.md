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

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
