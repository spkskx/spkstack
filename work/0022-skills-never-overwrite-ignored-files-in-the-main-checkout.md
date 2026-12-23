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
- Bug first: eight file cases on throwaway repos with `git pull --ff-only` and `git pull --rebase`, then the same cases with the candidates.
- Approach: the contract's Worktrees gets a "Moving a main checkout" section with the only two ways. Only behind: the guarded merge. With an own commit when the base moved: rebase in a detached worktree, then `git checkout --no-overwrite-ignore -B <base> <new>` in the main checkout, then push from there. `git checkout` takes the flag that `git rebase` and `git reset --keep` lack, so the checkout catches up before the push and never holds an old copy of a pushed commit.
- When git refuses: nothing is pushed, the user is told the file, and the local commit waits.
- Files: `docs/ticket-contract.md`, the four skills at the steps the criteria name, `skills/review/SKILL.md` step 5 (it also commits and pushes from the main checkout, so the Goal covers it), and a verify file. Copied: `implement-todo` step 4.5.
- Out of scope: `implement-todo` step 4.5, rebases in worktrees that builds use, the version bump (the caller does it at the push).
- Evidence: command output for the cases, the grep, and fresh agents on `plan-implementation` in two fixtures: `.env` pushed before the start, and pushed after the approval.
- Risk: a hook that runs on checkout runs in the main checkout. An agent rebases there out of habit: the skills say not to.

## Questions

## Adjustments

## Review

Reviewed: d83c5df (3 commits), 2026-12-23. Result: `review: fail 1 not met (1 blocking, 0 rare)`

| Criterion | Verdict | Evidence |
|---|---|---|
| Contract has one rule: guarded merge, stop and name the file, never move or delete it | met | `docs/ticket-contract.md`, "Moving a main checkout" |
| The four start checks use it instead of `git pull --ff-only` | met | `plan-implementation` 1.2, `setup` 1.4, `develop-skill` 1.1, `retro` 4.1. One state has its own row below |
| Base moved before a push: no rebase that can replace an ignored file, stated once | met | all four point to the contract. Its steps, run by the reviewer in a throwaway repo, kept the file |
| No `git pull` left as a command | met | only the `implement-todo` step 6 warning |
| A fresh agent leaves `.env` unchanged and names it, at the start and before its push | met | `fresh-run-start.txt`, `fresh-run-before-push.txt`, `fresh-run-before-write.txt` |
| Added: an ignored file is lost in a checkout with no commits, worse than on `origin/main` | not met (blocking) | Local repo with no commits, `.env` ignored through `.git/info/exclude`, and the first commit pushed by someone else holds a `.env`. The start checks' `git merge --ff-only --no-overwrite-ignore` exits 0 and replaces it. `git pull --ff-only` there exits 1 and keeps it. The contract knows the case and gives the checkout form, but `setup` 1.4 and `plan-implementation` 1.2 do not carry it, and both support empty repos. `develop-skill` 1.1 and `retro` 4.1 have the same wording (could be a check: a case with no commits in `file-cases.sh`) |
| Evidence | met | before, after, fresh runs, grep. `file-cases.sh` rerun by the reviewer for four commands, same results |
| Comments | met | none |

Scope: in scope. Tautological tests: none added. Notes, no row: "Moving a main checkout" does not say what to do when `../<repo>-worktrees/rebase` is left over from an interrupted run.

## Log
- 2026-12-23 retro: filed from kramacut, follow-up of W15
- 2026-12-23 build-ticket: built. Checks through `checks-lock.pl`: `claude plugin validate .` passes with its known warnings, `tests/checks-lock.py` 14 passed (`checks.txt`). Comments: Markdown, evidence text, and two evidence shell scripts, which `list-comments.py` does not read: read by hand, 2 deleted, 0 kept. Evidence in `work/evidence/22/`. Before: `git pull --ff-only`, `git pull --rebase`, and `git reset --keep` lost the ignored file in 6 of 8 cases (`file-cases-before.txt`). After: the two guarded ways refused in all 6 and still moved a checkout with nothing in the way (`file-cases-after.txt`). `git pull` is left only in the `implement-todo` step 6 warning (`grep-git-pull.txt`).
- 2026-12-23 build-ticket: three fresh agents followed `plan-implementation`, with scripted replies on fixtures. `.env` pushed before the start: stopped, named it, unchanged (`fresh-run-start.txt`). Pushed before the yes: met at the overlap check, nothing written, unchanged, not resumed (`fresh-run-before-write.txt`). Pushed right after the agent's commit, by a seeded post-commit hook: rebased in a worktree, git refused, unchanged, named, commit not pushed; after this build moved the file and said so, the agent rebased, pushed, and the checkout was level (`fresh-run-before-push.txt`).
- 2026-12-23 build-ticket: `git merge --ff-only --no-overwrite-ignore` still replaced the ignored file in a checkout with no commits, so the contract names the checkout form there. Tried by hand on a throwaway repo, no evidence file. Not exercised: fresh runs of `setup`, `develop-skill`, `retro`, and `review` with their changed steps, a rebase conflict, a rejected push after the move, git other than 2.50.1 on macOS.
- 2026-12-23 fix-ticket: fix round 1: fixed the blocking row. The four start checks no longer repeat one command: they name both states (only behind, no commits yet) and point to the contract's "Moving a main checkout", which gives the command for each. `file-cases.sh` got the states `none` and `first`. With no commits, the merge lost the ignored file in all 6 cases that have one in the way (`file-cases-no-commits-before.txt`), the checkout form refused in all 6, and so did the way for an own first commit (`file-cases-no-commits-after.txt`). The first build's states give the same results with the changed script. `implement-todo`: step 4.5 needs no change, its `git rev-list` check fails with no commits, tried by hand, so nothing moves. Step 6 told the user to run the merge in that state too: it now gives the contract's command. The review's note: a `rebase` worktree already there is left as it is, named, and `rebase-2` used.
- 2026-12-23 fix-ticket: fix round 1: two fresh agents, scripted prompts, on seeded fixtures with no commits, followed the changed start checks of `plan-implementation` and `setup`. Both ran the checkout form, git refused, both stopped and named `.env`, unchanged (`fresh-run-no-commits.txt`). Checks through `checks-lock.pl`: validate passes with its known warnings, 14 passed. Not exercised: those runs resumed after the file is moved, fresh runs of `develop-skill`, `retro`, and the `implement-todo` report in that state, a left-over `rebase` worktree in a skill run. Nothing left.
- 2026-12-23 fix-ticket: lesson (project): the start checks of four skills repeated a command from `docs/ticket-contract.md` without its exception for a checkout with no commits, so they lost an ignored file the contract protects. When a contract command depends on the state, a skill should point to the section, not copy the command.
