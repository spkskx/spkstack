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
- `docs/checks-lock.pl`: a call started inside a run of the same repo, but without `SPKSTACK_CHECKS_LOCK` in its environment, does not wait in silence. It may wait, as long as it prints the cause, the variable, and what to do. The script has no code that detects such a call by processes, pids, or run ids. A process left over from a run that ended still waits its turn.
- `tests/checks-lock.py` has a test for that case, and it fails on the script as it is now.
- `docs/ticket-contract.md`, One full check run at a time: the sentence that the lock file's "text only feeds the waiting message" is corrected. The text also decides whether a nested call skips the lock.
- The same section says that a checks line which clears the environment (`env -i`, some task runners and sandboxes) must pass the variable on, and what happens when it does not.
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
Simple version (2026-12-23, replaces the detection of nested calls):
- `docs/checks-lock.pl`: `origin/main`'s script plus one line in the waiting message, which names the cause and `SPKSTACK_CHECKS_LOCK`, and says to stop the call and pass the variable on. Printed for every waiting call, with no condition.
- `tests/checks-lock.py`: one new test, where the outer run ends and where it is stopped. It fails on `origin/main`'s script.
- `docs/ticket-contract.md` (One full check run at a time), `skills/setup/SKILL.md` step 7.1, `skills/develop-skill/SKILL.md` step 4.7, `work/verify/checks-lock.md`.
- Out of scope: Linux, the version bump (the caller does it at the push).

## Questions

## Adjustments
- [x] 2026-12-23: "Use the simple version": remove the detection of a nested call that lost its variable. It waits, and prints the cause and the fix. The contract tells checks that clear the environment to pass the variable on. (5a03129)

## Review

Reviewed: 3f394d3 (10 commits, after fix round 3), 2026-12-23. Result: `review: fail 2 not met (1 blocking, 1 rare)`

| Criterion | Verdict | Evidence |
|---|---|---|
| A call inside a run without the variable runs under the outer lock, or exits with a message naming cause and variable; a leftover waits its turn | not met (rare) | Normal use holds. Input that breaks it: the outer run waits for a call without the variable that is detached and reparented, or that cannot run `ps`. It prints cause and variable, then waits. `origin/main` waits too and names no cause |
| `tests/checks-lock.py` has a test that fails on the old script | met | 21 passed on this script, 16 passed and 5 failed on `origin/main`'s |
| Contract: "text only feeds the waiting message" corrected | met | `docs/ticket-contract.md`, One full check run at a time |
| Contract: `env -i` must pass the variable, or why not needed | met | same section |
| `setup` 7.1 and `develop-skill` 4.7 name `../../docs/checks-lock.pl` | met | both lines |
| All other tests still pass | met | 21 of 21, 0 overlaps in 200 race rounds |
| Added: a helper that does not answer delays the run, a stop signal, and the next run by up to 10 s, worse than `origin/main` | not met (blocking) | `docs/checks-lock.pl` waits up to 10 s for the display child with INT, TERM, and HUP blocked, and up to 10 s for `ps`. Input: `PERL5OPT` loading a module that reads stdin: 10.0 s where `origin/main` takes 0.0 s, TERM answered after 9.0 s instead of 0.0 s. A fake `ps` that hangs: a waiter starts after 10.5 s instead of 1.6 s, and the hung `ps` is left behind after a signal (could be a check) |
| Evidence | met | matches the reviewer's runs |
| Comments | met | none |

