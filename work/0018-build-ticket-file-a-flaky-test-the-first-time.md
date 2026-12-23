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

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
