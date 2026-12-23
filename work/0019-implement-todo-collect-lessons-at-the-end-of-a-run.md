---
id: 19
kind: ticket
title: "implement-todo: collect lessons at the end of a run"
status: ready
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level codebase: lessons written in ticket Logs reach the user at the end of every run, and become skills or tickets on one yes.

## Acceptance criteria
- [ ] `docs/build-ticket.md`, `docs/fix-ticket.md`, and `skills/implement-todo/SKILL.md` write a lesson in one format, as its own Log line: `- <date> <skill>: lesson (project): <text>` or `lesson (spkstack): <text>`. `docs/ticket-contract.md` defines it.
- [ ] `skills/implement-todo/SKILL.md` step 6 greps the run's tickets for those lines, lists them in the report, and asks once whether to run `/spkstack:develop-skill` for the project ones and `/spkstack:retro` for the spkstack ones. With none, it asks nothing.
- [ ] `skills/develop-skill/SKILL.md` and `skills/retro/SKILL.md` read those lines, and mark each one they used or dropped, so the next run does not offer it again.
- [ ] `skills/spkmode/SKILL.md` step 5 does not ask a second time for the same lessons.
- [ ] A fresh agent following this repo's `skills/implement-todo/SKILL.md`, on a fixture where a build notes a lesson, lists it and asks once. A second run does not offer it again.

## Evidence
- The fresh run's report and question, and the second run's report.

## Out of scope
- Running develop-skill or retro without a yes.

## Hints
- kramacut, tickets changed since 2026-12-21: 17 files in `work/` mention a lesson, for example "lesson for `/spkstack:develop-skill`: preset files mix sound, captions and motion in one sentence" (W89).
- In the same sessions implement-todo was started 16 times and develop-skill never. The last `skill:` commit is from 2026-12-16.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
