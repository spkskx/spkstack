---
id: 23
kind: ticket
title: "checks-lock: close the gaps left by W17"
status: ready
epic: none
type: bug
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level check: a check run cannot wait forever on its own outer run without saying so, and every skill that runs the full checks uses the lock.

## Acceptance criteria
- `docs/checks-lock.pl`: a call started inside a run of the same repo, but without `SPKSTACK_CHECKS_LOCK` in its environment, does not wait forever in silence. It either runs under the outer run's lock or exits with a message that names the cause and the variable. A process left over from a run that ended still waits its turn.
- `tests/checks-lock.py` has a test for that case, and it fails on the script as it is now.
- `docs/ticket-contract.md`, One full check run at a time: the sentence that the lock file's "text only feeds the waiting message" is corrected. The text also decides whether a nested call skips the lock.
- The same section says that a checks line which clears the environment (`env -i`, some task runners and sandboxes) must pass the variable on, or says why that is no longer needed.
- `skills/setup/SKILL.md` step 7.1 (Run every command that `### Checks` lists) and `skills/develop-skill/SKILL.md` step 4.7 (run the repo's checks) name `../../docs/checks-lock.pl` for a full run.
- All other tests in `tests/checks-lock.py` still pass.

## Evidence
- The new test against the old script (fails) and the new one (passes), with the full output of `python3 tests/checks-lock.py`.
- `grep -rn "checks-lock.pl" skills docs`.

## Out of scope
- A run on Linux. W17's Log says how to settle it when a Linux machine is there.

## Hints
- Reproduced on 2026-12-23: `perl checks-lock.pl sh -c "env -u SPKSTACK_CHECKS_LOCK perl checks-lock.pl echo nested-ok"` printed `waiting, held by <its own worktree>` and was still waiting when it was stopped after 6 seconds. With the variable it printed `nested-ok` at once.
- The skip is in `wait_for_lock`: `run_command() if length $holder && $holder eq ($ENV{$OUTER_RUN_VARIABLE} // '')`.
- The holder's line ends with its pid, so a call could look for that pid among its own parent processes.
- Copy: the test `nested_call_runs_at_once` in `tests/checks-lock.py`.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, follow-up of W17
