---
id: 17
kind: ticket
title: "ticket-contract: one full check run at a time"
status: ready
epic: none
type: feature
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
Level codebase: full check runs in one repo take turns across worktrees and sessions, so they do not slow each other down or fail on time limits.

## Acceptance criteria
- [ ] `docs/` has a small script that takes a lock in the repo's common git directory (`git rev-parse --git-common-dir`), runs the given command, and releases the lock when the command ends, also on failure or interrupt. A lock whose process is gone is taken over.
- [ ] While it waits, the script prints which worktree holds the lock and since when.
- [ ] `docs/ticket-contract.md` says every full run of the `### Checks` line goes through it. A single test file or a lint of changed files does not need it.
- [ ] `docs/build-ticket.md`, `docs/fix-ticket.md`, and the Push steps point at it.
- [ ] It works on macOS and Linux with what a git checkout already has, and says what to do on a system where it cannot run.

## Evidence
- Output of two runs started at once from two worktrees of a fixture: the second starts after the first ends.
- Output after the first run is killed: the second takes over the lock.

## Out of scope
- Building tickets in parallel in one run (W4).
- Limiting how many sessions the user opens.

## Hints
- kramacut, chat 2026-12-23: "Your Mac is very busy, with a load of about 80 on 10 cores". The user had asked "what's taking so long?". That session then set up "the shared lock, so all sessions can take turns on full test runs".
- kramacut W103 Log: a test "timed out once in a full run beside the build at load 26" and passed alone.
- `flock` is not on macOS by default. `mkdir` is atomic on both.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
