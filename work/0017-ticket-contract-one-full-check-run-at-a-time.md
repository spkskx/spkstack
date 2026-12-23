---
id: 17
kind: ticket
title: "ticket-contract: one full check run at a time"
status: done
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
- Approach: `docs/checks-lock.pl <command>`. It takes a kernel lock (`flock`) on `<common git dir>/spkstack-checks.lock`, runs the command in its own process group, and passes its exit code through.
- Why a kernel lock, not `mkdir` and a pid file: the kernel drops it when its holder dies. So there is no stale lock to delete, no gap between taking the lock and writing the pid, and no pid reuse. The file is never deleted. Its text (worktree, since when) only feeds the waiting message and never decides who holds the lock.
- Why Perl: `flock` is missing on macOS and `lockf` on Linux. Perl's `flock` works on both. macOS has Perl, and most Linux systems install it with git.
- The command does not inherit the lock, so a daemon it leaves behind does not hold it. The cost: with `kill -9` of the script alone, the lock would be free while the command runs on. A watchdog process, in its own process group, shares the lock. When the script dies it stops the command's group, and only then lets the lock go. If both are killed, the command may run on without the lock; the contract says so.
- INT, TERM, HUP: passed to the command's group, killed after about 10 seconds. A waiter keeps the default signal action, so it just ends.
- Waiting polls every 0.2 seconds and prints only when the holder changes. A blocking `flock` would keep the order of arrival but could not name a new holder.
- A run puts its line from the lock file (worktree, since when, pid) in an environment variable. A call that finds the lock taken runs its command at once only if the file still shows that line. The run, or its watchdog after `kill -9`, clears the line before it frees the lock. A call that finds the lock free takes it, so text left behind when both are killed does no harm.
- Files: `docs/checks-lock.pl`, `tests/checks-lock.py`, `docs/ticket-contract.md` (new section, Push step 3), `docs/build-ticket.md`, `docs/fix-ticket.md`, `skills/implement-todo/SKILL.md`, `work/verify/checks-lock.md`.
- Copy: `docs/list-comments.py`, a script in `docs/` called by its absolute path.
- Out of scope: building in parallel (W4), limiting sessions, the version bump (the caller does it at the push).
- Evidence: `tests/checks-lock.py` on fixture repos with linked worktrees and spaces in their paths, and the same tests on copies of the script with one behavior broken.
- Risks: Linux. Not in strict order of arrival. A process the checks move to another session is not stopped on an interrupt.

## Questions

## Adjustments

## Review

Ticket: W17 ticket-contract: one full check run at a time. Reviewed: b66b83c (5 commits)

| Criterion | Verdict | Evidence |
|---|---|---|
| Script locks in the common git dir, runs the command, releases on end, failure, or interrupt; a dead holder's lock is taken over | met | `docs/checks-lock.pl:52` skips the lock only while the file shows the outer run's line. Test `leftover_of_an_ended_run_takes_its_turn`. 14 passed; independent probes agree |
| While waiting, prints which worktree holds the lock and since when | met | `docs/checks-lock.pl:45-61`; test `two_worktrees_take_turns` |
| Contract says every full `### Checks` run goes through it; a single test file or lint of changed files does not | met | `docs/ticket-contract.md`, "One full check run at a time" |
| `build-ticket.md`, `fix-ticket.md`, and the Push steps point at it | met | build step 3; fix step 3 and Base branch; contract Push step 3 |
| Works on macOS and Linux; says what to do where it cannot run | met, Linux by reading only | macOS: run. Fallback: the "Exit code 125" bullet |
| Evidence | met | `work/evidence/17/checks-lock-tests.txt`, both items reproduced |
| Comments | met | none |

Scope: in scope. Tautological tests: 14 tests added. None found.

Result: all met, no tautological tests.

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
- 2026-12-23 build-ticket: built. Checks: `claude plugin validate .` passes with 2 warnings that are not from this ticket (`plugin-validate.txt`). `tests/checks-lock.py`: 13 passed on macOS (`checks-lock-tests.txt`). Evidence in `work/evidence/17/`. Two runs at once: `two_worktrees_take_turns`. Killed first run: `killed_holder_is_taken_over`. Racing waiters: `waiters_never_overlap`, 200 rounds, 0 overlaps, where the same race without the lock overlaps. Six broken copies of the script each fail at least one test (`broken-variants.txt`). Ctrl-C on a terminal: `terminal-ctrl-c.txt`.
- 2026-12-23 build-ticket: not run on Linux. There was no Linux machine and no container runtime running. The script uses only Perl core modules and calls that exist on both systems, but that is not a test. Run `python3 tests/checks-lock.py` on Linux to settle it.
- 2026-12-23 build-ticket: comments: `list-comments.py` lists 0 on this ticket, and `docs/checks-lock.pl`, which it does not read, has none. 0 deleted, 0 kept.
- 2026-12-23 fix-ticket: fix round 1: rebased onto origin/main. Fixed the failed row: a process left behind by an ended run no longer skips the lock. The new test `leftover_of_an_ended_run_takes_its_turn` ends the run normally, with `kill -9` of the script, and with `kill -9` of the script and its children. It fails on the script before this round (`broken-variants.txt`); `nested_call_runs_at_once` still passes. The contract now says how to write a single quote in the checks line, and that a suspended script keeps the lock. Checks: `claude plugin validate .` passes, `tests/checks-lock.py` 14 passed on macOS. Evidence captured again. Comments: 0. Left: still not run on Linux. The caller bumps the version at the push.
- 2026-12-23 implement-todo: review pass on b66b83c after fix round 1, rebased with no conflicts, checks green, version 0.27.12, pushed
