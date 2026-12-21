---
id: 12
kind: ticket
title: "implement-todo: read CI past a cancelled run"
status: done
epic: none
type: bug
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level verification: when a newer push cancels a commit's CI run, the result is read from the newest base commit that contains it, so a pushed ticket is never reported without a CI result or treated as red.

## Acceptance criteria
- [ ] `docs/ticket-contract.md` Push step 7 says a `cancelled` run is neither red nor green: read the runs of the newest commit on `<base>` that contains the pushed one, and record that result with its sha.
- [ ] `skills/implement-todo/SKILL.md` steps 1, 4.5, and 6 follow it. A cancelled run does not start a base fix.
- [ ] The rule covers a repo with more than one workflow: each workflow's latest result counts.
- [ ] A fresh run of the installed implement-todo, on a repo whose workflow sets `cancel-in-progress: true`, reports the CI result of the newest commit for a ticket whose own run was cancelled.

## Evidence
- Before: `gh run list` for a pushed ticket's commit showing `cancelled`, and what the current skill reports for it. After: the fresh run's report on the same case, naming the newer sha and its result.

## Out of scope
- CI jobs that never started (W1).
- Changing the project's CI concurrency settings.

## Hints
- kramacut runs for `9b1598c`, `a87d60f`, `e0bbccb`, and `ebd7bd9` were cancelled by newer pushes; both its workflows set `cancel-in-progress: true`.
- implement-todo's own run report can cause it: `cfabcb8` ("work: W52 run report") was pushed within a minute of `ebd7bd9` ("work: W54 done"), and the result that counts was the one on `cfabcb8`.

## Plan
- Approach: Push step 7 becomes the one place that says how to read CI: per workflow, skip `cancelled`, take the newest run whose commit contains the pushed one, record it with its sha. It also defines when the base is red. implement-todo steps 1, 4.5, and 6 point at it.
- Files: `docs/ticket-contract.md`, `skills/implement-todo/SKILL.md`, `docs/fix-ticket.md` (its base fix read `--limit 1`, which can be a cancelled run or another workflow's), `.claude-plugin/plugin.json` (0.27.3), `work/verify.md`, `work/evidence/12/`, this ticket.
- Copy: none. The closest text is the current step 7.
- Out of scope: jobs that never started (W1), concurrency settings, `skills/spkmode/SKILL.md`.
- Evidence: reproduce first with read-only `gh run list` on kramacut's commits. Then a fresh agent per version (origin/main's skill files, then this worktree's) runs implement-todo on identical fixtures: local bare origin, `cancel-in-progress: true`, two workflows, stubbed `gh`. The stub follows the real output's shape. Only shas, statuses, conclusions, and commands from kramacut are committed.
- Risks: a path filter means the newest commit may have no run of a workflow (kramacut's Native has none on `cfabcb8`), so the lookup is per workflow. The stub is not GitHub.

## Questions

## Adjustments

## Review

Reviewed: 6045f31 (5 commits), 2026-12-21. Result: `review: pass`

| Criterion | Verdict | Evidence |
|---|---|---|
| Push step 7: `cancelled` is neither red nor green, read the newest commit that contains the pushed one, record its sha | met | `docs/ticket-contract.md`, Push steps. The reviewer ran the lookup with real `gh` on kramacut |
| implement-todo steps 1, 4.5, and 6 follow it, and a cancelled run starts no base fix | met | `skills/implement-todo/SKILL.md` |
| Each workflow's latest result counts | met | `after-fresh-run.txt` reports two workflows on different shas |
| Fresh run reports the newest commit's result for a ticket whose own run was cancelled | met | `after-fresh-run.txt`, on a stubbed `gh`. Judged sufficient: this repo has no CI, and the same lookup works on real `gh` |
| Evidence | met | before and after captured. One wrong version label, corrected after the review |
| Comments | met | none added |

Scope: in scope. Tautological tests: none. Not exercised: a red run, and the `no result` case.

## Log
- 2026-12-21 retro: filed from kramacut W52
- 2026-12-21 build-ticket: built. Checks: `claude plugin validate .` passed with warnings (`plugin-validate.txt`). Evidence in `work/evidence/12/`. Real `gh`, read-only, on kramacut: `before-kramacut.txt`, `after-kramacut.txt`. Fresh runs on a local fixture where `gh` was a stub, not GitHub (`fixture-setup.txt`): `before-fresh-run.txt` (skill files of origin/main) ended with no CI result for the ticket, `after-fresh-run.txt` (this worktree) reported `CI green on 52038f2`, the newer commit, and started no base fix. The newer push in the fixture was scripted. No red run, and no missing result, was exercised. (983e156)
- 2026-12-21 build-ticket: an earlier fresh run at 26b8e15 got the final result only because the agent chose to wait 60 seconds, which the skill did not say. The skill now says to wait once after the run report push, and the evidence is from the rerun. The report appended to the epic's Log is written before that push, so it can still say `still going`.
- 2026-12-21 build-ticket: also changed `docs/fix-ticket.md`, whose base fix read only the newest run. Lesson: `skills/spkmode/SKILL.md` reports CI on `<base>` without pointing at Push step 7, left as out of scope.
- 2026-12-21 implement-todo: review passed. Rebased onto W10 with one conflict, in `work/verify.md` only: the row is now `work/verify/implement-todo-cancelled-ci.md`. Corrected the version label in `before-fresh-run.txt`: the old skill files were 0dfc43c (0.27.3). Pushed (682fe65, 5849268)
