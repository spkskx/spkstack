# Ticket contract

How spkstack tracks and lands work. Work is tracked in the repo, in a `work/` folder of Markdown files. There are no GitHub issues and no pull requests: built work is committed on top of the base branch and pushed straight to `origin`, once the push gate below passes.

`/spkstack:plan-implementation` writes epics and tickets. `/spkstack:implement-todo` builds, reviews, fixes, and pushes them: its subagents follow `build-ticket.md` and `fix-ticket.md`, and run `/spkstack:review`. `/spkstack:implement-idea` runs planning and implementing in a row. `/spkstack:spkmode` picks among them. `/spkstack:develop-skill` and `/spkstack:retro` turn lessons into skills and tickets. Where a correction should live is defined in `constraints.md`, and which model runs each kind of work in `models.md`. When an idea or a ticket needs the user's decisions, skills grill as `grilling.md` describes. Change this file first when the format changes, then update the skills.

## The work folder

```
work/
  README.md                 one paragraph: what this folder is, and a link to this contract
  verify.md                 how an agent runs and drives the app, and what cannot be run
  verify/login.md           one file per feature: how to reach it and what to capture
  0010-habit-tracker.md     an epic
  0011-scaffold.md          a ticket
  evidence/0011/            screenshots, recordings, and logs for ticket 11
```

- One file per epic or ticket: `work/<id>-<slug>.md`. `<id>` is zero-padded to 4 digits, `<slug>` is the title in short kebab-case.
- Ids are one sequence for epics and tickets. The next id is the highest id in `work/` on `origin/<base>` plus one, or 1 in an empty folder. An id is never reused. A ticket that will not be built keeps its file with `status: dropped`.
- Refer to an epic or ticket as `W<id>` with no padding (`W12`), in files, commit messages, and reports. Never write `#12`: GitHub links it to an issue or PR.
- Find work with grep, for example `grep -l '^status: ready' work/*.md`.
- `work/README.md` and `work/verify.md` are created by the first skill that writes to `work/` (usually `/spkstack:setup` or `/spkstack:plan-implementation`).

## Ticket file

```markdown
---
id: 12
kind: ticket
title: Add login
status: ready
epic: 10
type: feature
priority: p1
size: s
depends_on: [11]
hold: false
---

## Goal
<one or two sentences: what is true when this is done>

## Acceptance criteria
- <observable, testable statement>

## Evidence
- <what will convince the user it works, decided before the build>

## Out of scope
- <what this ticket does not do, and which ticket does it if any>

## Hints
- <files, modules, or approaches worth knowing; optional>
- Copy: <an existing file that shows the pattern to follow; optional>

## Plan

## Questions

## Adjustments

## Review

## Log
```

Frontmatter:

| Field | Values |
|---|---|
| `kind` | `ticket` |
| `status` | see Statuses |
| `epic` | the epic's id, or `none` |
| `type` | `bug`, `feature`, `engineering`, or `docs`. Exactly one |
| `priority` | `p0` (drop everything), `p1` (next up), `p2` (normal), `p3` (nice to have) |
| `size` | `s` (under half a day) or `m` (about a day). There is no `l`: a ticket that big gets split |
| `depends_on` | ids that must be `done` first, `[]` when none. Only for real ordering constraints |
| `hold` | `true` stops any skill from pushing the ticket's code. Building and fixing still happen. Only the user sets it back to `false`. For a ticket with a worktree, edit the worktree's copy |

Sections:

- **Acceptance criteria**: things a reviewer can check without asking the author. "Works well" is not one. Plain `- ` bullets, no checkboxes: the Review table is where each one is judged. Older tickets with `- [ ]` or `- [x]` criteria stay valid, ticked or not, and are not rewritten.
- **Evidence**: decided before the build, so the agent knows what to capture. One line per item: a test name and the command that runs it, a command and its expected output, a screenshot of a named screen in a named state, a recording of a flow, a performance trace. Prefer the cheapest item that convinces. A `bug` ticket always has one item that shows the bug before the fix and the same item after. How to capture is in Evidence below.
- **Hints**: a `Copy:` line names the existing code to imitate. Agents copy what they read, so point at a good example rather than describe one.
- **Plan**: written by the build (`build-ticket.md`) before it changes code. Empty until then.
- **Questions**: a numbered list, each a short question followed by `Recommended: <answer>` when it is a decision. Only while `status: needs-info`. Answers move into the acceptance criteria, and this section is emptied.
- **Adjustments**: change requests from the user, one checkbox each: `- [ ] <date>: <the user's words>`. Ticked by the skill that made the change: `- [x] <date>: <words> (done in <sha>)` or `(not made: <reason>)`. An unticked adjustment blocks the push.
- **Review**: the latest `/spkstack:review` table for this ticket, written by the skill that ran it, with the commit it reviewed.
- **Log**: one line per event, newest last: `- <YYYY-MM-DD> <skill>: <what happened> (<sha>)`. A lesson is a line of its own (see Lessons), and so is a flaky test (see Flaky tests).

