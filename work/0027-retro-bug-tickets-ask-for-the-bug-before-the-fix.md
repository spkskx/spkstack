---
id: 27
kind: ticket
title: "retro: bug tickets ask for the bug before the fix"
status: ready
epic: none
type: bug
priority: p3
size: s
depends_on: []
hold: false
---

## Goal
Level codebase: every skill that files a `bug` ticket writes an Evidence item for the bug before the fix, so the build captures it and the review does not fail on it.

## Acceptance criteria
- `skills/retro/SKILL.md` step 4.2: the Evidence line asks a `bug` ticket for the bug before the fix and the same item after, not only for the fresh run's output.
- `skills/develop-skill/SKILL.md`, where it files a ticket, asks for the same, or points to the contract's Evidence line in `docs/ticket-contract.md`.
- `docs/build-ticket.md` step 2: a `bug` ticket whose Evidence section has no such item gets one in the Plan, without a question to the user.
- The other places that file `bug` tickets (`skills/implement-todo/SKILL.md` step 4.2, the contract's Blocking and rare findings, `skills/plan-implementation/SKILL.md`) are checked and named in the Log. They already ask for it on 2026-12-24.
- A fresh agent following this repo's `skills/retro/SKILL.md` on a fixture session with one `bug` lesson files a ticket whose Evidence has a before and an after item.

## Evidence
- Before the fix: the ticket a fresh run files with the text of `origin/main`.
- After the fix: the ticket the fresh run files.

## Out of scope
- Rewriting tickets already filed.

## Hints
- W24 was filed by retro as a `bug` ticket with no before item. Its first review: "Missing: the bug before the fix", 1 blocking row, one extra fix round.
- `skills/retro/SKILL.md` step 4.2 says only "Evidence: that fresh run's output".
- Copy: `skills/plan-implementation/SKILL.md`, "A `bug` ticket shows the bug before and after".

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-24 retro: filed from the run of W22 to W24, lesson in W24's Log
