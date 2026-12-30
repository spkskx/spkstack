---
name: implement-todo
description: Build the tickets already planned in the repo's work/ folder and push each to main after one approval. Builds each in its own worktree in a subagent, has a fresh agent review it, fixes what fails, pushes it once the push gate passes, then builds the tickets that waited on it. Tests only each ticket's slice on the way, and everything once at the end. Also picks up parked tickets and fixes a red main branch first. Use when the user wants to implement the todo, build the tickets, work an epic, do the next ticket, clear the backlog, finish parked work, or run the plan end to end, optionally with W<epic> or ticket ids.
argument-hint: "[W<epic> | W<id> ...]"
compatibility: Requires git, subagents, and the spkstack review skill. The GitHub CLI (gh) is used only to read CI results. Run from the main checkout of a git repository with an origin remote.
---

# implement-todo

Build, review, fix, and push a queue of planned tickets in one run. Each ticket is built by a subagent in its own worktree following `../../docs/build-ticket.md`, reviewed by a fresh subagent running `/spkstack:review` in unattended mode, fixed by a subagent following `../../docs/fix-ticket.md` when its gate fails, and pushed to the base branch once the push gate passes. Tickets that depend on a pushed ticket join the queue. Parked tickets from earlier runs are picked up, and a red base branch is fixed first. A `needs-info` ticket is grilled in the main session while the run goes on. Each ticket is tested on its own slice only, and the full checks run once, when the queue is done. One approval up front covers the whole run. No branches, GitHub issues, or pull requests.

All paths here are relative to this skill's base directory. Read `../../docs/ticket-contract.md` once at the start: it defines eligibility, worktrees, `hold`, adjustments, the push gate, the Push steps, slice checks and the final check, and the result lines. Questions are asked as `../../docs/grilling.md` describes; read it the first time a ticket needs the user. Each subagent gets the model and effort for its kind of work from `../../docs/models.md`: builds and fixes the implementing row, reviews the reviewing row.

Arguments (may be empty): $ARGUMENTS

## Hard limits

- Do nothing outward-facing (pushes) before the user approves the queue in step 3.
- Build only the tickets in the approved queue, plus a blocker the user says yes to and tickets the user asks for in their own words (step 4.7). Nothing else starts until the queue is done.
- Never offer, recommend, or ask about a feature, an improvement, or an extra ticket while the run goes on (the `Build this?` of a ticket already in the approved queue is not an offer). The contract's Scope of a run says what happens to each thing found: only a blocker is asked about, a bug is filed for later, and an idea is filed at the end and not built in this session unless the user names it.
- No fix after round 3 without the user's answer (step 4.4, Round limit), except for an adjustment the user added.
- Never run the full checks for one ticket's build, fix, or push: only its slice checks. The full checks run in the final check (step 4.6).
- Push only through the contract's Push steps, when the push gate passes. Never force-push. No branches, issues, or pull requests.
- Never set `hold: false`, and never set an epic `done` or `dropped`. A ticket is `dropped` only when the user names it (step 4.7).
- Do not edit tickets or epics, except: the user's answers to questions (step 5), adjustments and `hold` from chat (step 4.7), the Review section, `status`, and Log lines the Push steps write, the ticket a yes to rare findings files (step 4.5), the Log line for a no to them (step 4.4), the ticket for a flaky test and the mark on its Log line, and the ticket for a bug found on the way (step 4.2, covered by the approval in step 3), the tickets for ideas (step 6, covered by it too), what the user chose at the round limit (step 4.4), dropping what the user names (step 4.7, Drop), lesson lines and their marks (step 6), and the run report (step 6).
- One writing subagent at a time, build or fix. Each works in its ticket's own worktree.
- After preflight, never change the main checkout's working tree: no checkout, pull, or file edit there. The user may be running the app in it. Only `git fetch origin`, `git worktree`, and commands that only read run from it. The one exception, with the user's yes in step 3, is the fast-forward in step 4.5. Never stash, reset, or merge there in any other way, and never install anything.
- The main session never edits code itself. Code changes come only from build and fix subagents.
- The limit of 3: at most 3 tickets built and not yet pushed at once. Only the ticket of a flaky test that one of them is stuck on may start past it.
- Every text the user can see, from the queue approval to the report, starts with the status line in `../../docs/status-line.md` (step 4). A one-sentence note before a tool call is such a text: give it the line, or do not write it.
- Write concisely. No em dashes. No emoji.

## 1. Preflight

From the main checkout: git checkout, `origin` exists, clean tree, the base branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, strip `origin/`), `git fetch origin`. If `origin/<base>` or `work/` on it is missing, stop and suggest `/spkstack:plan-implementation`. If any check fails, stop and say which.

