---
id: 12
kind: ticket
title: "implement-todo: read CI past a cancelled run"
status: ready
epic: none
type: bug
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level verification: when a newer push cancels a commit's CI run, the result is read from the newest base commit that contains it, so a pushed ticket is never reported without a CI result or treated as red.

## Acceptance criteria
- [ ] `docs/ticket-contract.md` Push step 7 says a `cancelled` run is neither red nor green: read the runs of the newest commit on `<base>` that contains the pushed one, and record that result with its sha.
- [ ] `skills/implement-todo/SKILL.md` steps 1, 4.5, and 6 follow it. A cancelled run does not start a base fix.
- [ ] The rule covers a repo with more than one workflow: each workflow's latest result counts.
- [ ] A fresh run of the installed implement-todo, on a repo whose workflow sets `cancel-in-progress: true`, reports the CI result of the newest commit for a ticket whose own run was cancelled.

## Evidence
- Before: `gh run list` for a pushed ticket's commit showing `cancelled`, and what the current skill reports for it. After: the fresh run's report on the same case, naming the newer sha and its result.

## Out of scope
- CI jobs that never started (W1).
- Changing the project's CI concurrency settings.

## Hints
- kramacut runs for `9b1598c`, `a87d60f`, `e0bbccb`, and `ebd7bd9` were cancelled by newer pushes; both its workflows set `cancel-in-progress: true`.
- implement-todo's own run report can cause it: `cfabcb8` ("work: W52 run report") was pushed within a minute of `ebd7bd9` ("work: W54 done"), and the result that counts was the one on `cfabcb8`.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-21 retro: filed from kramacut W52
