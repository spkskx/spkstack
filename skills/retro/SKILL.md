---
name: retro
description: Look back at a session run in spkmode and turn what went wrong or slow into tickets that improve spkmode and the spkstack skills, each moved as high up the constraint pyramid as it can go, filed in the spkstack repo's work/ folder and pushed to main. Use when the user wants a retro, says spkmode picked the wrong skill or asked too much, says a spkstack skill should have handled something better, or wants to improve spkstack from what just happened.
argument-hint: "[W<epic>]"
compatibility: Requires git. Run in the session the work happened in, from the project repo or the spkstack checkout.
---

# retro

Make spkmode and the spkstack skills better from a real session. Each lesson becomes a ticket in the spkstack repo's `work/`, built later with `/spkstack:implement-todo` there. Lessons about the project itself (its code, checks, and its own skills) belong to `/spkstack:develop-skill`, not here. No GitHub issues or pull requests.

Read `../../docs/constraints.md` (relative to this skill's base directory) before step 2: it says where each kind of lesson belongs. Tickets follow `../../docs/ticket-contract.md` (same base). Read it before step 2. A subagent that reads the session's tickets or the spkstack repo runs on the retro row of the `### Models` table, as `../../docs/models.md` describes.

Epic argument (may be empty): $ARGUMENTS

## Hard limits

- Edit nothing but new ticket files under the spkstack repo's `work/`, and the marks on `spkstack` lesson lines in the project's `work/` (the contract's Lessons section, nothing else in those files). Fixes are tickets, not side effects.
- File nothing before the user approves the table in step 3. Do not create an epic for a retro.
- Every lesson cites evidence: a quoted line from this session, a ticket's Log or Review line, or a commit.
- Push only `work:` commits: the tickets to the spkstack repo's base branch, the marks to the project's. No branches, issues, or pull requests. Never force-push.
- Write concisely. No em dashes. No emoji.

## 1. Find the repos

1. The spkstack repo: if the current checkout is spkstack (its `.claude-plugin/plugin.json` has `"name": "spkstack"`), use it. Otherwise read `../../.claude-plugin/plugin.json` for its `repository` URL, and ask the user for the path to a local clone. If they have none, offer to clone it to a temporary folder in step 4.
2. The project repo, if the session ran in one: the current checkout. The epic: the id given, else the most recently changed epic under its `work/`, saying which. No epic: the session only.

## 2. Gather lessons

Read, when they exist:

- **spkmode's routing**: each time spkmode picked a skill, whether the user went along, overrode it, or had to ask for one it did not offer. Work it did itself that a skill covers, or a skill it ran where a plain answer would do. Notes spkmode kept for retro.
- **The skills' runs**: questions a skill should have answered itself, approvals asked twice, steps skipped or done twice, a wrong default, a result line or report that misled, a subagent on a model or effort that did not fit the work.
- **The epic and its tickets**: Log lines (run reports, parked reasons, needs-info questions), Review tables (repeated `not met` rows, `(could be a check)` findings), and Adjustments, where the cause is in a skill or a doc rather than the project's code.
- **Open lessons**: the `spkstack` lines the command in the contract's Lessons section finds in the project repo, whichever ticket or session they came from. Each is a candidate, and its line is the evidence. After a yes to some lines and later to others, only the ones with a yes, as that section says.

For each candidate decide:

- **Where in spkstack**: spkmode, a skill (name it), or a doc in `docs/`.
- **Level**, as `constraints.md` describes, as high as it can go: `codebase` (change a skill's structure or a doc's format so the mistake cannot be made), `check` (something that fails when the skill is wrong, such as a validation step or a test run of the skill), `verification` (an evidence item or a fresh run of the installed skill), or `prose` (one line in a skill or doc). Prose only when nothing above fits, and say why.
- **Prune**: a line in a skill or doc this session showed is stale, contradicted, or ignored without harm. That is a lesson too: a ticket to delete it.

Keep a candidate only if a change would have prevented it. Merge duplicates. Drop one-offs. Move a lesson about the project to the report, for `/spkstack:develop-skill`.

Check spkstack's `work/` for tickets that are not `done` or `dropped`. Drop a lesson one already covers, and mention it. A `done` ticket that covered it means the fix did not hold: keep the lesson and name the old ticket.

Keep a list of the open lesson lines that got no row, each with why. One that is about the project is not dropped: its kind is swapped, for `/spkstack:develop-skill`.

## 3. Approve the table

| Row | Lesson | Evidence | Where | Level | Change | Ticket title | Type, priority, size |
|---|---|---|---|---|---|---|---|
| 1 | spkmode sent a one-line bug to plan-implementation | this session | spkmode | prose | routing: small fixes go to implement-idea | spkmode: route small fixes to implement-idea | feature, p2, s |
| 2 | implement-todo asked approval twice for one ticket | this session | implement-todo | codebase | step 3 skips the table for a single ticket already approved | implement-todo: one approval for one ticket | feature, p2, s |

Under the table, list the lesson lines that got no row and what happens to each: `dropped: <why>`, or swapped to `project`. Approval covers those marks too. Ask once. The user can drop, merge, or reword rows, or change the level. Show the table again after edits and ask again. A row the user drops marks its lesson `dropped: user said no`. With no rows, but lesson lines to mark: when the user dropped the last row, that is the answer, so write the marks (step 4.4); otherwise ask about the marks alone. With neither, go to step 5.

## 4. File

1. Use the spkstack main checkout when it is clean, on the base branch, and not behind `origin/<base>`. `git fetch origin`. When only behind, or with no commits while `origin/<base>` has some: bring it up to date as the contract's "Moving a main checkout" says for that state. If git refuses, stop and name the file in the way: never move or delete it. Otherwise stop and say why. With no local clone, `git clone <repository URL> "$(mktemp -d)/spkstack"` after the user says yes.
2. Assign ids after the highest in its `work/` on `origin/<base>`. Write each ticket in the contract's ticket format, `status: ready`, `epic: none` unless an open epic there clearly covers it:
   - Goal: what is true when done, naming the level.
   - Acceptance criteria: checkable statements, naming the file and step to change. A skill change includes a fresh run of the installed skill on a named target.
   - Evidence: that fresh run's output.
   - Hints: the evidence from this session, quoted briefly.
   - Log: `- <date> retro: filed from <project repo> W<epic>` (or the session).
3. Commit `work: retro lessons from <project>`, `git fetch origin`; if `origin/<base>` moved, rebase as the contract's "Moving a main checkout" says, never in the checkout itself. Then `git push origin <base>`. If the push is rejected twice, stop and report the local commit.
4. Mark every `spkstack` lesson line from step 2 in the project repo, once the tickets are pushed and their ids are final: `used: spkstack W<id>` for a filed row, `dropped: <why>` for the rest. A line that is about the project gets no mark: change its `spkstack` to `project`, and it stays open for `/spkstack:develop-skill`. Do it from a fresh worktree of the project, as the contract's Lessons section says: the state of the project's own checkout does not matter, and it is not touched. When the project is the spkstack repo itself, this is a second commit to the same base branch, made the same way, with `used: W<id>`.

## 5. Report

Tell the user, briefly:

- The tickets filed, each with `W<id>`, what it changes, and its level.
- Lessons dropped because an open ticket covers them, with that ticket.
- Lesson lines marked in the project: how many used, and each dropped one with why. The project's checkout is behind by that commit: say how to bring it up to date, as `../implement-todo/SKILL.md` step 6 does.
- Lessons about the project, for `/spkstack:develop-skill`, the swapped lines included.
- Next: `/spkstack:implement-todo` in the spkstack checkout, then reinstall the plugin.
