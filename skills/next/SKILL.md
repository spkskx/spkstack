---
name: next
description: Work every ticket of a GitHub epic that can start now, one after another, by running ticket-to-pr on each and opening one PR per ticket. Use when the user wants to work the epic, run all the tickets, do the next tickets, keep going through an epic, or stop typing ticket-to-pr once per ticket.
argument-hint: "[epic-number]"
compatibility: Requires git, the GitHub CLI (gh), and the spkstack ticket-to-pr skill. Run from a local clone of a GitHub repository.
---

# next

Run `/spkstack:ticket-to-pr` in unattended mode on each child of one epic that can start now, in the order of the epic's Tickets list, one at a time. One approval up front covers the whole pass. GitHub only, via `gh`.

The epic, eligibility, unattended runs, and worktrees are defined in the spkstack ticket contract: `../../docs/ticket-contract.md`, relative to this skill's base directory. Read it once at the start.

This skill never merges, so a ticket that depends on a PR from this pass waits for the next pass. Merge, then run it again.

Epic argument (may be empty): $ARGUMENTS

## Hard limits

- Do not merge. Do not push to the default branch.
- Do nothing outward-facing (claims, comments, branches, pushes, PRs) before the user approves the queue in step 3.
- Work only the tickets in the approved queue. Do not add tickets during a pass, and never work an issue outside the epic. A resumed pass (step 2) works the same approved queue, nothing more.
- Do not edit the epic: not its body, labels, or Tickets list. The only write to it is one pass report comment (step 5).
- One ticket at a time, each from `origin/<base>` after `git fetch origin`, in its own worktree (the contract's Worktrees section). No parallel runs, no stacked branches.
- After preflight, never change the main checkout's working tree: no checkout, pull, or file edit there. The user may be running the app in it. Only `git fetch origin` and `git worktree` / `git branch -D` commands run from it.
- Write concisely. No em dashes. No emoji.

## 1. Preflight

Run ticket-to-pr's preflight checks 1 to 5 yourself: git checkout, GitHub repo from `origin`, clean tree, `gh auth status` with write access, base branch, `git fetch origin`. Run them from the main checkout, not from a linked worktree. If the base branch is missing on the remote, stop and tell the user to run `/spkstack:ticket-to-pr` once by hand. If any check fails, stop and say which: every ticket would be skipped for the same reason.

The worktree root is `../<repo>-worktrees/`, relative to the main checkout's root, as the contract's Worktrees section says. The worktree of ticket `<N>` is `<root>/<N>`.

At the start of a new pass (not a resumed one, step 2), remove worktrees left by earlier runs whose PR is done. For each entry in `git worktree list --porcelain` under `<root>`:

- On a branch: `gh pr list --head <branch> --state all --json number,state`. If every PR for it is `MERGED` or `CLOSED`, run `git worktree remove <path>`, then `git branch -D <branch>`. If it has an open PR, or none, keep it.
- Detached (a build that never opened a PR): keep it. Step 4 reuses or skips it.
- If `git worktree remove` refuses because the tree is not clean, keep it and say so in step 3. Never force it.

Tell the user one line per worktree removed.

## 2. Find the epic and build the queue

First check whether this is the same pass. It is when all of these hold:

- Earlier in this session, the user approved a queue in step 3.
- That queue is for the same epic (the number given now, or the only open epic when none is given).
- No `## next pass` report was posted for it yet (step 5).

If so, do not build a new queue and do not ask again: the earlier approval still covers it. Tell the user one line, for example `Resuming the approved pass on #10 at #13 (3 of 4)`, and go to step 4 from the first ticket in the approved queue that has no result yet. Otherwise, this is a new pass: build a fresh queue as below and ask in step 3.

1. The epic:
   - A number was given (a leading `#` is fine): it must be open and labeled `epic`. Otherwise stop and say why.
   - No number: `gh issue list --repo OWNER/REPO --label epic --state open --json number,title`. Exactly one: use it. Several: ask which, and wait. None: stop and suggest `/spkstack:idea-to-tickets`.
2. Read the epic with `gh issue view <E>`. Take the issue numbers from its `## Tickets` task list, in order. Use each issue's state, not the checkbox, to know what is done.
3. Gather state the way ticket-to-pr step 2 does (open issues, open PRs with `closingIssuesReferences`, `git ls-remote --heads origin`) and the current `gh` user.
4. Sort each listed ticket into one group:
   - **Done**: closed.
   - **Runs**: eligible under the contract's Eligibility section.
   - **Blocked**: not eligible. Keep the reason (for example `depends on #12`, `needs-info`, `PR #20 open`, `assigned to someone else`).
5. Open issues whose body says `Epic: #<E>` but that are missing from the Tickets list are not run. Mention them in step 3 so the user can add them to the list.

A ticket that depends on another ticket in this epic is blocked until that ticket is closed. So dependents of anything this pass works are never in this pass's queue, whatever result that ticket gets.

## 3. Approve the queue

Show the queue in Tickets-list order:

| # | Title | Status |
|---|---|---|
| 12 | ... | runs |
| 13 | ... | blocked: depends on #12 |
| 11 | ... | done |

Then say what approval covers. For each ticket that runs, next creates a worktree `../<repo>-worktrees/<N>` from `origin/<base>`, and ticket-to-pr runs inside it. It will comment and assign itself, comment its plan, push a branch `<N>-<slug>`, and open a PR, or a draft PR when a check stays red or sources are missing. If it cannot proceed without the user, it comments numbered questions on the ticket and adds `needs-info` instead. Worktrees of opened PRs are kept; the main checkout is not touched after preflight. At the end, next posts the pass report as one comment on the epic.

Ask once and wait. A resumed pass (step 2) skips this step. If the user drops tickets, remove them, show the queue again, and ask again. If nothing runs, skip to step 5.

## 4. Run

For each ticket in the approved queue, in order:

1. `git fetch origin` from the main checkout. If that fails, stop the pass and go to step 5.
2. Check the ticket is still eligible (state can change during a pass). If not, record `skipped: <reason>` and move on.
3. Create its worktree: `git worktree add --detach <root>/<N> origin/<base>`. If that path is already a worktree from an earlier run, reuse it only when its tree is clean and it is detached (`git -C <path> status --porcelain` empty, `git -C <path> branch --show-current` empty), after `git -C <path> checkout --detach origin/<base>`. Otherwise record `skipped: worktree <path> is in use` and move on.
4. Run `/spkstack:ticket-to-pr <N> --unattended` (Skill tool, args `<N> --unattended`) inside the worktree: prefix every shell command with `cd <path> &&`, use absolute paths under `<path>` for file reads and edits, and do not touch the main checkout. The user's approval in step 3 is the approval that unattended runs require.
5. Read the last line of its output:
   - `opened #<PR>` or `draft #<PR>`: record it with its worktree path.
   - Any `skipped:` line, or no PR found: remove the worktree (`git worktree remove --force <path>`; no PR was opened, so nothing in it is worth keeping) and delete any local branch `<N>-*` it created that has no remote branch.
   - `skipped: <reason>`: record it. If the reason is about the environment (not a git checkout, remote, `gh` auth, dirty tree, base branch), stop the pass: the remaining tickets would hit the same problem.
   - No result line: check `gh pr list --search "<N>" --state open` for a PR that closes the ticket, and record what you find as `unclear: <what you found>`.
6. Tell the user one line, for example `#12 Add login: opened #20 at ../repo-worktrees/12 (2 of 4)`.
7. Keep only the result in mind for the rest of the pass. Do not re-read that ticket's files or diff.

Do not retry a ticket in the same pass.

## 5. Report

Tell the user, briefly:

- The epic URL.
- Opened: each ticket with its PR URL and worktree path.
- Draft: each ticket with its PR URL, worktree path, and why (failing check or `TODO`s).
- Worktrees removed at the start of the pass, if any, and any kept because their tree was not clean.
- Skipped: each ticket with its reason. For `needs-info`, the questions are on the ticket.
- Blocked: each ticket and what it waits on.
- Unclear: each ticket with what you found.
- Not in the Tickets list, if any (step 2.5).
- Next: review and merge the PRs, answer any `needs-info` questions (on the ticket, or by running `/spkstack:ticket-to-pr <N>`, which grills through them and goes on to the PR), then run `/spkstack:next <E>` again; it removes the worktrees of merged or closed PRs. If every listed ticket is closed, say the epic can be closed; do not close it.

Then post the same report on the epic, as one comment, headed `## next pass`. Write it to a temp file (`mktemp`) and run `gh issue comment <E> --body-file <file>`. Post only if the user approved a queue in step 3; a pass that stopped earlier, or had nothing to run, posts nothing. If the comment fails, do not retry: tell the user it was not posted and show the error.
