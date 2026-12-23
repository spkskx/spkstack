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
- Reproduce first: new tests in `tests/checks-lock.py`, each with a time limit that stops the stuck run, against the script as it is.
- Approach: a call that finds the lock taken runs under it when the outer run's line is in `SPKSTACK_CHECKS_LOCK` (as now), or when the pid in that line is one of its parent processes, read from one `ps` call per holder. A process left over from an ended run has lost that parent, so it waits.
- A call that is not a child of its outer run, or cannot run `ps`, cannot be told from any other call. So the waiting message gets a second line that names the cause and the variable.
- Files: `docs/checks-lock.pl`, `tests/checks-lock.py`, `docs/ticket-contract.md` (One full check run at a time), `skills/setup/SKILL.md` step 7.1, `skills/develop-skill/SKILL.md` step 4.7, `work/verify/checks-lock.md`.
- Copy: the test `nested_call_runs_at_once`.
- Out of scope: Linux, the version bump (the caller does it at the push).
- Evidence: the full test output on the old and the new script, the Hints' command by hand, a copy of the script that skips the lock for every call, and the grep.
- Risks: a wrong skip would let two runs overlap. The existing turn-taking, leftover, and race tests cover that. W22 edits the same line of `develop-skill` or its neighbors.

## Questions

## Adjustments

## Review

Reviewed: 2b91e2f (6 commits, after fix round 1), 2026-12-23. Result: `review: fail 2 not met (1 blocking, 1 rare)`

| Criterion | Verdict | Evidence |
|---|---|---|
| A call inside a run without the variable runs under the outer lock, or exits with a message naming cause and variable; a leftover waits its turn | not met (rare) | Runs at once with the variable unset, wrong, or cleared, 4 levels deep, under `xargs -P6`, from another worktree. A leftover waited. Input that breaks it: the outer run waits for a detached (reparented) call without the variable, or for a call without it where `ps` is denied or missing. It prints cause and variable, then waits. `origin/main` waits too and names no cause |
| `tests/checks-lock.py` has a test that fails on the old script | met | 17 passed on the new script, 15 passed and 2 failed on `origin/main`'s |
| Contract: "text only feeds the waiting message" corrected | met | `docs/ticket-contract.md`, One full check run at a time |
| Contract: `env -i` must pass the variable, or why not needed | met | same section, matches the reviewer's probes |
| `setup` 7.1 and `develop-skill` 4.7 name `../../docs/checks-lock.pl` | met | both lines |
| All other tests still pass | met | 17 of 17, 0 overlaps |
| Added: exits 0 without running the command when the script is read from a pipe or stdin, worse than `origin/main` | not met (blocking) | `docs/checks-lock.pl` `restart_with_run_id` runs `$0` a second time. Input: `perl - sh -c 'echo CHECKS; exit 3' < docs/checks-lock.pl`, or `perl <(cat docs/checks-lock.pl) sh -c '...'`. The second perl reads a consumed script: nothing runs, nothing is printed, exit 0. `origin/main` prints `CHECKS` and exits 3 (could be a check) |
| Evidence | met | matches the reviewer's runs |
| Comments | met | none |

Scope: in scope. Tautological tests: 3 added, none found. Notes, no row: the foreign pid row of the last review is fixed. Restart probes were fine: exit codes, piped stdin, no `PATH`, 20,000 arguments, 150 signals during start, 40 concurrent runs. Old and new script versions take turns with each other.

