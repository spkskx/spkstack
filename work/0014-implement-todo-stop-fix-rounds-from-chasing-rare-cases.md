---
id: 14
kind: ticket
title: "implement-todo: stop fix rounds from chasing rare cases"
status: done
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
- Evidence: throwaway repos with a ticket parked after fix round 2, so the run's own review is the third. One kind has only a rare case left, the other can lose data. A fresh agent follows `skills/implement-todo/SKILL.md` on each. The seeded history and the user's scripted replies are stated in the evidence.
- Out of scope: limiting rounds for red checks or adjustments, and the round behavior before round 2.
- Risk: whether a finding is rare is a judgment, so doubt blocks.

## Questions

## Adjustments

## Review

Reviewed: a70016b (3 commits), 2026-12-23. Result: `review: pass`

| Criterion | Verdict | Evidence |
|---|---|---|
| 1. The Push gate says what blocks after fix round 2; data loss, security, and privacy always block | met | `docs/ticket-contract.md`, "Blocking and rare findings". Doubt blocks |
| 2. `review` marks each row blocking or rare with its input; the result line carries both counts | met | `skills/review/SKILL.md` steps 3 to 5, and the same line in the contract's Unattended runs section |
| 3. Step 4.4 and the "No cap on rounds" line change: after round 2, rare only, ask once, loop goes on | met | `skills/implement-todo/SKILL.md` steps 3, 4.4, 4.6, 4.7. No "no cap" wording left |
| 4. Yes: one ticket in the same push, named in the pushed Review. No: rounds go on | met | Push step 5. In the fixture, `d98f7bd` changes W2 and adds W3. The no path is text only |
| 5. A fresh agent asks once on a rare third review, then pushes and files on a yes | met | `data-loss-then-rare-run.txt`, matched against the fixture's origin by the reviewer |
| Evidence | met | Same file: data loss in W1's third review was fixed in rounds 3 and 4 and never offered. Seeded and scripted parts are stated |
| Comments | met | none added |

Scope: in scope. Tautological tests: none added. Notes: a no is kept only in the main session, so a later run that adopts the ticket asks again; `skills/implement-idea/SKILL.md` still sums up the approval as "fixed until it passes"; "ask once" does not say to send the question right away.

## Log
- 2026-12-23 retro: filed from kramacut, tickets and sessions of 2026-12-21 to 2026-12-23
- 2026-12-23 build-ticket: built. Checks: `claude plugin validate .` (`plugin-validate.txt`). Comments: only Markdown and JSON changed, 0 added. Evidence in `work/evidence/14/`. One fresh run showed both cases (`data-loss-then-rare-run.txt`): W1's third review found data loss, which was fixed in rounds 3 and 4 and never offered; W2, built from scratch, had only rare findings in its third review, was asked about once, and on a yes was pushed with the ticket W3 that its Review names. The user's replies were scripted. W1's history up to round 2 was seeded (`fixture-setup.txt`).
- 2026-12-23 build-ticket: what failed on the way. The first two runs, stopped at the queue, showed that "needs a fix" for an adopted ticket could spend a round on a head that only lacked a review: reworded, and run again on new fixtures. Two runs on the rare fixture asked about W1 while W2 went on, then auto mode denied their push of W2 (`rare-question-while-loop-goes-on.txt`). The first used a URL override, because the fixture's origin URL was relative. The second used a plain push. Neither was retried or worked around.
- 2026-12-23 build-ticket: not exercised: a no to the question, a yes ended by a changed head, an id taken by another push before the filing, and a ticket adopted with its question or yes still open.
- 2026-12-23 implement-todo: review passed after 0 fix rounds. Pushed
