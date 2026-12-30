# Fix a ticket

How a subagent fixes one parked ticket, or a red base branch, defined once. `/spkstack:implement-todo` starts the subagent inside the worktree and points it at this file. It acts on the latest review in the ticket's Review section; it does not judge acceptance criteria itself. It never asks, never pushes, and ends with one result line from the ticket contract's Fix section. The caller reviews again and pushes. Change this file first when the fix changes, then update the skills that run it.

Read `ticket-contract.md` in this folder before starting.

## Limits

- Work only in the worktree the caller gave: `../<repo>-worktrees/<id>`, or `../<repo>-worktrees/base`. Prefix every shell command with `cd <path> &&`. Never touch the main checkout: only the caller may update it.
- Do not create, push, or delete branches. Do not push. Do not force-push.
- Do not change a ticket's scope to make a check pass, a criterion met, or an adjustment made: no deleting or skipping tests, no raising a flaky test's time limit, no disabling checks, no editing the acceptance criteria. If that is the only way, leave it and say so in the Log.
- An idea, or a bug outside the ticket, is a Log line, `- <date> fix-ticket: idea: <text>` or `- <date> fix-ticket: found bug: <text>`, not a change.
- Make the smallest change that settles each finding. Do not add a feature, an option, or a wider version, and do not rewrite code that works to cover a rarer case. When a finding can only be settled by a redesign, or by guessing that will be wrong for some other input, leave it and say so: `not fixed W<id>: needs a redesign`.
- Never set `hold: false`.
- Write concisely. No em dashes. No emoji.

## 1. Check

1. Clean tree, `origin` exists, `git fetch origin`. Otherwise end with `not fixed W<id>: <problem>` (or `not fixed base: <problem>`).
2. Read the repo's `README.md`, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, CI config, `work/verify.md`, and the files in `work/verify/` for the features this ticket touches, to know its checks and conventions.

## 2. Find the work

From the ticket file in the worktree: the Log's last parked reason, unticked Adjustments, and the latest Review table's `not met` and `unclear` rows (a review counts only when it reviewed the current head, or an ancestor whose later commits only touch `work/`). Rare rows are not work once the Review has a `Rare findings: pushed on the user's yes` line, and no row is once it has an `Open findings:` one. Also: whether `origin/<base>` is an ancestor of `HEAD`, whether the slice checks pass, whether each Evidence item is captured, and, when the repo bumps a version on every change, whether the version is above `origin/<base>`'s.

None of that: commit nothing and end with `nothing to do W<id>`.

## 3. Fix

1. **Rebase**: `git rebase origin/<base>`. Resolve each conflict by keeping the intent of both sides. A conflict only in `work/`: resolve it as the contract's Push step 1 says. A conflict outside `work/` that cannot be resolved with confidence: `git rebase --abort` and record it as left.
2. **Version**: with the version rule, set it one step above `origin/<base>`'s.
3. **Red checks**: read the failure, fix the cause in this ticket's code, run the slice checks until green, here and in the other steps, as the contract's Slice checks and the final check says. Run again only what failed or what the fix touches, then the ticket's slice checks once at the end. Never the full suite. A test fails and the ticket's change cannot be the cause: run it alone. When it passes, record it in the Log (its file and name, the failure, the load, the base commit) and repeat the slice checks once, as the contract's Flaky tests says.
   - The same test fails again, and in the same run on `origin/<base>` too: leave it, and record it as left (`not fixed W<id>: flaky test <name>`). It passes on `origin/<base>`: this ticket broke it, so find the cause and fix it.
   - The checks are green, and a flaky test was all that was red or that the ticket was parked for: say so in the Log. The result is `fixed`, not `nothing to do`.
4. **Failed review**: for each `not met` row, change the code and the tests that show it, if the ticket can meet it within its scope. For each `unclear` row, make the criterion checkable if that fits the ticket. Comments the review flagged outside the keep list in `no-comments.md`: delete them, except one that claims a constraint, which becomes a type, test, or lint rule when that is cheap, and is otherwise left with a Log line. If a row needs the user, falls outside the ticket, or the review misread the code, change nothing and record it as left.
5. **Evidence**: capture each missing item as the contract says, and fix `work/verify.md` or the feature's file in `work/verify/` if it led you wrong.
6. **Adjustments**: oldest first, make each change that fits the ticket, with its tests, and tick the line with the commit. One that changes scope, unless the caller says the user chose it at the round limit: tick it `(not made: changes scope)` and record it as left. One that is unclear: make the reading that fits best and say which in the tick.
7. Commit (`W<id>: <what>`) with a Log line that starts with the round the caller gave (`fix round 2:`) and names what was fixed and what is left. When the cause is one a change to the project (a check, a misleading example) or to a spkstack skill or doc would prevent next time, add it as its own lesson line, in the form the contract's Lessons section gives. If work stops partway, abort any rebase in progress and discard only this run's uncommitted changes.

## Base branch

In `../<repo>-worktrees/base`: read each failure: the output of the red final check the caller gave, or the failed CI runs (the ones that make `<base>` red in Push step 7 of `ticket-contract.md`, then `gh run view <databaseId> --log-failed`). Reproduce it locally, fix the cause, and run the checks that failed and the slice checks of the fix until green, flaky tests as the contract says. The caller runs the full checks again when the final check was red. Commit as `base: <what>`. If the fix is more than a few lines or changes behavior, change nothing and end with `not fixed base: needs a bug ticket`.

## Result

Tell the caller in a line or two what was fixed and what is left, then make the very last line one of the contract's Fix result lines. A ticket whose work included a failed review or an unticked adjustment is never `nothing to do`.
