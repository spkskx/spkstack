# Ticket contract

The format of a GitHub issue that spkstack can work. `/spkstack:idea-to-tickets` writes issues in this format. `/spkstack:ticket-to-pr` reads them. `/spkstack:next` runs ticket-to-pr over an epic, using the Eligibility and Unattended runs sections. `/spkstack:autopilot` also merges, using the Merge gate section. A PR that changes what users see carries a Preview section. When an idea or a ticket needs the user's decisions, both skills grill the user as `grilling.md` describes. Change this file first when the format changes, then update both skills.

## Labels

Create them idempotently before filing issues:

```bash
gh label create bug         --color d73a4a --description "Something is broken" --force
gh label create feature     --color a2eeef --description "New or changed behavior" --force
gh label create engineering --color 5319e7 --description "Tooling, CI, refactors, infra in code" --force
gh label create docs        --color 0075ca --description "Documentation or content" --force
gh label create p0          --color b60205 --description "Drop everything" --force
gh label create p1          --color d93f0b --description "Next up" --force
gh label create p2          --color fbca04 --description "Normal" --force
gh label create p3          --color c2e0c6 --description "Nice to have" --force
gh label create size:s      --color ededed --description "Under half a day" --force
gh label create size:m      --color bfdadc --description "About a day" --force
gh label create epic        --color 3e4b9e --description "Tracking issue, not worked directly" --force
gh label create needs-info  --color d876e3 --description "Waiting on input from the user" --force
gh label create hold        --color 000000 --description "Do not merge automatically" --force
```

Every ticket has exactly one type label, one priority label, and one size label. There is no `size:l`: a ticket that big gets split.

## Ticket body

```markdown
## Context
Epic: #<epic> (holds the spec)

## Goal
<one or two sentences: what is true when this is done>

## Acceptance criteria
- [ ] <observable, testable statement>
- [ ] <...>

## Out of scope
- <what this ticket does not do, and which ticket does it if any>

## Hints
- <files, modules, or approaches worth knowing; optional>

Depends on #<N>
```

- `Depends on #N` is one line per dependency and only appears when the ticket truly cannot start before #N is merged.
- Acceptance criteria are things a reviewer can check without asking the author. "Works well" is not one.
- Never invent facts, prices, URLs, or names. Mark gaps `TODO` and add the `needs-info` label.

## Sizing rule

One ticket is one pull request that can be verified on its own: it adds or changes a check, a test, or a visible behavior. Prefer vertical slices (a thin path through every layer) over horizontal layers (all models, then all endpoints, then all UI).

A repo is greenfield (empty) when it has no commits, or no files besides `README*`, `LICENSE*`, `.gitignore`, and `CLAUDE.md`. Skills that need to know whether a repo is empty use this definition.

In a greenfield repo the first ticket is always the scaffold: project skeleton, the lint, typecheck, test, and build commands, and a CI workflow that runs them. Every later ticket depends on it, so `ticket-to-pr` always has real checks to run.

A JS/TS scaffold ticket uses `/spkstack:setup` for lint, format, typecheck, test, and CI. Its Hints tell `ticket-to-pr` to build them from setup's `profiles/typescript-skeleton.md` and `profiles/typescript.md`, and to add setup's `## spkstack` section to `CLAUDE.md`, all on the ticket's own branch. The scaffold stays one ticket and one PR, with no questions mid-run, so it also works unattended.

## Epic (the spec lives here)

One tracking issue per idea. Its body is the spec, so planning produces only GitHub issues: no files, no branches, no pull requests.

- Title: `[epic] <idea in a few words>`
- Labels: `epic`
- Body:

```markdown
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
- [ ] #12 Scaffold project and CI
- [ ] #13 <...>
```

The Tickets task list holds the children in the order they should land. When the spec changes, edit the epic body and say what changed in a comment on it.

`ticket-to-pr` never picks an issue labeled `epic`. It reads the epic as the spec for any ticket that links it.

## Eligibility

An open issue can be worked unless any of these is true (label matches are case-insensitive):

- It has a label `blocked`, `wontfix`, `question`, or `epic`, or a label that starts with `needs-` (for example `needs-info`, `needs-design`). An `epic` is a tracking issue: work its children, never the epic itself.
- It is assigned to someone other than the current `gh` user. Unassigned issues are eligible. Already assigned to the current user is eligible (treat as already claimed).
- An open PR already closes or links it (`closingIssuesReferences`, or the PR title or body cites `#N`), or `origin` has a branch named `N-*`.
- A `Depends on #N` or `Blocked by #N` line in the body points at an issue that is still open. A dependency is met only when that issue is closed, or its closing PR is merged. Also parse a `Dependencies:` line that lists `#N`.

