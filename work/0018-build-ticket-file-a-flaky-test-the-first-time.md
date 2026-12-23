---
id: 18
kind: ticket
title: "build-ticket: file a flaky test the first time"
status: ready
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level check: a test that fails in the full run and passes alone gets a bug ticket the first time it is seen, so later tickets do not pay for it again.

## Acceptance criteria
- [ ] `docs/build-ticket.md` step 3.3 and `docs/fix-ticket.md` step 3.3 say what to do when a test outside the ticket's change fails in the full run: run it alone, and when it passes, record in the Log the test's file and name, the failure, and the load.
- [ ] The run then repeats the full checks once. A second failure of the same test parks the ticket as today.
- [ ] `skills/implement-todo/SKILL.md` step 4.2 reads that Log line and files a `bug` ticket in a `work:` commit, unless an open ticket already names the test. The status line names the ticket.
- [ ] The build does not raise the test's time limit, skip it, or delete it.
- [ ] A fresh agent following this repo's `skills/implement-todo/SKILL.md`, on a fixture with a test that fails only on its first full run, files one ticket, and does not file a second when the next build meets the same test.

## Evidence
- The fresh run's Log line, the filed ticket, and `ls work/` after the second build.

## Out of scope
- Fixing the flaky test.

## Hints
- kramacut W164: `editChat` failed in W133, W134, and W135, and `createProject` in W87, before a ticket was filed.
- kramacut W129 run report: the test "waits 4 s and fails on a busy computer; it cost several second runs of the tests".
- W17 lowers how often this happens. It does not replace this ticket.

## Plan
- Approach: a Flaky tests section in `docs/ticket-contract.md` holds the steps (load, could the ticket have broken it, run alone, Log line, one repeat) and the one line format. `build-ticket.md` 3.3 and `fix-ticket.md` 3.3 state the rule and point there. implement-todo 4.2 finds the lines and files the ticket.
- Decisions: "cannot tell" counts as the ticket's own failure. A different flaky test on the repeat gets its line and parks too, with no third run. The same rule holds in Push step 3 and in a base fix or push, so a flake there does not start a fix with nothing to fix. A fix stuck on a flaky test ends `not fixed`, which makes the ticket stuck instead of looping.
- Filing is covered by the queue approval, happens before the next build starts, and does not add the ticket to the run's queue. The status line names it from then on.
- Files: the three docs, `docs/status-line.md`, `skills/implement-todo`, `skills/implement-idea`, `README.md`, `.claude-plugin/plugin.json`, `work/verify/implement-todo-flaky-test.md`.
- Imitated: the lesson line and its grep (W19), the rare findings ticket (W14).
- Evidence: fresh agents on throwaway repos: two builds that meet one flake, and a test that fails in both full runs.
- Out of scope: fixing the flaky test, a CI run that is red on a flake.
- Risk: prose, so it depends on the agents writing the line in the exact form.

## Questions

## Adjustments

## Review

Reviewed: 1cc8471 (6 commits, after fix round 1), 2026-12-23. Result: `review: fail 1 not met (1 blocking, 0 rare)`

| Criterion | Verdict | Evidence |
|---|---|---|
| build-ticket 3.3 and fix-ticket 3.3: run it alone, record file and name, failure, load | met | both steps, and the contract's Flaky tests steps 1 to 4 |
| Full checks repeat once, a second failure of the same test parks | met | contract step 5; `second-failure-parks.txt` |
| implement-todo 4.2 reads the line, files a `bug` ticket unless an open one names the test, status line names it | met | step 4.2, `docs/status-line.md`, `two-builds-one-ticket.txt` |
| No raised time limit, skip, or delete | met | build-ticket 3.3, fix-ticket Limits, the contract |
| A fresh agent files one ticket, and no second when the next build meets the test | met | `two-builds-one-ticket.txt` |
| Evidence | met | shas and times agree; seeded and scripted parts stated |
| Comments | met | none |
| Added: a build that overlaps the flaky test's fix files that test a second time | not met (blocking) | Input: a queue holds W3 (the flaky test's ticket) and W5. W5 is built from an `origin/<base>` without W3's fix, meets the test, and writes the line. W3 is pushed while W5 is still building. Step 4.2 then finds only W3, which is `done`, and files a new ticket for a fixed test. The commands were run by the reviewer in that state. `origin/main` files nothing |

What would settle it: when a `done` ticket names the test and its fix is not in the commit the failing run was built on, file nothing and mark the line with that ticket.

