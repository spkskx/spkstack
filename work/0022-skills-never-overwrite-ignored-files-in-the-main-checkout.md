---
id: 22
kind: ticket
title: "skills: never overwrite ignored files in the main checkout"
status: ready
epic: none
type: bug
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
Level codebase: no spkstack skill can replace a git-ignored file, such as a local `.env`, when it brings the main checkout up to date or rebases its own commit there.

## Acceptance criteria
- `docs/ticket-contract.md` Worktrees has one rule for bringing a main checkout up to date, for every skill: `git fetch origin`, then `git merge --ff-only --no-overwrite-ignore origin/<base>`. When git refuses, stop and name the file in the way. Never move or delete it.
- The start checks use that rule instead of `git pull --ff-only`: `skills/plan-implementation/SKILL.md` step 1.2, `skills/setup/SKILL.md` step 1.4, `skills/develop-skill/SKILL.md` step 1.1, and `skills/retro/SKILL.md` step 4.1.
- When `origin/<base>` moved before a push, the skills that commit in the main checkout no longer rebase in a way that can replace an ignored file: `plan-implementation` step 6.5 and `setup` step 7.2 (both `git pull --rebase`), `develop-skill` step 4.7, and `retro` step 4.3 (both "rebase if it moved"). The contract states the safe way once.
- No `git pull` is left in `skills/` or `docs/` as a command to run. The line in `skills/implement-todo/SKILL.md` step 6 that warns against it stays.
- In a fixture where the pushed work adds a `.env` that the main checkout has as an ignored file, a fresh agent following this repo's `skills/plan-implementation/SKILL.md` leaves the local `.env` unchanged and names it, both at the start and when the base moves before its push.

## Evidence
- Before the fix: the content of the fixture's `.env` before and after `git pull --ff-only` and `git pull --rebase`.
- After the fix: the same file after the fresh runs, with what the agent told the user.
- `grep -rn "git pull" skills docs`.

## Out of scope
- `implement-todo` step 4.5, which W15 already fixed.
- Rebases in detached worktrees, which do not hold the user's ignored files.

## Hints
- Reproduced on 2026-12-23 in a throwaway repo: `.env` held `MINE`, the push added one with `THEIRS`. `git pull --ff-only` and `git pull --rebase` both exited 0 and left `THEIRS`. The guarded merge aborted and kept `MINE`.
- `git rebase` does not accept `--no-overwrite-ignore`: it prints its usage. One way to settle it: do the rebase and the push in a detached worktree, then bring the main checkout along with the guarded merge. That checkout then has its own old commit, so the ticket has to say how it catches up without a reset that loses work.
- Copy: `skills/implement-todo/SKILL.md` step 4.5, "Update the main checkout".

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, follow-up of W15