Never invent facts, prices, URLs, or names. Mark gaps `TODO` and set `status: needs-info` with the question in Questions.

## Statuses

| Status | Meaning |
|---|---|
| `ready` | Can be built once every `depends_on` ticket is `done` |
| `needs-info` | Waiting on the user. The questions are in its Questions section |
| `parked` | Built but not pushed: the push gate failed. Its commits wait in its worktree (see Worktrees), and the Log says why. This status exists only in the worktree's copy of the file |
| `done` | Its commits are on `origin/<base>` |
| `dropped` | Will not be built, because the user said so. Its Log says why, and so does its epic |

An epic is `open`, `done`, or `dropped`. Skills never set an epic `done` or `dropped`: they say in their report when every ticket is `done` or `dropped`, and the user decides.

## Epic file

One file per idea. It is the spec.

```markdown
---
id: 10
kind: epic
title: Habit tracker
status: open
---

## Problem
## Users
## MVP scope
## Out of scope
## Approach
<architecture sketch, main data shapes, key flows; real files in an existing repo>
## Decisions
<one line each, settled while grilling the idea; `(assumed)` marks a recommendation taken without an answer>
## Phases
## Risks
## Open questions
<every TODO lives here>

## Tickets
- [ ] W11 Scaffold project and CI
- [ ] W12 <...>

## Log
```

The Tickets list holds the children in the order they should land. The skill that pushes a ticket ticks its line in the same push. A dropped ticket's line stays, unticked, with ` (dropped)` at the end. When the spec changes, edit the epic and add a Log line saying what changed. A run report (`implement-todo`) is appended to the epic's Log as a short block headed with the skill and the date.

## Sizing rule

One ticket is one push that can be verified on its own: it adds or changes a check, a test, or a visible behavior. Prefer vertical slices (a thin path through every layer) over horizontal layers (all models, then all endpoints, then all UI).

A repo is greenfield (empty) when it has no commits, or no files besides `README*`, `LICENSE*`, `.gitignore`, `CLAUDE.md`, and `work/`. Skills that need to know whether a repo is empty use this definition.

In a greenfield repo the first ticket is always the scaffold: project skeleton, the lint, typecheck, test, and build commands, a CI workflow that runs them on every push to the base branch, and a first `work/verify.md`, whose Drive section, for an app with a screen, names a screenshot command tried once on the skeleton (see Evidence). Every later ticket depends on it, so every build has real checks to run. A JS/TS scaffold ticket's Hints tell the build to make those from `/spkstack:setup`'s `profiles/typescript-skeleton.md` and `profiles/typescript.md`, and to add setup's `## spkstack` section to `CLAUDE.md`. The scaffold stays one ticket and one push, with no questions mid-run, so it also works unattended.

A flow with many states and transitions (payments, sync, retries, concurrent edits, permissions) or an intricate algorithm gets a model ticket before the tickets that build it, as `constraints.md` describes under Verification. Simple code does not.

## Eligibility

A ticket can be built unless any of these is true:

- Its `status` is not `ready`.
- A `depends_on` id is not `done`.
- It already has a worktree (`../<repo>-worktrees/<id>`) with commits that are not on `origin/<base>`: it is parked or being built. `/spkstack:implement-todo` adopts and fixes it, not a fresh build.

`hold: true` does not stop a build, only the push. Read status from `origin/<base>` (`git show origin/<base>:work/<file>`) after `git fetch origin`, not from a local checkout that may be behind. Which eligible ticket goes first is up to the skill that picks.

## Scope of a run

The approved queue is the scope, and it does not grow by itself. A run that keeps offering one more thing never ends, and a yes to a recommended button is not the user asking for a feature. What an agent finds or thinks of during a run is one of these:

| Found on the way | What happens |
|---|---|
| **A gap in the ticket**: a criterion or an adjustment it does not meet yet | Fixed in the ticket |
| **A blocker**: a queued ticket cannot meet its criteria without other work | The build or fix parks with `needs W?: <what is missing>` as the reason. The caller asks whether to add that work to the run. The only addition an agent may ask about |
| **A bug**: something already on `origin/<base>` that is wrong in normal use, with the steps that show it | Filed as a `bug` ticket without asking, unless an open one covers it. Not built in this run |
| **An idea**: a feature, an option, a better look, a wider version, a refactor, a bug only in rare use | Filed as a ticket at the end of the run, without asking. Not built in the session that filed it unless the user names it (below), and not asked about or recommended while the run goes on |