Also read:

- The worktree root: `../<repo>-worktrees/`, relative to the main checkout's root. `git worktree list --porcelain` shows worktrees left by earlier runs: those holding commits not on `origin/<base>` are parked tickets, except a ticket that is `dropped` on `origin/<base>`: its worktree was kept for its uncommitted changes. Never adopt it. Name it in the report.
- Whether the repo has CI on GitHub (`gh run list --branch <base> --limit 1` succeeds and returns a run), and whether `<base>` is red, as the contract's Push step 7 defines it: each workflow's newest run that is not `cancelled`. A cancelled run is neither red nor green.
- The version rule: whether the repo bumps a version on every change, from its `CLAUDE.md`, `CONTRIBUTING.md`, or `README.md`.
- The `### Models` table in the repo's `CLAUDE.md`, if there is one.

## 2. Build the queue

1. The input, read from `origin/<base>`:
   - An epic id (`W10` or `10`): it must be an `open` epic. Take the ticket ids from its Tickets list, in order.
   - Ticket ids: use them in the order given. None may be an epic.
   - Nothing: every ticket under `work/` that is not `done` or `dropped`, leaving out ideas filed in this session, open epics first in their Tickets order, then tickets with no epic by priority and id. Add every parked ticket.
2. Sort each ticket into one group:
   - **Done**: `done` or `dropped` on `origin/<base>`, with or without a worktree.
   - **Adopt**: parked in a worktree. It joins the open set as is. Its latest Review is its result when only `work/` changed since, with the user's yes if it has the `Rare findings:` or `Open findings:` line. A no to pushing with rare findings in its Log still holds. Step 4 then decides: a review when its head has none, a fix, the rare findings or round limit question, or a push. Its fix round count is the highest `fix round <n>` in its Log, else 0, and a `round limit:` answer in its Log still holds.
   - **Runs**: eligible under the contract's Eligibility section.
   - **Asks**: `needs-info`. Grilled in step 5, then it joins Runs.
   - **Waits**: `ready` or `needs-info`, and every unmet dependency is a ticket in this queue. It joins Runs once those are pushed.
   - **Blocked**: anything else, with the reason (`depends on W12` outside the queue, `hold` on a parked ticket).
3. Order Runs by priority (`p0` first), then type (`bug` and `engineering` before `feature`, then `docs`), then position in the epic's Tickets list, then id.

## 3. Approve the queue

Show the queue:

| Ticket | Title | Status |
|---|---|---|
| base | CI on main | fix first: lint red |
| W12 | ... | runs |
| W13 | ... | waits: W12 |
| W14 | ... | adopt: parked, review 1 not met |
| W15 | ... | asks: 2 questions |

Then say what approval covers:

