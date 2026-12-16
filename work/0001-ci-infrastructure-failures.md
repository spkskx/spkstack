---
id: 1
kind: ticket
title: implement-todo: tell CI infrastructure failures from red code
status: ready
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level check: implement-todo, build-ticket and fix-ticket recognise a CI run whose jobs never started (billing, runner outage) as an infrastructure failure, not red code, and use the repo's local checks in its place.

## Acceptance criteria
- [ ] `skills/implement-todo/SKILL.md` step 1 reads the failed run's reason (job annotations or logs) and, when no job started, reports "CI did not run: <reason>" once instead of queuing a red-main fix.
- [ ] `docs/build-ticket.md` and `docs/fix-ticket.md` say the local checks from CLAUDE.md stand in when CI cannot run, and the push gate in `docs/ticket-contract.md` records which checks stood in.
- [ ] A fresh run of the installed implement-todo on a repo whose last CI run failed with "The job was not started" reports it as infrastructure and builds the queue.

## Evidence
- The fresh run's status block and report.

## Out of scope
- Fixing the CI provider's billing.

## Hints
- kramacut W5: every GitHub Actions run failed in about 4 s with "The job was not started because recent account payments have failed or your spending limit needs to be increased"; the orchestrator had to tell each subagent that local checks stand in for CI.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-16 retro: filed from kramacut W5