- In doubt between a bug and an idea, it is an idea. Something the app never promised to do is not a bug.
- Only the user's own words make new scope: they ask for it in chat without being offered it. Tickets another session files are not offered to the run either.
- When the user has to judge something (a look, a sound, a text), ask only whether it is good enough. Do not add a list of improvements to the question. If they say what is wrong, that is an adjustment.
- An idea's ticket: the ticket format above, `type: feature` (or `engineering`), `priority: p3`, `epic: none`, `status: needs-info`, with the question `Build this? Recommended: <yes or no, and why>` first in Questions, and a Log line `- <date> <skill>: idea, filed in the run of W<id>`. The status keeps it from being built before the user has said yes. At most five per run, the most useful ones, and none that an open or `dropped` ticket already covers.
- **Not in the same session**: no skill builds, grills, or suggests as next an idea's ticket in the session that filed it. A general yes ("continue", "do the rest", "build everything open") does not include it. Only the user naming that ticket and saying to build it now does, and that also answers its `Build this?`. The session keeps the ids it filed in its notes; when unsure, a ticket whose idea line has today's date counts as filed in this session.
- A no to `Build this?` sets the ticket `dropped`, with the user's words in its Log, so it is not asked again.

## Commits and pushes

- The base branch is the repo's default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, usually `origin/main`). There are no feature branches. Never create, push, or delete a remote branch.
- Builds and fixes commit in a linked worktree detached at `origin/<base>` (see Worktrees), and push with `git push origin HEAD:<base>`. Never force-push.
- Attended planning skills (`plan-implementation`, `develop-skill`, `retro`, `setup`) commit in the main checkout on the base branch, only when it is clean and not behind `origin/<base>`, and push with `git push origin <base>`. `retro` marks lessons from a worktree instead (see Lessons).
- Commit messages: `W12: <what changed>` for a ticket's code, `work: <what changed>` for a commit that touches only `work/`.
- Before every push: `git fetch origin`, then rebase onto `origin/<base>`. In a main checkout, only the way "Moving a main checkout" says (under Worktrees). If the rebase conflicts outside `work/` and the conflict cannot be resolved with confidence, `git rebase --abort` and park the ticket. If the rebase brought in new commits, run the slice checks again before pushing code (see Slice checks and the final check).
- A rejected push (something else was pushed first): fetch, rebase, check, and push again, up to 3 times. Then park.
- A commit that touches only `work/` (a new ticket, answered questions, a run report) skips the push gate. A commit that touches anything else needs it.
- Two attended skills change files outside `work/` after the user approved the exact change in chat: `setup` (`setup:` commits) and `develop-skill` (`skill:` commits). They run the slice checks of what they changed before pushing and skip the rest of the gate: there is no ticket to review.
- Unattended skills never push. They commit in their worktree and end with a result line. The skill that called them pushes, by the Push steps below.

## Push gate

A ticket's code reaches `origin/<base>` only when all of these hold for the head of its worktree, after the rebase:

- The ticket's slice checks pass locally (see Slice checks and the final check). A repo with no checks yet passes this line only for its scaffold ticket.
- `/spkstack:review W<id> --unattended`, run by an agent that did not write the code, ended with `review: pass`, or ended with `0 blocking` after fix round 2 or later and the user said yes to pushing with its rare findings (see Blocking and rare findings), or the user said to push at the round limit (see Round limit). A rebase keeps that result and that yes, unless conflicts outside `work/` were resolved: that needs a new review.
- Every Evidence item is captured in `work/evidence/<id>/` or named in the Log with its output, or the Log says why it cannot be (see Evidence).
- No unticked Adjustment.
- `hold: false`.
- In a repo that bumps a version on every change (its `CLAUDE.md`, `CONTRIBUTING.md`, or `README.md` says so), the version is above the version on `origin/<base>`.

A gate that fails sets `status: parked` in the worktree copy with a Log line naming every failed line, and pushes nothing.

### Blocking and rare findings

`review` marks each `not met` or `unclear` row as one of these:

- **blocking**: the criterion is not met in normal use, or something behaves worse than on `origin/<base>`, for any input. Data loss, security, and privacy findings always block, however rare the input. So do the Comments and Adjustments rows, and a row with one blocking finding among rare ones. When it cannot be told which one a finding is, it blocks.
- **rare**: the criterion is met in normal use, `origin/<base>` is no better, and only an unusual input or state, named in the row, breaks it. The Evidence row is rare only when all it lacks is a rare finding of another row.

Up to and including the review after fix round 1, the mark changes nothing: every such row needs a fix. From the review after fix round 2 on, a review with `0 blocking` no longer needs one by itself: `/spkstack:implement-todo` asks the user whether to push and file the rare findings as a ticket, unless the Log has their no.

