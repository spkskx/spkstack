---
id: 11
kind: ticket
title: "build-ticket: check the diff's comments before built"
status: done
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

Reviewed: 77d4b87 (6 commits), 2026-12-21, after fix round 1. Result: `review: pass`

| Criterion | Verdict | Evidence |
|---|---|---|
| `docs/no-comments.md` gives one way to list every comment the commits add or change, for the profile languages | met | `docs/list-comments.py`. The earlier failing cases now list. On about 18,000 real JS, TS, Go, and Rust files, every comment an independent reference found is in the output, 4 of them cut short |
| `docs/build-ticket.md` step 3 runs it before the `built` Log line, judges each comment, deletes the ones that do not qualify | met | step 3.5 |
| `skills/review/SKILL.md` step 3 uses the same list and names every comment outside the keep list | met | `review-names-every-comment.txt`, 3 of 3 named |
| Fresh run ends `built` without the comment, and the first review's Comments row is `met` | met | `after-fresh-run.txt`, `after-first-review.txt`. The run predates the script fix; the current script gives the same list on that fixture |
| Evidence | met | both captured |
| Comments | met | the script lists 0 on this ticket |

Scope: in scope. Tautological tests: none.

Gaps the reviewer found, not stated in `docs/no-comments.md`:
- A `/*` in a string with a `*/` in a later string prints as one block, with any real comment between them inside it and not on its own line.
- Files under `work/` are left out of the `not read` lines.

## Log
- 2026-12-21 retro: filed from kramacut W52
- 2026-12-21 build-ticket: built. Checks: `claude plugin validate .` (`plugin-validate.txt`). Comments: `list-comments.py` on this ticket's range lists 0, and the Markdown and JSON it does not read add none. Evidence in `work/evidence/11/`. Comment list: `after-fresh-run.txt`, 5 listed, 4 deleted, 1 kept, `built W1`. First review table: `after-first-review.txt`, Comments `met`, `review: pass`. The script on all profile languages: `list-comments-languages.txt`. (e84d051)
- 2026-12-21 build-ticket: the first fixture did not exercise the deletion, because the agent dropped the restating comments while moving the code (`first-fixture-run.txt`). The second fixture, functions changed in place, did. The old docs on that fixture left all 5 comments (`before-fresh-run.txt`).
- 2026-12-21 build-ticket: naming every comment in one review was shown on a hand-scripted build (`review-names-every-comment.txt`). Limit: the verdict on a doc comment is still a judgment. A reviewer accepted all 5 of the old run's comments because they name the locale format, where the new build deleted 4 similar ones. The build was the stricter of the two, so this did not cost a fix round.
- 2026-12-21 implement-todo: parked. Review 1 not met: `list-comments.py` silently misses comments in TSX and Rust. (9fd64ca)
- 2026-12-21 fix-ticket: rebased onto origin/main (e84d051 is now cb39943, version 0.27.7). Fixed the failed row: `docs/list-comments.py` no longer guesses where a string or regex ends. Python goes through `ast` and `tokenize`, and a file they reject is printed as `not read`. JS, TS, Go, and Rust list every `//` and closed `/*`, so a string that looks like a comment is listed too. Rust attributes are read to their closing bracket. Each reported case was reproduced first, with neighbours: 12 of 40 comments missed before, 0 after (`list-comments-cases.txt`, `before-list-comments-cases.txt`, `after-list-comments-cases.txt`). On real files, no comment a parser finds is missed (`list-comments-real-files.txt`); Rust had no parser to compare with. Limits are in `docs/no-comments.md`. Corrected the fixture in `work/verify/build-ticket-comment-check.md`. (c004a35)
- 2026-12-21 fix-ticket: reran the script on the surviving fixtures and the sample repo. The fresh runs' lists are unchanged, so the fresh build and its first review were not repeated. `list-comments-languages.txt` gained 3 strings that look like comments. Checks: `claude plugin validate .` (`plugin-validate.txt`). Comments on this ticket: 0 listed. Left: none.
- 2026-12-21 implement-todo: review passed after fix round 1, pushed (cb39943, c004a35, 77d4b87)