Scope: in scope. Tautological tests: 7 added, none found. Notes, no row: the inputs of the blocking row are contrived, and every delay ends with the right exit code. The blocking rows of the earlier reviews are fixed. 200 rounds of mixed old and new scripts with random signals: 0 overlaps. Not exercised: Linux, a real container.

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
- 2026-12-23 fix-ticket: flaky test (W25) `tests/checks-lock.py` > `signal_stops_the_command`: `TERM: exit 143, survivors [72200]`. Passes alone. Load not read at the time (two copies of this test file ran side by side), 10 cores. Base 767c5e6. Seen once, in an evidence run on the script of round 1. Cause: `alive()` uses `kill 0`, which also sees a process that has ended but is not reaped yet. Stopping 1500 runs, 60 at a time, showed it 10 times with `origin/main`'s script and 10 times with this one, each gone 0.5 s later
- 2026-12-23 fix-ticket: fix round 3: fixed the blocking row, for the class: no step that makes, shows, or reads the run id stops a run any more. Failure paths this ticket had added, each now a run as on `origin/main` whose nested calls without the variable wait with the message: `/dev/urandom` cannot be opened or gives too little (the holder's line then has no run id), either pipe or the fork of the display child fails, that child cannot open `/dev/null` or start `perl`, it never answers (10 s limit), its process takes the last free slot so the fork of the watchdog or the command fails (it is ended and the fork tried again), and `ps` hangs in a waiting call (10 s limit; it kept waiting after the lock was free). `docs/ticket-contract.md` says so.
- 2026-12-23 fix-ticket: fix round 3: new tests `run_without_a_proof_still_runs_the_command` (10 faults) and `waiter_whose_ps_fails_or_hangs_takes_its_turn`. Both fail on the reviewed script (`before-fix-round-3.txt`). The faults are simulated from outside the script, without `sandbox-exec`: a Perl module loaded before it replaces `open`, `pipe`, `fork`, or the path of `perl`, and a fake `ps` comes first in `PATH`. For real, by hand (`by-hand.txt`): the review's `sandbox-exec` input prints `ran`, exit 0, and open file limits from 3 to 15 give the same result as `origin/main`'s script. Not exercised: a real process limit, Linux, a real container. The display child still takes one process while the checks run, so checks that need the very last free process of a limit get one fewer than on `origin/main`.
- 2026-12-23 fix-ticket: fix round 3: rebased onto origin/main (W25 filed), no conflicts. Checks through `checks-lock.pl` on the rebased code: `claude plugin validate .` passes with its 2 known warnings, `tests/checks-lock.py` 21 passed, 0 overlaps in 200 race rounds. On `origin/main`'s script 5 fail and 16 pass. Evidence captured again. Comments: 0 in `docs/checks-lock.pl`.
- 2026-12-23 fix-ticket: fix round 3: left: the rare row (a detached call, or `ps` denied, waits with a message that names cause and variable). The user was asked and has not answered; the criterion is unchanged. The flaky test is W25, not touched here.
- 2026-12-23 implement-todo: the user chose the simple version after fix round 3: three fixes of the detection each brought a new rare fault. Criteria 1 and 4 changed to match
- 2026-12-23 fix-ticket: fix round 4: made the Adjustment (5a03129): `docs/checks-lock.pl` is `origin/main`'s script plus one printed line, and the run id, display child, `ps` call, time limits, and their 7 tests are gone. This removes the code behind the last review's blocking row, and criterion 1 now allows the wait of its rare row. The line is printed for every waiting call, also one that no run started, because the script does not tell them apart. One new test, `nested_call_without_the_variable_says_why_it_waits`: the nested call runs once its outer run ends, and ends with an outer run that is stopped. Checks through `checks-lock.pl`: `claude plugin validate .` passes with warnings, `tests/checks-lock.py` 15 passed, 0 overlaps in 200 race rounds. On `origin/main`'s script the new test fails and the other 14 pass. By hand: the Hints' command and `env -i`, with and without the variable, on both scripts, stopped after 6 s. `work/evidence/23/` replaced. No new commits on `origin/main` to rebase onto. Left: nothing. Not exercised: Linux, a container, a real task runner or sandbox that clears the environment (`env -u` and `env -i` stand in for it).
- 2026-12-23 fix-ticket: lesson (spkstack): in W23 the rule that anything worse than the base "for any input" blocks a push kept fix rounds going on contrived inputs once the design had added machinery (3 rounds, each fix brought a new rare fault), and nothing in `implement-todo` or `fix-ticket.md` told the run to offer the user a simpler design
