---
name: ship
description: Make every open pull request of a GitHub epic merge-ready in one pass: clear merge conflicts, fix failing checks, address review threads, and meet the criteria a failed /spkstack:review left, pushing only to each PR's branch. Use when the user wants to ship the epic, get the PRs green, fix conflicts after a merge, clean up the PRs that /spkstack:next opened, or make PRs ready to merge.
argument-hint: "[epic-number] | --pr <pr-number> --unattended"
compatibility: Requires git and the GitHub CLI (gh). Run from a local clone of a GitHub repository.
---

# ship

One pass over the open PRs of one epic. For each, in turn: merge the base branch in to clear conflicts, fix failing checks, address unresolved review threads, meet the criteria its latest failed self review left, make its unanswered `## adjustment` requests, push to the PR branch, and comment what was done. One approval up front covers the pass. GitHub only, via `gh`.

The epic and its Tickets list are defined in the spkstack ticket contract: `../../docs/ticket-contract.md`, relative to this skill's base directory. Read it once at the start.

Epic argument (may be empty): $ARGUMENTS

- If `--pr <P>` and `--unattended` are both present, run in unattended mode (below). If only one of them is present, stop and say both are needed.

This skill is one pass, not a watch. To keep watching one PR until it merges, the user can type `/steward` on its branch; ship does not call it. Ship does not judge acceptance criteria itself: it acts on the verdicts of the latest `/spkstack:review` comment.

## Hard limits

- Do not merge, approve, or close a PR. Do not push to the default branch. Do not force-push.
- Do nothing outward-facing (pushes, comments, thread replies) before the user approves the table in step 3. With `--unattended`, the caller's approval stands in for it.
- Touch only the PRs in the approved table (with `--unattended`, only `<P>`). Never push to a branch from a fork.
- Do not edit the epic, the tickets, or PR titles and bodies. The one exception: adding or replacing the `## Preview` section of a PR body to meet a not-met Preview row (step 4.5). Do not resolve review threads: reply, and leave resolving to the reviewer.
- Do not change a ticket's scope to make a check pass, a review criterion met, or an adjustment made: no deleting or skipping tests, no disabling checks, no editing the ticket. If that is the only way, leave it and say so on the PR.
- One PR at a time, starting each from a clean tree.
- Write concisely. No em dashes. No emoji.

## Unattended mode

For another skill that runs this one on a single PR without a user in the loop, such as `/spkstack:autopilot`. Follow the contract's `ship` subsection under Unattended runs. The caller must already have the user's approval for pushes, thread replies, and the `## ship` comment on `<P>`. Without `--pr` and `--unattended`, ignore this section.

1. Run step 1. If a check fails, do nothing else and end with `not fixed #<P>: <check>`.
2. Skip steps 2.1 to 2.3: no epic is needed. Load `<P>` with the `gh pr view` fields from step 2.3. If it is not open, or `isCrossRepository` is true, end with `not fixed #<P>: <PR not open | branch is on a fork>`.
3. Gather step 2.4 for `<P>` only.
4. Skip step 3. If there are no conflicts, it is not behind, no check is failing, no thread is unresolved and non-outdated, there is no failed review on the head, there is no unanswered adjustment, and the version check from step 2.4 holds (or the repo does not bump a version on every change), check nothing out, post nothing, and end with `nothing to do #<P>`.
5. Otherwise run step 4 on `<P>` only, never asking. Where step 4 would leave something for the user, record it as left.
6. If work stops partway, `git merge --abort` any merge in progress and discard only this run's uncommitted changes on the PR branch. Then check out the base branch, or in a linked worktree stay on the PR branch. The tree must be clean.
7. Skip step 5. Tell the caller in a line or two what was fixed and what is left, then make the very last line of output exactly one of the contract's result lines: `fixed #<P>`, `nothing to do #<P>`, or `not fixed #<P>: <what is left>`. A PR whose work included a failed review is never `nothing to do`: it is `fixed` once every criterion was met and pushed, or `not fixed` naming the criteria left. The same holds for an unanswered adjustment: `fixed` only when it was made, pushed, and linked from the `## ship` comment; `not fixed` naming each one not made, including one that changes the ticket's scope.

## 1. Preflight