Which eligible issue goes first is up to the skill that picks.

## Preview

A pull request that changes what a user sees, or how they move through the app, carries a `## Preview` section in its body with images that render on the PR page. `/spkstack:ticket-to-pr` writes it. Other PRs write `N/A` there. `/spkstack:review` gives such a PR a `Preview` row, `not met` when the section is missing, and `/spkstack:ship` meets that row by adding the section.

What it holds:

- Before and after screenshots of each changed screen, labeled with the screen and the state.
- A GIF for a change to a flow (several steps, a transition, an animation). No mp4.

How it is made:

1. Run the app and capture with the tool the session has: the browser pane, Chrome, Playwright, or the simulator. Take "before" from the base branch and "after" from the work branch.
2. Commit the images to `pr-previews/<N>/` on the PR branch, where `<N>` is the issue number. Note that commit's SHA.
3. In the next commit, remove `pr-previews/<N>/`, so the images never reach the base branch. Push both commits.
4. Link each image in the section as `![<label>](https://github.com/OWNER/REPO/blob/<sha>/pr-previews/<N>/<file>?raw=true)`, with the SHA of the commit that added it. The PR keeps that commit reachable.

With no capture tool, or no way to run the app (missing secrets, a device, a service), the section says which and why instead of images. It never holds made-up or placeholder images.

## Adjustments

An adjustment is a change request on a PR: a PR comment whose first line is `## adjustment`. The rest of the comment says what to change. The user posts it on GitHub, or a skill posts it for them.

- It is answered when a later PR comment that starts with `## ship` links it by the comment URL. Until then it is unanswered.
- `/spkstack:ship` treats an unanswered adjustment as work. It makes the change when it fits the ticket, and its `## ship` comment links the adjustment with what changed (and the commit) or why it was not made.
- An adjustment that changes the ticket's scope is not made. Ship links it with that reason, so it is answered, and the run is `not fixed`.

## Merge gate

`/spkstack:autopilot` merges a PR only when all of these hold at once, for its current head commit:

- `/spkstack:review <P> --unattended` ended with `review: pass` on this head commit.
- CI is green: every check passed or was skipped. A PR with no checks at all passes this line. A pending check means wait.
- The wait has passed since the latest push to the PR. The default is 3 minutes. A repo sets its own with a line `autopilot wait: <minutes>` in the `## spkstack` section of its `CLAUDE.md`.
- Every review thread is addressed: resolved, outdated by a later commit, or its latest comment is a reply from the PR author (a fix commit or an answer). Autopilot never resolves threads.
- Neither the PR nor the ticket it closes has the `hold` label. `hold` is how the user stops a merge.
- No unanswered adjustment on the PR (see Adjustments).
- The PR is not a draft, and GitHub reports it mergeable (no conflicts).
- In a repo that bumps a version on every change (its `CLAUDE.md`, `CONTRIBUTING.md`, or `README.md` says so), the PR's version is above the base branch's version. Identical changes do not conflict, so a PR built from an older base can carry the same version as the base and still be mergeable. Repos that do not bump a version skip this line.

A PR that only waits (wait not over, checks pending, review not yet run on the head, mergeability not computed) is waiting. Any other unmet line means the gate failed.

## Unattended runs

Another skill can run `ticket-to-pr` on one ticket without anyone answering questions mid-run. The caller passes `<N> --unattended`, and must already have the user's approval for the whole run (claim, branch, push, PR). The hard limits of `ticket-to-pr` still apply.

At every point where `ticket-to-pr` would stop and ask, it does this instead:

| Situation | Action | Result |
|---|---|---|
| No issue number given | Nothing | `skipped: no issue number` |
| Not a git checkout, no GitHub remote or more than one plausible one, `gh` not signed in or cannot write, dirty tree, base branch missing on the remote | Nothing. The issue is not touched | `skipped: <problem>` |
| Issue is not eligible (closed, a label above, assigned to someone else, open PR or branch, unmet dependency) | Nothing. No other issue is picked | `skipped: <rule that failed>` |
| Acceptance criteria are ambiguous, or the ticket needs facts only the user can supply | Comment the questions on the issue as a numbered list, each followed by `Recommended: <answer>` when it is a decision, add `needs-info` (create the label first if missing), no branch, no PR | `skipped: needs-info` |
| Content or docs ticket missing sources | Draft structure with `TODO`s, as in an attended run | `draft #<PR>` |
| A check stays red and this run cannot fix it | Push the branch and open a draft PR that names the failing check and the command that shows it | `draft #<PR>` |

