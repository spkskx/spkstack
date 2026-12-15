---
name: next
description: Build every ticket of an epic that can start now, one after another, each in its own worktree, and push each to main when its push gate passes, in one pass with one approval. Use when the user wants to work the epic, run all the tickets, do the next tickets, keep going through an epic, or stop typing ticket-to-main once per ticket.
argument-hint: "[W<epic>]"
compatibility: Requires git, subagents, and the spkstack ticket-to-main and review skills. Run from the main checkout of a git repository with an origin remote.
---

# next

One pass over an epic. For each ticket that can start, in the order of the epic's Tickets list: build it with `/spkstack:ticket-to-main` in unattended mode in its own worktree, have a fresh agent run `/spkstack:review`, and push it to the base branch when the push gate passes. A ticket that fails its gate is parked for `/spkstack:ship`; next does not fix it. Tickets that depend on one pushed in this pass join the pass. One approval up front covers it. No GitHub issues or pull requests.

For a run that also fixes parked tickets and keeps going until everything is pushed, use `/spkstack:autopilot`.

The epic, eligibility, unattended runs, the push gate, the Push steps, and worktrees are defined in the spkstack ticket contract: `../../docs/ticket-contract.md`, relative to this skill's base directory. Read it once at the start.

Epic argument (may be empty): $ARGUMENTS

## Hard limits

- Do nothing outward-facing (commits pushed, tracking commits) before the user approves the queue in step 3.
- Build only the tickets in the approved queue. Never build a ticket outside the epic. A resumed pass (step 2) works the same approved queue, nothing more.
- Push only through the contract's Push steps, after the push gate passes. Never force-push. No branches, issues, or pull requests.
- Do not fix a parked ticket. Park it and move on.
- Do not edit the epic except to tick pushed tickets (in their push) and to append the run report to its Log (step 5).
- One ticket at a time, each in its own worktree.
- After preflight, never change the main checkout's working tree: no checkout, pull, or file edit there. The user may be running the app in it. Only `git fetch origin` and `git worktree` commands run from it.
- Write concisely. No em dashes. No emoji.

## 1. Preflight

From the main checkout: git checkout, `origin` exists, clean tree, the base branch (`git symbolic-ref --short refs/remotes/origin/HEAD`), `git fetch origin`. If `origin/<base>` or `work/` on it is missing, stop and suggest `/spkstack:idea-to-tickets` or `/spkstack:ticket-to-main` once by hand. If any check fails, stop and say which.

The worktree root is `../<repo>-worktrees/`, relative to the main checkout's root. List `git worktree list --porcelain` under it: worktrees holding commits not on `origin/<base>` are parked tickets, which this pass skips and the report lists. A worktree with no such commits is stale: remove it (`git worktree remove <path>`; if it refuses because the tree is not clean, keep it and say so).

## 2. Find the epic and build the queue

First check whether this is the same pass. It is when all of these hold:

- Earlier in this session, the user approved a queue in step 3 for the same epic.
- No run report was appended for it yet (step 5).

If so, do not ask again: tell the user one line, for example `Resuming the approved pass on W10 at W13 (3 of 4)`, and go to step 4 from the first ticket in the approved queue with no result yet.

Otherwise:

1. The epic, read from `origin/<base>`: the id given (`W10`, `10`, or `#10`), which must be an `open` epic. None given: the open epics under `work/`. Exactly one: use it. Several: ask which. None: stop and suggest `/spkstack:idea-to-tickets`.
2. Take the ticket ids from its Tickets list, in order, and read each ticket file from `origin/<base>`.
3. Sort each into one group:
   - **Done**: `done` or `dropped`.
   - **Runs**: eligible under the contract's Eligibility section.
   - **After**: `ready`, and every unmet dependency is a ticket in Runs or After. It runs in this pass once those are pushed.
   - **Blocked**: anything else. Keep the reason (`depends on W12`, `needs-info`, `parked in ../app-worktrees/13`).
4. Tickets whose `epic` is this one but that are missing from the Tickets list are not run. Mention them in step 3.

## 3. Approve the queue

Show the queue in Tickets-list order:

