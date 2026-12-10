---
name: autopilot
description: Clear a list of GitHub tickets to merged PRs after one approval. Builds each ticket with ticket-to-pr in a subagent, watches its PR, runs review, fixes failing checks, review threads, and conflicts through ship, and merges once the merge gate passes, then builds the tickets that waited on it. Use when the user wants to autopilot an epic, clear the tickets to merged, run the epic end to end, merge the PRs when they are green, or stop merging by hand between next passes.
argument-hint: "[epic-number | #N ...]"
compatibility: Requires git, the GitHub CLI (gh), subagents, and the spkstack ticket-to-pr, review, and ship skills. Run from a local clone of a GitHub repository.
---

# autopilot

Build, watch, and merge a queue of tickets in one run. Each ticket is built by `/spkstack:ticket-to-pr` in unattended mode in a subagent, one build at a time. Each PR is reviewed by `/spkstack:review` in unattended mode, fixed by `/spkstack:ship` in single-PR unattended mode when something fails, and merged once the merge gate passes. Tickets that depend on a merged ticket join the queue. A ticket the build returns as `needs-info` is grilled in the main session and built again. One approval up front covers the whole run. GitHub only, via `gh`.

The epic, eligibility, unattended runs, worktrees, the `hold` label, and the merge gate are defined in the spkstack ticket contract: `../../docs/ticket-contract.md`, relative to this skill's base directory. Read it once at the start. Questions are asked as `../../docs/grilling.md` (same base) describes; read it the first time a build returns `needs-info`.

Arguments (may be empty): $ARGUMENTS

## Hard limits

- Do nothing outward-facing (claims, comments, branches, pushes, PRs, fixes, thread replies, merges) before the user approves the queue in step 3.
- Work only the tickets in the approved queue. Merge only PRs in the watch set, only when the merge gate passes, always with `--match-head-commit`. Never `--admin`, never bypass branch protection, never turn on GitHub auto-merge.
- Do not push to the default branch. Do not force-push. Do not approve PRs, resolve review threads, or close issues, PRs, or the epic.
- Change labels only to remove `needs-info` (step 5) and to add or remove `hold` on a PR in the watch set when the user says `hold #P` or `unhold #P` in chat (step 4.9). File a new issue only after the user says yes to filing it (step 4.9).
- Do not edit the epic or the tickets, except to record the user's answers to `needs-info` questions (step 5). Otherwise the only write to the epic is one run report comment (step 6).
- One writing subagent at a time, build or fix. Each works in its ticket's own worktree (the contract's Worktrees section).
- After preflight, never change the main checkout's working tree: no checkout, pull, merge, or file edit there. The user may be running the app in it. Only `git fetch origin` and `git worktree` / `git branch -D` commands run from it.
- Fix PRs only through `/spkstack:ship --pr <P> --unattended` in a subagent. The main session never edits or pushes PR code itself.
- Write concisely. No em dashes. No emoji.

## 1. Preflight

Run ticket-to-pr's preflight checks 1 to 5 yourself: git checkout, GitHub repo from `origin`, clean tree, `gh auth status` with write access, base branch, `git fetch origin`. Run them from the main checkout, not from a linked worktree. If the base branch is missing on the remote, stop and tell the user to run `/spkstack:ticket-to-pr` once by hand. If any check fails, stop and say which.

Also read:

- The worktree root: `../<repo>-worktrees/`, relative to the main checkout's root, as the contract's Worktrees section says. The worktree of ticket `<N>` is `<root>/<N>`. `git worktree list` shows any left from an earlier run.
- The wait: a line `autopilot wait: <minutes>` in the `## spkstack` section of the repo's `CLAUDE.md`. Default 3.
- The merge method: `gh repo view --json squashMergeAllowed,mergeCommitAllowed`. Squash if allowed, else a merge commit. If neither is allowed, say so in step 3: PRs will be built and reviewed but not merged.
- The current `gh` user.
- The version rule: whether the repo bumps a version on every change, and in which file, from its `CLAUDE.md`, `CONTRIBUTING.md`, or `README.md` (for example `Bump version in .claude-plugin/plugin.json on every change`). If none says so, skip every version check below.

## 2. Build the queue