The run ends on the base branch with a clean tree, so the caller can start the next ticket. A run inside a linked worktree (see Worktrees) ends on its work branch with a clean tree instead, and never checks out the base branch. The result lines are the same either way. Its last line is exactly one of:

```
opened #<PR>
draft #<PR>
skipped: <reason on one line>
```

### review (`<P> --unattended`)

Another skill can run `review` on one PR without asking before posting. It requires a PR number or URL, never asks, posts the one review comment without confirmation, and ends with one of:

```
review: pass
review: fail <n> not met
```

`review: pass` means every acceptance criterion is `met`. `review: fail <n> not met` counts both `not met` and `unclear` criteria in `<n>`. If a prerequisite fails (no PR number given, no closing ticket, no acceptance criteria, or posting fails), report the error without posting and do not emit `review: pass`.

### ship (`--pr <P> --unattended`)

Another skill can run `ship` on one PR without the approval table. It requires `--pr <P>`, needs no epic (the PR's ticket may be in none), never asks, keeps ship's hard limits, ends on the base branch with a clean tree (on the PR branch with a clean tree inside a linked worktree, see Worktrees), and ends with one of:

```
fixed #<P>
nothing to do #<P>
not fixed #<P>: <reason on one line>
```

- `fixed #<P>`: there was work (conflicts, behind the base, failing checks, unresolved review threads, a failed review on the head, unanswered adjustments, or a version not above the base), and all of it was pushed or replied to. An adjustment counts only when it was made and its `## ship` comment answered it.
- `nothing to do #<P>`: no conflicts, not behind, no failing checks, no unresolved, non-outdated threads, no failed review on the head, no unanswered adjustment, and the Merge gate's version line holds. An unanswered adjustment is always work, never `nothing to do`. A PR whose version is not above the base is work, not `nothing to do`: ship sets it to one step above the base. A failed review on the head is the latest `## review` comment, posted after the head commit, with a `not met` or `unclear` row. Nothing was pushed or posted. Pending checks are not waited on and do not count as failing.
- `not fixed #<P>: <reason>`: anything is left, even after partial fixes, or the run could not start (dirty tree, `gh` cannot write, PR not open, PR from a fork, push rejected). The reason names what is left, including each review criterion not met and each adjustment not made (for example one that changes the ticket's scope).

## Worktrees

A caller can run `ticket-to-pr <N> --unattended` or `ship --pr <P> --unattended` inside a linked git worktree, so the main checkout is never touched while the run goes on.

- Path: `../<repo>-worktrees/<N>`, relative to the main checkout's root. `<repo>` is the repository's directory name, `<N>` the ticket number (for ship, the number of the ticket the PR closes).
- The caller creates it, from the main checkout, after `git fetch origin`:
  - For a build: `git worktree add --detach <path> origin/<base>`.
  - For an existing PR: `git worktree add <path> <headRefName>`, which checks out the PR branch (created from `origin/<headRefName>` when there is no local branch). If the worktree already exists from an earlier run, reuse it.
- A branch can be checked out in only one place. If the PR branch is already checked out in the main checkout or another worktree, `git worktree add` fails. The caller does not run the skill for that PR and reports `skipped: <branch> is checked out in <place>` (for ship, `not fixed #<P>: <branch> is checked out in <place>`). It never switches the main checkout's branch to free it.
- Subagents do not keep `cd` between commands. The caller's prompt gives the path and says to prefix every command with `cd <path> &&`.
- The skills detect a linked worktree when `git rev-parse --git-dir` differs from `git rev-parse --git-common-dir`. Inside one they never check out or pull the base branch: ticket-to-pr branches `<N>-<slug>` from `origin/<base>`, and ship stays on the PR branch. Both end on their work branch with a clean tree.
- The caller removes it when the work is done: `git worktree remove <path>`, then `git branch -D <branch>`.
- Outside a linked worktree the skills behave as before.
