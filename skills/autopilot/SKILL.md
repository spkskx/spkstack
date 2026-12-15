---
name: autopilot
description: Clear a list of tickets to pushed-on-main after one approval. Builds each ticket with ticket-to-main in a subagent, has a fresh agent review it, fixes failed gates through ship, pushes each to main once the push gate passes, then builds the tickets that waited on it. Use when the user wants to autopilot an epic, clear the tickets, run the epic end to end, push the work when it is green, or stop running next and ship by hand.
argument-hint: "[W<epic> | W<id> ...]"
compatibility: Requires git, subagents, and the spkstack ticket-to-main, review, and ship skills. The GitHub CLI (gh) is used only to read CI results. Run from the main checkout of a git repository with an origin remote.
---

# autopilot

Build, review, fix, and push a queue of tickets in one run. Each ticket is built by `/spkstack:ticket-to-main` in unattended mode in a subagent, in its own worktree. Each build is reviewed by `/spkstack:review` in unattended mode in another subagent, fixed by `/spkstack:ship` in unattended mode when its gate fails, and pushed to the base branch once the push gate passes. Tickets that depend on a pushed ticket join the queue. A ticket that comes back `needs-info` is grilled in the main session and built again. One approval up front covers the whole run. No GitHub issues or pull requests.

The epic, eligibility, unattended runs, worktrees, `hold`, adjustments, the push gate, and the Push steps are defined in the spkstack ticket contract: `../../docs/ticket-contract.md`, relative to this skill's base directory. Read it once at the start. Questions are asked as `../../docs/grilling.md` (same base) describes; read it the first time a build returns `needs-info`.

Arguments (may be empty): $ARGUMENTS

## Hard limits

- Do nothing outward-facing (pushes) before the user approves the queue in step 3.
- Build only the tickets in the approved queue, plus tickets the user says yes to filing mid-run (step 4.7).
- Push only through the contract's Push steps, when the push gate passes. Never force-push. No branches, issues, or pull requests.
- Never set `hold: false`, and never set an epic `done`.
- Do not edit tickets or the epic, except: the user's answers to `needs-info` questions (step 5), adjustments and `hold` from chat (step 4.7), the Review section and status lines the Push steps write, and the run report (step 6).
- One writing subagent at a time, build or fix. Each works in its ticket's own worktree.
- After preflight, never change the main checkout's working tree: no checkout, pull, or file edit there. The user may be running the app in it. Only `git fetch origin` and `git worktree` commands run from it.
- Fix code only through `/spkstack:ship W<id> --unattended` (or `--base`) in a subagent. The main session never edits code itself.
- At most 3 tickets built and not yet pushed at once.
- Write concisely. No em dashes. No emoji.

## 1. Preflight

From the main checkout: git checkout, `origin` exists, clean tree, the base branch (`git symbolic-ref --short refs/remotes/origin/HEAD`), `git fetch origin`. If `origin/<base>` or `work/` on it is missing, stop and suggest `/spkstack:idea-to-tickets` or `/spkstack:ticket-to-main` once by hand. If any check fails, stop and say which.

Also read:

- The worktree root: `../<repo>-worktrees/`, relative to the main checkout's root. `git worktree list` shows worktrees left by earlier runs: those holding commits not on `origin/<base>` are parked tickets.
- Whether the repo has CI on GitHub (`gh run list --branch <base> --limit 1` succeeds and returns a run).
- The version rule: whether the repo bumps a version on every change, from its `CLAUDE.md`, `CONTRIBUTING.md`, or `README.md`.

## 2. Build the queue

1. The input, read from `origin/<base>`:
   - An epic id (`W10`, `10`, or `#10`): it must be an `open` epic. Take the ticket ids from its Tickets list, in order.
   - Several ticket ids: use them in the order given. None may be an epic. The epic for the report is the one they all name in `epic`, if they agree.
   - Nothing: the open epics under `work/`. Exactly one: use it. Several: ask which. None: stop and suggest `/spkstack:idea-to-tickets`.
2. Sort each ticket into one group:
   - **Done**: `done` or `dropped`.
   - **Adopt**: parked in a worktree. It joins the fix set as is.
   - **Runs**: eligible under the contract's Eligibility section.
   - **Waits**: `ready`, and every unmet dependency is a ticket in this queue. It joins Runs once those are pushed.
   - **Blocked**: anything else. Keep the reason (`depends on W12` outside the queue, `needs-info`, `hold` on a parked ticket).
3. With an epic, tickets whose `epic` is this one but that are missing from its Tickets list are not run. Mention them in step 3.

## 3. Approve the queue

Show the queue in order:

| Ticket | Title | Status |
|---|---|---|
| W11 | ... | done |
| W12 | ... | runs |
| W13 | ... | waits: W12 |
| W14 | ... | adopt: parked, review 1 not met |
| W15 | ... | blocked: needs-info |

Then say what approval covers:

