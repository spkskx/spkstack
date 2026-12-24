---
id: 26
kind: ticket
title: "implement-todo: offer a simpler design when fix rounds keep finding rare faults"
status: ready
epic: none
type: bug
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level codebase: when fixes keep bringing new faults on unusual inputs, the run asks the user once whether to simplify, instead of starting another round.

## Acceptance criteria
- `docs/ticket-contract.md`, Blocking and rare findings: `review` names, for each blocking row, the input that breaks it, and says when the row blocks only because an unusual input behaves worse than on `origin/<base>`.
- `skills/implement-todo/SKILL.md` step 4.4: from the review after fix round 2 on, when every blocking row is of that kind, no fix starts. The user is asked once, with three answers: a simpler version (what is removed, what stops working, which criteria change), another fix round, or push and file the findings as a ticket.
- The question names the code the ticket added that the findings come from, and recommends one answer.
- On a simpler version, the main session changes the criteria the user agreed to, adds an Adjustment with the user's words, and starts a fix. Step 4.4 and the hard limit on editing tickets both allow this.
- Data loss, security, and privacy findings are never part of the question: they are fixed first, as now. So is a blocking row that breaks normal use.
- The rules for rare findings, a recorded no, and the Push gate agree with this, in the contract and in `docs/status-line.md`.
- A fresh agent following this repo's `skills/implement-todo/SKILL.md`, on a fixture ticket after fix round 2 whose review has one blocking row of that kind, asks the question and starts no fix. With a data loss row added, it starts the fix.

## Evidence
- Before the fix: a fresh run on the same fixture with the text of `origin/main`, which starts another round without asking.
- After the fix: both fresh runs' messages.

## Out of scope
- Changing what counts as worse than `origin/<base>`.
- W23's own code, which is already simplified.

## Hints
- W23, 2026-12-23: fix rounds 1 to 3 each solved the reported fault and the next review found a new one (a script read from a pipe, `/dev/urandom` denied, a helper that hangs). All came from about 95 added lines. The version pushed in the end adds one line.
- W23's fourth review: "the inputs are contrived", and it blocks "only because the contract says" so.
- W14 added the question for rare findings. It did not apply here, because each review also had a blocking row.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-24 retro: filed from the run of W22 to W24, lesson in W23's Log
