---
id: 5
kind: ticket
title: implement-todo: recheck in-flight worktrees after each push
status: ready
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level verification: after each push, implement-todo rebases every built but unpushed worktree and runs its checks, so a break caused by a sibling ticket becomes a fix round before that ticket's push gate.

## Acceptance criteria
- [ ] `skills/implement-todo/SKILL.md` step 5, after a push: for each worktree that is built and not pushed, rebase onto the new base and run the checks; red checks start a fix round with the cause named.
- [ ] A fresh run on two tickets where the first adds a test that the second must update shows the fix round start right after the first push.

## Evidence
- The fresh run's log lines for the recheck and the fix round.

## Out of scope
- Rechecking tickets not yet built.

## Hints
- kramacut W5 W12 Log: "parked at push: after the rebase onto W17, src/previewCoverage.test.ts fails its stale check because the 10 animation presets now have previews but are still in ALLOWED_WITHOUT_PREVIEW".

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-16 retro: filed from kramacut W5
