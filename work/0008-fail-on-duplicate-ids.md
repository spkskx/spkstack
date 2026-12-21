---
id: 8
kind: ticket
title: "ticket-contract: fail on duplicate ids before a push"
status: ready
epic: none
type: bug
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
Level check: a push that adds epics or tickets stops when two files in `work/` share an id, and ids are assigned from the base branch as it is after the user's approval.

## Acceptance criteria
- [ ] `docs/ticket-contract.md` gives one command that prints every id used by more than one file in `work/`, and says every skill that files an epic or ticket runs it after its last rebase and before the push. Any output stops the push.
- [ ] `skills/plan-implementation/SKILL.md` step 6 starts with `git fetch origin` and a fast-forward, then recomputes the highest id. When the ids shown in the approval table are taken, it shifts them in the file names, the frontmatter, and every `W<id>` reference before writing, and tells the user the new ids.
- [ ] `skills/develop-skill/SKILL.md` step that files tickets, `skills/retro/SKILL.md` step 4, and `skills/implement-todo/SKILL.md` step 4.7 point at the same check.
- [ ] A fresh run of the installed plan-implementation, on a fixture repo where another commit takes the planned ids on `origin/<base>` while the approval is pending, writes its files with free ids and pushes no duplicate.

## Evidence
- Before: the current skill on the same fixture, with two files for one id in `ls work/`. After: the fresh run's output, and `ls work/` with no duplicate.
- The check's output on a fixture with two files for one id (it names the id) and on this repo's `work/` (no output).

## Out of scope
- Noticing that the other work overlaps with the plan (W9).
- Reserving ids across sessions.

## Hints
- kramacut W52: `9b1598c` added W37 to W39 with `df63949`, which already held W37 to W51, as its parent. `a87d60f` and `f5ea700` renumbered them to W52 to W54.
- Step 5 of plan-implementation says "Assign ids now", before the approval. Step 6.5 mentions a collision only when `origin/<base>` moved after the commit.
- A starting point: `ls work | grep -oE '^[0-9]{4}' | sort | uniq -d`.

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-21 retro: filed from kramacut W52
