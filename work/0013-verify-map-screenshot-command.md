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
- Approach: the contract's Evidence section owns the rule (Drive names a command that writes a `.png`, tried once, else Limits says none works), and the Sizing rule points the scaffold at it. Setup's step 6 runs the trial before writing Drive, or in step 7 when the app needs an install first. The command goes in runnable as written, with a real URL and path.
- Files: `docs/ticket-contract.md`, `skills/setup/SKILL.md`, `skills/plan-implementation/SKILL.md` (it can also create `work/verify.md`), `work/verify/setup-screenshot-command.md`, `.claude-plugin/plugin.json`, `work/evidence/13/`, this ticket.
- Copy: `work/verify/implement-todo-verify-map.md` for the feature file.
- Out of scope: GIFs, kramacut's own map, existing `work/verify.md` files (setup leaves them as they are).
- Evidence: a fresh agent follows this worktree's `skills/setup/SKILL.md` on a fixture web app with a local bare `origin`. Then run the Drive command exactly as committed, from a new clone, and look at the `.png`.
- Risks: the build stands in for the user's answers and approval in the fresh run. A command found on this machine may not exist on another.

## Questions

## Adjustments

## Review

## Log
- 2026-12-21 retro: filed from kramacut W52
