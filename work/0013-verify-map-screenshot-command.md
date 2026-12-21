---
id: 13
kind: ticket
title: "setup: verify map names a working screenshot command"
status: ready
epic: none
type: feature
priority: p3
size: s
depends_on: []
hold: false
---

## Goal
Level verification: the verify map names a command that saves a screenshot to a file, tried once when the map is written, so builds do not have to find one.

## Acceptance criteria
- [ ] `docs/ticket-contract.md`, Evidence: for an app with a screen, Drive names the command or tool that writes a `.png` to a given path. The example no longer suggests that the browser pane alone is enough.
- [ ] `skills/setup/SKILL.md` runs that command once against the app before writing Drive. When none works, it says so under Limits.
- [ ] The contract's scaffold paragraph (Sizing rule) asks the same of the first `work/verify.md`.
- [ ] A fresh run of the installed setup, on a fixture web app, writes a Drive section whose screenshot command produces a `.png` when run as written.

## Evidence
- The Drive section from the fresh run and the `.png` its command wrote.

## Out of scope
- Recording GIFs.
- Fixing kramacut's own `work/verify.md`.

## Hints
- kramacut W54 Log: "Screenshots taken with headless Chrome on the web UI, since the browser pane cannot save files".
- kramacut's Drive section lists the browser pane, while several of its feature rows each explain the headless Chrome flags again.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-21 retro: filed from kramacut W52