Notes, no row: (1) contract step 2 reads the changes with `git diff origin/<base>`, which also shows other tickets' pushes in reverse; `git diff $(git merge-base origin/<base> HEAD)` shows only this ticket's. (2) a test that fails twice under load and passes once on `origin/<base>` loses its line: the text could say so. (3) implement-todo steps 4.1 and 4.6 do not mention the exception to the limit of 3. (4) Hard limits name the flaky test's ticket, but not the mark on the Log line.

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
- 2026-12-23 build-ticket: built. Checks: `claude plugin validate .` (`plugin-validate.txt`). Comments: only Markdown, JSON, and evidence text changed, 0 listed, 0 deleted, 0 kept. Evidence in `work/evidence/18/`. In `two-builds-one-ticket.txt` the builds of W1 and W2 both met `tests/search.sh` and wrote the line, the run filed W3 after the first and nothing after the second. In `second-failure-parks.txt` the test failed in the repeat too: W1 parked, W2 was filed, one fix round changed nothing, and W1 was reported stuck. The approvals were scripted.
- 2026-12-23 build-ticket: how the flake was made: a 4 s index build against the test's 2 s limit, on a cache each new worktree starts without. It is not caused by load. Every agent saw this, and two noted as a lesson that the test passes alone only on what the red run left behind. The rule now says that still counts, and that the line says so.
- 2026-12-23 build-ticket: a first run on the same fixture as `two-builds-one-ticket.txt` also filed one ticket for two builds, but its final status line did not name it. The text said only the first message after the filing. Changed to every message from then on, and run again on a new fixture, which is the run in evidence. `second-failure-parks.txt` was not run again after that change.
- 2026-12-23 build-ticket: not exercised: a flake that comes from load, a flake in a Push step or a base fix, a different flaky test failing on the repeat, a fix that ends green after a flake, a flaky line in an adopted ticket, a rejected push of the filed ticket, building the filed ticket and unsticking the parked one, a runner that names single tests, and `implement-idea`.
- 2026-12-23 fix-ticket: fix round 1: both blocking rows fixed. (1) The contract's Flaky tests step 2 now rules the ticket out first: anything it adds to the full run that could reach the test, a new test included, or that cannot be ruled out, is a normal red check. After a second failure a full run on `origin/<base>` decides: green there means the ticket broke it, the line is deleted, and the fix works on it. (2) implement-todo step 4.2 marks each handled line with its ticket, `flaky test (W<id>)`, so an adopted ticket does not file it again. Notes: a ticket stuck on a flaky test is not pushed, and only a head change outside `work/` lifts stuck (1); that test's own ticket, once the user adds it, goes first, past the limit of 3 (2); in a base fix or push the line goes in the commit message, and a flaky test that fails on `origin/<base>` too does not hold the push up (3). Nothing left.
- 2026-12-23 fix-ticket: evidence, all replaced and run on the new text: `two-builds-one-ticket.txt`, `second-failure-parks.txt` (now with the run on `origin/main`), and new `adopted-after-the-fix.txt` (the commands before and after the mark, then a second run that adopts W1, files nothing, and pushes it) and `ticket-caused-failure.txt`. In the last one the fix agent repaired a ticket seeded with a wrong flaky line. The build agent on the old text also found the cause by itself, so that run shows no difference between the texts: the old text allowed the mistake, it did not force it. The seeded parts are named in each file. The approval line's "cannot have broken" was worded after the two first runs.
- 2026-12-23 fix-ticket: not exercised: a build that writes the line, fails twice, and finds `origin/<base>` green; a flaky test's ticket added to the run past the limit of 3; a flake in a Push step, base fix, or base push; two unmarked lines left by a run that was cut off after its ticket was already done.
- 2026-12-23 fix-ticket: fix round 2: the blocking row is fixed. The flaky line now ends with the base commit the failing run was on (`Base <sha>`), because a rebase before the line is read would hide it. When only a `done` ticket names the test, step 4.2 checks whether the commit that made it `done` is an ancestor of that base: no, nothing is filed and the line is marked with it; yes, the test is flaky again and gets a new ticket that names the old one. This also covers an unmarked line left by a cut-off run. Notes: (1) step 2 diffs against the base commit; (2) the contract says a real flake can lose its line and is recorded by the next ticket that meets it; (3) the limit of 3 and its one exception are stated in Hard limits, and steps 3, 4.1, 4.4, and 4.6 agree with it; (4) Hard limits name the mark. Nothing left.
- 2026-12-23 fix-ticket: evidence: new `done-ticket-names-the-test.txt` runs the real commands in the reviewer's state, in the same state after a rebase, and with the fix in the base. `two-builds-one-ticket.txt` was run again with a fresh agent, because the line and the build text changed. `second-failure-parks.txt`, `adopted-after-the-fix.txt`, and `ticket-caused-failure.txt` ran on the text of fix round 1: their lines have no `Base`, and the steps they show did not change. Not exercised by an agent: filing for a test that is flaky again, and the exception to the limit of 3.
