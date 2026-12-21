---
id: 10
kind: ticket
title: "ticket-contract: one verify file per feature"
status: done
epic: none
type: engineering
priority: p2
size: m
depends_on: []
hold: false
---

## Goal
Level codebase: two builds that touch different features cannot conflict in the verify map, and the contract gives one rule for a rebase conflict that is only in `work/`.

## Acceptance criteria
- [ ] `docs/ticket-contract.md` moves the Features table out of `work/verify.md` into one file per feature, `work/verify/<feature>.md`, holding how to reach it and what to capture. `work/verify.md` keeps Run, Drive, and Limits.
- [ ] The contract says how an existing repo moves over: rows still in a Features table stay valid, and a build moves the rows it touches.
- [ ] `docs/build-ticket.md`, `docs/fix-ticket.md`, `docs/constraints.md`, `skills/setup/SKILL.md`, `skills/plan-implementation/SKILL.md`, and `skills/review/SKILL.md` describe the new layout wherever they mention verify rows.
- [ ] The Push gate in `docs/ticket-contract.md` says a new review is needed only when conflicts outside `work/` were resolved, and it agrees with Push step 1.
- [ ] This repo's own `work/verify.md` rows are moved.
- [ ] A fresh run of the installed implement-todo, on a fixture with two tickets that each add a feature, rebases the second onto the first with no conflict in the verify map.

## Evidence
- The fresh run's rebase output and the files under `work/verify/` in the fixture.
- `grep -rn 'verify' skills docs`, showing no instruction left to add a table row.

## Out of scope
- Conflicts in the epic's Tickets list or Log.
- Migrating other repos in one go.

## Hints
- kramacut Logs record `work/verify.md` conflicts, or both sides' rows being kept, in W14, W15, W26, W32, W38, W46, and W54.
- The Push gate says "A rebase that needed conflicts resolved needs a new review". Push step 1 keeps both sides of a conflict only in `work/` and carries on. kramacut W54 was "rebased onto W47 with one conflict, in `work/verify.md` only" and pushed without a new review.
- W6 removes duplicate rows after such a merge. With this layout it is mostly unnecessary: settle with the user whether to drop it.

## Plan
- Approach: `work/verify.md` keeps Run, Drive, and Limits, and each feature gets its own file, `work/verify/<feature>.md`, so two builds touching different features write different files. No index of features: it would be a new shared file to conflict in. The contract defines the layout, the move from an old Features table, and one rule for a rebase conflict: only a conflict resolved outside `work/` needs a new review. Every doc and skill that mentions verify rows points at the new layout.
- Files: `docs/ticket-contract.md`, `docs/build-ticket.md`, `docs/fix-ticket.md`, `docs/constraints.md`, `skills/setup/SKILL.md`, `skills/plan-implementation/SKILL.md`, `skills/review/SKILL.md`, `work/verify.md`, `work/verify/`, `.claude-plugin/plugin.json`, `work/evidence/10/`, this ticket.
- Copy: the contract's one file per epic or ticket, `work/<id>-<slug>.md`.
- Out of scope: conflicts in the epic, migrating other repos, W6 (stays as it is), W13 (what a feature entry holds beyond today's columns).
- Evidence: a fresh agent follows this worktree's `skills/implement-todo/SKILL.md` on a fixture repo with a local bare `origin` and two tickets that each add a feature. Save the second ticket's rebase output and the files under `work/verify/`. Save the `grep` output.
- Risks: the run may push the first ticket before the second is built, so no real rebase happens. The Log says so if it does.

## Questions

## Adjustments

## Review

Reviewed: b9b0c22 (3 commits), 2026-12-21. Result: `review: pass`

| Criterion | Verdict | Evidence |
|---|---|---|
| Contract moves the Features table to `work/verify/<feature>.md` | met | `docs/ticket-contract.md`, Evidence |
| Contract says how an existing repo moves over | met | old rows stay valid, a build moves each row it touches. Text only, the move was not run |
| The six named docs and skills describe the new layout | met | the reviewer's own grep found no leftover row instruction |
| Push gate and Push step 1 agree on when a new review is needed | met | `docs/ticket-contract.md`, Push gate and Push steps |
| This repo's own rows are moved | met | two files under `work/verify/`, same text |
| Fresh implement-todo run rebases the second ticket with no verify map conflict | met | `work/evidence/10/second-ticket-rebase.txt`. The reviewer replayed it, and showed that the old table does conflict |
| Evidence | met | rebase output, fixture verify files, grep |
| Comments | met | none added |

Scope: in scope. Tautological tests: none.

## Log
- 2026-12-21 retro: filed from kramacut W52
- 2026-12-21 build-ticket: built. Checks: `claude plugin validate .` passed with warnings (`work/evidence/10/plugin-validate.txt`). A fresh agent followed this worktree's `skills/implement-todo/SKILL.md` on a fixture with a local bare origin and W1, W2 each adding a CLI command. Both worktrees started at the same commit, W1 was pushed first, and W2 rebased onto it with no conflict (`second-ticket-rebase.txt`). The verify map ends with `slug.md` and `count.md`, and the old table row for an untouched feature is unchanged (`fixture-verify-map.txt`). `grep-verify.txt` has no instruction to add a row. Limits of the run: its queue approval came from the build's prompt, not a person, and reviewers read this worktree's review skill because the Skill tool loads an older installed copy. Not exercised: moving a row out of an old table, and a rebase conflict in that table. W6 is left as it is. (3bb0dc9)
- 2026-12-21 build-ticket: lessons from the fresh run, outside this ticket: after a rebase the Log and Review still cite the old shas, and nothing says who ticks the acceptance criteria.
- 2026-12-21 implement-todo: review passed, pushed (3bb0dc9)