- For each ticket that runs or waits: autopilot creates `../<repo>-worktrees/<id>` from `origin/<base>`, ticket-to-main builds it there, commits, and captures its evidence. If it needs the user, its questions are written into its file and pushed as a `work:` commit, and autopilot asks you here.
- For each `needs-info` result: after you confirm the answers, autopilot writes them into the ticket (and the epic if the spec changes), pushes that `work:` commit, and builds the ticket again.
- For each build: a fresh agent reviews it. When the push gate passes (checks green after rebase, review pass, evidence captured, no unticked adjustment, no `hold`), autopilot pushes it to `<base>` and removes its worktree.
- For each gate that fails: ship runs in the ticket's worktree, rebases, fixes, and commits; then review runs again. No cap on rounds. A `hold` stops the push, not the fixes.
- If CI goes red on `<base>` after a push: ship fixes the base branch in `../<repo>-worktrees/base`, and builds pause until it is green.
- At most 3 tickets are built and not yet pushed at once.
- While the run goes on, you can type in chat: a change for a ticket not yet pushed becomes an adjustment in its file, `hold W<id>` / `unhold W<id>` sets its `hold`, and anything new makes autopilot ask whether to file it as a ticket.
- At the end, the run report is appended to the epic's Log and pushed.
- The main checkout is not touched after preflight. `git pull` there shows the pushed work.

Ask once and wait. If the user drops tickets, remove them (and any that wait only on them become blocked), show the queue again, and ask again. If nothing runs, waits, or is adopted, skip to step 6.

## 4. The loop

Keep this state in the main session: the queue (Runs, then Waits), tickets with questions out and how many times each came back `needs-info`, and the open set: tickets built and not yet pushed, each with its worktree, head commit, review result for that head, fix round count, and whether it is stuck. Also the base branch's CI state.

Start subagents in the background where the harness allows, so the loop goes on while they work. Otherwise run each to completion between loop turns. Repeat until step 4.6 says the run is over:

1. **Fix or build.** Only when no writing subagent is running.
   - If CI on `<base>` is red: start a fix on the base (step 4.4) and do nothing else until it is green.
   - Else, if a ticket in the open set needs a fix (step 4.4) and is not stuck: start that fix.
   - Else, if the open set holds fewer than 3 tickets and Runs is not empty: build the next ticket.
     1. `git fetch origin` from the main checkout. If that fails, stop building, say why, and keep going with the open set.
     2. Check it is still eligible on `origin/<base>`. If not, record `skipped: <reason>` and take the next.
     3. `git worktree add --detach <root>/<id> origin/<base>`. If the path exists, record `skipped: worktree <path> exists` and take the next.
     4. Start a subagent with: in the worktree `<path>`, run `/spkstack:ticket-to-main W<id> --unattended` with the Skill tool, then reply with only the last line of its output. Prefix every shell command with `cd <path> &&`, use absolute paths under `<path>`, and do not touch the main checkout at `<main checkout path>`. The approval from step 3 is the approval unattended runs require.
2. **Build results.** When a build subagent returns, read its line:
   - `built W<id>` or `parked W<id>: <reason>`: add the ticket to the open set with its worktree.
   - `needs-info W<id>`: push its `work:` commit from the worktree (fetch, rebase, `git push origin HEAD:<base>`; no gate), remove the worktree, and go to step 5 the first time for this ticket. The second time, record it and leave the ticket.
   - `skipped: <reason>`: remove the worktree (`git worktree remove --force <path>`). If the reason is about the environment, stop building and keep going with the open set.
   - No result line: commits in the worktree beyond `origin/<base>` mean the open set, with `parked: no result line`. None: remove it and record `unclear`.
3. **Review.** For each ticket in the open set with no review result for its head, no fix running on it, and no review subagent running: start one that, in the worktree `<path>`, runs `/spkstack:review W<id> --unattended` with the Skill tool, prefixes every command with `cd <path> &&`, and replies with the table and the last line. Review does not write, so it may run while a build or fix runs in another worktree. Record the result against the head it ran on, and write the table into the ticket's Review section with a `work: W<id> review` commit when no subagent is writing in that worktree. If the head moved while it ran, discard the result.
4. **Fix.** A ticket needs a fix when its review failed, it was parked by its build or by a Push step (red checks, missing evidence, rebase conflict, rejected push), or it has an unticked adjustment. `hold` alone is not a fix: it waits for the user. When step 4.1 starts a fix:
   - Add one to the ticket's round count, report the round and the triggers, and start a subagent with: in the worktree `<path>`, run `/spkstack:ship W<id> --unattended` with the Skill tool, then reply with only the last line. Same `cd <path> &&` and main checkout rules. The approval from step 3 covers it.
   - `fixed W<id>`: clear its review result. Review runs again on the new head.
   - `nothing to do W<id>` while a trigger still holds: treat it as `not fixed W<id>: <the trigger>`.
   - `not fixed W<id>: <reason>`: report it. Mark the ticket stuck: no new fix starts on it until its head changes or the user adds an adjustment. Keep it in the open set.
   - For the base: create or reuse `<root>/base`, run `/spkstack:ship --base --unattended` the same way. On `fixed base`, push it from that worktree (fetch, rebase, run the checks, `git push origin HEAD:<base>`) and remove the worktree. On `not fixed base`, stop building and report it.
   There is no cap on rounds.
