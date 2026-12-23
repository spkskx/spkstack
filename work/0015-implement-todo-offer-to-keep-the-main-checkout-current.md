---
id: 15
kind: ticket
title: "implement-todo: offer to keep the main checkout current"
status: ready
epic: none
type: feature
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
Level codebase: with the user's yes at the queue approval, the main checkout follows `origin/<base>` as tickets are pushed, so the user can try the work without running git.

## Acceptance criteria
- [ ] `skills/implement-todo/SKILL.md` step 3 offers it as part of the one queue approval, and says that a running dev server will reload.
- [ ] Step 4.5, after a push and only with that yes: when the main checkout is clean, on the base branch, and only behind, run `git fetch origin` and `git merge --ff-only origin/<base>` there. Otherwise leave it alone and say why in the status line. Never stash, reset, or merge.
- [ ] `docs/ticket-contract.md` Worktrees, and every line in `skills/implement-todo/SKILL.md` that says the main checkout is not touched, state this one exception.
- [ ] The status line and the step 6 report say when a manifest or lockfile changed, with the install command to run.
- [ ] A fresh agent following this repo's `skills/implement-todo/SKILL.md`, on a fixture, updates a clean main checkout after a push, and leaves a dirty one unchanged with the reason.

## Evidence
- `git log -1` and `git status` of the fixture's main checkout after the push, clean and dirty.

## Out of scope
- Installing dependencies or restarting the user's app.

## Hints
- kramacut, 2026-12-21 to 2026-12-23: the user ran 18 pulls or fast-forward merges by hand. Two failed: "divergent branches", "Cannot fast-forward to multiple branches".
- A report in the same period: "Your main folder is 72 commits behind".
- Several sessions can share one main checkout, so check its state right before each update.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
