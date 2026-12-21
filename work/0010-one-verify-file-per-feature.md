---
id: 10
kind: ticket
title: "ticket-contract: one verify file per feature"
status: ready
epic: none
type: engineering
priority: p2
size: m
depends_on: []
hold: false
---

## Goal
Level codebase: two builds that touch different features cannot conflict in the verify map, and the contract gives one rule for a rebase conflict that is only in `work/`.

## Acceptance criteria
- [ ] `docs/ticket-contract.md` moves the Features table out of `work/verify.md` into one file per feature, `work/verify/<feature>.md`, holding how to reach it and what to capture. `work/verify.md` keeps Run, Drive, and Limits.
- [ ] The contract says how an existing repo moves over: rows still in a Features table stay valid, and a build moves the rows it touches.
- [ ] `docs/build-ticket.md`, `docs/fix-ticket.md`, `docs/constraints.md`, `skills/setup/SKILL.md`, `skills/plan-implementation/SKILL.md`, and `skills/review/SKILL.md` describe the new layout wherever they mention verify rows.
- [ ] The Push gate in `docs/ticket-contract.md` says a new review is needed only when conflicts outside `work/` were resolved, and it agrees with Push step 1.
- [ ] This repo's own `work/verify.md` rows are moved.
- [ ] A fresh run of the installed implement-todo, on a fixture with two tickets that each add a feature, rebases the second onto the first with no conflict in the verify map.

## Evidence
- The fresh run's rebase output and the files under `work/verify/` in the fixture.
- `grep -rn 'verify' skills docs`, showing no instruction left to add a table row.

## Out of scope
- Conflicts in the epic's Tickets list or Log.
- Migrating other repos in one go.

## Hints
- kramacut Logs record `work/verify.md` conflicts, or both sides' rows being kept, in W14, W15, W26, W32, W38, W46, and W54.
- The Push gate says "A rebase that needed conflicts resolved needs a new review". Push step 1 keeps both sides of a conflict only in `work/` and carries on. kramacut W54 was "rebased onto W47 with one conflict, in `work/verify.md` only" and pushed without a new review.
- W6 removes duplicate rows after such a merge. With this layout it is mostly unnecessary: settle with the user whether to drop it.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-21 retro: filed from kramacut W52
