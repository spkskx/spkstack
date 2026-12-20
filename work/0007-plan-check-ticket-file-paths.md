---
id: 7
kind: ticket
title: plan-implementation: check ticket file paths exist
status: done
epic: none
type: feature
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
Level verification: before approval, plan-implementation checks that every file path named in a ticket's Acceptance criteria and Hints exists in the repo, or that the ticket says it will create that file.

## Acceptance criteria
- [ ] `skills/plan-implementation/SKILL.md` adds a step before the approval table: collect every repo path named in each ticket's Acceptance criteria and Hints, and confirm each path exists or is a file that ticket will create.
- [ ] A path that does not exist and is not marked as created by the ticket becomes a grilling question, with the closest existing file as `Recommended:` when one is obvious.
- [ ] The approval table shows a line per missing path, or "none found".
- [ ] A fresh run of the installed plan-implementation on a repo whose browser Platform lives at `src/platform/browser.ts` does not approve a ticket that names `src/platform/web.ts` unless the ticket says it will create that file.

## Evidence
- The fresh run's grilling question or approval table, showing the missing-path check.

## Out of scope
- Checking paths named only in the epic Approach.
- W2, which checks deliberately removed code rather than paths that never existed.
- Correcting kramacut `work/0026-platform-updater-bridge.md`, which still names `src/platform/web.ts`.

## Hints
- kramacut W26 Acceptance criteria: "`src/platform/web.ts` provides safe unavailable/no-op stubs."
- kramacut W26 build Log: "Browser stubs are in `src/platform/browser.ts` (the ticket named `web.ts`)."
- Copy: `skills/plan-implementation/SKILL.md` step 6.4, which already checks that every `W<id>` reference points at a file that exists.

## Plan
- Approach: in `skills/plan-implementation/SKILL.md` step 5, before the approval table, collect every repo path named in each ticket's Acceptance criteria and Hints. Confirm each path exists, or that the ticket says it will create that file. A missing unmarked path becomes a grilling question, with the closest existing file as `Recommended:` when one is obvious. Under the approval table, one line per missing path, or `none found`.
- Files: `skills/plan-implementation/SKILL.md`, `.claude-plugin/plugin.json` (bump above 0.27.0), `work/verify.md`, `work/evidence/7/`, this ticket.
- Copy: `skills/plan-implementation/SKILL.md` step 6.4, which already checks that every `W<id>` reference points at a file that exists.
- Out of scope: W2 (deliberately removed code), paths named only in the epic Approach, correcting kramacut `work/0026-platform-updater-bridge.md`.
- Evidence: a fresh `claude --plugin-dir` run of plan-implementation on a fixture repo whose browser Platform lives at `src/platform/browser.ts`, with an idea that names `src/platform/web.ts`. Capture the grilling question or approval table. If Claude CLI auth fails, save that output and record why in the Log. Do not invent an installed run.
- Risks: W2 also edits plan-implementation; this ticket only adds the missing-path check. Claude CLI is logged out, so the live run may be impossible.

## Questions

## Adjustments
- [x] 2026-12-20: this is AI harness/tool agnostic stack for development. (done in f3c42e3)

## Review

Ticket: W7 plan-implementation: check ticket file paths exist. Reviewed: 4b70c67 (6 commits)

| Criterion | Verdict | Evidence |
|---|---|---|
| SKILL.md adds a path check before the approval table | met | `skills/plan-implementation/SKILL.md:85` collects repo paths from each ticket's Acceptance criteria and Hints, then confirms each exists or that the ticket will create it. The approval table is at line 87. |
| Missing unmarked path becomes a grilling question with `Recommended:` | met | `skills/plan-implementation/SKILL.md:85`. Fresh run: `work/evidence/7/grilling-question.txt` asks about `src/platform/web.ts` with `Recommended: src/platform/browser.ts`. |
| Approval table shows a line per missing path, or "none found" | met | `skills/plan-implementation/SKILL.md:94`. `work/evidence/7/approval-table.txt:58` lists `src/platform/web.ts`. |
| Fresh run does not approve a ticket naming `src/platform/web.ts` | met | `work/evidence/7/fresh-run.txt:513` raises the grilling question, then `fresh-run.txt:528` shows the table and `Not approved`. Fixture `/tmp/spkstack-w7-fixture` HEAD `e531383` matches cited SHAs; `src/platform/browser.ts` exists and `src/platform/web.ts` is missing. Adjustment treats the stack as harness-agnostic, matching `work/verify.md` Limits. |
| Evidence | met | `work/evidence/7/grilling-question.txt` and `work/evidence/7/approval-table.txt` are the fresh run's question and table, and both show the missing-path check. |
| Adjustments | met | `- [x] 2026-12-20: this is AI harness/tool agnostic stack for development. (done in f3c42e3)` |
| Comments | met | no new comments outside the keep list |

Scope: in scope. Skill step, version bump 0.27.1 to 0.27.2, `work/` updates, `work/verify.md` row, and evidence files serve this ticket. W2's removed-code check stays in place.

Tautological tests: 0 tests added or changed. None found.

Result: all met, no tautological tests. For bugs and security, run `/code-review`.

## Log
- 2026-12-20 retro: filed from kramacut W24
- 2026-12-20 build-ticket: built. Checks: `claude plugin validate .` passed with warnings. Evidence files: `work/evidence/7/plugin-validate.txt`, `work/evidence/7/claude-auth-status.txt`, `work/evidence/7/installed-run.txt`. The live installed plan-implementation run could not be done: `claude auth status` shows loggedIn false, and `claude --plugin-dir` failed because the login reached its time limit. No grilling question or approval table from that run was captured. (3d735e6)
- 2026-12-20 fix-ticket: rebased onto origin/main, kept W2 removed-code check and this path check, set version 0.27.2. Captured a harness-agnostic fresh run of worktree `skills/plan-implementation/SKILL.md` on `/tmp/spkstack-w7-fixture` whose browser Platform lives at `src/platform/browser.ts`. The run raised `src/platform/web.ts` before approval. Grilling question and approval table in `work/evidence/7/`. Ticked the harness-agnostic adjustment. Left: none. (f3c42e3)
- 2026-12-20 implement-todo: review pass on 4b70c67. Push gate: `claude plugin validate .` passed, evidence captured, no unticked adjustment, hold false, version 0.27.2 above origin/main 0.27.1.
