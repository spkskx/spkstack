---
id: 16
kind: ticket
title: "implement-todo: start updates with one status line"
status: ready
epic: none
type: feature
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
Level prose, because it is about how a message is worded: the first line of every update answers "are we done?".

## Acceptance criteria
- [ ] `skills/implement-todo/SKILL.md` step 4 gives one format for the first line of every message during a run: how many tickets are on `<base>` out of the queue, what is running, and what the user has to do, or "nothing needed from you". For example: `Not done: 5 of 12 on main. W89 building, W93 in review. Nothing needed from you.`
- [ ] Step 6's report starts with the same line, saying `Done` or `Not done`, and lists what only the user can do right under it.
- [ ] `skills/spkmode/SKILL.md` uses the same line when the user asks how the work is going, covering every run in the session.
- [ ] Details of a fix or a review come after that line and stay short.
- [ ] A fresh agent following this repo's `skills/implement-todo/SKILL.md` on a two-ticket fixture starts every update and the report with the line.

## Evidence
- Every message of the fresh run, in order.

## Out of scope
- Changing how often updates are sent.

## Hints
- kramacut, 2026-12-21 to 2026-12-23: about 23 messages like "how's it", "are we done here?", and "are we good now?", often right after a long update.
- One of those updates described how undo works in detail and named the open state only in its last line. The next message was "are we done?".

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