1. The input:
   - An epic number (a leading `#` is fine): it must be open and labeled `epic`. Take the issue numbers from its `## Tickets` task list, in order.
   - Several issue numbers: use them in the order given. None may be labeled `epic`. The epic for the report is the one they all name in `Epic: #<E>`, if they agree, else none.
   - Nothing: `gh issue list --label epic --state open --json number,title`. Exactly one: use it. Several: ask which, and wait. None: stop and suggest `/spkstack:idea-to-tickets`.
2. Gather state the way ticket-to-pr step 2 does (open issues, open PRs with `closingIssuesReferences`, `git ls-remote --heads origin`).
3. Sort each ticket into one group:
   - **Done**: closed.
   - **Adopt**: an open PR from this repo (not a fork) closes it. That PR joins the watch set as is.
   - **Runs**: eligible under the contract's Eligibility section.
   - **Waits**: not eligible only because it depends on another ticket in this queue that is not closed. It joins Runs once those are merged.
   - **Blocked**: not eligible for any other reason. Keep the reason (for example `depends on #12` outside the queue, `needs-info`, `branch 13-x exists`, `assigned to someone else`).
4. With an epic, open issues whose body says `Epic: #<E>` but that are missing from the Tickets list are not run. Mention them in step 3.

## 3. Approve the queue

Show the queue in order:

| # | Title | Status |
|---|---|---|
| 11 | ... | done |
| 12 | ... | runs |
| 13 | ... | waits: #12 |
| 14 | ... | adopt: PR #20 |
| 15 | ... | blocked: needs-info |

Then say what approval covers:

- For each ticket that runs or waits: autopilot creates a worktree `../<repo>-worktrees/<N>` from `origin/<base>`, and ticket-to-pr runs inside it. It claims the ticket (comment and assignee), comments its plan, pushes a branch `<N>-<slug>`, and opens a PR, or a draft PR when a check stays red or sources are missing. If it cannot proceed without the user, it comments numbered questions on the ticket and adds `needs-info` instead.
- For each `needs-info` result: autopilot asks you the questions here, and after you confirm the answers, records them on the ticket (acceptance criteria edited, decisions commented, `needs-info` removed when nothing is left, and the epic edited if the spec changes), then builds the ticket again.
- For each PR built or adopted: review posts one review comment per head commit.
- For each PR with a failing check, an unanswered review thread, a failed review, a conflict, behind the base, or (in a repo that bumps a version on every change) a version not above the base: ship runs in the PR's worktree (an adopted PR without one gets `../<repo>-worktrees/<N>` on its branch first), may merge the base in and add fix commits, pushes to that branch (never force), replies on the threads it addressed, and posts one `## ship` comment. There is no cap on fix rounds.
- Each PR that passes the merge gate is merged (squash, or a merge commit if squash is not allowed), its remote branch deleted, and its worktree and local branch removed (`git worktree remove`, `git branch -D`). Worktrees of PRs still open at the end are kept and listed in the report. The main checkout is not touched after preflight. The gate, the wait in minutes, and that a `hold` label on the PR or ticket stops a merge but not fixes.
- At most 3 PRs from this run are open at once. Builds pause at 3 and resume as PRs merge.
- While the run goes on, you can type in chat. A change for an open PR in the watch set is posted on that PR as a `## adjustment` comment quoting your words, and ship makes it before the PR merges. `hold #P` or `unhold #P` adds or removes the `hold` label on that PR. Anything that is new scope makes autopilot ask whether to file it as a ticket; nothing is filed without your yes.
- At the end, one run report comment on the epic, if there is one.

Ask once and wait. If the user drops tickets, remove them (and any that wait only on them become blocked), show the queue again, and ask again. If nothing runs, waits, or is adopted, skip to step 6.

## 4. The loop

Keep this state in the main session: the queue (Runs, then Waits), the tickets with questions out and how many times each came back `needs-info`, the watch set (open PRs from this run with their ticket, head commit, when that head was first seen, the review result for that head, the fix round count, and whether a fix is parked), and the results.

Start subagents in the background where the harness allows, so polling continues while they work. Otherwise run each to completion and poll between them. Repeat until step 4.7 says the run is over:

