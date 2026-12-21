---
id: 9
kind: ticket
title: "plan-implementation: check for overlapping work before writing"
status: done
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level verification: work filed while a plan was being made is compared with that plan, and any overlap reaches the user before the files are written.

## Acceptance criteria
- [ ] `skills/plan-implementation/SKILL.md` step 6 lists the epics and tickets in `work/` on `origin/<base>` that were added or changed since step 1.4 read it, and compares their Goal, Acceptance criteria, and Hints with the planned tickets.
- [ ] A planned ticket that changes or removes the same tool, file, or API as one of them becomes a question to the user, with a `Recommended:` answer (drop it, depend on it, or do it first), before any file is written.
- [ ] With no overlap the step says so in one line and does not ask for a second approval.
- [ ] A fresh run of the installed plan-implementation, on a fixture repo where a ticket removing the same tool lands on `origin/<base>` while the approval is pending, raises the overlap before writing.

## Evidence
- The fresh run's question, naming both tickets.

## Out of scope
- Duplicate ids (W8).
- Overlap with work that has not been pushed.

## Hints
- kramacut W52 Decisions: "W50 also lists its removal; W53 does it first, so W50 finds it already gone." W50 was filed in `df63949` while the plan was being made; the overlap was noticed only through the id collision, after the approval.
- Step 1.4 reads open epics once, at the start.

## Plan
- Approach: step 1.4 notes the commit it read. Step 6 opens with one self-contained paragraph block, before the numbered list: fetch, list the `work/` epics and tickets added or changed between that commit and `origin/<base>`, compare them with the planned tickets, then either ask about each overlap or say in one line that there is none. Nothing is written until the answers are in.
- Files: `skills/plan-implementation/SKILL.md`, `work/verify/plan-implementation-overlap-check.md`, `.claude-plugin/plugin.json`, `work/evidence/9/`, this ticket.
- Copy: the removed-code check in step 5 of the same skill (list, compare, each hit becomes a question).
- Out of scope: shifting taken ids (W8), work not pushed.
- Evidence: a fresh agent follows this worktree's skill on a fixture with a local bare origin and stops at the approval table. A ticket removing the same tool is then pushed from a second clone, the approval is sent, and the agent's question is saved. A second fixture, where an unrelated ticket is pushed, shows the one-line case.
- Risks: W8 rewrites the numbered list of step 6. The new block sits above that list so the rebase stays small. A ticket pushed meanwhile usually takes an id the plan also uses, so the question names both by id and title.

## Questions

## Adjustments

## Review

Reviewed: a5c970a (3 commits), 2026-12-21. Result: `review: pass`

| Criterion | Verdict | Evidence |
|---|---|---|
| Step 6 lists epics and tickets changed since step 1.4 and compares them with the plan | met | `skills/plan-implementation/SKILL.md` steps 1.4 and 6. The reviewer ran the listed command on the fixture |
| An overlap becomes a question with `Recommended:` before any file is written | met | `work/evidence/9/overlap-run.txt` |
| With no overlap, one line and no second approval | met | `no-overlap-changed-ticket-run.txt`. In `no-overlap-new-ticket-run.txt` the stop came from the id collision rule, W8's scope |
| Fresh run raises an overlap with a ticket pushed while the approval is pending | met | `overlap-run.txt`. The fixture's reflog shows no commit before the answer |
| Evidence | met | the question names both tickets by id and title |
| Comments | met | none added |

Scope: in scope. Tautological tests: none. Not exercised: the "depend on it" and "drop it" answers, an empty repo, work pushed after the check.

## Log
- 2026-12-21 retro: filed from kramacut W52
- 2026-12-21 build-ticket: built. Checks: `claude plugin validate .` passed with warnings (`work/evidence/9/plugin-validate.txt`). Three fresh agents followed this worktree's `skills/plan-implementation/SKILL.md` on fixtures with a local bare origin, and other work was pushed while each approval was pending. Overlap (`overlap-run.txt`): a ticket removing `export_csv` was pushed, and before writing the agent asked about it once per planned ticket, naming both by id and title, with `Recommended: drop`. Answered "do both planned tickets first", it checked again, wrote the plan, and set `depends_on: [4, 5]` on the pushed ticket (`fixture-origins.txt`). No overlap, existing ticket reworded (`no-overlap-changed-ticket-run.txt`): one line, then written and pushed with no second approval. No overlap, new ticket pushed (`no-overlap-new-ticket-run.txt`): the check found none, but the agent then stopped to ask about renumbering, because the new ticket took a planned id. That is the existing id collision rule, which W8 changes. (1c4ff54)
- 2026-12-21 build-ticket: limits of the runs: approvals and answers came from the build agent, not a person, and the agents read the skill files because the Skill tool loads an older installed copy. Not exercised: the "depend on it" and "drop it" answers, an empty repo, and work pushed after the check but before the push.
- 2026-12-21 build-ticket: for the rebase if W8 lands first: step 6 conflicts, because both change its start. Keep this ticket's block above W8's whole numbered list.
- 2026-12-21 implement-todo: review passed, rebased onto W12 with no conflict, pushed (92e6a73)
