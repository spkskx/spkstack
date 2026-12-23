---
id: 19
kind: ticket
title: "implement-todo: collect lessons at the end of a run"
status: done
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level codebase: lessons written in ticket Logs reach the user at the end of every run, and become skills or tickets on one yes.

## Acceptance criteria
- [ ] `docs/build-ticket.md`, `docs/fix-ticket.md`, and `skills/implement-todo/SKILL.md` write a lesson in one format, as its own Log line: `- <date> <skill>: lesson (project): <text>` or `lesson (spkstack): <text>`. `docs/ticket-contract.md` defines it.
- [ ] `skills/implement-todo/SKILL.md` step 6 greps the run's tickets for those lines, lists them in the report, and asks once whether to run `/spkstack:develop-skill` for the project ones and `/spkstack:retro` for the spkstack ones. With none, it asks nothing.
- [ ] `skills/develop-skill/SKILL.md` and `skills/retro/SKILL.md` read those lines, and mark each one they used or dropped, so the next run does not offer it again.
- [ ] `skills/spkmode/SKILL.md` step 5 does not ask a second time for the same lessons.
- [ ] A fresh agent following this repo's `skills/implement-todo/SKILL.md`, on a fixture where a build notes a lesson, lists it and asks once. A second run does not offer it again.

## Evidence
- The fresh run's report and question, and the second run's report.

## Out of scope
- Running develop-skill or retro without a yes.

## Hints
- kramacut, tickets changed since 2026-12-21: 17 files in `work/` mention a lesson, for example "lesson for `/spkstack:develop-skill`: preset files mix sound, captions and motion in one sentence" (W89).
- In the same sessions implement-todo was started 16 times and develop-skill never. The last `skill:` commit is from 2026-12-16.

## Plan
- Approach: one line format, its marks, and the grep that finds open lines, all in a Lessons section of `docs/ticket-contract.md`. The mark goes inside the brackets (`lesson (project, used: W4):`), so a marked line stops matching the grep without a second filter. Older free-form lines do not count.
- Writers: `build-ticket.md`, `fix-ticket.md`, and implement-todo's main session, which writes what it noticed in step 6.
- The question is the last thing in the report. A no marks the lines `dropped: user said no`, a yes to one kind is a no to the other, "later" or no answer leaves them open. It is an offer, so the run is still `Done`.
- "The run's tickets" are all it took in, done ones included, so an epic's open lessons come back on its next run. A lesson in the worktree of a ticket not pushed waits for the push.
- Who marks where: develop-skill in the main checkout, in the push it makes anyway. implement-todo and retro in a fresh worktree of the project, so a dirty or behind checkout does not matter.
- Files: `docs/ticket-contract.md`, `docs/build-ticket.md`, `docs/fix-ticket.md`, `docs/status-line.md`, `skills/implement-todo`, `implement-idea`, `spkmode`, `develop-skill`, `retro`, `README.md`, `.claude-plugin/plugin.json`, `work/verify/implement-todo-lessons.md`.
- Imitated: the rare findings mark and question (W14).
- Evidence: fresh agents on two throwaway repos: yes to both kinds with a second run after it, and spkmode with a no.
- Out of scope: running develop-skill or retro without a yes, and `git pull --ff-only` replacing an ignored file in those two skills.
- Risk: prose, so it depends on the agents writing the line in the exact form.

## Questions

## Adjustments

## Review

Reviewed: dfbe327 (2 commits), 2026-12-23. Result: `review: pass`

| Criterion | Verdict | Evidence |
|---|---|---|
| One lesson format, own Log line, in build, fix, and implement-todo, defined in the contract | met | `docs/ticket-contract.md` Lessons; `docs/build-ticket.md`, `docs/fix-ticket.md`, implement-todo step 6. A build wrote the form unprompted in `yes-run.txt` |
| Step 6 greps the run's tickets, lists the lessons, asks once; asks nothing with none | met | `yes-run.txt`, `second-run.txt`. The reviewer ran the grep on open, marked, older, and quoted lines |
| develop-skill and retro read the lines and mark each one used or dropped | met | develop-skill steps 2, 3, 4.5; retro steps 2, 3, 4.4; marks in `yes-run.txt` |
| spkmode step 5 does not ask again for the same lessons | met | `skills/spkmode/SKILL.md` step 5; `spkmode-no-run.txt` |
| A fresh agent lists the lesson and asks once; a second run does not offer it again | met | `yes-run.txt`, then `second-run.txt` with a new agent on the same epic |
| Evidence | met | both reports and the question; scripted replies, seeded lines, and the usage limit cut-off stated |
| Comments | met | none |

Scope: in scope. Tautological tests: none added. Notes, no row: (1) the question does not say that naming one kind drops the other. (2) `spkmode`'s own notes could end up in the pushed run report. (3) retro step 4.4 leaves out the swapped lines. (4) yes to one project lesson and later to another: develop-skill takes both. (5) after a failed mark push nothing says to remove the `lessons` worktree.

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
- 2026-12-23 build-ticket: built. Checks: `claude plugin validate .` (`plugin-validate.txt`). Comments: only Markdown, JSON, and evidence text changed, 0 listed, 0 deleted, 0 kept. Evidence in `work/evidence/19/`. In `yes-run.txt` a fresh run's build noted a lesson, the report listed it with an older spkstack one and asked once, and after a yes develop-skill and retro each filed a ticket and marked their line, retro with the project's checkout dirty. In `second-run.txt` a new agent ran the same epic: no lesson listed, no question. The user's replies were scripted.
- 2026-12-23 build-ticket: `spkmode-no-run.txt`: "just the project one" marked the spkstack line dropped, dropping every row marked the project one, and spkmode offered nothing at the end of the session.
- 2026-12-23 build-ticket: the usage limit cut off the second run during W4's review, before anything was pushed. The same agent carried on after the reset, started that review again, and finished.
- 2026-12-23 build-ticket: seeded: the spkstack lesson line, the suppression in the file to copy, W4 put into the epic before the second run, and the uncommitted change before retro marked. retro ran against a throwaway clone of spkstack with a local bare origin.
- 2026-12-23 build-ticket: not exercised: a lesson written by a fix or by the main session, "later" and no answer, a lesson swapped to the other kind, a skill (not a ticket) made from a lesson, a lesson of a parked or dropped ticket, a mark kept through a rebase conflict, a failed mark push, retro run inside the spkstack repo, implement-idea's report, and spkmode with notes of its own next to a run's lessons.
- 2026-12-23 implement-todo: review passed after 0 fix rounds. Pushed
