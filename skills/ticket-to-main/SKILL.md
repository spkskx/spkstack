---
name: ticket-to-main
description: Pick a ticket from the repo's work/ folder, plan it, build it in its own worktree, capture the evidence it names, and push it to main once the push gate passes. Use when the user wants to pick up a ticket, work the next ticket, build a work item, run a ticket-to-main workflow, or unblock a needs-info ticket by answering its questions, optionally with a ticket id like W12.
argument-hint: "[W<id>] [--unattended]"
compatibility: Requires git and subagents. The GitHub CLI (gh) is used only to read CI results. Run from the main checkout of a git repository with an origin remote.
---

# ticket-to-main

Turn one ticket into commits on the base branch. Work is tracked in the repo's `work/` folder, never in GitHub issues or pull requests. The ticket is built in its own worktree, checked, shown working, reviewed by an agent that did not write it, and pushed straight to `origin/<base>`.

Read the spkstack ticket contract once at the start: `../../docs/ticket-contract.md`, relative to this skill's base directory. Read `../../docs/constraints.md` (same base) before step 4. When a ticket needs the user's decisions, step 3 grills as `../../docs/grilling.md` describes; read it only then.

Ticket argument (may be empty): $ARGUMENTS

- If an id was given (`W12`, `12`, or `#12`), use that ticket after the checks in step 2.
- If none was given, pick the highest-value eligible ticket as step 2 defines.
- If `--unattended` is present, run in unattended mode (below).

## Hard limits

- Do not create, push, or delete branches. Do not open issues or pull requests. Do not force-push.
- Push code only through the contract's Push steps, after the push gate passes. In unattended mode, never push.
- Do not touch the main checkout's working tree after preflight: build in the ticket's worktree.
- Do not touch secrets, infra dashboards, DNS, or billing. If the ticket needs those, write numbered manual steps in its Log and say so in the report.
- Do not invent facts in content or docs. Mark gaps `TODO` and park.
- Do not copy a suppression, a workaround, or commented-out code from the code you imitate.
- Write concisely in commits and work files. No em dashes. No emoji.

## Unattended mode

For another skill that runs this one in a loop, such as `/spkstack:next` or `/spkstack:autopilot`. The caller creates the worktree and runs this skill inside it. Follow the contract's Unattended runs section: it needs a ticket id, never asks the user anything, replaces every "stop and ask" below with the action it lists, skips the review and the push (step 6), and makes the last line of output the result line it defines. Without `--unattended`, ignore this section.

## 1. Preflight

1. `git rev-parse --show-toplevel` succeeds and `origin` exists. If `origin` is on GitHub, note `owner/repo` for CI reads.
2. The base branch: `git symbolic-ref --short refs/remotes/origin/HEAD` (strip `origin/`). If that is not set, `git remote show origin` and its `HEAD branch` line.
3. `git status` is clean. If not, stop and say so. Do not stash, commit, or discard other work.
4. `git fetch origin`.
5. Whether this is a linked worktree: `git rev-parse --git-dir` differs from `git rev-parse --git-common-dir`. Unattended runs must be in one (the caller made it). An attended run starts in the main checkout and makes the worktree in step 4.
6. If `origin/<base>` does not exist (empty repo): the first push creates it. Stop and ask the user whether this ticket's work may be the first commit on `<base>`. Unattended: `skipped: base branch missing on the remote`.
7. If `work/` is missing on `origin/<base>`: there are no tickets. Stop and suggest `/spkstack:idea-to-tickets`.

## 2. Pick the ticket

Read every ticket on `origin/<base>`: `git ls-tree --name-only origin/<base> work/`, then `git show origin/<base>:work/<file>` for each, and parse the frontmatter. List existing worktrees with `git worktree list --porcelain`.

An id was given: the ticket must exist. If it is `done` or `dropped`, stop and say so. If it is an epic, stop and name its first eligible ticket instead. If it is ineligible for another rule in the contract's Eligibility section, stop and say which, except `needs-info`: then go on to step 3, which grills the user on its Questions.

No id: from the eligible tickets, pick the first by these keys, in order:

1. Priority: `p0`, `p1`, `p2`, `p3`.
2. Type: `bug` and `engineering` before `feature`, then `docs`, unless the repo's `CLAUDE.md` or `AGENTS.md` says otherwise.
3. Size: `s` before `m`, only to break a tie among otherwise equal tickets.
4. Its position in its epic's Tickets list, then the lowest id.

Say the pick in one line: id, title, and the main reason. If nothing is eligible, stop and say which tickets wait on what (dependencies, `needs-info`, parked in a worktree). Do not start a random one.

## 3. Plan

