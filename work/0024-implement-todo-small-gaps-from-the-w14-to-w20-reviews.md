---
id: 24
kind: ticket
title: "implement-todo: small gaps from the W14 to W20 reviews"
status: ready
epic: none
type: bug
priority: p3
size: m
depends_on: []
hold: false
---

## Goal
Level codebase where the format can carry it, else prose, because the rest are single steps an agent follows: the gaps the reviews of W14, W18, W19, and W20 noted without a failing row are closed.

## Acceptance criteria
From W14, rare findings:
- A "no" to pushing with rare findings is written in the ticket's Log in its worktree. A later run that adopts the ticket reads it and does not ask about that ticket again, unless the user brings it up, as step 4.4 already says within one run.
- `skills/implement-todo/SKILL.md` step 4.4 says to send the question as soon as the review ends, not at the next event.
- `skills/implement-idea/SKILL.md` no longer sums up the approval as "fixed until it passes". It names the rare findings question.

From W18, flaky tests:
- `skills/implement-todo/SKILL.md` step 4.2 says which ticket to compare with when more than one `done` ticket names the test: the one that became `done` last.

From W19, lessons:
- The lessons question in `skills/implement-todo/SKILL.md` step 6 says that naming one kind marks the other dropped, unless the user says later.
- Step 6 says to remove the `lessons` worktree after a failed push of the marks too.
- `skills/spkmode/SKILL.md` step 5 says that its own notes are shown under the list in chat and do not go into the pushed run report.
- A yes to one project lesson and "later" to another: `skills/develop-skill/SKILL.md` takes only the lines the user said yes to.
- `skills/retro/SKILL.md` step 4.4 says what happens to a line swapped to `project`.

From W20, stop and drop, all in `skills/implement-todo/SKILL.md` step 4.7 unless named:
- Drop waits for a subagent that cannot be stopped to finish before it checks that ticket's worktree.
- Stop: a ticket whose review was stopped, with no other change, gets its review run again. It does not become `parked: stopped`.
- Stop without a goal question ends with one question: what goes on.
- `skills/spkmode/SKILL.md` step 1 does not count the kept worktree of a `dropped` ticket as parked.

All:
- A gap that a later ticket already closed is named in the Log with that commit, and not changed again.
- A fresh agent following this repo's `skills/implement-todo/SKILL.md` on a fixture adopts a ticket with a recorded "no" and does not ask again, then asks the lessons question with the new wording.

## Evidence
- The fresh run's messages for the adopted ticket and for the lessons question.
- The Log line with the "no", and one table in the build's Log or evidence: each gap, the file and line that closes it.

## Out of scope
- Notes 1 and 2 of W18's review: a real flake that loses its line, and the comparison on the tip of `origin/<base>`. The contract accepts the first on purpose.
- Changes to what counts as blocking or rare.

## Hints
- The notes are at the end of the Review section in `work/0014-*.md`, `work/0018-*.md`, `work/0019-*.md`, and `work/0020-*.md`.
- W14: "a no is kept only in the main session, so a later run that adopts the ticket asks again".
- W19: "the question does not say that naming one kind drops the other".
- W20: "a stopped review should be run again, not become `parked: stopped`".

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, follow-up of W14, W18, W19, and W20
