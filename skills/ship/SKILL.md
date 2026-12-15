---
name: ship
description: Get parked tickets onto main in one pass: rebase each onto the base branch, fix red checks, meet the criteria a failed review left, make unticked adjustments, capture missing evidence, then review and push. Also fixes a red base branch. Use when the user wants to ship the epic, get parked work onto main, fix a ticket that failed its gate, make the adjustments they asked for, or fix CI that went red on main.
argument-hint: "[W<epic> | W<id> ...] | --base | W<id> --unattended | --base --unattended"
compatibility: Requires git and subagents. The GitHub CLI (gh) is used only to read CI results. Run from the main checkout of a git repository with an origin remote.
---

# ship

One pass over parked work. A ticket is parked when its build is committed in its worktree but the push gate failed: a red check, a failed review, missing evidence, an unticked adjustment, a rebase conflict, a rejected push, or `hold`. For each, in turn: fix what failed, have an agent that did not write the code review it, and push it to the base branch. `--base` does the same for a red CI run on the base branch itself. One approval up front covers the pass. No GitHub issues or pull requests.

Read the spkstack ticket contract once at the start: `../../docs/ticket-contract.md`, relative to this skill's base directory. Ship acts on the verdicts of the latest review in each ticket's Review section; it does not judge acceptance criteria itself.

Arguments (may be empty): $ARGUMENTS

- `--unattended` with `W<id>` or `--base`: unattended mode (below).
- `W<epic>`: the parked tickets of that epic. `W<id> ...`: those tickets. `--base`: the base branch only. Nothing: every parked ticket, and the base branch if its latest CI run is red.

## Hard limits

- Do not create, push, or delete branches. Do not open issues or pull requests. Do not force-push.
- Push only through the contract's Push steps, after the push gate passes. In unattended mode, never push.
- Do nothing outward-facing (pushes) before the user approves the table in step 2. With `--unattended`, the caller's approval stands in for it.
- Work only in worktrees: `../<repo>-worktrees/<id>`, or `../<repo>-worktrees/base` for `--base`. Never change the main checkout's working tree.
- Do not change a ticket's scope to make a check pass, a criterion met, or an adjustment made: no deleting or skipping tests, no disabling checks, no editing the acceptance criteria. If that is the only way, leave it and say so in the ticket's Log.
- Never set `hold: false`. Only the user clears a hold.
- One ticket at a time.
- Write concisely. No em dashes. No emoji.

## Unattended mode

For another skill that runs this one on a single ticket without a user in the loop, such as `/spkstack:autopilot`. Follow the contract's ship subsection under Unattended runs. The caller made the worktree and runs this skill inside it.

1. Run step 1. If a check fails, do nothing else and end with `not fixed W<id>: <check>` (or `not fixed base: <check>`).
2. Gather step 2's state for this ticket only. If there is no work, commit nothing and end with `nothing to do W<id>`.
3. Run step 3 on this ticket only, never asking. Skip 3.7 and 3.8 (review and push): the caller does them. Where step 3 would leave something for the user, record it as left.
4. If work stops partway, `git rebase --abort` or `git merge --abort` any operation in progress and discard only this run's uncommitted changes. The tree must be clean.
5. Tell the caller in a line or two what was fixed and what is left, then make the very last line of output exactly one of the contract's result lines. A ticket whose work included a failed review or an unticked adjustment is never `nothing to do`.

## 1. Preflight

1. Git checkout, `origin` exists, the base branch (`git symbolic-ref --short refs/remotes/origin/HEAD`), `git fetch origin`. Attended: from the main checkout, with a clean tree. Unattended: inside the worktree the caller gave, with a clean tree.
2. Read the repo's `README.md`, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, CI config, and `work/verify.md` once, to know its checks and conventions (for example, a version bump on every change).

## 2. Find the work and approve

Parked tickets: each entry of `git worktree list --porcelain` under `../<repo>-worktrees/` whose name is a ticket id and that has commits not on `origin/<base>` (`git -C <path> log --oneline origin/<base>..HEAD`). Keep those the arguments name. A worktree with no commits beyond `origin/<base>` is stale: offer to remove it.

For each, gather from the worktree:

- Its ticket file: `status`, `hold`, the Log's last parked reason, unticked Adjustments, the latest Review table's `not met` and `unclear` rows (a review counts only when it reviewed the current head or an ancestor whose later commits are only `work/` changes).
- Behind or conflicting: `git -C <path> merge-tree --write-tree origin/<base> HEAD` reports conflicts. Behind when `origin/<base>` is not an ancestor of `HEAD`.
- Checks: run them, or read the last result from the Log if the head has not changed since.
- Evidence: each Evidence item captured or not.
- Version: only when the repo bumps a version on every change. Whether the ticket's version is above `origin/<base>`'s.