- Each ticket that runs or waits gets a worktree `../<repo>-worktrees/<id>` from `origin/<base>`. A subagent builds it there, commits, and captures its evidence.
- A fresh agent reviews each build. When the push gate passes (the ticket's slice checks green after rebase, review pass, evidence captured, no unticked adjustment, no `hold`), it is pushed to `<base>` and its worktree removed.
- A gate that fails gets a fix subagent in the same worktree, then a new review, for at most 3 rounds. After fix round 2, when a review leaves only rare findings, you are asked once whether to push and file them as a ticket. A finding in normal use, worse behavior than on `<base>`, or a data loss, security, or privacy finding is always fixed first. When a ticket still fails after fix round 3, you are asked whether to push and file what is left (never offered for data loss, security, or privacy), take that part out, go on for 2 more rounds, or drop the ticket. `hold` stops the push, not the fixes.
- Builds, fixes, and pushes test only the ticket's own slice. When every ticket is through, the full checks run once on `<base>`, and what they find is fixed before the run counts as done.
- A red base branch is fixed in `../<repo>-worktrees/base` before any build, and again if CI goes red after a push.
- Questions are asked here while the run goes on. Answers are written into the ticket and pushed as a `work:` commit.
- At most 3 tickets are built and not yet pushed at once. Only the ticket of a flaky test that one of them is stuck on, if you add it, may start past that.
- A test that fails in a check run but passes alone, and that the ticket cannot have broken, gets one more run and a `bug` ticket, filed and pushed as a `work:` commit without asking, unless an open ticket already names it. That ticket is not built in this run unless you ask. So does a bug found on the way that is already on `<base>` and shows in normal use.
- The queue does not grow by itself. Ideas for features and improvements are filed as tickets at the end, at most five, without asking, and are not built in this session. You are asked about more work only when a ticket here cannot be finished without it.
- While the run goes on, a change typed in chat for a ticket becomes an adjustment, `hold W<id>` / `unhold W<id>` sets its `hold`, and anything new makes the run ask whether to file it as a ticket for after this work. Asking why something is being built stops new builds until you say what to keep and what to drop.
- With an epic, the run report is appended to its Log and pushed. Lessons noticed on the way are written into ticket Logs and pushed too, and you are asked once at the end what to do with them.
- The main checkout at `<path>` is kept current: after each push it is fast-forwarded to `origin/<base>`, so the pushed work can be tried right away. A dev server running there will reload. It happens only while that checkout is on `<base>`, with no uncommitted changes and no commits of its own; otherwise it is left alone and you are told why. Nothing is installed: you are told when a manifest or lockfile changed. A plain "yes" includes this. Answer "yes, but leave my checkout alone" to approve the queue without it: nothing there is touched after preflight.

Say the last one in full, the two answers included, even when the rest is shortened. Ask once and wait. If the user drops tickets, remove them (and any that wait only on them become blocked), show the queue again, and ask again. If nothing runs, waits, asks, or is adopted, and the base is green, skip to step 6.

## 4. The loop

Keep this state in the main session: Runs, Waits, tickets with questions out, tickets whose rare findings the user was asked about, with the answer (a no in an adopted ticket's Log included), tickets at the round limit, with the answer, the ideas for the report, whether a goal question is out (step 4.7), with the tickets it lists as not serving the goal (steps 4.3 to 4.5 skip those until it is settled), and the open set: tickets built and not yet pushed, each with its worktree, head commit, review result for that head, fix round count, and whether it is stuck. Also the base branch's CI state, and whether the user's yes covers updating the main checkout.

Start the questions of every ticket in Asks (step 5) right away: write them to the user before the first build starts. Start subagents in the background where the harness allows, so the loop goes on while they work. Otherwise run each to completion between loop turns. Every subagent prompt says: work in `<path>`, prefix every shell command with `cd <path> &&`, use absolute paths under it, never touch the main checkout at `<main checkout path>`, and the user's approval in this run is the approval the run requires.

1. **Fix or build.** Only when no writing subagent is running.
   - If CI on `<base>` is red: fix the base (step 4.4) and do nothing else until it is green.
   - Else, if a ticket in the open set needs a fix (step 4.4) and is not stuck: start that fix.
   - Else, if no goal question is out, Runs is not empty, and the limit of 3 lets its next ticket start: build it.
     1. `git fetch origin` from the main checkout. If that fails, stop building, say why, and keep going with the open set.
     2. Check it is still eligible on `origin/<base>`. If not, record `skipped: <reason>` and take the next.
     3. `git worktree add --detach <root>/<id> origin/<base>`. If the path exists, record `skipped: worktree <path> exists` and take the next.
     4. Start a subagent on the implementing row: read `<absolute path of ../../docs/build-ticket.md>` and follow it for `W<id>` in `<path>`, then reply with only its last line.
2. **Build results.** When a build subagent returns, read its line:
   - `built W<id>` or `parked W<id>: <reason>`: add the ticket to the open set.
   - `needs-info W<id>`: push its `work:` commit from the worktree (fetch, rebase, `git push origin HEAD:<base>`; no gate), remove the worktree, and grill it (step 5) the first time for this ticket. The second time, record it and leave the ticket.
   - `skipped: <reason>`: remove the worktree (`git worktree remove --force <path>`). If the reason is about the environment, stop building and keep going with the open set.
   - No result line: commits in the worktree beyond `origin/<base>` mean the open set, with `parked: no result line`. None: remove it and record `unclear`.
   - **Flaky tests.** Whatever the line, before removing the worktree or starting the next build, look for the Log lines of the contract's Flaky tests section with the command there. Do the same after every fix (step 4.4) and on an adopted ticket. A line the main session wrote itself during a push (step 4.5) is handled once that push is through or parked. For each line found:
     1. `git fetch origin`, then search `origin/<base>` for an open ticket that names the test: `git grep -lF -e '<test name>' origin/<base> -- ':(top,glob)work/*.md'`, and the same with the file. Open is any status but `done` and `dropped`. A ticket that mentions the test only in a hint or a Log line, or a file only for another of its tests, does not count. One found: file nothing, and name it in the event line. Only `done` ones found: the fix may be newer than the failing run. With more than one, compare with the ticket that became `done` last: give the command the files of all of them, and it takes that one's commit. Check with the `Base` sha in the line:

        ```
        git merge-base --is-ancestor $(git log -1 --format=%H -G'^status: done' origin/<base> -- <its file, or all their files>) <Base sha>
        ```

        Exit 1: the run did not have the fix. File nothing, as with an open one. Exit 0: it did, and the test is flaky again.
     2. None, or flaky again: file it, from a fresh worktree `<root>/tracking` detached at `origin/<base>`, with the next free id, in the contract's ticket format: `type: bug`, `priority: p2`, `size: s`, `status: ready`, `epic: none`, and a title that names the test. Acceptance criteria: the cause is named in the Log, the test passes in full runs under the load that broke it, and it is not skipped or deleted. Evidence: the failure before the fix, with the command that shows it, and the same command after. Hints: the test's file and name, the failure and load from the Log line, the command that runs it alone, the ticket whose run met it, and the `done` ticket if it is flaky again. Only facts from the line and the repo.
     3. Commit `work: W<new id> flaky test <name>`, `git push origin HEAD:<base>`, and remove the worktree. Rejected: rebase, search again, take the next free id if this one is taken, up to 3 times, then say it is not filed.
     4. Mark the line with that ticket, new or found, as the contract says, and commit `work: W<id> flaky test marked` in the ticket's worktree. After its push there is nothing to mark.
     5. Name a filed ticket in the status line of every message from then on, the report's included (`Filed W<new id>: flaky test <name>`). It does not join this run's queue unless the user asks.
   - **Bugs and ideas.** In the same place, look for new `found bug:` and `idea:` Log lines, and take what the main session noticed itself. Sort each one by the contract's Scope of a run, whatever its writer called it. A bug: search the open tickets for it, and when none covers it, file it as in points 2 and 3 above (`work: W<new id> <title>`), with the steps that show it as its Evidence, and name it in one event line. An idea: keep it for step 6. Ask about neither. Add ` (filed: W<id>)` or ` (kept)` to the end of each Log line handled, so a later run does not take it again.
3. **Review.** For each ticket in the open set with no review result for its head, no fix running on it, and no review subagent running: start one on the reviewing row, that did not write the code: in `<path>`, run `/spkstack:review W<id> --unattended` with the Skill tool, and reply with the table and the last line. Review does not write, so it may run while a build or fix runs in another worktree. Record the result against the head it ran on, and write the table into the ticket's Review section with a `work: W<id> review` commit when no subagent is writing in that worktree. If the head moved while it ran, discard the result.
4. **Fix.** A ticket needs a fix when its review failed (except on rare findings or at the round limit, below), it was parked by its build or a Push step (red checks, missing evidence, rebase conflict, rejected push), or it has an unticked adjustment. `hold` alone is not a fix: it waits for the user.
   - **Rare findings.** Its review ended with `0 blocking`, its round count is 2 or more, its Log has no line with the user's no, and nothing else above holds: do not start a fix, stuck or not. Ask the user once whether to push it and file the rare findings as one ticket. Send the question as soon as the review ends (for an adopted ticket that already has that review, as soon as the queue is approved), not at the next event. Give each finding with its input, what happens, and what `<base>` does. The question holds up only this ticket: go on with the loop, and do not repeat it. The contract's Push gate, "Blocking and rare findings", says what is blocking and what the yes covers.
     - Yes: write the `Rare findings:` line in its Review, commit `work: W<id> review`, and push it (step 4.5).
     - No: write the contract's Log line for it in its worktree and commit `work: W<id> rare findings: no`, before the fix starts. It needs a fix. Rounds go on up to the round limit, without asking about its rare findings again, in this run or a later one, unless the user brings it up.
     - Its head changes before the push, outside `work/` and the version: the question or the yes is void. Say so, and go by the new review.
   - **Blocker.** It was parked with `needs W?:`: start no fix. Ask as step 4.7 says for a blocker. On a yes, add the new ticket's id to its `depends_on`. Once that one is pushed, this ticket needs a fix, which finishes the build. On a no, ask whether to take that criterion out (as at the round limit) or drop the ticket.
   - **Round limit.** Its round count is 3 or more, it still needs a fix for something other than an adjustment the user added since, and the rare findings question does not apply or got a no: start no fix, stuck or not. Ask once, with the choices the contract's Round limit gives, as soon as this is known, and go on with the loop. Ask again after 2 more rounds on "go on", or 1 on "take the part out". Write the answer's Log line in its worktree, then:
     - Push and file: write the `Open findings:` line in its Review, commit `work: W<id> review`, and push it (step 4.5).
     - Take the part out: file the new ticket and change this one's criterion as the contract says, add the user's words as an adjustment, and start a fix whose prompt says the user chose it.
     - Go on: a fix, no longer stuck. Drop: step 4.7, Drop.
   - Add one to the round count, report the round and the triggers, and start a subagent on the implementing row: read `<absolute path of ../../docs/fix-ticket.md>` and follow it for `W<id>` in `<path>`, fix round `<n>`, then reply with only its last line.
   - `fixed W<id>`: clear its review result. Review runs again on the new head.
   - `nothing to do W<id>` while a trigger still holds: treat it as `not fixed W<id>: <the trigger>`.
   - `not fixed W<id>: <reason>`: report it and mark the ticket stuck: no new fix until its head changes outside `work/` or the user adds an adjustment. Stuck on a flaky test: do not push it, and name that test's ticket as what to build first. If the user adds that one to the run, it goes to the front of Runs. Once it is pushed, the ticket needs a fix again and is no longer stuck.
   - The base: create or reuse `<root>/base` detached at `origin/<base>`, and start the same subagent for the base. A flaky test is in its commit message, and is filed as in step 4.2. On `fixed base`, push it from that worktree (fetch, rebase, run the slice checks of the fix, or after a red final check the full checks through `../../docs/checks-lock.pl`, a flaky test as the contract says, `git push origin HEAD:<base>`) and remove the worktree. On `not fixed base`, stop building, offer to file a `bug` ticket, and report it.
   - **The user has to judge it.** An Evidence item or criterion asks for the user's own look or ear: when its review ends, send them the evidence and ask once whether it is good enough, adding no improvements of your own. It is not pushed before the answer. Fixes for other findings go on, and the question is repeated only when a fix changes what they judged. A yes goes in the Log and settles that row; what they say is wrong is an adjustment.
5. **Push.** For each ticket in the open set with `review: pass` on its head, or the user's yes to that review's rare findings or to a push at the round limit, no fix running, and no subagent writing in its worktree: run the contract's Push steps in its worktree from the main session (git and the ticket's slice checks only; a step that would need a code change parks it for a fix).
   - Pushed: remove it from the open set, report it, and move every ticket in Waits whose dependencies are now all `done` into Runs, in order. If the repo has CI, read each workflow's result for the pushed commit on later turns, as Push step 7 says: when its run was `cancelled`, the result is the newer commit's. Red means a base fix. A cancelled run does not.
   - Pushed on a yes: the ticket for its findings went out in the same push (Push step 5). Name it in the push's event line and the report. It does not join this run's queue unless the user asks.
   - Parked by a Push step: it needs a fix, unless the only failed line is `hold`, which waits for the user.
   - **Update the main checkout.** Only when the user's yes covers it, and after every push this run makes to `<base>`: a ticket, a base fix, and `work:` commits, the run report included. Other sessions may share that checkout, so check it again each time, right before the update:
     1. From the main checkout: `git fetch origin`, and note `git rev-parse HEAD` as `<old>`.
     2. It is on `<base>` (`git symbolic-ref --short HEAD`), with no merge, rebase, cherry-pick, or revert in progress (`git status` names one). It is clean: `git status --porcelain --untracked-files=no` prints nothing. It is only behind: `git rev-list --left-right --count HEAD...origin/<base>` prints `0` and then more than `0`. `0 0` is already current: nothing to do.
     3. All true: `git merge --ff-only --no-overwrite-ignore origin/<base>`, with every flag: a plain fast-forward silently replaces a git-ignored file the push also adds, and `git status` does not show it. Git then refuses when an untracked or ignored file is in the way: that is a reason too, with the file it names, not something to clear away.
     4. Anything not true, or git refused: change nothing and say why in the event line ("main checkout not updated: uncommitted changes in `src/app.ts`"). Say it again only when the reason changes. The next push checks again.
     5. Either way, look for manifests and lockfiles (`package.json`, `pnpm-lock.yaml`, `go.mod`, `uv.lock`, and the like) in `git diff --name-only <old>...origin/<base>` (three dots: only what came from `<base>`, not the user's own commits). Name each new one in the event line with the install command the repo itself uses (its `CLAUDE.md`, `README.md`, or CI, else the one that goes with the lockfile): to run now when the checkout moved, after the update when it did not. Do not run it.
6. **Final check, then end.** When everything below holds, and this run pushed something outside `work/` that no final check covers yet, run the contract's final check once, from the main session, in the background. Say so in the status line (`Final check running`).
   - Green: the run is over. Record the commit it ran on.
   - Red: start a base fix (step 4.4) with the failed output, and name the pushed tickets that most likely caused it. The full checks run again on the fix before it is pushed: green there is the final check, unless `<base>` moved outside `work/` since. On `not fixed base`, do not run it again on the same commit: the run ends `Not done`.
   - Tickets stuck or on hold do not hold it back: it covers what was pushed. The user ends the run early: run it all the same, unless they say to skip it. The report then says the pushed work was only tested in slices.

   The run is over when, besides that, no subagent is running, no questions are out (the rare findings one, the round limit one, a blocker, something the user has to judge, and a goal question included), no chat question is waiting, no build can start (Runs is empty, building has stopped, or the limit of 3 holds its next ticket back), and every ticket left in the open set is stuck or on hold.
7. **Chat.** Read each message as it arrives, without stopping the loop. Sort it, and ask in one line when it is unclear:
   - An answer to questions that are out: step 5. An answer about rare findings, the round limit, or something they had to judge: step 4.4.
   - `hold W<id>` or `unhold W<id>`: for a ticket in the open set, set `hold` in its worktree copy and commit `work: W<id> hold` (or `unhold`). For one not yet built, set it on the base branch in a `work:` commit pushed from a fresh worktree `<root>/tracking`. A ticket already pushed cannot be held: say so.
   - A change for a ticket in the open set: append it to the ticket's Adjustments in its worktree, as `- [ ] <date>: ` and the user's words unchanged, and commit `work: W<id> adjustment`. The ticket now needs a fix. For a ticket already pushed, treat it as new scope.
   - New scope, asked for by the user in their own words: ask whether to file it as a ticket, without blocking the loop. On a yes, write it in the contract's ticket format with the next id, and push it as a `work:` commit from `<root>/tracking`. It waits until this queue is done. Add it to the end of Runs only when the user says to build it in this run. Do not suggest that. A blocker (the contract's Scope of a run) is the one thing you bring up yourself: say which ticket cannot be finished without it, and on a yes file it and put it before that ticket.
   - **The user questions the goal**, the amount of work, or its use ("why are we building this", "this takes too long"). A question only about time or progress ("how long will this take?") is not one. A message that also asks for a change gets both.
     1. A goal question is now out: start no new build. Subagents already running go on. If the user says stop, in this message or later, do **Stop** below as well.
     2. Answer right away. Read the epic and the remaining tickets, and `git status --porcelain` and the commits not on `origin/<base>` in each one's worktree. Then give:
        - The goal, in the user's own words: from this chat, or the epic's Problem. With neither, the tickets' Goal lines, and say so.
        - A table of every ticket in the queue not yet pushed, the running, waiting, and blocked ones included: what state it is in, and `serves` or `does not`, with the reason in a few words. A ticket that a serving one depends on serves too.
        - Which to drop, or that you would drop none. For each, the tickets that depend on it, and what is lost with its worktree: its unpushed commits, and what a running build makes until then. A worktree with uncommitted changes is kept.
        - One question: which to drop, and which to keep. Suggest no new tickets here, a smaller version of one included.
     3. Until the user answers, a built ticket that serves goes on as usual: review, fix, push. One that does not waits where it is, with no new review, fix, or push: once pushed it cannot be dropped. A red `<base>` is still fixed.
     4. When only this question holds up the run, say so once and wait for the user. Never drop, or start building again, without their answer.
     5. The question is settled when they say what to drop, or to keep everything or go on. Do **Drop** for the tickets they name. The rest go on where they were, and builds start again. Keeping everything changes no file. If they want the run to end here, go to step 6 with the rest as not built.
   - **Drop** what the user names, also when they name it without a question first. A ticket already pushed cannot be dropped: say so, taking it out is new scope.
     1. A subagent still working on it: stop it. Where the harness cannot, tell the user and wait until it ends before going on: steps 2 and 3 look at its worktree. Review, fix, and push nothing of it.
     2. In a fresh worktree `<root>/tracking` detached at `origin/<base>`, in one commit `work: drop W<id>, W<id>`: each ticket gets `status: dropped`, an empty Questions section, and a Log line with the user's words, after any lesson lines only its worktree's copy has. Its epic gets what was dropped moved from MVP scope to Out of scope with the reason, ` (dropped)` at the end of its line in Tickets, unticked, and a Log line, both quoting the user. Push with `git push origin HEAD:<base>` (rebase and retry up to 3 times), and remove the worktree. If the push fails, say so, remove no ticket worktree, and build none of the dropped tickets.
     3. Its worktree, after that push: when `git status --porcelain` prints nothing there, note its head sha and `git worktree remove <path>`, without `--force`. If it holds commits and the user was not told they would be lost, tell them and wait for a yes first. With uncommitted changes, keep it and name its path and those files.
     4. Take it out of the queue, with any question about it. A ticket in `work/` that depends on it and was not dropped is now blocked.
     5. Tell the user before any other build, review, or fix starts: what was dropped, which worktree was removed (with the head sha) or kept, and for each blocked ticket a one-line question: drop it too, or build it without that dependency? On the second, take the id out of its `depends_on` in a `work:` commit from `<root>/tracking`. The other tickets do not wait for this.
   - **Stop**: stop every running subagent. Start and push nothing until the user says what goes on. Every worktree stays as it is. For a stopped ticket they keep, abort any rebase in progress, commit what is uncommitted as `W<id>: work so far, stopped`, and add it to the open set as `parked: stopped`, so a fix finishes it. With no commits at all, remove the worktree and put the ticket at the front of Runs. A ticket whose review was stopped, with nothing uncommitted and no fix stopped, is not `parked: stopped`: it stays in the open set with no review result, and its review is run again (step 4.3). When no goal question is out, end the message that says what was stopped with one question: what goes on. If they want the run to end here, go to step 6 with the rest as not built.
   - "Leave my checkout alone", or "keep my checkout current": it holds from the next push on.
8. **Wait** about 2 minutes, with whatever wait the harness offers, then go back to 4.1.

Write to the user only when something changes, or to answer them. Every message starts with the status line, as `../../docs/status-line.md` defines it: how many tickets are on `<base>` out of the queue, what is running, and what the user has to do, or "Nothing needed from you". That includes a question, an answer to a chat message, and a note between two steps ("W1's review passed, pushing it"). Something new the user has to do is a change: say it before the next tool call, not in the message that ends the run.

```
Not done: 5 of 12 on main. W89 building, W93 in review. Nothing needed from you.
```

Under it goes one line per event. Once a ticket has had a fix, every line about it shows its round count:

```
base CI red: fixing
W12 built at ../app-worktrees/12
W12 review: fail 1 not met (1 blocking, 0 rare)
W12 fix round 1: review 1 not met, 1 adjustment
W12 round 1: pushed abc1234. W13 joins the queue
main checkout updated to abc1234. package-lock.json changed: run `npm ci` there
W14 round 3: not fixed: conflict in src/app.ts. Kept at ../app-worktrees/14
W16 round 2: only rare findings left (1). Push it and file them?
W16 round 2: pushed def5678. Rare findings filed as W21
W15 needs-info
Filed W22: bug found on the way: export fails with an empty title
W23 round 3: still 1 blocking. Push and file it, take it out, go on, or drop?
final check green on def5678: 412 tests
W17, W18 dropped. W17's worktree removed (2 commits, 0a1b2c3). W18's kept at ../app-worktrees/18: uncommitted changes in src/app.ts
W19 depends on W17: drop it too, or build it without W17?
```

## 5. Questions

Grill the user on a `needs-info` ticket right away, in the main session, while the loop goes on.

1. Read the ticket file on `origin/<base>`. The questions are its Questions section, each with its `Recommended:` answer. Look up anything the repo or the epic already answers instead of asking.
2. Ask them as `grilling.md` describes, recommended answers first, as one numbered list so one "yes" accepts them all. Do not block on the answer where the harness allows it. Restate the result and wait for the user to confirm before writing it.
3. Record the answers as `grilling.md` says, in a fresh worktree `<root>/tracking` detached at `origin/<base>`: acceptance criteria and Evidence edited, Questions emptied, `status: ready` when nothing is left, a Log line, and the epic edited if the spec changes. Commit `work: W<id> answers`, push with `git push origin HEAD:<base>`, and remove the worktree.
4. With no question left, put the ticket at the front of Runs. A no to `Build this?` drops it (step 4.7, Drop).
5. If the run would otherwise end with questions still out, ask once more and wait. If there is still no answer, leave the ticket `needs-info` with what was settled written down, and list it in the report.

## 6. Report

**Lessons first**, before writing the report. The contract's Lessons section has the line, the marks, and the command that finds the open ones.

1. Write down what the main session noticed and no subagent did: a correction the user or the reviews made twice, a review finding a check could catch, a step of a spkstack skill that misled the run. It goes in the Log of the ticket it came from: in its worktree's copy when it has one, committed `work: W<id> lesson`, else on `origin/<base>`. One about the whole run goes in the epic's Log, or with no epic in the last pushed ticket's. For those on `origin/<base>`: a fresh worktree `<root>/tracking` detached at `origin/<base>`, commit `work: run lessons`, push as below. Only if the user approved a queue in step 3. Usually there is nothing to write.
2. `git fetch origin`, run the contract's command, and keep the lines in this run's files: every ticket it took in at step 2 or added since, `done` and `dropped` ones included, and the epic. These are the lessons to list and ask about.

**Then the ideas**, only if the user approved a queue in step 3 and there are any: write their tickets as the contract's Scope of a run says, in a fresh worktree `<root>/tracking` detached at `origin/<base>`, in one commit `work: ideas from the run of W<id>`, `git push origin HEAD:<base>` (rebase, take the next free ids, and retry up to 3 times), and remove the worktree. They do not join the queue, the status line's count, or the epic.

Start with the status line, saying `Done` or `Not done`. Right under it, list what only the user can do, one line each with how to do it: answer a question, clear a `hold` in the ticket's worktree copy, decide on a stuck ticket. Leave the list out when there is nothing. Then, briefly:

- Pushed: each ticket with its commit range and round count, the ticket its left findings were filed as, and each workflow's CI result with the sha it ran on, read again just before the report as Push step 7 says. `cancelled` is not a result.
- Still open: each ticket with its worktree path, round count, and what is left (the `not fixed` reason, `hold`, the rare findings or round limit question), so a later run can adopt it.
- Flaky tests: each one met, with the ticket filed or already open for it, and the tickets that met it.
- Filed on the user's word during the run: each ticket. None: leave this out.
- Bugs filed on the way: each one with its ticket. None: leave this out.
- Ideas filed for later: each ticket with its title, on one line, with no question. Say once that they are not built in this session. None: leave this out.
- Dropped: each ticket, with the head sha of the commits removed with its worktree (git deletes them in time), or the path of a worktree kept for its uncommitted changes and the files that hold them. Tickets still blocked by a drop.
- Final check: green, with the commit it ran on and the commands, or what failed and what is left. Not run: why.
- Base branch: green, or what is left.
- Skipped, needs-info, blocked, not built (and why), unclear.
- Lessons: each open one as `W<id>, project: <text>` or `W<id>, spkstack: <text>`. One that is only in the worktree of a ticket not pushed is named as such, and not asked about: the run that pushes the ticket does. None: leave this out.
- Main checkout, read again just before the report: current with `origin/<base>`, or how many commits behind and why (not approved, or the reason it was left alone), and any commits of its own. Every manifest or lockfile this run changed, with its install command.
- Next: when the checkout is behind, how to bring it up to date: `git fetch origin && git merge --ff-only --no-overwrite-ignore origin/<base>` there, after what blocks it is settled (commit or put away the changes, move the file git named, switch to `<base>`). Not `git pull`: it can silently replace an ignored file and does not take that flag. In a checkout with no commits yet, give the contract's command for that state instead ("Moving a main checkout"): there this one replaces the file. With commits of its own, that command fails: say so, and leave how to join them to the user. When it is current, no such line. With tickets left, run `/spkstack:implement-todo` again once the list at the top is settled: it adopts parked tickets. If every ticket of an epic is `done` or `dropped`, say the epic can be marked `done`; do not mark it.

With an epic, and only if the user approved a queue in step 3, append the same report to its Log as a block headed `- <date> implement-todo:`, in a fresh worktree `<root>/tracking` detached at `origin/<base>`: commit `work: W<epic> run report`, push with `git push origin HEAD:<base>` (rebase and retry up to 3 times), and remove the worktree. Then update the main checkout as in step 4.5. If the push fails, tell the user and show the error. This push can cancel a run that was still going: if the report gave one as still going, wait once after the push as in 4.8, read it again, and tell the user the newer sha and its result, or that it is still going.

**Ask about the lessons**, once, as the last thing in the report message, after the push above so nothing is left to do while you wait. With no open lesson, ask nothing. It is an offer: it does not go in the status line and does not make the run `Not done`. Name only the kinds there are:

```
Turn these into fixes? Project lessons go to /spkstack:develop-skill, spkstack lessons to /spkstack:retro. Each shows you a table before it writes anything.
"yes" runs both. Name one kind, or some of the lessons, to run only those: the rest are marked dropped, unless you say "later" for them. "no" marks them dropped in a pushed work: commit, and they are not offered again. "later" leaves them open.
```

If the user asked for the main checkout to be left alone, add that develop-skill works in it and brings it up to date first.

- **Yes**, to all or some: first mark the ones they said no to. A yes to one kind or to some lines is a no to the rest, unless they say later. Then run `/spkstack:develop-skill` when a project lesson got a yes, and after it `/spkstack:retro` when a spkstack one did, with the Skill tool and the epic's id if there is one. They mark the lines they used or dropped.
- **No**: mark each one `dropped: user said no`, as the contract's Lessons section says.
- **Later**, or no answer: change nothing and do not ask again in this session. A later run that takes in the ticket offers them again, and `/spkstack:develop-skill` and `/spkstack:retro` find them whenever they are run.

When the push of the marks fails, say so and remove the `lessons` worktree all the same: the lines stay open.

Never run either skill without a yes.
