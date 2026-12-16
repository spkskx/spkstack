---
id: 3
kind: ticket
title: ticket-contract: mark tickets that need the user present
status: ready
epic: none
type: feature
priority: p2
size: m
depends_on: []
hold: false
---

## Goal
Level codebase: a ticket says in its frontmatter when its build or evidence needs the user at their machine, so implement-todo plans for it instead of blocking mid-run.

## Acceptance criteria
- [ ] `docs/ticket-contract.md` adds `needs_user:` (empty, or what the user must do and when, for example "quit the dev app for the live evidence").
- [ ] `skills/plan-implementation/SKILL.md` fills it for tickets whose evidence needs the user's app, browser sign-in, or hardware, and shows it in the approval table.
- [ ] `skills/implement-todo/SKILL.md` asks for those moments in its status block and runs those tickets together while the user is there; a subagent that hits an unplanned need parks with the reason instead of retrying.
- [ ] A fresh run of the installed plan-implementation on an idea with live-app evidence fills `needs_user`.

## Evidence
- The written ticket's frontmatter and the approval table from the fresh run.

## Out of scope
- Automating sign-ins.

## Hints
- kramacut W5 W6 Log: the live check was blocked first by the user's app holding the ports, then by "All Gemini accounts are resting", then by the Google sign-in page; the plan did not mark any of it.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-16 retro: filed from kramacut W5