| Ticket | Title | Status |
|---|---|---|
| W12 | ... | runs |
| W13 | ... | after W12 |
| W14 | ... | blocked: needs-info |
| W11 | ... | done |

Then say what approval covers. For each ticket that runs: next creates `../<repo>-worktrees/<id>` from `origin/<base>`, ticket-to-main builds it there, commits, and captures its evidence; a fresh agent reviews it; and when the push gate passes, next pushes it to `<base>` and removes the worktree. A ticket that fails the gate stays parked in its worktree for `/spkstack:ship`. A ticket that needs the user gets its questions written into its file, pushed as a `work:` commit. At the end, next appends the run report to the epic's Log and pushes it. The main checkout is not touched after preflight.

Ask once and wait. If the user drops tickets, remove them (and the After tickets that wait only on them become blocked), show the queue again, and ask again. If nothing runs, skip to step 5.

## 4. Run

For each ticket in the approved queue, in order (an After ticket when its dependencies were pushed in this pass; otherwise it stays blocked):

1. `git fetch origin` from the main checkout. If that fails, stop the pass and go to step 5.
2. Check the ticket is still eligible on `origin/<base>`. If not, record `skipped: <reason>` and move on.
3. Create its worktree: `git worktree add --detach <root>/<id> origin/<base>`. If the path exists, record `skipped: worktree <path> exists` and move on.
4. Run `/spkstack:ticket-to-main W<id> --unattended` (Skill tool) inside the worktree: prefix every shell command with `cd <path> &&`, use absolute paths under `<path>` for file reads and edits, and do not touch the main checkout. The approval in step 3 is the approval unattended runs require.
5. Read the last line of its output:
   - `built W<id>`: spawn a fresh subagent (Agent tool, `general-purpose`) that did not build it: in `<path>`, run `/spkstack:review W<id> --unattended` with the Skill tool, prefix every command with `cd <path> &&`, and reply with the table and the last line. Write the table into the ticket's Review section and commit (`work: W<id> review`). On `review: pass`, run the contract's Push steps. A step that parks: commit the parked status with its reasons and keep the worktree. On `review: fail`, park the same way.
   - `parked W<id>: <reason>`: keep the worktree. Record it.
   - `needs-info W<id>`: push its `work:` commit (`git -C <path> fetch origin && git -C <path> rebase origin/<base> && git -C <path> push origin HEAD:<base>`; no gate), then remove the worktree.
   - `skipped: <reason>`: remove the worktree (`git worktree remove --force <path>`; nothing in it is worth keeping). If the reason is about the environment (not a git checkout, remote, dirty tree, base branch), stop the pass: the rest would hit the same problem.
   - No result line: look at `git -C <path> log origin/<base>..HEAD`. Commits: treat it as parked with `unclear: no result line`. None: remove the worktree and record `unclear`.
6. Tell the user one line, for example `W12 Add login: pushed abc1234 (2 of 4)` or `W13: parked, review 1 not met (3 of 4)`.
7. Keep only the result in mind for the rest of the pass. Do not re-read that ticket's files or diff.

Do not retry a ticket in the same pass.

## 5. Report

Tell the user, briefly:

- The epic (`W<id>` and its file).
- Pushed: each ticket with its commit range and CI result, if there is CI.
- Parked: each ticket with its worktree path and why.
- Needs info: each ticket. The questions are in its file.
- Skipped, blocked, and unclear: each ticket with its reason.
- Not in the Tickets list, if any (step 2.4).
- Next: `git pull` in the main checkout to see the pushed work. `/spkstack:ship W<epic>` for parked tickets, `/spkstack:ticket-to-main W<id>` to answer a needs-info ticket's questions and build it, then `/spkstack:next W<epic>` again. If every listed ticket is `done`, say the epic can be marked `done`; do not mark it.

Then append the same report to the epic's Log, as a block headed `- <date> next:`, only if the user approved a queue in step 3. Do it in a fresh worktree `<root>/report` detached at `origin/<base>`: edit, commit `work: W<epic> next report`, push with `git push origin HEAD:<base>` (rebase and retry up to 3 times), and remove the worktree. If the push fails, tell the user and show the error.
