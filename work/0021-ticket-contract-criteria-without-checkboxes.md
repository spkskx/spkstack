---
id: 21
kind: ticket
title: "ticket-contract: criteria without checkboxes"
status: ready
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

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