5. **Push.** For each ticket in the open set with `review: pass` on its head, no fix running, and no subagent writing in its worktree: run the contract's Push steps in its worktree from the main session (git and the repo's checks only; a step that would need a code change parks the ticket for step 4.4 instead).
   - Pushed: remove it from the open set, report it, and move every ticket in Waits whose dependencies are now all `done` into Runs, in queue order. If the repo has CI, check the base branch's run for the pushed commit on later turns; red means step 4.1's base fix.
   - Parked by a Push step: it needs a fix (step 4.4), unless the only failed line is `hold`, which waits for the user.
6. **End.** The run is over when no subagent is running, no questions are out (step 5), no chat question is waiting (step 4.7), no build can start (Runs is empty, building has stopped, or the open set holds 3), and every ticket left in the open set is stuck or on hold. Tickets still in Waits are blocked on those.
7. **Chat.** The user can type while the loop runs. Read each message as it arrives, without stopping the loop. Sort it, and ask in one line when it is unclear:
   - An answer to `needs-info` questions that are out: step 5.
   - `hold W<id>` or `unhold W<id>`, for a ticket in the open set: set `hold` in its worktree copy and commit `work: W<id> hold` (or `unhold`). For a ticket not yet built, set it on the base branch in a `work:` commit pushed from a fresh worktree `<root>/tracking`. A ticket already pushed cannot be held: say so.
   - A change for a ticket in the open set (it names `W<id>`, or clearly the thing that ticket builds): append it to the ticket's Adjustments in its worktree, as `- [ ] <date>: ` and the user's words unchanged, and commit `work: W<id> adjustment`. The ticket now needs a fix. A ticket already pushed cannot take an adjustment: treat the message as new scope.
   - New scope: ask whether to file it as a ticket, and wait for the answer without blocking the loop. On a yes, write it in the contract's ticket format with the next id and the epic, push it as a `work:` commit from `<root>/tracking`, and add it to the end of Runs if it is eligible.

   Each action is one status line, for example `W12 adjustment added` or `W12 hold set`.
8. **Wait** about 2 minutes, with whatever wait the harness offers, then go back to 4.1.

Each event is one status line to the user, only when something changes. Once a ticket has had a fix, every line about it shows its round count. For example:

```
W12 built at ../app-worktrees/12 (1 of 4)
W12 review: fail 1 not met
W12 fix round 1: review 1 not met, 1 adjustment
W12 round 1: fixed
W12 round 1: review: pass
W12 round 1: pushed abc1234 (1 of 4). W13 joins the queue
base CI red after abc1234: fixing
W14 round 3: not fixed: conflict in src/app.ts. Kept at ../app-worktrees/14
W15 needs-info
W12 hold set
```

Do not re-read a pushed ticket's diff or files later in the run.

## 5. needs-info

Grill the user on the ticket right away, in the main session, while the loop goes on.

1. Read the ticket file on `origin/<base>`. The questions are its Questions section, each with its `Recommended:` answer. Look up anything the repo or the epic already answers instead of asking.
2. Ask them as `grilling.md` describes, recommended answers first, as one numbered list so one "yes" accepts them all. Do not block on the answer where the harness allows it. Recompute the frontier after each answer, and restate the result and wait for the user to confirm before writing it.
3. Record the answers as `grilling.md` says, in a fresh worktree `<root>/tracking` detached at `origin/<base>`: the ticket's acceptance criteria and Evidence edited, Questions emptied, `status: ready` when nothing is left, a Log line, and the epic edited if the spec changes. Commit `work: W<id> answers`, push with `git push origin HEAD:<base>`, and remove the worktree.
4. With no question left, put the ticket at the front of Runs.
5. If the user says skip, or the run would otherwise end with questions still out, ask once more and wait. If there is still no answer, leave the ticket `needs-info` with what was settled written down, and list it in the report.

## 6. Report

Tell the user, briefly:

- The epic, if there is one.
- Pushed: each ticket with its commit range and round count, and the CI result on `<base>`.
- Still open: each ticket with its worktree path, round count, and what is left (the `not fixed` reason, `hold`), so the user can look at it or the next run can adopt it.
- Base branch: green, or what is left if a fix did not land.
- Skipped, needs-info, blocked (including tickets still in Waits), not built (and why), unclear.
- Answered: each ticket grilled in this run, with its new result.
- Not in the Tickets list, if any (step 2.3).
- Next: `git pull` in the main checkout. `/spkstack:ship` for what is left, answer any `needs-info` questions (by running `/spkstack:ticket-to-main W<id>`), clear a `hold` in the ticket's worktree copy, then run `/spkstack:autopilot` again: it adopts parked tickets. If every listed ticket is `done`, say the epic can be marked `done`; do not mark it.

With an epic, append the same report to its Log as a block headed `- <date> autopilot:`, in a fresh worktree `<root>/tracking` detached at `origin/<base>`: commit `work: W<epic> autopilot report`, push with `git push origin HEAD:<base>` (rebase and retry up to 3 times), and remove the worktree. Only if the user approved a queue in step 3. If the push fails, tell the user and show the error.