1. **Fix or build.** Only when no writing subagent (build or fix) is running. Start a fix (step 4.4) if any PR needs one. Otherwise build, if the watch set has fewer than 3 open PRs and Runs is not empty:
   1. `git fetch origin` from the main checkout. If that fails, stop building, say why, and keep watching.
   2. Check the next ticket is still eligible. If not, record `skipped: <reason>` and take the next.
   3. Create its worktree: `git worktree add --detach <root>/<N> origin/<base>`. If that path is already a worktree from an earlier run, reuse it only when its tree is clean and it is detached (`git -C <path> status --porcelain` empty, `git -C <path> branch --show-current` empty), after `git -C <path> checkout --detach origin/<base>`. Otherwise record `skipped: worktree <path> is in use` and take the next.
   4. Start a subagent with: in the worktree `<path>`, run `/spkstack:ticket-to-pr <N> --unattended` with the Skill tool (args `<N> --unattended`), then reply with only the last line of its output. Subagents do not keep `cd` between commands, so prefix every shell command with `cd <path> &&` and use absolute paths under `<path>` for file reads and edits. Do not touch the main checkout at `<main checkout path>`. The approval from step 3 is the approval unattended runs require.
2. **Build results.** When a build subagent returns, read its line:
   - `opened #<P>` or `draft #<P>`: add the PR to the watch set with its worktree path. A draft can be fixed but fails the gate until the user marks it ready.
   - Any `skipped:` line, or no PR found: remove the worktree (`git worktree remove --force <path>`; the run made no commits worth keeping when no PR was opened) and delete any local branch `<N>-*` it created that has no remote branch.
   - `skipped: needs-info`: the first time for this ticket, go to step 5, then go on with the loop. The second time, record it and leave the ticket. The questions are on the ticket.
   - `skipped: <reason>`: record it. If the reason is about the environment (not a git checkout, remote, `gh` auth, dirty tree, base branch), stop building and keep watching.
   - No result line: `gh pr list --search "<N>" --state open`. A PR that closes the ticket joins the watch set with the worktree; otherwise record `unclear: <what you found>`.
3. **Poll.** For each PR in the watch set:
   - `gh pr view <P> --json state,isDraft,headRefOid,mergeable,mergeStateStatus,labels,author,closingIssuesReferences,comments`, `gh pr checks <P> --json name,bucket`, the ticket's labels, and the review threads with the reviewThreads query in `../ship/SKILL.md` step 2, which returns `isResolved`, `isOutdated`, and each comment's author.
   - When the PR has no checks, `gh pr checks` exits 1 and prints `no checks reported on the '<branch>' branch`. That means no checks: record it as such, not as an error. Any other non-zero exit from `gh pr checks`, or a failed read above, is a poll error: report it, skip that PR for this poll, and read it again on the next one. A poll error is never a pass.
   - Merged or closed by someone else: drop it from the watch set, record it, and remove its worktree and local branch as in step 4.6.
   - With the version rule: the version in its file on the PR head and on the base branch, `gh api "repos/OWNER/REPO/contents/<file>?ref=<ref>" -H "Accept: application/vnd.github.raw"` with `ref` set to `headRefOid`, then to `<base>`. Compare them as the repo's scheme does (for semver: major, then minor, then patch). Read the base again on every poll: it moves when another PR merges.
   - Unanswered adjustments, as the contract's Adjustments section defines them: each comment whose first line is `## adjustment` and whose URL no later comment starting with `## ship` contains.
   - A head commit not seen before: record the time now as its first seen time (never earlier than the push), clear its review result, and unpark it. A new comment on any of its review threads, or a new adjustment, also unparks it.
   - No review result for the head, no fix running on it, and no review subagent is running: start one that runs `/spkstack:review <P> --unattended` with the Skill tool and replies with only its last line. Record that line against the head commit it ran on. Review does not touch the working tree, so it may run while a build or fix runs. If the head moved while it ran, discard the result.
