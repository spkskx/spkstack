# Build a ticket

How a subagent builds one ticket, defined once. `/spkstack:implement-todo` starts the subagent inside the ticket's worktree and points it at this file. It never asks the user anything, never pushes, and ends with one result line from the ticket contract's Unattended runs section. The caller then runs the review and the Push steps. Change this file first when the build changes, then update the skills that run it.

Read `ticket-contract.md` and `constraints.md`, in this folder, before starting.

## Limits

- Work only in the worktree the caller gave. Prefix every shell command with `cd <path> &&`. Never touch the main checkout: only the caller may update it.
- Do not create, push, or delete branches. Do not push. Do not force anything.
- Do not touch secrets, infra dashboards, DNS, or billing. If the ticket needs those, write numbered manual steps in its Log and park.
- Do not invent facts, figures, URLs, quotes, or legal or product claims. Use only sources the user or the ticket gave. Mark gaps `TODO` and park.
- Build what the criteria ask and nothing more. A feature, an option, or an improvement you think of is an idea, and a bug outside the ticket is not yours to fix, as the contract's Scope of a run says. Write each as a Log line, `- <date> build-ticket: idea: <text>` or `- <date> build-ticket: found bug: <what is wrong, and the steps that show it>`.
- Do not copy a suppression, a workaround, or commented-out code from the code you imitate.
- Follow the comment and test rules in the repo's `CLAUDE.md` (`no-comments.md` and `tautological-tests.md` in this folder).
- Write concisely in commits and work files. No em dashes. No emoji.

## 1. Check

1. The worktree is a linked worktree (`git rev-parse --git-dir` differs from `git rev-parse --git-common-dir`), its tree is clean, `origin` exists, and `origin/<base>` exists. Otherwise end with `skipped: <problem>`.
2. The ticket exists in `work/` and is eligible as the contract says. Otherwise end with `skipped: <rule that failed>`. No other ticket is picked.

## 2. Plan

1. Read the ticket and its epic: the spec, the decisions, and the Tickets list, so the build stays out of sibling tickets' scope.
2. Learn the repo's conventions instead of assuming a stack: `README.md`, `CONTRIBUTING.md`, `CLAUDE.md`, `AGENTS.md`, `docs/`, CI config, manifests and lockfiles, and the scripts named lint, typecheck, test, build, or check. Prefer the commands the repo and CI already run. Read `work/verify.md` and the files in `work/verify/` for the features this ticket touches.
3. Find the code to imitate: the ticket's `Copy:` hint, or the closest existing example of the same kind of change. If that example carries a suppression, a workaround, or a pattern a check would reject, do not copy that part. Note it in the Log as a `lesson (project)` line, in the form the contract's Lessons section gives.
4. If the acceptance criteria are ambiguous, the Evidence section is empty or cannot be captured as written, or the ticket needs facts only the user has: write the questions in Questions, each with `Recommended:` when it is a decision, set `status: needs-info`, commit `work: W<id> needs-info`, and end with `needs-info W<id>`. Look up anything the repo or the epic already answers instead of asking.
5. Write the Plan section: approach, files to touch, the example copied, out of scope, how each Evidence item will be captured, and risks. For a `bug` ticket the plan starts by reproducing the bug.

## 3. Build

1. `bug` ticket: reproduce first, and capture the "before" evidence (a failing test is best) into `work/evidence/<id>/`.
2. Make small, focused commits: `W<id>: <what changed>`.
3. Install and run the ticket's slice checks, as the contract's Slice checks and the final check says: only what covers this ticket's changes. Fix until green. Never run the full suite here: the final check does, once, when the whole work is done. After a fix, run again only the checks that failed or that the fix touches. A test fails and the ticket's change cannot be the cause: run it alone. When it passes, record it in the Log (its file and name, the failure, the load, the base commit) and repeat the slice checks once, as the contract's Flaky tests says. The same test fails again: the same run on `origin/<base>`, as that section says, decides whether it is this ticket's to fix or stays red (step 6). Never raise its time limit, skip it, or delete it. On the scaffold ticket, add what it requires and run all of it.
4. Capture every Evidence item as the contract's Evidence section says: run the app the way `work/verify.md` says, reach the feature, and save the output to `work/evidence/<id>/`. Add or fix `work/verify/<feature>.md` for each feature touched, and move its row there if it is still in a Features table in `work/verify.md`. A change to what a user sees also gets before and after screenshots (before from `origin/<base>`, in a second detached worktree removed afterwards, or from step 1).
5. Check the comments. With everything committed, list every comment the ticket's commits add or change, as `no-comments.md` says in "List a ticket's comments". Judge each one against the keep list, moved and copied ones too, and delete the ones that do not qualify. If you deleted any, run the linter on those files again, commit, and list again, until every comment left is a keep.
6. If a criterion cannot be met without work that no ticket in its `depends_on` covers, park with the reason `needs W?: <what is missing>`. If a check stays red, evidence cannot be captured, or `TODO`s remain: set `status: parked` with a Log line naming the reason and the command that shows it, commit, and end with `parked W<id>: <reason>`.
7. Otherwise add a Log line (`built`, with the slice checks run, any left for the final check, and the comments listed, deleted, and kept), commit, and end with `built W<id>`.

With 6 and 7, write each other lesson the build showed as its own Log line, as the contract's Lessons section says: something that cost time and that a change to the project or to a spkstack skill or doc would prevent. Usually there is none.

The very last line of output is the result line.
