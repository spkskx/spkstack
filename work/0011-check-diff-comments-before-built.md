---
id: 11
kind: ticket
title: "build-ticket: check the diff's comments before built"
status: ready
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level check: a build does not end with `built` while its diff adds or changes a comment outside the keep list, so a leftover comment does not cost a fix round and a second review.

## Acceptance criteria
- [ ] `docs/no-comments.md` gives one way to list every comment a ticket's commits add or change, doc comments included, for the languages setup has profiles for.
- [ ] `docs/build-ticket.md` step 3 runs it before the `built` Log line, checks each comment against the keep list, and deletes the ones that do not qualify.
- [ ] `skills/review/SKILL.md` step 3 uses the same list for the Comments row, and names every comment outside the keep list in one review.
- [ ] A fresh run of `docs/build-ticket.md`, on a fixture ticket whose natural change leaves a doc comment that defines no contract on an exported function, ends with `built` and no such comment, and the review's Comments row is `met` the first time.

## Evidence
- The fresh run's comment list and its first review table.

## Out of scope
- Changing the lint rule in `skills/setup/profiles/typescript/no-comments.js`: it cannot tell whether a doc comment defines a contract.

## Hints
- kramacut W54's first review failed only on its Comments row, for one doc comment that "defines no contract". The fix deleted that one and "five others on code this ticket changed", which the review had not named.
- kramacut W33 also took a fix round for "a doc comment restating a name".
- Lint passed on W54: the rule allows any doc comment directly before an export.
- `docs/build-ticket.md` only says to follow the comment rules, under Limits.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-21 retro: filed from kramacut W52
