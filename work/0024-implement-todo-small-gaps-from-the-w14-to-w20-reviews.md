---
id: 24
kind: ticket
title: "implement-todo: small gaps from the W14 to W20 reviews"
status: done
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
- Contract first: the Log line for a no to rare findings (Blocking and rare findings), a yes to some lessons and later to others (Who marks), and removing the `lessons` worktree after a failed push (How to mark). Then the skill steps the criteria name, each one or two sentences.
- `skills/retro/SKILL.md` step 2 gets the same "yes to some, later to others" clause as develop-skill: the contract's rule covers both.
- Copy: the flaky test line in the contract (a Log line with a fixed form, read by a later run).
- Out of scope: the contract's One full check run at a time and the step 4.7 lines of develop-skill, which W23 changes.
- Evidence: run A, a fresh agent adopts a ticket after fix round 2 with a rare-only review, asks, gets a no, and is stopped. Run B, another fresh agent on what A left, adopts the ticket with the no and goes to the lessons question. The `done` ticket command is run on a small repo with two `done` tickets. A table of gap, file, and line.
- Risk: a rule that contradicts a line near it. Each edit is read against step 2, step 4's state, steps 4.4 to 4.7, `fix-ticket.md`, and `status-line.md`.

## Questions

## Adjustments

## Review

Reviewed: d7e060f (5 commits, after fix round 1), 2026-12-23. Result: `review: pass`

| Criterion | Verdict | Evidence |
|---|---|---|
| W14: a "no" is in the Log, a later run does not ask again | met | contract, Blocking and rare findings; `implement-todo` 2, 4, 4.4. In the fixture, run B adopted the ticket and did not ask |
| W14: the question goes out as soon as the review ends | met | `implement-todo` 4.4 |
| W14: `implement-idea` names the question, no "fixed until it passes" | met | `implement-idea` step 1 |
| W18: several `done` tickets, the last one done | met | `implement-todo` 4.2. Command run by the reviewer |
| W19: naming one kind drops the other, unless later | met | `implement-todo` 6 |
| W19: `lessons` worktree removed after a failed push | met | `implement-todo` 6, contract, How to mark |
| W19: `spkmode`'s notes in chat only | met | `spkmode` 5 |
| W19: yes to one project lesson, later to another | met | `develop-skill` 2, contract, `retro` 2 |
| W19: a line swapped to `project` | met | `retro` 4.4 |
| W20: Drop waits for a subagent that cannot be stopped | met | `implement-todo` 4.7 |
| W20: a stopped review is run again | met | `implement-todo` 4.7 |
| W20: Stop ends with one question | met | `implement-todo` 4.7, run A |
| W20: `spkmode` does not count a dropped ticket's worktree | met | `spkmode` 1 |
| Gaps already closed are named in the Log | met | none was |
| A fresh agent adopts with a "no", then asks the lessons question | met | `run-b-adopts-with-no.txt`, matched against the fixture |
| Evidence | met | The three listed items, and the bug before and after: `before-runs.txt` run 2 (old text asks again) and run 4 (new text does not), `before-after.md`. The reviewer compared all 19 old lines with `origin/main` |
| Comments | met | none |

Scope: in scope. Tautological tests: none added. Notes, no row: text only, not run by an agent: Drop with a subagent that cannot be stopped, a stopped review, a failed push of the marks, `retro`'s, `implement-idea`'s, and `spkmode`'s changes, a second rare-only review after a no, and yes to one project lesson with later to another. When a no becomes a yes, only the contract says to delete the Log line. After a failed push of the marks, a refused lesson may be offered again, as before.

## Log
- 2026-12-23 retro: filed from kramacut, follow-up of W14, W18, W19, and W20
- 2026-12-23 build-ticket: built. Each gap with the file and line that closes it: `work/evidence/24/gaps.md`. No gap was already closed by a later ticket. Checks through `checks-lock.pl`: `claude plugin validate .` passed with its two existing warnings, `python3 tests/checks-lock.py` 14 passed (`checks.txt`). Comments: 0 listed, the files not read are Markdown and have none
- 2026-12-23 build-ticket: evidence in `work/evidence/24/`. Run A asked the rare findings question right after the queue approval, and wrote the no: `- 2026-12-23 implement-todo: rare findings: the user said no to pushing with them, after fix round 2`. Run B, a new agent on what A left, started fix round 3 without asking, pushed after round 4, and asked the lessons question with the new wording. On "just the project one, later for the other", develop-skill took only the project line, and the three spkstack lines stayed open without a mark. `last-done-ticket.txt`: the command with two `done` tickets
- 2026-12-23 build-ticket: scripted: every user reply, and the agents wrote their own transcripts. Seeded: the ticket up to fix round 2, its rare-only review, and one open lesson of each kind. Run A ran before the last sentence of Stop (go to step 6 when the user wants the run to end) was added, because run A showed Stop had no way to end. Not exercised, text only: Drop with a subagent that cannot be stopped, a stopped review, a failed push of the marks, retro's two changes, implement-idea's approval, spkmode's two changes, a second rare-only review after a no (run B's third-round review had a blocking row), and a yes to one project lesson with later to another (run B had only one project lesson, so it shows a yes to one kind and later to the other)
- 2026-12-23 fix-ticket: fix round 1: captured the missing before evidence. `before-after.md`: the old and the new line of each gap. `before-runs.txt`: fresh agents on origin/main's text. A later run asks the rare findings question again when the first run was cut off after the no, and the lessons question does not say that naming one kind drops the other. With the first run's report in the epic's Log, the old text did not ask again: run B had that report too, so a new run on the new text, with only the Log line, was added, and it does not ask. Corrected "Not exercised" above for a yes to one project lesson and later to another. Scripted: the user's replies. Seeded: the states of the later runs, and those runs end where the first subagent would start. Rebased on W25's ticket. Only files under `work/` changed, so only `claude plugin validate .` ran: passed with its known warnings. No version bump: the caller does it at the push. Left: none
- 2026-12-23 fix-ticket: lesson (spkstack, used: W27): W24's Evidence section, filed by `/spkstack:retro`, had no item for the bug before the fix, though the contract asks one of every `bug` ticket, so the build, which `build-ticket.md` also tells to capture it, missed it and the review failed on it
- 2026-12-23 implement-todo: review passed after 1 fix round. Pushed
