---
id: 4
kind: ticket
title: implement-todo: offer parallel builds for disjoint tickets
status: ready
epic: none
type: feature
priority: p2
size: m
depends_on: []
hold: false
---

## Goal
Level codebase: implement-todo offers to build tickets in parallel when their files do not overlap, and plan-implementation flags shared generated files with a merge rule.

## Acceptance criteria
- [ ] `skills/implement-todo/SKILL.md` step 4 lists ready tickets with disjoint files (from each ticket's Hints and Plan) and offers to build them at once, with a cap; the default stays one at a time.
- [ ] `skills/plan-implementation/SKILL.md` names any file several tickets will append to (a manifest, a registry, work/verify.md) and writes its merge rule into each such ticket's Hints.
- [ ] Pushes stay one at a time, each rebased and rechecked.
- [ ] A fresh run of the installed implement-todo on an epic with three disjoint tickets offers parallel builds.

## Evidence
- The fresh run's offer and the order of its pushes.

## Out of scope
- Parallel pushes.

## Hints
- kramacut W5: the user overrode the one-builder limit twice ("run the look batches in parallel too", "run W10 to W12 in parallel too"); seven pushes then conflicted in format/previews/manifest.json and work/verify.md.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-16 retro: filed from kramacut W5
