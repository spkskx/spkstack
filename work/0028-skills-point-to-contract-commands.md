---
id: 28
kind: ticket
title: "skills: point to a contract command that depends on the state, do not copy it"
status: ready
epic: none
type: engineering
priority: p3
size: s
depends_on: []
hold: false
---

## Goal
Level prose, because no check can tell whether a copied command has lost its exception: whoever changes a skill is told to point to the contract section instead of copying such a command.

## Acceptance criteria
- `CLAUDE.md`, Adding or changing a skill, has one line: when a command in `docs/` depends on the state of the checkout, a skill names the section and does not repeat the command.
- Every git command that `skills/` repeats from `docs/ticket-contract.md` is listed in the Log, with whether the contract gives an exception for it.
- Each one with an exception that the skill leaves out now points to the section. `skills/implement-todo/SKILL.md` steps 4.5 and 6 are part of the list: a copy that stays says why.

## Evidence
- The list of repeated commands before the change, with the exceptions they leave out, and the same list after.

## Out of scope
- Changing what the commands do.

## Hints
- W22's first review: four start checks repeated `git merge --ff-only --no-overwrite-ignore origin/<base>` without the contract's exception for a checkout with no commits. There the command replaced a local `.env`.
- The fix made the four skills name both states and point to "Moving a main checkout".

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-24 retro: filed from the run of W22 to W24, lesson in W22's Log