From the repository root: git checkout, GitHub repo from `origin`, clean tree (`git status`), `gh auth status` with write access, base branch (`gh repo view --json defaultBranchRef`), `git fetch origin`. If any check fails, stop and say which.

A caller may run this skill inside a linked worktree (the contract's Worktrees section). It is one when `git rev-parse --git-dir` differs from `git rev-parse --git-common-dir`. In a linked worktree, work only the PR whose branch the worktree has checked out (`git branch --show-current`); if that is not the PR's `headRefName`, record `not fixed #<P>: worktree is not on the PR branch` and touch nothing. Never check out the base branch there: it may be checked out in the main checkout. Outside a worktree, everything below runs as written.

Read the repo's `README.md`, `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, and CI workflows once, to know its checks and conventions (for example, a version bump on every change).

## 2. Find the PRs

1. The epic: a number was given (a leading `#` is fine): it must be open and labeled `epic`. No number: `gh issue list --label epic --state open --json number,title`. Exactly one: use it. Several: ask which, and wait. None: stop and say so.
2. Take the ticket numbers from the epic's `## Tickets` task list.
3. `gh pr list --state open --limit 100 --json number,title,url,headRefName,baseRefName,isDraft,isCrossRepository,mergeable,mergeStateStatus,closingIssuesReferences`. Keep the PRs whose `closingIssuesReferences` include a listed ticket.
4. For each kept PR, gather:
   - CI: `gh pr checks <P>`. Failing, pending, passing, or none.
   - Conflicts: `mergeable` (`CONFLICTING` means conflicts; `UNKNOWN` means GitHub has not computed it yet, so check again once).
   - Review threads that are not resolved:

     ```bash
     gh api graphql -f query='query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){reviewThreads(first:100){nodes{id isResolved isOutdated path line comments(first:20){nodes{author{login} body url}}}}}}}' -F o=OWNER -F r=REPO -F n=<P>
     ```

   - Whether it is behind the base branch (`mergeStateStatus` `BEHIND`).
   - Version bump: only when the repo bumps a version on every change. Whether the PR's diff changes the version file (`gh pr diff <P>`), and to what. Then the version check: read the version file on the PR head and on the base (`git show origin/<headRefName>:<file>` and `git show origin/<base>:<file>`) and record whether the PR's version is above the base's. Identical bumps do not conflict, so a PR can be mergeable with the same version as the base. A version not above the base is work to do.
   - Failed review: the latest PR comment that starts with `## review` (`gh pr view <P> --json comments,commits`). It counts only when it was posted after the head commit's `committedDate` and its table has rows with the verdict `not met` or `unclear`. Keep those rows, and read the ticket it names for the full criterion text.
   - Unanswered adjustments, as the contract's Adjustments section defines them: from the same `comments`, each comment whose first line is `## adjustment` and whose URL no later comment starting with `## ship` contains. Keep each one's URL and body.

## 3. Approve the table

Show the PRs in Tickets-list order:

| PR | Ticket | CI | Conflicts | Open threads | Review | Adjustments | Version | Plan |
|---|---|---|---|---|---|---|---|---|
| #20 | #12 | failing: test | yes | 2 | fail: 1 not met | 1 | 0.9.0 | merge base, fix test, address 2 threads, meet 1 criterion, make 1 adjustment, set 0.9.0 |
| #21 | #13 | passing | no | 0 | pass | 0 | 0.10.0 | set 0.10.0 |
| #22 | #14 | - | - | - | - | - | - | skip: branch is on a fork |

Assign versions before showing the table. Among the PRs that will be in it (not skipped) and bump the version, in table order: the first gets the base branch's version plus one step, the second plus two steps, and so on. A single such PR gets one step above the base branch's version. A step is the kind of bump the repo's conventions give that change. A PR whose version differs from its assigned one has work to do: set the version. Re-assign if the user drops PRs.

Then say what approval covers: for each PR with work to do, ship checks out its branch, may add a merge commit from the base branch and fix commits, pushes to that branch (never force), replies on the review threads it addressed, and posts one comment on the PR saying what it did. When more than one PR has an assigned version, also say that each gets the version in the table and that they should merge in table order.

Ask once and wait. If the user drops PRs, remove them, show the table again, and ask again. If nothing has work to do, go to step 5.

## 4. Work each PR

For each approved PR with work to do, in order:

1. Tree clean. `gh pr checkout <P>`, then `git pull --ff-only` so the branch matches the remote. In a linked worktree already on the PR branch, skip `gh pr checkout` and only run `git pull --ff-only`.
2. **Conflicts, behind, or version**: if it has conflicts or is behind, `git merge origin/<base>`. Resolve each conflict by keeping the intent of both sides. Follow the repo's conventions. If it bumps a version on every change, resolve a version conflict to the PR's assigned version from step 3, and set that version even when there is no conflict. If more than one PR in the approved table bumps the version, that is the base branch's version plus one step for the first, plus two for the second, and so on, in table order; a single one gets one step above the base branch's version. With `--unattended` there is no table, so `<P>` gets one step above the base branch's version (a step as step 3 defines it) when its version is not above the base, even when there is no conflict and it is not behind; a version already above the base stays. If a conflict cannot be resolved with confidence, `git merge --abort` and record it as not fixed.
3. **Failing checks**: read the failure (`gh run view <run-id> --log-failed`, or run the same command locally). Fix the cause in this PR's code. Run the repo's own checks locally, the way CI does, until green.
4. **Review threads**: for each unresolved, non-outdated thread, read it and the code it points at. If it asks for a change that fits the ticket, make it. If it does not (out of scope, a question, a disagreement), do not change code. Either way, reply in the thread afterwards saying what changed (with the commit) or why not.
5. **Failed review**: for each `not met` row, read the full criterion on the ticket and the review's evidence. If the PR can meet it within the ticket's scope, change the code, and the tests that show it, until it does. For each `unclear` row, make the criterion checkable, for example with a test or a clearer name, if that fits the ticket. If a criterion needs the user, falls outside the ticket, or the review misread the code, do not change code; record it as left with the reason. A not-met `Preview` row is not a ticket criterion: meet it by capturing the preview as the contract's Preview section says (before from the base branch, after from the PR branch, images committed to `pr-previews/<N>/` and removed in the next commit, linked by the adding commit's SHA), then write the PR body with its `## Preview` section added, or replacing an `N/A` or empty one, through `gh pr edit <P> --body-file <file>`, changing nothing else in the body. Edit the body only after the push in 4.7 succeeds, so the links resolve. With no capture tool or no way to run the app, write the section with that reason instead of images. Run the repo's checks again after these changes.
6. **Adjustments**: for each unanswered adjustment, oldest first, read it and the code it points at. If it fits the ticket, make the change, and the tests that show it, then run the repo's checks again. If it changes the ticket's scope (new behavior the ticket does not ask for, or undoing an acceptance criterion), do not make it; record it as left with that reason. If it is unclear, make the reading that fits the ticket best and say which one in the `## ship` comment.
7. Commit with clear messages. `git push` (no `--force`). If the push is rejected, stop work on this PR and record it.
8. Post one PR comment headed `## ship`: what was fixed (conflicts, checks, threads, review criteria, the Preview section, each with its commit), and what was not, each with the problem and the command that shows it. Link every adjustment gathered in step 2.4 by its comment URL, with what changed and the commit, or why it was not made; that link is what answers it. Do not post the `## ship` comment before the push succeeds, so an adjustment is never answered by unpushed work. Name each review criterion left, so the next review can confirm or the user can decide. If the PR has an assigned version, state it; if more than one PR in the table has one, also say the PRs should merge in table order and name that order.
9. Check out the base branch; in a linked worktree, stay on the PR branch with a clean tree instead. Tell the user one line, for example `#20 (#12): merged main, fixed test, 2 threads (1 of 3)`.

Do not retry a PR in the same pass. Do not re-read a finished PR's diff later in the pass.

## 5. Report

Tell the user, briefly:

- The epic URL.
- Fixed: each PR with its URL and what changed.
- Not fixed: each PR with what is left and why.
- Skipped: each PR with its reason (fork, dropped by the user, nothing to do).
- Next: review and merge the PRs, then run `/spkstack:next <E>` for any tickets that waited on them. For a PR that needs watching until it merges, type `/steward` on its branch.