- The yes covers the findings of that review, on the head it reviewed. A later commit that touches anything outside `work/`, except the version bump, ends it: the new head needs a new review, and a new yes if rare findings are left.
- It is written under the table in the ticket's Review: `Rare findings: pushed on the user's yes, <date>.` The other lines of the gate still apply.
- A no is a line in the ticket's Log, in its worktree: `- <YYYY-MM-DD> implement-todo: rare findings: the user said no to pushing with them, after fix round <n>`. It holds for every later review of the ticket, in a later run too: up to the round limit, each one that does not pass needs a fix, and the user is not asked again unless they bring it up. If they then say yes, delete the line.
- On a yes, the rare findings become one ticket, in the same push (Push step 5): the ticket format above, `type: bug`, `priority: p3`, `status: ready`, `epic: none`, one acceptance criterion per finding with the input that shows it, Evidence with each input before and after the fix, and Hints naming the ticket it came from.

### Round limit

Fix rounds do not go on without the user. When a ticket has had 3 fix rounds and still needs a fix, for a failed review, red checks, or anything but an adjustment the user added since, `/spkstack:implement-todo` starts no fix and asks the user what to do, with each finding's input, what happens, and what `origin/<base>` does. A no to rare findings does not lift this limit. The choices, the best one first as recommended:

- **Push and file**: not offered when a finding is about data loss, security, or privacy. It works as a yes to rare findings does, for all findings of that review: the same conditions end it, and they are filed as one ticket in the same push, `priority: p2` when one is blocking. The line under the Review table is `Open findings: pushed on the user's yes, <date>.`
- **Take the failing part out**: say exactly what goes, the smallest part that settles the finding, and what the ticket still does without it. The caller narrows or moves the criterion, if there is one, and files what was taken out as a ticket (`type` and `epic` of this one, `priority: p3`, `depends_on` this one). The user's words go in as an adjustment, which here may change the scope. It gets one fix round, then the same question again if it still fails.
- **Go on**: 2 more rounds, then the same question again. It also ends a `not fixed` that had the ticket stuck.
- **Drop** the ticket.

The answer is a line in the ticket's Log, so a later run keeps it: `- <YYYY-MM-DD> implement-todo: round limit: the user said <answer>, after fix round <n>`.

## Push steps

Any skill that pushes a ticket runs these, in the ticket's worktree:

1. `git fetch origin`, then `git rebase origin/<base>`. A conflict outside `work/`: if it cannot be resolved with confidence, `git rebase --abort`, park, stop. Resolved, it needs a new review before the push. A conflict only in `work/`: keep the worktree's copy of this ticket's file, with any lesson mark `origin/<base>` has (see Lessons), and both sides of anything else (two tickets ticking the same epic), then carry on with the review result it has.
2. Version rule: set the version one step above `origin/<base>`'s, if it is not already above, in a `W<id>: bump version` commit.
3. If the rebase brought new commits, or step 2 changed a file: run the slice checks. Red: go by Flaky tests. Still red: park, stop.
4. Check the push gate. Any line fails: park, stop.
5. Commit the ticket file (status `done`, Review, Log) and the epic's ticked line: `work: W<id> done`. On a yes to rare findings, or to a push at the round limit, the same commit adds their ticket with the next free id, and the Review's `Rare findings:` or `Open findings:` line ends with `Filed as W<new id>.` Back here after a rejected push: if `origin/<base>` now has a file with that id, give the filed ticket the next free one, in its file name, its `id`, and the Review.
6. `git push origin HEAD:<base>`. Rejected: back to step 1, at most 3 times, then park.
7. If the repo has CI: `gh run list --branch <base> --commit <full sha> --json workflowName,status,conclusion`. Each workflow that ran counts on its own.
   - A `cancelled` run is neither red nor green: a newer push usually stopped it. For that workflow, read the runs of the newest commit on `<base>` that contains the pushed one: `git fetch origin`, `gh run list --branch <base> --workflow <name> --limit 20 --json headSha,status,conclusion` (newest first), and take the first run that is not `cancelled` and whose `headSha` passes `git merge-base --is-ancestor <pushed sha> <headSha>`. The very newest commit may have no run of that workflow, when a path filter skipped it.
   - Record each workflow's result in the report with the sha it ran on: `CI green on cfabcb8 (own run cancelled), Native green on ebd7bd9`. A run still going is not waited on, except once after `implement-todo`'s run report: record it as still going, with its sha. No run that was not cancelled: record `no result`, never green or red.
   - `<base>` is red when any workflow's newest run that is not `cancelled` failed: `gh run list --branch <base> --limit 50 --json databaseId,workflowName,headSha,status,conclusion`. Ignore a workflow that was deleted from the repo. A red base branch is fixed first by `/spkstack:implement-todo` (a base fix, `fix-ticket.md`). A cancelled run never starts one.
8. Remove the worktree: `git worktree remove <path>`.

## Slice checks and the final check

While work is under way, only the slice that was just changed is tested. Everything is tested once, when the whole work is done. This keeps a run from paying for the full suite on every build, fix, and push.

**Slice checks** cover one ticket's changes, `git diff --name-only origin/<base>...HEAD` plus what is not committed yet. The build, the fix, and the Push steps run these and nothing wider:

