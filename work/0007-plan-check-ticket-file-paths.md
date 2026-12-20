---
id: 7
kind: ticket
title: plan-implementation: check ticket file paths exist
status: ready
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

## Questions

## Adjustments

## Review

## Log
- 2026-12-20 retro: filed from kramacut W24
