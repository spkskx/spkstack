---
id: 16
kind: ticket
title: "implement-todo: start updates with one status line"
status: ready
epic: none
type: feature
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
Level prose, because it is about how a message is worded: the first line of every update answers "are we done?".

## Acceptance criteria
- [ ] `skills/implement-todo/SKILL.md` step 4 gives one format for the first line of every message during a run: how many tickets are on `<base>` out of the queue, what is running, and what the user has to do, or "nothing needed from you". For example: `Not done: 5 of 12 on main. W89 building, W93 in review. Nothing needed from you.`
- [ ] Step 6's report starts with the same line, saying `Done` or `Not done`, and lists what only the user can do right under it.
- [ ] `skills/spkmode/SKILL.md` uses the same line when the user asks how the work is going, covering every run in the session.
- [ ] Details of a fix or a review come after that line and stay short.
- [ ] A fresh agent following this repo's `skills/implement-todo/SKILL.md` on a two-ticket fixture starts every update and the report with the line.

## Evidence
- Every message of the fresh run, in order.

## Out of scope
- Changing how often updates are sent.

## Hints
- kramacut, 2026-12-21 to 2026-12-23: about 23 messages like "how's it", "are we done here?", and "are we good now?", often right after a long update.
- One of those updates described how undo works in detail and named the open state only in its last line. The next message was "are we done?".

## Plan
- Approach: `implement-todo` and `spkmode` share the line, so it is defined once in `docs/status-line.md`, as `CLAUDE.md` asks. Step 4 states what it holds with an example and points there. Step 6 and `spkmode` use it too.
- Files: `docs/status-line.md` (new), `skills/implement-todo/SKILL.md`, `skills/spkmode/SKILL.md`, `README.md`, `.claude-plugin/plugin.json`, `work/verify/implement-todo-status-line.md`.
- Imitated: `docs/grilling.md`, a format shared by two skills.
- The queue approval carries the line too: `Needs you: approve the queue`.
- A new need is said before the next tool call. That also settles W14's note that a question could first show up in the message that ends the run.
- Evidence: fresh agents on throwaway repos with one `ready` and one `needs-info` ticket, so both "needs you" and "nothing needed" come up. Every message is copied from the transcript by a script.
- Out of scope: how often updates are sent, and what the report lists.
- Risk: the line is prose, so an agent can still leave it off a short note.


## Questions

## Adjustments

## Review

Reviewed: 201967d (4 commits), 2026-12-23. Result: `review: fail 1 not met (1 blocking, 0 rare)`

| Criterion | Verdict | Evidence |
|---|---|---|
| Step 4 gives one format for the first line of every message | met | `skills/implement-todo/SKILL.md` step 4, `docs/status-line.md` |
| Step 6's report starts with the same line, with what only the user can do right under it | not met (blocking) | `skills/implement-idea/SKILL.md:38` still says the report is "headed with the epic (`W<id>` and its file)". Input: any `/spkstack:implement-idea` run. Missing: where the epic goes relative to the status line |
| spkmode uses the same line, covering every run in the session | met | `skills/spkmode/SKILL.md`, `spkmode-two-runs.txt` |
| Details come after the line and stay short | met | `docs/status-line.md`, `two-ticket-run.txt` |
| A fresh agent starts every update and the report with the line | met | `two-ticket-run.txt`: 7 of 7, compared with the run's transcript |
| Evidence | met | shas match the fixture's origin; seeded and scripted parts stated |
| Comments | met | none |

Notes, no row: `skills/implement-idea/SKILL.md:34` "status block" is easy to confuse with the status line; `docs/status-line.md` does not name implement-idea as a user of the line; `skills/implement-todo/SKILL.md:22` uses "status lines" for ticket status edits; under spkmode during a run it is unclear whether "are we done?" counts the run or the session.

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
- 2026-12-23 build-ticket: built. Checks: `claude plugin validate .` (`plugin-validate.txt`). Comments: only Markdown, JSON, and evidence text changed, 0 listed, 0 deleted, 0 kept. Evidence in `work/evidence/16/`. On the final text, a fresh agent started all 7 messages of a two-ticket run with the line, the report included, through a question, an "are we done?", and a real fix round (`two-ticket-run.txt`). A fresh spkmode session gave one count over two runs when asked how it was going (`spkmode-two-runs.txt`). The user's replies were scripted.
- 2026-12-23 build-ticket: what failed on the way (`earlier-runs.txt`). First text: two short notes between steps had no line, and the question of the `needs-info` ticket came only after the other ticket was pushed. Second text: a leftover folder nobody waits on made the end read `Not done: 2 of 2`. Both fixed in the text and run again. Two spkmode runs were given up before a build: in one the agent did not take this build's scripted "yes" as the user's, because the prompt had said a person was typing, and the prompt was corrected; the other was stopped for the second text.
- 2026-12-23 build-ticket: in the second run auto mode denied a review subagent's script that included deleting its own temporary files. Nothing was worked around; the folder is left in the scratch directory.
- 2026-12-23 build-ticket: not exercised: a rare-findings question, a `hold`, a stuck ticket, a red base, CI still going, an epic's run report, and spkmode asked with no run yet.
- 2026-12-23 build-ticket: lesson for `/spkstack:develop-skill`: `docs/list-comments.py` does not read shell files, so two runs read them by hand.
- 2026-12-23 fix-ticket: fix round 1: `implement-idea`'s report starts with the status line, then what only the user can do, then the epic. The four notes under the review are reworded too. No other line in `skills/`, `docs/`, or `README.md` gives a run's message or report another start. Checks: `claude plugin validate .` passes. Wording only, no new fresh run. Left: none