- The formatter and the linter on the changed files.
- The type checker or the compiler as the repo runs it, when it cannot be limited to files.
- The tests the ticket adds or changes, and the tests that cover the changed code: what the runner's own option selects (`vitest related`, `jest --findRelatedTests`), else the changed packages and those that import them, else the test files of the changed modules.
- The ticket's Evidence items.

The commands are the `Slice` line under `### Checks` in the `## spkstack` section of `CLAUDE.md`, with the changed files or packages filled in. With no such line, narrow the full line's commands the same way. A command that cannot be narrowed and is slow waits for the final check: name it in the Log. A change to what every test depends on (the test setup, a lockfile, a compiler or lint config) still gets only the slice checks it can select, and the Log says the final check has to cover it. The scaffold ticket is the one exception: its slice is every check it adds.

**The full checks** are the `Full` line under `### Checks`, or else what CI runs. An older section with one line, `Run before every push: ...`, gives the full line: it does not ask for a full run on every push.

**The final check** is one run of the full checks for all the work of a run, a single ticket or a whole queue, by the main session of `/spkstack:implement-todo` when nothing is left to build, fix, or push:

1. `git fetch origin`, then a worktree `../<repo>-worktrees/base` detached at `origin/<base>`, with its dependencies installed.
2. Run the full checks there, through `checks-lock.pl` (see One full check run at a time).
3. Run each Evidence command of the tickets pushed in this run that the full line does not cover, such as an end-to-end flow. Screenshots are not taken again.
4. Green: remove the worktree. The result holds for that commit, and for later ones that touch only `work/`.
5. Red: go by Flaky tests, then a base fix (`fix-ticket.md`), and steps 2 and 3 again on the fixed head, before it is pushed.

A run that pushed nothing outside `work/` has no final check. CI, where the repo has it, still runs on every push.

## One full check run at a time

Full check runs in one repo take turns, across worktrees and sessions: side by side they slow each other down and fail on time limits. Every run of the full checks goes through `checks-lock.pl`, in this folder: the final check, the base fix after a red one, a scaffold ticket's, and a comparison run of the full line. Run it from the worktree:

```
perl <absolute path of this folder>/checks-lock.pl sh -c '<the full checks line>'
```

Write a single quote inside the line as `'\''`.

Slice checks do not need it.

- It waits for the lock in the repo's common git directory (`git rev-parse --git-common-dir`), runs the command, and exits with the command's exit code. While it waits, it prints once per holder which worktree holds the lock and since when, and what to do if that run started this call.
- The wait has no limit and can be as long as every run ahead of it. Run it in the background, or with a time limit that covers the wait and the checks. A run that is waiting is not stuck, unless it waits on the run that started it (below): do not start a second one or go around it.
- INT, TERM, or HUP to the script stops the command and everything it started in its process group, then frees the lock. A command that has not stopped after about 10 seconds is killed. `kill -9` of the script does the same through a watchdog process, so the next run starts only once the old command is gone. If the watchdog is killed with it, the command may run on without the lock.
- The kernel holds the lock and drops it when its processes end, so a stale lock cannot exist. Never delete or edit `spkstack-checks.lock`: its text names the holder in the waiting message, and decides whether a call inside a run skips the lock. A server or daemon the checks leave behind does not hold it.
- A suspended script (Ctrl-Z, SIGSTOP) keeps the lock until it is resumed or killed. The waiting message gives its pid.
- A call inside a run of the same repo runs its command at once, under the lock the outer run holds: its `SPKSTACK_CHECKS_LOCK` is the line in the lock file. A checks line that clears the environment (`env -i`, some task runners and sandboxes) must pass the variable on: `env -i SPKSTACK_CHECKS_LOCK="$SPKSTACK_CHECKS_LOCK" ...`. Without it, the call waits on its own run, which never ends by itself when it waits for that call, and prints this cause: stop the call and pass the variable on. Let the outer run wait for a nested call: one left in the background can outlast the lock. A process left over from a run that ended waits like any other call.
- Exit code 125 means it could not lock and the command did not run. It needs `git`, `perl` (part of macOS, and installed with git on most Linux systems), and a file system with `flock`. Where it cannot run (no `perl`, plain Windows, a read-only git directory), run the checks without it, one full run at a time in this session, and say so in the ticket's Log or the report.

## Flaky tests

A test that fails in a check run, slice or full, passes alone, and was not broken by the ticket is flaky. It gets a `bug` ticket the first time it is seen, so later tickets do not pay for it again. The build, the fix, and the main session in the Push steps or a base push take every test that failed in a red run through this:

