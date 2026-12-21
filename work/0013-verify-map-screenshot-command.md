---
id: 13
kind: ticket
title: "setup: verify map names a working screenshot command"
status: done
epic: none
type: feature
priority: p3
size: s
depends_on: []
hold: false
---

## Goal
Level verification: the verify map names a command that saves a screenshot to a file, tried once when the map is written, so builds do not have to find one.

## Acceptance criteria
- [ ] `docs/ticket-contract.md`, Evidence: for an app with a screen, Drive names the command or tool that writes a `.png` to a given path. The example no longer suggests that the browser pane alone is enough.
- [ ] `skills/setup/SKILL.md` runs that command once against the app before writing Drive. When none works, it says so under Limits.
- [ ] The contract's scaffold paragraph (Sizing rule) asks the same of the first `work/verify.md`.
- [ ] A fresh run of the installed setup, on a fixture web app, writes a Drive section whose screenshot command produces a `.png` when run as written.

## Evidence
- The Drive section from the fresh run and the `.png` its command wrote.

## Out of scope
- Recording GIFs.
- Fixing kramacut's own `work/verify.md`.

## Hints
- kramacut W54 Log: "Screenshots taken with headless Chrome on the web UI, since the browser pane cannot save files".
- kramacut's Drive section lists the browser pane, while several of its feature rows each explain the headless Chrome flags again.

## Plan
- Approach: the contract's Evidence section owns the rule (Drive names a command that writes a `.png`, tried once, else Limits says none works), and the Sizing rule points the scaffold at it. Setup's step 6 runs the trial before writing Drive, or in step 7 when the app needs an install first. The command goes in runnable as written, with a real URL and path.
- Files: `docs/ticket-contract.md`, `skills/setup/SKILL.md`, `skills/plan-implementation/SKILL.md` (it can also create `work/verify.md`), `work/verify/setup-screenshot-command.md`, `.claude-plugin/plugin.json`, `work/evidence/13/`, this ticket.
- Copy: `work/verify/implement-todo-verify-map.md` for the feature file.
- Out of scope: GIFs, kramacut's own map, existing `work/verify.md` files (setup leaves them as they are).
- Evidence: a fresh agent follows this worktree's `skills/setup/SKILL.md` on a fixture web app with a local bare `origin`. Then run the Drive command exactly as committed, from a new clone, and look at the `.png`.
- Risks: the build stands in for the user's answers and approval in the fresh run. A command found on this machine may not exist on another.

## Questions

## Adjustments

## Review

Reviewed: 4dd78a4 (5 commits), 2026-12-21. Result: `review: pass`

| Criterion | Verdict | Evidence |
|---|---|---|
| Contract's Evidence: Drive names what writes a `.png` to a given path, and the browser pane alone is not enough | met | `docs/ticket-contract.md`, Evidence |
| Setup runs the command once before writing Drive, and says so under Limits when none works | met | `skills/setup/SKILL.md` step 6. The "none works" and step 7 paths were not exercised |
| Scaffold paragraph asks the same of the first `work/verify.md` | met | `docs/ticket-contract.md`, Sizing rule |
| Fresh setup run writes a Drive command that produces a `.png` as written | met | the reviewer cloned the fixture, ran the command with only the output path changed, and got a byte-identical image |
| Evidence | met | `drive-command.png` shows the fixture's notes page |
| Comments | met | none added |

Scope: in scope. Tautological tests: none.

## Log
- 2026-12-21 retro: filed from kramacut W52
- 2026-12-21 build-ticket: built. Checks: `claude plugin validate .` passed with warnings (`work/evidence/13/plugin-validate.txt`). A fresh agent followed this worktree's `skills/setup/SKILL.md` on a fixture web app with a local bare origin, with no screenshot tool named in its prompt. It tried `playwright screenshot` once in step 6 and pushed the `work/verify.md` in `fresh-run-verify-md.txt`. The build then cloned that origin, started the app, and ran the Drive command as written: exit 0 (`drive-command-run.txt`), and the image shows the notes page (`drive-command.png`). An earlier fresh run, on the first wording, tried a different output path than the one it wrote down, so step 6 now says to run the command exactly as Drive will have it. Limits of the run: its answers and approval came from the build's prompt, not a person, and the fresh agent read this worktree's files by path because the Skill tool loads an older installed copy. Not exercised: no screenshot command works, an app that needs an install first (the step 7 trial), and a scaffold ticket's first `work/verify.md`. (a85b9df)
- 2026-12-21 build-ticket: lessons from the fresh runs, outside this ticket: setup step 4 has no path for a user who declines all tooling when a profile exists, the JS/TS profile knows only vitest and jest as test runners, and the Work paragraph does not say whether to fill in `<base>`.
- 2026-12-21 implement-todo: review passed, pushed (2c945ac, a85b9df)