4. **Fix.** A PR needs a fix when it is not parked, no fix is running on it, and any of these holds:
   - A check is failing. No checks (step 4.3) is not a failing check.
   - A review thread is unresolved, not outdated, and its latest comment is not a reply from the PR author (a new comment from a bot or the user).
   - The review result for its head is `review: fail`.
   - It has conflicts (`mergeable` is `CONFLICTING`) or is behind the base (`mergeStateStatus` is `BEHIND`), for example after another PR merged.
   - With the version rule: its version is not above the base branch's version (step 4.3). Identical version bumps do not conflict, so this can hold while GitHub reports the PR mergeable.
   - It has an unanswered adjustment (step 4.3), whether posted from chat (step 4.9) or on GitHub.

   A PR that needs a fix is not merged, even if the gate would pass. `hold` blocks the merge, not the fix. When step 4.1 starts a fix:

   - The PR's worktree is `<root>/<N>`, where `<N>` is the ticket it closes. A PR built in this run already has one, on its branch. An adopted PR without one gets one first: `git fetch origin`, then `git worktree add <path> <headRefName>`. If `<path>` is already a worktree on `<headRefName>` from an earlier run, reuse it. If that fails because the branch is checked out in the main checkout or another worktree, record `not fixed #<P>: <branch> is checked out in <place>` and park the PR, as below. Never switch the main checkout's branch to free it.
   - Add one to the PR's round count, report the round and the triggers, and start a subagent with: in the worktree `<path>`, run `/spkstack:ship --pr <P> --unattended` with the Skill tool (args `--pr <P> --unattended`), then reply with only the last line of its output. Prefix every shell command with `cd <path> &&`, use absolute paths under `<path>`, and do not touch the main checkout. The approval from step 3 covers it.

   When it returns, read its line:
   - `fixed #<P>`: nothing more. The next poll sees the new head, so the wait restarts and review runs again on it.
   - `nothing to do #<P>`, while a trigger still holds on the same head: treat it as `not fixed #<P>: <the trigger>`. This guards against a loop when ship and the trigger disagree.
   - `not fixed #<P>: <reason>`: report the reason to the user. Do not merge. Park the PR: no new fix starts on it until its head commit changes, a review thread gets a new comment, or a new adjustment is posted. Keep it in the watch set, so it merges if the user fixes it, and move on.
   - No result line: treat it as `not fixed #<P>: no result line`. If the worktree's tree is not clean (`git -C <path> status --porcelain`), say so; the next fix on this PR reuses it only once it is clean, and until then the PR stays parked.

   There is no cap on rounds.
5. **Gate.** Check each PR that needs no fix, and has no fix running, against the contract's Merge gate. For the wait, use the head's first seen time. No checks (step 4.3) is the contract's "a PR with no checks at all passes this line" for CI.
   - **Pass**: go to step 4.6.
   - **Waiting**: nothing to do.
   - **Failed** for a line no fix covers (`hold`, `draft`, no merge method allowed): report it once per head commit and reason, leave it open, and keep it in the watch set, so it merges if the user clears it.
6. **Merge.** Read the head again; if it moved, wait for the next poll. With the version rule, also read the base branch's version again; if the PR's version is not above it (another PR merged first), do not merge, and let the next poll start a fix. Otherwise:

   ```bash
   gh pr merge <P> --repo OWNER/REPO --squash --match-head-commit <sha>
   gh api -X DELETE repos/OWNER/REPO/git/refs/heads/<branch>
   ```

   Use `--merge` instead of `--squash` when squash is not allowed. The remote branch is deleted through the API so the main checkout is never touched. Then remove the PR's worktree and local branch, from the main checkout:

   ```bash
   git worktree remove <path>
   git branch -D <branch>
   ```

   If `git worktree remove` refuses because the tree is not clean, report it and leave the worktree; do not force it. If the merge fails, report the error and park the PR. After a merge, move every ticket in Waits whose dependencies are now all closed into Runs, in queue order.
