---
id: 11
kind: ticket
title: "build-ticket: check the diff's comments before built"
status: ready
epic: none
type: feature
priority: p2
size: s
depends_on: []
hold: false
---

## Goal
Level check: a build does not end with `built` while its diff adds or changes a comment outside the keep list, so a leftover comment does not cost a fix round and a second review.

## Acceptance criteria
- [ ] `docs/no-comments.md` gives one way to list every comment a ticket's commits add or change, doc comments included, for the languages setup has profiles for.
- [ ] `docs/build-ticket.md` step 3 runs it before the `built` Log line, checks each comment against the keep list, and deletes the ones that do not qualify.
- [ ] `skills/review/SKILL.md` step 3 uses the same list for the Comments row, and names every comment outside the keep list in one review.
- [ ] A fresh run of `docs/build-ticket.md`, on a fixture ticket whose natural change leaves a doc comment that defines no contract on an exported function, ends with `built` and no such comment, and the review's Comments row is `met` the first time.

## Evidence
- The fresh run's comment list and its first review table.

## Out of scope
- Changing the lint rule in `skills/setup/profiles/typescript/no-comments.js`: it cannot tell whether a doc comment defines a contract.

## Hints
- kramacut W54's first review failed only on its Comments row, for one doc comment that "defines no contract". The fix deleted that one and "five others on code this ticket changed", which the review had not named.
- kramacut W33 also took a fix round for "a doc comment restating a name".
- Lint passed on W54: the rule allows any doc comment directly before an export.
- `docs/build-ticket.md` only says to follow the comment rules, under Limits.

## Plan
- Approach: one script, `docs/list-comments.py <range>`, prints every comment that overlaps a line the range adds or changes. It reads the whole file at the range's end, so a changed line inside a block comment or docstring counts, which a grep over the diff misses. The build runs it on `origin/<base>...HEAD`; the review runs the same and gives a verdict per listed comment. Whether a doc comment defines a contract stays a judgment, so `no-comments.md` gets one question to ask of each.
- Files: `docs/list-comments.py` (new), `docs/no-comments.md`, `docs/build-ticket.md` step 3, `skills/review/SKILL.md` steps 1 and 3, `.claude-plugin/plugin.json` (0.27.5), `work/verify/build-ticket-comment-check.md`, `work/evidence/11/`.
- Copy: none. The only script here is the oxlint rule, which needs a JS toolchain.
- Out of scope: the lint rule in `skills/setup/profiles/typescript/no-comments.js`, `docs/fix-ticket.md`, comments the ticket did not touch.
- Evidence: run the script on a sample repo with all profile languages. Then a fresh agent follows `docs/build-ticket.md` on a fixture ticket that moves exported functions with doc comments, some restating the signature and some defining a contract, and another fresh agent reviews the result. A baseline with origin/main's files on the same fixture shows whether the fixture leaves such a comment without the change.
- Risks: the script finds comments with regular expressions, not a parser, so it leans to listing too much. It needs `python3`.

## Questions

## Adjustments

## Review

## Log
- 2026-12-21 retro: filed from kramacut W52
- 2026-12-21 build-ticket: built. Checks: `claude plugin validate .` (`plugin-validate.txt`). Comments: `list-comments.py` on this ticket's range lists 0, and the Markdown and JSON it does not read add none. Evidence in `work/evidence/11/`. Comment list: `after-fresh-run.txt`, 5 listed, 4 deleted, 1 kept, `built W1`. First review table: `after-first-review.txt`, Comments `met`, `review: pass`. The script on all profile languages: `list-comments-languages.txt`. (e84d051)
- 2026-12-21 build-ticket: the first fixture did not exercise the deletion, because the agent dropped the restating comments while moving the code (`first-fixture-run.txt`). The second fixture, functions changed in place, did. The old docs on that fixture left all 5 comments (`before-fresh-run.txt`).
- 2026-12-21 build-ticket: naming every comment in one review was shown on a hand-scripted build (`review-names-every-comment.txt`). Limit: the verdict on a doc comment is still a judgment. A reviewer accepted all 5 of the old run's comments because they name the locale format, where the new build deleted 4 similar ones. The build was the stricter of the two, so this did not cost a fix round.
