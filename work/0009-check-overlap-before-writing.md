---
id: 9
kind: ticket
title: "plan-implementation: check for overlapping work before writing"
status: ready
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level verification: work filed while a plan was being made is compared with that plan, and any overlap reaches the user before the files are written.

## Acceptance criteria
- [ ] `skills/plan-implementation/SKILL.md` step 6 lists the epics and tickets in `work/` on `origin/<base>` that were added or changed since step 1.4 read it, and compares their Goal, Acceptance criteria, and Hints with the planned tickets.
- [ ] A planned ticket that changes or removes the same tool, file, or API as one of them becomes a question to the user, with a `Recommended:` answer (drop it, depend on it, or do it first), before any file is written.
- [ ] With no overlap the step says so in one line and does not ask for a second approval.
- [ ] A fresh run of the installed plan-implementation, on a fixture repo where a ticket removing the same tool lands on `origin/<base>` while the approval is pending, raises the overlap before writing.

## Evidence
- The fresh run's question, naming both tickets.

## Out of scope
- Duplicate ids (W8).
- Overlap with work that has not been pushed.

## Hints
- kramacut W52 Decisions: "W50 also lists its removal; W53 does it first, so W50 finds it already gone." W50 was filed in `df63949` while the plan was being made; the overlap was noticed only through the id collision, after the approval.
- Step 1.4 reads open epics once, at the start.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-21 retro: filed from kramacut W52