7. **End.** The run is over when no subagent is running, no questions are out (step 5), no chat question is waiting for an answer (step 4.9), no build can start (Runs is empty, building has stopped, or the watch set holds 3 PRs), and every PR left in the watch set is stuck: parked, or failed for a line no fix covers. Tickets still in Waits are blocked on those PRs. Tickets still in Runs are not built.
8. **Wait** about 2 minutes, with whatever wait the harness offers, then go back to 4.1.
9. **Chat.** The user can type while the loop runs. Read each message as it arrives, the same way step 5 reads needs-info answers: do not stop or block the loop, and keep polling, reviewing, fixing, and merging. Sort each message into one of these, and ask in one line when it is unclear which:
   - An answer to needs-info questions that are out: step 5.
   - `hold #P` or `unhold #P`, for a PR in the watch set: `gh pr edit <P> --add-label hold` or `--remove-label hold` (create the label first if missing, as the contract's Labels section does). The gate reads it on the next poll. Holding a PR not in the watch set: say so and change nothing.
   - A change for an open PR in the watch set (it names `#P`, its ticket, or clearly the thing that PR builds): post it on that PR with `gh pr comment <P> --body-file <file>`, the body starting `## adjustment`, then the user's words quoted with `> `, unchanged. Do not reword or add to the request. The next poll sees an unanswered adjustment, so the PR needs a fix (step 4.4) and is not merged until ship answers it. A PR already merged cannot take an adjustment: treat the message as new scope.
   - New scope (not about an open PR in the watch set): ask whether to file it as a ticket, and wait for the answer without blocking the loop. On a yes, file it in the contract's ticket format, with `Epic: #<E>` if there is an epic, and add it to the end of Runs if it is eligible. Without a yes, file nothing.

   Each action is one status line, for example `#20 adjustment posted` or `#20 hold added`.

Each event is one status line to the user, only when something changes. Once a PR has had a fix, every line about it shows its round count. For example:

```
#12 built: opened #20 at ../repo-worktrees/12 (1 of 4)
#20 review: fail 1 not met
#20 fix round 1: CI failing: test, 1 thread
#20 round 1: fixed
#20 round 1: review: pass
#20 round 1: waiting: 7 min left, checks pending
#20 round 1: merged (1 of 4). #13 joins the queue
#21 round 3: not fixed: conflict in src/app.ts. Left open
#14 skipped: needs-info
#20 adjustment posted
#20 fix round 2: 1 adjustment
#21 hold added
```

Do not re-read a merged PR's diff or files later in the run.

## 5. needs-info

Grill the user on the ticket right away, in the main session, while the loop goes on.

1. Read the ticket with `gh issue view <N> --comments`. The questions are the latest numbered list the build commented, each with its `Recommended:` answer. Look up anything the repo or the epic already answers instead of asking.
2. Ask them as `../../docs/grilling.md` describes, recommended answers first, as one numbered list so one "yes" accepts them all. Do not block on the answer where the harness allows it: keep polling, reviewing, fixing, and merging, and read the answer when it arrives. Recompute the frontier after each answer, and restate the result and wait for the user to confirm before writing it.
3. Record the answers as ticket-to-pr step 3 does: edit the ticket body so the acceptance criteria say what was decided, and comment the decisions on the ticket. If a decision changes the spec, edit the epic and comment what changed. Remove `needs-info` (`gh issue edit <N> --remove-label needs-info`) when no question is left.
4. With no question left, put the ticket back at the front of Runs, so the next build builds it.
5. If the user says skip, or the run would otherwise end and the questions are still out, ask once more and wait. If there is still no answer, leave the ticket `needs-info` with what was settled recorded, and list it in the report.

## 6. Report

Tell the user, briefly:

- The epic URL, if there is one.
- Merged: each ticket with its PR URL and its round count.
- Open: each PR with its URL, its round count, its worktree path (kept, so the user can look at it or the next run can reuse it), and what is left (the `not fixed` reason or the gate line), or that it is still waiting.
- Skipped: each ticket with its reason. For `needs-info` (answer skipped, none given, or back a second time), the open questions are on the ticket.
- Answered: each ticket grilled in this run, with its new result.
- Blocked: each ticket and what it waits on, including tickets still in Waits.
- Not built: tickets still in Runs, and why (3 PRs open, or building stopped).
- Unclear: each ticket with what you found.
- Not in the Tickets list, if any (step 2.4).
- Next: fix or merge the open PRs (or run `/spkstack:ship`), remove a kept worktree with `git worktree remove <path>` once its PR is merged or closed, answer any `needs-info` questions left (on the ticket, or by running `/spkstack:ticket-to-pr <N>`), then run `/spkstack:autopilot` again: it adopts open PRs that close queued tickets. If every listed ticket is closed, say the epic can be closed; do not close it.

With an epic, post the same report on it as one comment headed `## autopilot run`. Write it to a temp file (`mktemp`) and run `gh issue comment <E> --body-file <file>`. Post only if the user approved a queue in step 3. If the comment fails, do not retry: tell the user it was not posted and show the error.
