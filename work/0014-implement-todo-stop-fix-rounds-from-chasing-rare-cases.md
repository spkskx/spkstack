---
id: 14
kind: ticket
title: "implement-todo: stop fix rounds from chasing rare cases"
status: ready
epic: none
type: feature
priority: p1
size: m
depends_on: []
hold: false
---

## Goal
Level codebase: a ticket stops going round fix and review once it works in normal use and is no worse than the base branch. Rarer cases become their own ticket.

## Acceptance criteria
- [ ] `docs/ticket-contract.md` Push gate says what a finding must be to block a push after fix round 2: an acceptance criterion not met in normal use, or behavior worse than on `origin/<base>`. Data loss, security, and privacy findings always block.
- [ ] `skills/review/SKILL.md` marks each `not met` or `unclear` row as blocking or rare by that rule, with the input that shows it, and the result line in the contract's Unattended runs section carries both counts.
- [ ] `skills/implement-todo/SKILL.md` step 4.4, and the "No cap on rounds" line in step 3, change: after round 2, when only rare findings are left, it asks the user once whether to push and file them as a ticket. The loop goes on while it waits.
- [ ] On a yes, the rare findings are filed as one ticket in the same push, and the pushed ticket's Review names it. On a no, the fix rounds go on.
- [ ] A fresh agent following this repo's `skills/implement-todo/SKILL.md`, on a fixture ticket whose third review finds only a rare case, asks once, then pushes and files the ticket on a yes.

## Evidence
- The fresh run's status lines, question, and the filed ticket.
- The same run with a data loss finding in the third review: it is fixed, not offered for a push.

## Out of scope
- Limiting rounds for red checks or unticked adjustments.

## Hints
- kramacut W62 and W66: "review pass after 5 rounds". W118: fix round 5 on 2026-12-23.
- kramacut W104, chat 2026-12-22: "Each review round finds something rarer, while `main` still has the bigger problem". The user answered "Push on those terms".
- Late rounds also found real faults: W81 round 4 found that the chat could overwrite a hand edit. The rule must keep blocking those.

## Plan
- Approach: define blocking and rare once, under the contract's Push gate. `review` marks each failed row and prints both counts. `implement-todo` keeps today's behavior through the second review; from the third on, `0 blocking` leads to one question instead of a fix. The gate, the Push steps, the fix, the end condition, and adoption of a parked ticket all follow the user's answer.
- Files: `docs/ticket-contract.md`, `docs/fix-ticket.md`, `skills/review/SKILL.md`, `skills/implement-todo/SKILL.md`, `README.md`, `.claude-plugin/plugin.json`, `work/verify/implement-todo-rare-findings.md`.
- Imitated: the `Adjustments` rules, which also thread one state through review, fix, and gate.
- Evidence: two throwaway repos, each with a ticket parked after fix round 2, so the run's own review is the third. One has only a rare case left, the other can lose data. A fresh agent follows `skills/implement-todo/SKILL.md` on each. The seeded history and the user's scripted replies are stated in the evidence.
- Out of scope: limiting rounds for red checks or adjustments, and the round behavior before round 2.
- Risk: whether a finding is rare is a judgment, so doubt blocks.

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
