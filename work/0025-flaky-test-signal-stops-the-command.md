---
id: 25
kind: ticket
title: "flaky test: signal_stops_the_command in tests/checks-lock.py"
status: ready
epic: none
type: bug
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
`signal_stops_the_command` fails only when a signal leaves a process of the command running, not when that process has ended and is waiting to be reaped.

## Acceptance criteria
- The cause of the failure is named in the Log.
- `tests/checks-lock.py` > `signal_stops_the_command` passes in full runs with two copies of the test file running side by side, the load that broke it.
- The test still fails when a process of the command really survives the signal.
- The test is not skipped or deleted, and gets no retry of the whole test.

## Evidence
- Before the fix: the failure, with the command that shows it (many stopped runs at once, or two copies of the test file side by side).
- After the fix: the same command with no failure, and a run on a copy of the script that leaves a process alive, which fails.

## Out of scope
- `docs/checks-lock.pl`: the same failure showed up with the script before and after W23.

## Hints
- `tests/checks-lock.py` > `signal_stops_the_command`: `TERM: exit 143, survivors [72200]`. Met once by W23's fix round 2 on 2026-12-23, with two copies of the test file side by side on 10 cores, load not read. Base 767c5e6.
- W23's Log: `alive()` uses `os.kill(pid, 0)`, which also succeeds for a process that has ended but is not reaped yet. Stopping 1500 runs, 60 at a time, showed it 10 times with each version of the script, each gone 0.5 s later.
- `command_that_ignores_term_is_killed` and `daemon_left_behind_does_not_hold` use the same kind of check.
- The test file runs as a whole: `python3 tests/checks-lock.py`.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 implement-todo: filed from the flaky test line in W23's Log