1. Right after the red run, read the load (`uptime`, and the number of cores) and the base commit the run was on: `git merge-base origin/<base> HEAD`.
2. **Rule the ticket out.** Read all its changes (`git diff <base commit>`, and untracked files). It is a normal red check, even if it passes alone, when they touch the test or what it runs or reads, or when something they add to the run, a new test included, could reach it: a file, row, port, environment value, or process it leaves behind, or heavy load. So is a test the ticket is about, one CI failed on in a base fix, and any you cannot rule out.
3. Run that test alone, or its file when the runner cannot pick one test. This needs no lock. It fails: a normal red check.
4. It passes, even if only on what the red run left behind: write this line in the ticket's Log before going on, one per test:

   ```
   - <YYYY-MM-DD> <skill>: flaky test `<file>` > `<test name>`: <the failure, as the run printed it>. Passes alone. Load <the three averages>, <n> cores. Base <sha>
   ```

   When the file is the test, leave out ``> `<test name>` ``.
5. Fix the normal red checks, if any. Then run the same checks once more, full ones through `checks-lock.pl`:
   - Green: go on. The line stays.
   - The same test fails again, in this run or a later one of the same build, fix, or push: run the same checks on `origin/<base>`, in a detached worktree `../<repo>-worktrees/<id>-base` removed afterwards. It fails there too: end the line with `Fails on origin/<base> too`. The checks stay red: park. It passes there: the ticket may have broken it. Delete the line and treat it as a normal red check. A real flake can lose its line this way: the next ticket that meets it records it again.
   - Another flaky test fails instead: write its line too. The checks stay red: park, with no third run.

A base fix or push has no Log: the line goes in the fix's commit message. A flaky test that fails on `origin/<base>` too does not hold up that push. In the final check, "the ticket" is all the work this run pushed: compare with the commit `<base>` was at before it. With no commit to hold the line, the main session files the ticket straight from it. When a flaky test is all that is red, after the one repeat, the final check counts as green except for that test, and the report names it.

Never get past a flaky test by raising its time limit, skipping it, deleting it, adding a retry, or running until it is green. Its own ticket fixes it.

`/spkstack:implement-todo` files the tickets (its step 4.2). It finds the lines in a worktree with the command below, and marks each one it handled with the ticket for that test, ``flaky test (W<id>) `<file>` ``, so it no longer matches:

```
git diff origin/<base>...HEAD -- ':(top,glob)work/*.md' | grep -E '^\+- [0-9-]+ [a-z-]+: flaky test `'
```

## Evidence

An agent that cannot observe the running software cannot tell a good theory from a plausible mistake. So every ticket names its evidence before the build, and the build captures it.

The verify map is what an agent reads before capturing. `work/verify.md` holds what every feature shares:

```markdown
# Verify

## Run
<the command that starts the app, the URL or port, anything it needs (env vars, a seeded database, a device)>

## Drive
<the tool that drives it: a CLI, Playwright, the simulator, curl, the browser pane>
<for an app with a screen: the command or tool that writes a `.png` to a given path, tried once, for example `playwright screenshot http://localhost:5173 /tmp/shot.png`>

## Limits
<what cannot be run here, and why>
```

For an app with a screen, Drive always names the command or tool that writes a `.png` to a given path. A browser pane that only shows the page is not enough: evidence is a file. Whoever writes Drive starts the app, runs that command once, and looks at the image before writing it down, runnable as written. When none works, Limits says so, with what was tried and how it failed.

Each feature has its own file, `work/verify/<feature>.md`, named after the feature in short kebab-case, so two builds that touch different features never edit the same file:

```markdown
# Login

## How to reach it
`/login`, sign in as the seeded user

## What to capture
screenshot after sign-in
```

- The build reads `work/verify.md` and the files of the features it touches before capturing, and adds or fixes the file of every feature it touched, in the same push. `ls work/verify/` is the list of features: do not keep one in `work/verify.md`. Every run leaves the map a little better, so later agents do not wander.
- An older repo may still have a `## Features` table in `work/verify.md`. Its rows stay valid. A build moves each row it touches into that feature's file and deletes it from the table, leaves the other rows alone, and never adds a row. The build that moves the last row deletes the section. A rebase conflict in the table: delete every row either side moved.
- Evidence goes in `work/evidence/<id>/`: text output as `.txt`, screenshots as `.png`, flows as `.gif`. Before and after shots are named `before-<state>.png` and `after-<state>.png`. Keep each file under 1 MB. No mp4. No made-up or placeholder images.
- A test name and its passing run count as evidence, and are usually the cheapest. A change to what a user sees, or how they move through the app, also needs a screenshot or a GIF.
- With no way to run the app (missing secrets, a device, a service) or no capture tool, the Log says which and why. That is a stated reason, not a pass: `review` judges whether it is enough.

## Adjustments

An adjustment is a change the user asks for on a ticket that is not `done`: a line in its Adjustments section. The user adds it by hand, or a skill adds it for them, quoting their words unchanged.

- The fix (`fix-ticket.md`) treats an unticked adjustment as work. It makes the change when it fits the ticket, and ticks the line with the commit, or with why it was not made.
- An adjustment that changes the ticket's scope is not made, except one the user chose at the round limit. The fix ticks it with that reason and the result is `not fixed`, so the user decides.
- A change to a `done` ticket is a new ticket.

