---
id: 2
kind: ticket
title: plan-implementation: check the plan against deliberately removed code
status: ready
epic: none
type: feature
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
Level verification: before approval, plan-implementation checks that every tool, file and API the tickets rely on exists and was not removed on purpose, and grills on each finding.

## Acceptance criteria
- [ ] `skills/plan-implementation/SKILL.md` adds a step before the approval: list what each ticket relies on, search the repo for it, for removal lists and deprecation notes, and `git log -S` for its removal; each hit becomes a grilling question.
- [ ] The approval table shows a line per finding, or "none found".
- [ ] A fresh run of the installed plan-implementation on a repo where a needed tool sits in a removed-tools list raises it before approval.

## Evidence
- The fresh run's grilling question and approval table.

## Out of scope
- Checking third-party APIs online.

## Hints
- kramacut W5: the approved plan used MCP generate tools that `src/mcp/removed.ts` had removed on purpose; found after approval, it forced a replan (dev-only tools, then W6 dropped).

## Plan
- Approach: add a step in `skills/plan-implementation/SKILL.md` after tickets are sliced and ids assigned, and before the approval table. For each ticket, list every tool, file, and API it relies on. Search the repo for each item, search removal lists and deprecation notes, and run `git log -S` for its removal. Each hit becomes a grilling question. Show one line per finding, or "none found", with the approval table.
- Files: `skills/plan-implementation/SKILL.md`, `.claude-plugin/plugin.json` (version bump), `work/verify.md` (feature row), `work/evidence/2/`.
- Copy: `skills/plan-implementation/SKILL.md` step 5, which already grills a slicing decision before showing the table.
- Out of scope: checking third-party APIs online; W7 missing-path check; W3 `needs_user`; W4 merge rules.
- Evidence: live interactive plan-implementation needs the user for grilling and approval, so an unattended run cannot finish it. Capture the skill text, a dry check on a fixture repo whose needed tool sits in a removed-tools list, and `claude plugin validate .`. Log why the live run was not done.
- Risks: W7 and W3 also edit this skill later; this ticket only adds the removed-code check.

## Questions

## Adjustments

## Review

## Log
- 2026-12-16 retro: filed from kramacut W5
- 2026-12-20 build-ticket: built. Checks: `claude plugin validate .` passed with warnings (pre-existing CLAUDE.md and missing icon). Evidence in `work/evidence/2/`: skill step, dry check on a fixture whose `generateImage` sits in `src/mcp/removed.ts`, plugin validate, version 0.27.1. Live fresh run of plan-implementation not captured: `claude -p` failed to authenticate, and the skill waits for grilling and approval so an unattended interactive run cannot finish. Dry check is the stand-in. (4b3a92e)