## Log
- 2026-12-23 retro: filed from kramacut, follow-up of W17
- 2026-12-23 build-ticket: built. Checks: `claude plugin validate .` passes with its 2 known warnings, `tests/checks-lock.py` 16 passed on macOS (`after-checks-lock-tests.txt`), both through `checks-lock.pl`. On the old script the 2 new tests fail and the other 14 pass (`before-checks-lock-tests.txt`). A copy that skips the lock for every waiting call fails 7 (`broken-variant.txt`). Evidence in `work/evidence/23/`.
- 2026-12-23 build-ticket: scripted, on fixture repos: variable unset, environment cleared, a call from another worktree, a call through a run of another repo, and a detached call. By hand: the Hints' command before and after, and once with `ps` denied by `sandbox-exec`, which waits and names the variable (`by-hand.txt`). Not exercised: Linux, a container, a real task runner or build daemon, and a run of `setup` or `develop-skill` with the new wording.
- 2026-12-23 build-ticket: comments: `list-comments.py` lists 0, and `docs/checks-lock.pl`, which it does not read, has none. 0 deleted, 0 kept.
- 2026-12-23 fix-ticket: fix round 1: fixed the blocking row. A pid alone no longer skips the lock: each run restarts itself once with a random run id as an argument (`--run=<id>`, same pid), writes the id in its lock line, and a call skips the lock only when the pid is one of its parents and `ps` shows that id among that process's arguments. No proof: it waits like any other call. This replaces a start time and host check, which two containers started in the same second could pass. The new test `unrelated_call_waits_when_the_holder_pid_is_one_of_its_parents` rewrites the pid in the holder's line to 1 and to another parent of the call. It fails on the reviewed script (`before-fix-round-1.txt`). Checks through `checks-lock.pl`: `claude plugin validate .` passes with its 2 known warnings, `tests/checks-lock.py` 17 passed, 0 overlaps in 200 race rounds. On `origin/main`'s script the 2 tests from the build fail and the other 15 pass. Evidence captured again. Comments: 0.
- 2026-12-23 fix-ticket: fix round 1: left: the rare row (a detached call, or `ps` denied, waits with a message that names cause and variable). The user was asked whether that is acceptable; the criterion is unchanged. The foreign pid was simulated by editing the lock file. Not exercised: Linux, and a real container.
- 2026-12-23 fix-ticket: fix round 1: rebased onto origin/main (W22). Conflicts in `skills/develop-skill/SKILL.md` step 4.7 and `skills/setup/SKILL.md` steps 7.1 and 7.2: kept the rebase wording of W22 and the `checks-lock.pl` wording of this ticket. Both checks ran again on the rebased code and pass; `after-checks-lock-tests.txt` and the grep are from there.
- 2026-12-23 fix-ticket: fix round 2: fixed the blocking row. The script no longer restarts itself or reads its own file again. After it takes the lock it starts one small child process (`perl -e`) that shows the run id in its arguments and ends with the run. A call skips the lock only when `ps` shows that id on a child of the pid in the holder's line and that pid is one of the call's parents. If that child cannot start, nested calls without the variable wait with the message. `docs/ticket-contract.md` says so. New tests: `script_that_can_be_read_only_once_runs_the_command` (stdin, a pipe on stdin, `/dev/fd`; output, exit code, and a nested call) fails on the reviewed script with exit 0 and no output (`before-fix-round-2.txt`), and `no_helper_outlives_the_run`.
- 2026-12-23 fix-ticket: fix round 2: checks through `checks-lock.pl`: `claude plugin validate .` passes with its 2 known warnings, `tests/checks-lock.py` 19 passed, 0 overlaps in 200 race rounds. By hand, `origin/main`'s script and this one side by side (`by-hand.txt`): 31 ways to start it (`perl` options, `PERL5OPT`, closed stdin, stdout, stderr, a 900,000 byte argument, 20,000 arguments, the script deleted or emptied during the run) give the same exit code and output, and 150 signals during start each stop it. Evidence captured again. Comments: 0.
- 2026-12-23 fix-ticket: fix round 2: left: the rare row (a detached call, or `ps` denied, waits with a message that names cause and variable). The user was asked and has not answered; the criterion is unchanged. The foreign pid was simulated by editing the lock file. Not exercised: Linux, and a real container.
- 2026-12-23 fix-ticket: flaky test `tests/checks-lock.py` > `signal_stops_the_command`: `TERM: exit 143, survivors [72200]`. Passes alone. Load not read at the time (two copies of this test file ran side by side), 10 cores. Base 767c5e6. Seen once, in an evidence run on the script of round 1. Cause: `alive()` uses `kill 0`, which also sees a process that has ended but is not reaped yet. Stopping 1500 runs, 60 at a time, showed it 10 times with `origin/main`'s script and 10 times with this one, each gone 0.5 s later