## Lessons

A lesson is something that cost time or a correction, and that a change to the project or to spkstack would prevent next time. The build, the fix, and the main session of `/spkstack:implement-todo` write it when they notice it, as its own line in a Log, never inside another line:

```
- <YYYY-MM-DD> <skill>: lesson (project): <text>
- <YYYY-MM-DD> <skill>: lesson (spkstack): <text>
```

`project` is about this repo: its code, checks, docs, or own skills. `spkstack` is about a spkstack skill or doc. `<skill>` is the writer: `build-ticket`, `fix-ticket`, or `implement-todo`. The text says what happened and where, on one line, so it makes sense without the ticket.

**Marks.** A line is open until a mark is added inside its brackets. The rest of the line stays as it is:

```
- 2026-12-23 build-ticket: lesson (project, used: skill release-notes): <text>
- 2026-12-23 build-ticket: lesson (project, used: W31): <text>
- 2026-12-23 fix-ticket: lesson (spkstack, used: spkstack W40): <text>
- 2026-12-23 implement-todo: lesson (project, dropped: one-off): <text>
```

`used` names what it became, `dropped` says why in a few words. A lesson filed under the wrong kind is not marked: `project` and `spkstack` are swapped, and it stays open.

**Find the open ones**, after `git fetch origin`:

```
git grep -nE '^- [0-9]{4}-[0-9]{2}-[0-9]{2} [a-z-]+: lesson \((project|spkstack)\): ' origin/<base> -- ':(top,glob)work/*.md'
```

A marked line does not match. Neither does an older free-form one ("lesson for `/spkstack:develop-skill`: ..."): those do not count, are never offered, and are not rewritten. Anything that quotes a lesson elsewhere in `work/*.md`, such as a run report, writes it in another shape, so it is not counted twice.

**Who marks.** `/spkstack:implement-todo` offers the open lessons of its run at the end, and marks the ones the user says no to. `/spkstack:develop-skill` marks the `project` ones it used or dropped, and `/spkstack:retro` the `spkstack` ones. When the user said yes to some lines and later to others, the skill that runs on that yes takes only the lines with a yes: the others get no row and no mark. Only lines on `origin/<base>` are offered or marked: a lesson in the worktree of a ticket that is not pushed waits for the run that pushes it.

**How to mark.** `develop-skill` marks in the main checkout, in the push it makes anyway. The other two use a fresh worktree `../<repo>-worktrees/lessons` detached at `origin/<base>`, so it does not matter whether the main checkout is dirty or behind: change the lines, commit `work: mark lessons`, `git push origin HEAD:<base>` (rebase and retry up to 3 times), remove the worktree, after a failed push too. If the push fails, say so: the lines stay open.

## Worktrees

Builds and fixes run in a linked git worktree, so the main checkout is not touched while the run goes on, with the one exception below.

- Path: `../<repo>-worktrees/<id>`, relative to the main checkout's root. `<repo>` is the repository's directory name, `<id>` the ticket's id. A fix to the base branch itself uses `../<repo>-worktrees/base`.
- The caller creates it, from the main checkout, after `git fetch origin`: `git worktree add --detach <path> origin/<base>`. A worktree left by an earlier run is reused: it holds the parked commits.
- Subagents do not keep `cd` between commands. The caller's prompt gives the path and says to prefix every command with `cd <path> &&`.
- A skill knows it is in a linked worktree when `git rev-parse --git-dir` differs from `git rev-parse --git-common-dir`. Inside one it never checks out a branch.
- The worktree is removed after its push (Push steps 8), or when the run made no commits worth keeping. A parked worktree is kept until `implement-todo` pushes it or the user drops the ticket.
- A dropped ticket's worktree is removed, its unpushed commits with it, when `git status --porcelain` prints nothing there and the user was told about those commits. With uncommitted changes it is kept and named in the report. No later run adopts it.
- **The one exception**: with the user's yes at the queue approval, the main session of `/spkstack:implement-todo` brings the main checkout up to date after its pushes (its step 4.5), as "Moving a main checkout" below says for one that is only behind. The state is checked right before each update. Anything else leaves it as it is, and the user is told why. Never by a subagent.
- Without that yes, or when an update was not possible, the main checkout falls behind `origin/<base>` as work is pushed. Skills say so in their report, with how to bring it up to date.

### Moving a main checkout

A main checkout holds git-ignored files that exist nowhere else, such as a local `.env`. A pull, a plain fast-forward, a rebase, and a reset all replace or delete one without a word when the new commits have something at its path, and `git status` does not show it. So every skill moves a main checkout to new commits in one of these two ways only, and only while it is on the base branch, clean, and with no merge or rebase in progress.

**Only behind, or no commits yet while `origin/<base>` has some**: `git fetch origin`, then look at `git rev-parse --verify HEAD`. The two states need different commands:

