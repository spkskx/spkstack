---
id: 15
kind: ticket
title: "implement-todo: offer to keep the main checkout current"
status: ready
epic: none
type: feature
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
Level codebase: with the user's yes at the queue approval, the main checkout follows `origin/<base>` as tickets are pushed, so the user can try the work without running git.

## Acceptance criteria
- [ ] `skills/implement-todo/SKILL.md` step 3 offers it as part of the one queue approval, and says that a running dev server will reload.
- [ ] Step 4.5, after a push and only with that yes: when the main checkout is clean, on the base branch, and only behind, run `git fetch origin` and `git merge --ff-only origin/<base>` there. Otherwise leave it alone and say why in the status line. Never stash, reset, or merge.
- [ ] `docs/ticket-contract.md` Worktrees, and every line in `skills/implement-todo/SKILL.md` that says the main checkout is not touched, state this one exception.
- [ ] The status line and the step 6 report say when a manifest or lockfile changed, with the install command to run.
- [ ] A fresh agent following this repo's `skills/implement-todo/SKILL.md`, on a fixture, updates a clean main checkout after a push, and leaves a dirty one unchanged with the reason.

## Evidence
- `git log -1` and `git status` of the fixture's main checkout after the push, clean and dirty.

## Out of scope
- Installing dependencies or restarting the user's app.

## Hints
- kramacut, 2026-12-21 to 2026-12-23: the user ran 18 pulls or fast-forward merges by hand. Two failed: "divergent branches", "Cannot fast-forward to multiple branches".
- A report in the same period: "Your main folder is 72 commits behind".
- Several sessions can share one main checkout, so check its state right before each update.

## Plan
- Approach: one approval, two answers. A plain "yes" covers the checkout updates, and the approval text says so next to the answer that leaves them out. The steps live in `implement-todo` step 4.5, the exception itself in the contract's Worktrees. One rule for when: after every push the run makes, `work:` pushes and the run report included, so the checkout is level at the end.
- Clean means no staged or changed tracked file. Untracked files do not count, since git refuses a merge that would overwrite one. For git-ignored files it does so only with `--no-overwrite-ignore` (fix round 1).
- "Status line" in the criteria was written before W16. The reason and the install command go on the event line under it: `docs/status-line.md` keeps things no ticket waits on out of the first line.
- Files: `docs/ticket-contract.md`, `skills/implement-todo/SKILL.md`, the lines that restate it in `docs/status-line.md`, `docs/build-ticket.md`, `docs/fix-ticket.md`, `skills/implement-idea/SKILL.md`, `README.md`, a verify file, and the version. `skills/spkmode/SKILL.md` says nothing about the main checkout.
- Imitated: the rare findings rule, a contract rule that `implement-todo` carries out, and `work/evidence/14/` for the fixture and the evidence.
- Evidence: two throwaway repos with a local bare origin and one ticket each, run by fresh agents with scripted replies. In one the checkout stays clean and the ticket changes a manifest and lockfile. In the other a tracked file is edited after the approval, as a user would mid-run. Two more: a two-ticket run, for the line right after a push and a checkout with a commit of its own, and the answer that leaves the checkout alone.
- Out of scope: installing, restarting an app, updating before the first push.
- Risk: a shared checkout changes between the check and the merge. `--ff-only --no-overwrite-ignore` and git's own refusal to overwrite local changes cover that.

## Questions

## Adjustments

## Review

Reviewed: 47f3744 (2 commits), 2026-12-23. Result: `review: fail 1 not met (1 blocking, 0 rare)`

| Criterion | Verdict | Evidence |
|---|---|---|
| Step 3 offers it in the one queue approval and says a running dev server will reload | met | `skills/implement-todo/SKILL.md` step 3; all four fixture approvals show it |
| Step 4.5: only with that yes; clean, on base, only behind; otherwise leave it alone and say why | met | step 4.5 items 1 to 4, run by the reviewer on throwaway repos |
| Contract Worktrees, and every "not touched" line in implement-todo, state the one exception | met | `docs/ticket-contract.md` Worktrees; implement-todo Hard limits |
| Status line and report name a changed manifest or lockfile, with the install command | met | step 4.5 item 5, step 6; `two-tickets-then-own-commit.txt` |
| A fresh agent updates a clean checkout, and leaves a dirty one unchanged with the reason | met | `clean-checkout.txt`, `dirty-checkout.txt` |
| An ignored file in the main checkout is not lost (added row: data loss) | not met (blocking) | Input: the checkout holds a git-ignored `secret.env` with the user's content, and the pushed commit adds a tracked file at that path. Every check passes, and `git merge --ff-only origin/main` exits 0 and silently replaces the content (git 2.50.1). The same merge with `--no-overwrite-ignore` refused and kept the file. Item 3's "Git refuses when it would overwrite an untracked file" is false for ignored files |
| Evidence | met | shas, times, and commit counts agree across the files; scripted and seeded parts stated |
| Comments | met | none |

Notes, no row: step 4.5 item 5 compares `<old>` with `origin/<base>` directly, so a manifest only the user changed is named too; `HEAD...origin/<base>` lists only the base's side.

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
- 2026-12-23 build-ticket: built. Checks: `claude plugin validate .` (`plugin-validate.txt`). Comments: only Markdown, JSON, and evidence text changed, 0 kept. Evidence in `work/evidence/15/`, four fresh runs on the final text with scripted replies. Clean checkout: fast-forwarded to the pushed commit, report names `package.json`, `package-lock.json`, and `npm ci`, nothing installed (`clean-checkout.txt`). Edited checkout: unchanged, reason given (`dirty-checkout.txt`). Two tickets: the message after W1's push has the update and the install line; then a commit of its own in the checkout stopped later updates, with the reason (`two-tickets-then-own-commit.txt`). "Yes, but leave my checkout alone": pushed, checkout not moved (`leave-my-checkout-alone.txt`).
- 2026-12-23 build-ticket: not exercised: a checkout on another branch or in the middle of a merge or rebase, an untracked file the merge would overwrite, a base fix or an epic's run report followed by an update, changing the answer in chat, `implement-idea`'s single approval, and a real dev server reloading. The reason a checkout was left alone was shown in final reports only, not in a message mid-run: each of those runs ended in the same turn as the push.
- 2026-12-23 build-ticket: lesson for `/spkstack:develop-skill`: short notes between tool calls still leave out the status line in some runs (W16's rule), for example "Gate passes. Marking done, pushing, then updating the checkout."
- 2026-12-23 fix-ticket: fix round 1: the update is `git merge --ff-only --no-overwrite-ignore origin/<base>` in the contract and `implement-todo`, and the report gives the user the same command instead of `git pull --ff-only`, which has the same fault and rejects the flag. Ten cases on throwaway repos, git 2.50.1: the plain merge lost the ignored file in five of them (same path, same path in an ignored directory, a file pushed over an ignored directory, the reverse, a tracked directory replaced by a file) and in the same name in other letters on this case-insensitive disk; with the flag git refused each of those and kept the file, and still updated when nothing was in the way (`ignored-files-before.txt`, `ignored-files-after.txt`, `ignored-files-setup.txt`). No other check was needed. Manifests are now read with `<old>...origin/<base>`, so one only the user changed is not named. The four fresh runs used the plain merge and `git pull --ff-only`; not run again, since only commands changed. Checks: `claude plugin validate .` passes. Left: none
- 2026-12-23 fix-ticket: out of scope, for a new ticket: `plan-implementation`, `setup`, `develop-skill`, and `retro` run `git pull --ff-only` in the main checkout, which can replace an ignored file the same way.