The base branch, with `--base` or no arguments: `gh run list --branch <base> --limit 1 --json headSha,status,conclusion,databaseId`. Red when the latest completed run failed.

Attended: show the table, then ask once:

| Ticket | Worktree | Checks | Review | Evidence | Adjustments | Behind | Hold | Plan |
|---|---|---|---|---|---|---|---|---|
| W12 | ../app-worktrees/12 | failing: test | 1 not met | missing 1 | 1 | yes | no | rebase, fix test, meet 1 criterion, capture 1, make 1 adjustment, review, push |
| W14 | ../app-worktrees/14 | passing | pass | done | 0 | no | yes | nothing until you clear hold |
| base | ../app-worktrees/base | failing: lint | - | - | - | - | - | fix lint, review, push |

Say what approval covers: for each row with work, ship rebases onto `origin/<base>`, adds fix commits in the worktree, has a fresh agent review it, and pushes to `<base>` when the push gate passes. The worktree of a pushed ticket is removed. If the user drops rows, show the table again and ask again. If nothing has work, go to step 4.

## 3. Work each ticket

For each approved row, in order, inside its worktree (`cd <path> &&` before every command):

1. **Rebase**: `git rebase origin/<base>`. Resolve each conflict by keeping the intent of both sides and the repo's conventions. A conflict only in `work/`: keep the worktree's copy of this ticket's file, and both sides of anything else (two tickets ticking the same epic). If a code conflict cannot be resolved with confidence, `git rebase --abort` and record it as left.
2. **Version**: with the version rule, set the version one step above `origin/<base>`'s if it is not above.
3. **Red checks**: read the failure, fix the cause in this ticket's code, and run the repo's checks until green.
4. **Failed review**: for each `not met` row, read the full criterion and the review's evidence. If the ticket can meet it within its scope, change the code and the tests that show it. For each `unclear` row, make the criterion checkable (a test, a clearer name, a captured evidence item) if that fits the ticket. If a criterion needs the user, falls outside the ticket, or the review misread the code, change nothing and record it as left with the reason.
5. **Evidence**: capture each missing item as the contract's Evidence section says, reading `work/verify.md`, and fix the map's row if it led you wrong.
6. **Adjustments**: for each unticked line, oldest first, make the change when it fits the ticket, with the tests that show it, and tick the line with the commit. If it changes the ticket's scope, tick it `(not made: changes scope)` and record it as left. If it is unclear, make the reading that fits the ticket best and say which in the tick.
7. Commit with clear messages (`W<id>: <what>`), and a Log line naming what was fixed and what is left. Then spawn a fresh subagent (Agent tool, `general-purpose`) that did not write the fixes: in the worktree `<path>`, run `/spkstack:review W<id> --unattended` with the Skill tool, prefix every shell command with `cd <path> &&`, and reply with the table and the last line. Write the table into the Review section and commit.
8. If anything is left, the review failed, or `hold: true`: keep `status: parked` with a Log line naming every reason, commit, and move on. Otherwise run the contract's Push steps.
9. Tell the user one line, for example `W12: rebased, fixed test, 1 adjustment, pushed abc1234 (1 of 3)`.

**Base branch**: create `../<repo>-worktrees/base` detached at `origin/<base>` (or reuse it). Read the failed run (`gh run view <id> --log-failed`), reproduce it locally, fix the cause, and run the checks until green. Commit as `base: <what>`. Review is not needed (there is no ticket), but the checks are. Then fetch, rebase, push with `git push origin HEAD:<base>`, and remove the worktree. If the fix is more than a few lines or changes behavior, stop and suggest a `bug` ticket instead.

Do not retry a ticket in the same pass.

## 4. Report

Tell the user, briefly:

- Pushed: each ticket with its commit range and the CI result, if there is CI.
- Still parked: each ticket with its worktree path and what is left (criteria, adjustments, a conflict, hold).
- Base branch: fixed and pushed, or what is left.
- Skipped: dropped by the user, or nothing to do.
- Next: `git pull` in the main checkout to see the pushed work. For a ticket on hold, set `hold: false` in its worktree copy and run `/spkstack:ship W<id>` again. For criteria that need the user, answer them in the ticket and run it again.