- It prints a commit: `git merge --ff-only --no-overwrite-ignore origin/<base>`.
- It fails, so the checkout has no commits: `git checkout --no-overwrite-ignore -B <base> origin/<base>`. Never the merge: there it ignores the flag and replaces the file.

**With a commit of its own**, when `origin/<base>` moved before an attended skill's push:

1. `git fetch origin`, and note `git rev-parse HEAD` as `<old>`. `git worktree add --detach ../<repo>-worktrees/rebase <old>`. If that path exists, an interrupted run left it or another session uses it, and it may hold commits that are nowhere else: leave it as it is, name it to the user, and use `rebase-2` (or the next free number) here.
2. In that worktree: `git rebase origin/<base>`, and note its `git rev-parse HEAD` as `<new>`. On a conflict that cannot be resolved with confidence: `git rebase --abort`, remove the worktree, stop, and report the local commit.
3. In the main checkout, still clean, on `<base>`, and at `<old>`: `git checkout --no-overwrite-ignore -B <base> <new>`. It moves the branch to the rebased commits, or changes nothing.
4. Remove the worktree, whether step 3 worked or not.
5. It moved: run the slice checks if a commit touches anything outside `work/`, then `git push origin <base>`. Rejected: from 1 again, as often as the skill says.

**Git refuses**, in either way, when an ignored or untracked file is in the way. Nothing changed. Stop, push nothing, and tell the user which file git named, that it is as it was, and, when there is one, that `<old>` is a local commit not pushed yet. Never move, delete, or copy over that file, drop the flag, or push from the worktree instead. Once the user says it is out of the way, do the same again from `git fetch origin`.

## Unattended runs

`/spkstack:implement-todo` runs three things on one ticket in subagents, without anyone answering questions mid-run: the build (`build-ticket.md`), the review (`/spkstack:review W<id> --unattended`), and the fix (`fix-ticket.md`). The caller must already have the user's approval for the whole run. These runs commit in the worktree and never push.

### Build (`build-ticket.md`)

At every point where it would stop and ask, it does this instead:

| Situation | Action | Result |
|---|---|---|
| No ticket given | Nothing | `skipped: no ticket` |
| Not a git checkout, no `origin` remote, dirty tree, base branch missing on the remote, not inside a linked worktree | Nothing | `skipped: <problem>` |
| Ticket is not eligible | Nothing. No other ticket is picked | `skipped: <rule that failed>` |
| Acceptance criteria are ambiguous, or the ticket needs facts only the user can supply | Write the questions in Questions, each with `Recommended:` when it is a decision, set `status: needs-info`, commit `work: W<id> needs-info`. No code | `needs-info W<id>` |
| A check stays red (after the one repeat a flaky test gets), evidence cannot be captured, or `TODO`s remain | Commit what was built, set `status: parked` with the reason in the Log | `parked W<id>: <reason>` |
| Built, slice checks green, evidence captured | Commit, with the Plan and Log filled in | `built W<id>` |

The last line of output is exactly one of:

```
built W<id>
parked W<id>: <reason on one line>
needs-info W<id>
skipped: <reason on one line>
```

The caller then runs `review` on a `built` ticket and the Push steps on a pass (or on the user's yes to rare findings or at the round limit), pushes the commit of a `needs-info` ticket (it touches only `work/`, so no gate), and keeps the worktree of a `parked` one.

### review (`W<id> --unattended`)

Needs a ticket. Reviews the commits in the current worktree that are not on `origin/<base>` (or, for a `done` ticket, the commits whose message starts `W<id>:`), never asks, writes nothing, and ends with one of:

```
review: pass
review: fail <n> not met (<b> blocking, <r> rare)
```

`review: pass` means every acceptance criterion, and every other row (Evidence, Comments, Adjustments, and any the review added), is `met`. `<n>` counts `not met` and `unclear` rows, `<b>` and `<r>` those marked blocking and rare (see Push gate), so `<n>` is their sum. If a prerequisite fails (no ticket, no acceptance criteria, no commits to review), report the error and do not emit `review: pass`.

### Fix (`fix-ticket.md`, on a ticket or on the base)

Works one parked ticket in its worktree, or a red base branch in `../<repo>-worktrees/base`. Never asks, never pushes, keeps the fix's hard limits, and ends with one of:

```
fixed W<id>
nothing to do W<id>
not fixed W<id>: <reason on one line>
```

For the base, the lines read `fixed base`, `nothing to do base`, `not fixed base: <reason>`.

- `fixed`: there was work (red checks, a failed review, unticked adjustments, a rebase conflict, a version not above the base) and all of it is committed in the worktree. The caller reviews again and pushes.
- `nothing to do`: none of that holds. Nothing was committed.
- `not fixed`: anything is left, even after partial fixes. The reason names what is left, including each review criterion not met and each adjustment not made. A finding the user said yes to pushing with is not left work.
