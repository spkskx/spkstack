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

## Questions

## Adjustments

## Review

## Log
- 2026-12-16 retro: filed from kramacut W5
