---
id: 21
kind: ticket
title: "ticket-contract: criteria without checkboxes"
status: done
epic: none
type: bug
priority: p3
size: s
depends_on: []
hold: false
---

## Goal
Level codebase: a finished ticket cannot look unfinished, because its acceptance criteria have no checkbox to forget. The Review table holds the verdict.

## Acceptance criteria
- [ ] `docs/ticket-contract.md` Ticket file writes acceptance criteria as plain `- ` bullets, and says the Review table is where each one is judged.
- [ ] The contract says old tickets with `- [ ]` or `- [x]` criteria stay valid and are not rewritten.
- [ ] `skills/plan-implementation/SKILL.md`, `skills/develop-skill/SKILL.md`, `skills/retro/SKILL.md`, `skills/implement-todo/SKILL.md`, and `skills/setup/SKILL.md` show no checkbox for criteria wherever they show or write a ticket.
- [ ] Checkboxes stay for Adjustments and for an epic's Tickets list, where a skill ticks them.
- [ ] A fresh agent following this repo's `skills/plan-implementation/SKILL.md` on a fixture writes a ticket with plain criteria, and `/spkstack:review` judges each of them.

## Evidence
- The written ticket, its review table, and a grep of `docs/` and `skills/` for `- [ ]`.

## Out of scope
- Rewriting existing tickets.

## Hints
- 23 `done` kramacut tickets have unticked criteria on 2026-12-23, W98 to W103 among them. So do all 7 `done` tickets in this repo.
- W10 Log in this repo: "nothing says who ticks the acceptance criteria".

## Plan
- Reproduce: record the grep and the unticked criteria of `done` tickets, and let a fresh agent write a ticket with the skills as they are on `origin/main`.
- `docs/ticket-contract.md`: the Ticket file template shows a plain bullet, and the Acceptance criteria line in Sections says where a criterion is judged and that old checkbox criteria stay valid. Nothing else moves.
- The five skills: grep each one. Edit only one that shows a checkbox for criteria.
- Copy: the Evidence list in the same template, already plain bullets.
- Out of scope: existing tickets, Adjustments, an epic's Tickets list, the version bump (the caller's).
- Evidence: a fixture repo with a local bare origin. One fresh agent plans a small idea, another reviews one built ticket with `--unattended`. The written ticket, the review table, and the grep go to `work/evidence/21/` unedited.
- Risk: an agent may still write checkboxes from habit or from old tickets in the repo. The fresh run shows it for a repo with no tickets.

## Questions

## Adjustments

## Review

Ticket: W21 ticket-contract: criteria without checkboxes. Reviewed: 7802141 (3 commits)

| Criterion | Verdict | Evidence |
|---|---|---|
| Ticket file uses plain `- ` criteria and says the Review table is where each is judged | met | `docs/ticket-contract.md:45`, `:83` |
| Old `- [ ]` / `- [x]` criteria stay valid and are not rewritten | met | `docs/ticket-contract.md:83` |
| The five named skills show no checkbox for criteria | met | grep of `docs/` and `skills/`: the only checkbox in them is `skills/implement-todo/SKILL.md:126`, for Adjustments |
| Checkboxes stay for Adjustments and an epic's Tickets list | met | `docs/ticket-contract.md:88`, `:132-133` |
| A fresh agent following plan-implementation writes plain criteria, and review judges each | met | `work/evidence/21/after-written-ticket.md`, 5 criteria; `after-review-table.md`, 5 matching rows |
| Evidence | met | `work/evidence/21/`, before and after, checked against the fixture's commits |
| Comments | met | none |

Scope: in scope. Tautological tests: 0 tests added or changed.

Result: all met (0 blocking, 0 rare), no tautological tests.

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
- 2026-12-23 build-ticket: built. The contract's template shows plain bullets, and its Acceptance criteria line names the Review table and keeps old checkbox criteria valid. No skill needed an edit: `after-grep.txt` shows no checkbox in four of the five named skills, and only the Adjustments line in `implement-todo`.
- 2026-12-23 build-ticket: evidence in `work/evidence/21/`. Same idea and answers, fresh agents: the old contract gave 6 checkbox criteria (`before-written-ticket.md`), the new one 5 plain ones (`after-written-ticket.md`), and the review judged each of the 5 (`after-review-table.md`). Not tested: a repo whose older tickets have checkbox criteria. Checks: `claude plugin validate .` passes with 2 warnings that are not from this ticket (`plugin-validate.txt`). Comments: 0 listed, 0 deleted, 0 kept. The caller bumps the version at the push.
- 2026-12-23 implement-todo: review pass on 7802141, rebased with no conflicts, checks green, version 0.27.13, pushed
