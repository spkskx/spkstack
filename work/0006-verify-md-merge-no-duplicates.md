---
id: 6
kind: ticket
title: ticket-contract: no duplicate rows when merging verify.md
status: ready
epic: none
type: bug
priority: p2
size: xs
depends_on: []
hold: false
---

## Goal
Level check: a rebase conflict in work/verify.md never leaves two rows for one feature.

## Acceptance criteria
- [ ] `docs/ticket-contract.md` push step 1: in work/verify.md, a row whose feature name is on both sides keeps the incoming row; other rows from both sides are kept.
- [ ] The push gate checks that work/verify.md has no two rows with the same feature name and fails naming it.
- [ ] A fresh run of the installed implement-todo pushing a ticket that rewrites an existing verify.md row while main added another row ends with one row per feature.

## Evidence
- work/verify.md after the fresh run.

## Out of scope
- Other files under work/.

## Hints
- kramacut commit 60ded75 removed a duplicate stale "Preview coverage" row left by following "keep both sides of anything else" when W12 rewrote that row.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-16 retro: filed from kramacut W5