Read the ticket and its epic (the spec: scope, approach, decisions, and the Tickets list, so you stay out of sibling tickets' scope).

Discover the repo's conventions instead of assuming a stack: `README.md`, `CONTRIBUTING.md`, `CLAUDE.md`, `AGENTS.md`, `docs/`, CI config, lockfiles and manifests, and the scripts named lint, typecheck, test, build, or check. Prefer the commands the repo and CI already run. Read `work/verify.md`.

Find the code to imitate: the ticket's `Copy:` hint, or the closest existing example of the same kind of change. Agents copy what they read. If that example carries a suppression, a workaround, or a pattern a check would reject, do not copy that part, and note it for the report as a candidate for `/spkstack:retro`.

Grill the user, as `grilling.md` describes, when the acceptance criteria are ambiguous, the ticket is `needs-info`, the Evidence section is empty or cannot be captured as written, or it needs facts, sources, names, credentials, or prices only the user has. Look up anything the repo or the epic already answers instead of asking. Record the answers as `grilling.md` says (ticket file edited, Questions emptied, `status: ready`, `work: W<id> answers` pushed). Never write a secret the user gives you into a file or a commit. Unattended: follow the contract's needs-info row instead, then end.

Write the Plan section of the ticket: approach, files to touch, the example being copied, out of scope, how each Evidence item will be captured, and risks. For a `bug` ticket the plan starts by reproducing the bug and capturing it.

For content or docs tickets: never invent facts, figures, URLs, quotes, or legal or product claims. Use only sources the user or the ticket gave. If they are missing, write the structure with `TODO`s and park.

Attended: show the plan and ask once: "Build W<id> in `../<repo>-worktrees/<id>` and push to `<base>` when the push gate passes?" This approval covers the commits and the push. Wait.

## 4. Build

Attended: create the worktree from the main checkout, `git worktree add --detach ../<repo>-worktrees/<id> origin/<base>`, and run everything below inside it (`cd <path> &&` before every command). If the path already exists, the ticket is parked there: stop and suggest `/spkstack:ship W<id>`. Unattended: you are already in it.

1. For a `bug` ticket: reproduce first. Capture the "before" evidence (a failing test is best), into `work/evidence/<id>/`.
2. Make small, focused commits: `W<id>: <what changed>`. Follow the conventions from step 3.
3. Install and run the repo's checks (lint, typecheck, test, build, and what CI runs). Fix until green. If this is the ticket that adds the checks, run what exists and add what it requires.
4. Capture every Evidence item, as the contract's Evidence section says: run the app the way `work/verify.md` says, reach the feature, and save the output to `work/evidence/<id>/`. Add or fix the `work/verify.md` row for each feature you touched. A change to what a user sees also gets before and after screenshots (before from `origin/<base>`, in a second detached worktree you remove afterwards, or from the "before" capture in step 1).
5. If the user corrects the same thing twice during an attended run, offer (once) to file a ticket that moves the correction up the pyramid, as `constraints.md` describes. File it only on a yes.

If a check stays red, evidence cannot be captured, or `TODO`s remain: set `status: parked` in the ticket file with a Log line naming the reason and the command that shows it, commit, and go to step 7. Attended: tell the user and ask whether to keep going together; park if they say no.

Otherwise add a Log line (`built`, with the checks run) and commit. Unattended: end with `built W<id>`.

## 5. Review

Attended only. Spawn a fresh subagent (Agent tool, `general-purpose`) that did not write the code. Tell it: in the worktree `<path>`, run `/spkstack:review W<id> --unattended` with the Skill tool, prefix every shell command with `cd <path> &&`, and reply with the review table and the last line of its output.

Write the table into the ticket's Review section with the head commit it reviewed. On `review: fail`, fix what is in scope (a `not met` criterion, a missing evidence item) and review again, at most twice. If it still fails, park as step 4 says.

## 6. Push

Attended only, after `review: pass`. Run the contract's Push steps in the worktree. A step that parks: commit the parked status, keep the worktree, and go to step 7.

## 7. Report

Tell the user, briefly:

- The ticket (`W<id>` and title) and the result: pushed (with the commit range on `<base>` and the CI result if there is CI), parked (with the reason and the worktree path), or needs-info (the questions are in the ticket).
- What was captured as evidence, with paths under `work/evidence/<id>/`.
- Anything the user must do: manual steps, missing facts, `git pull` in the main checkout to see the pushed work.
- Any example you chose not to copy, as a candidate for `/spkstack:retro`.
- Next: `/spkstack:ticket-to-main` for the next ticket, or `/spkstack:ship W<id>` for a parked one.

Unattended: make the very last line of output the contract's result line.
