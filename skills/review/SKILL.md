---
name: review
description: Review a ticket's commits against its acceptance criteria and evidence, flag work outside its scope and tests that would pass with the behavior broken, and report one review table. Use when the user wants to review a ticket's work, check a build against its ticket, see if the commits do what the ticket asked, check tests for tautological tests, check for comments that break the no-comments rule, or check what /spkstack:implement-todo pushed.
argument-hint: "[W<id>] [--unattended]"
compatibility: Requires git. Run from the main checkout or the ticket's worktree.
---

# review

Check one ticket's commits against the ticket: does each acceptance criterion hold, is the evidence there and convincing, does the change stay in scope, and can its tests fail? Report one table. Work is tracked in the repo's `work/` folder, never in GitHub issues or pull requests.

Read the spkstack ticket contract once at the start: `../../docs/ticket-contract.md`, relative to this skill's base directory. Tests are judged against `../../docs/tautological-tests.md` (same base): its two-edit check and its list of common causes. Read it once at the start. Do not restate it in the table; name the cause. Comments are judged against the keep list in `../../docs/no-comments.md` (same base). Findings a check could catch next time are named as `../../docs/constraints.md` (same base) describes.

Ticket argument (may be empty): $ARGUMENTS

- If `--unattended` is present, run in unattended mode (below).

This is a ticket review, not a code review. For bugs and security, suggest `/code-review` and `/security-review`.

## Hard limits

- Read-only. The one exception: in an attended run, after the user says yes, write the table into the ticket's Review section (step 5).
- Do not change code. Commit, rebase, and push only as step 5 allows, and check nothing out otherwise.
- Do not run the repo's full checks. Run only the ticket's own tests, or the command that settles one criterion or finding, and only when the diff and the captured evidence do not settle it.
- Do not hunt for bugs or style issues. Judge the criteria, the evidence, the scope, and whether the tests can fail. Do not generate inputs in bulk (random or made-up projects, every ordering) to find one that fails: use the inputs the criterion, the evidence, and normal use suggest.
- After a fix round, check that the last review's findings are settled and that the fix broke nothing the criteria name. Do not widen the search to rarer inputs than the last review used.
- A missing feature or a better design is not a finding when no criterion asks for it. Leave it out of the table.
- Do not rewrite or suggest replacement tests. Name the problem; fixing it is the builder's job.
- Every verdict cites evidence: a file and line, a test, a file under `work/evidence/<id>/`, or a command and its output. No evidence means `unclear`, not `met`.
- Write concisely. No em dashes. No emoji.

## Unattended mode

For another skill that runs this one without a user in the loop, such as `/spkstack:implement-todo`, always from an agent that did not write the code. Follow the contract's review subsection under Unattended runs: it needs a ticket id, never asks, writes nothing, prints the table, and makes the last line `review: pass` or `review: fail <n> not met (<b> blocking, <r> rare)`. Without `--unattended`, ignore this section.

## 1. Find the ticket and the commits

1. The ticket: the id given (`W12` or `12`). None given: in a ticket's worktree, the ticket whose id the worktree path ends with; otherwise ask which.
2. Read the ticket file from the working tree when you are in its worktree, else from `origin/<base>`. Take its Acceptance criteria, Evidence, Out of scope, Adjustments, and Log. If it has no acceptance criteria, stop and say the ticket cannot be reviewed this way; suggest `/code-review`.
3. The epic: the ticket's `epic`. Read its Out of scope and its Tickets list, so work that belongs to a sibling ticket can be named.
4. The commits:
   - In a worktree with commits not on `origin/<base>`: `git log origin/<base>..HEAD` and `git diff origin/<base>...HEAD`.
   - Otherwise (a `done` ticket): the commits on `origin/<base>` whose message starts `W<id>:` (`git log origin/<base> --grep '^W<id>:' --format=%H`). Diff each against its parent.
   - No commits found: stop and say so.

## 2. Read the change

- The full diff. For a large diff, start from the file list and read the parts each criterion needs. When a criterion depends on code the change did not touch, read it at the reviewed head.
- Every test the diff adds or changes: the file and the test name (`it`, `test`, `def test_`, `#[test]`, `func Test`, and similar), and the code under test.
- The files under `work/evidence/<id>/` and the Log lines that name evidence or say why it could not be captured.

## 3. Judge

For each acceptance criterion, in the ticket's order, give one verdict:

- **met**: the diff, a test, or the evidence shows it. Cite it.
- **not met**: the diff contradicts it or leaves it out. Say what is missing.
- **unclear**: it cannot be shown from the diff, the tests, and the evidence. Say what would show it.

Then one row named `Evidence`:

- **met**: every item in the ticket's Evidence section is captured (a file under `work/evidence/<id>/`, or a Log line with the command and its output), and it shows what the item says. A `bug` ticket shows the bug before and gone after. A change to what users see has a screenshot or GIF.
- **not met**: an item is missing, shows something else, or is a placeholder.
- **unclear**: the Log gives a reason it could not be captured. Say whether the reason holds and what would settle it.

Then one row named `Adjustments`, only when the ticket has any: `met` when every line is ticked with a commit or a reason, else `not met`.

Then one row named `Comments`: list every comment the ticket's commits add or change, as `no-comments.md` says in "List a ticket's comments" (for a `done` ticket, each commit's range, leaving out a comment a later commit of the ticket deleted), and judge each one against the keep list. `met` when none falls outside it, else `not met` with the `file:line` of every one that does, not only the first, so one fix clears them all. A comment that claims a constraint (`do not remove`, `IMPORTANT`) is named with the constraint it claims.

When judging shows something that behaves worse than on `origin/<base>`, or loses data or breaks security or privacy, and no criterion covers it, add a `not met` row named for what breaks. Do not hunt for these.

Then mark each `not met` or `unclear` row **blocking** or **rare**, as the contract's Push gate says under "Blocking and rare findings":

- Give the input or state that shows it, and what happens, for every finding in the row. Run it when you can. A finding with no input to name (a missing part, a comment) says what is missing and blocks.
- For a rare one, say what `origin/<base>` does with the same input (`git show origin/<base>:<file>`), or that the feature is not there.
- Mark by the finding alone, not by how many reviews the ticket has had.

Then check scope:

- Changes that serve no criterion or the ticket's goal.
- Changes that hit the ticket's or the epic's Out of scope, or that belong to a sibling ticket (name it).
- Version bumps, `work/` updates, `work/verify.md` and `work/verify/<feature>.md` changes, and housekeeping the repo's `CLAUDE.md` requires are in scope.
- A copied suppression, workaround, or commented-out code: name it.

Then check each test from step 2 with the doc's first edit: break the behavior the test name claims (a wrong value, a skipped effect, an effect done twice). Would the test still pass?

- **Yes**: flag it. Name the file, the test, the cause from the doc's list, and the edit that would leave it green.
- **No, or it depends on code you cannot see**: do not flag it. Flag only what you can show.

Flag a test that fails the doc's second edit (pinned to internals) only when the cause is plain from the diff. List tests with no finding as a count.

For each finding a lint rule, a type, or a test could catch next time, add `(could be a check)` after it.

## 4. The table

```markdown
## Review

Ticket: W<id> <title>. Reviewed: <short sha of the head> (<n> commits)

| Criterion | Verdict | Evidence |
|---|---|---|
| <criterion, shortened> | met | `path/to/file:42` |
| ... | not met (blocking) | <what is missing, and the input that shows it> |
| ... | not met (rare) | <the unusual input, what happens, and what the base does with it> |
| Evidence | met | `work/evidence/<id>/after-signed-in.png` |
| Comments | met | no new comments outside the keep list |

Scope: <in scope, or each change outside it and why>

Tautological tests: <N> tests added or changed. <None found, or one line each: `file` > `test`: cause; still passes when ...>

Result: <all met | N not met | N unclear> (<b> blocking, <r> rare), <N tautological tests | no tautological tests>. For bugs and security, run `/code-review`.
```

## 5. Report

Attended: show the table, then ask whether to write it into the ticket's Review section. On yes: in the ticket's worktree, replace the section and commit it there as `work: W<id> review` (not pushed). For a `done` ticket (no worktree), write it in the main checkout only if it is clean and on the base branch, commit `work: W<id> review`, and push it (no gate: it touches only `work/`). If `origin/<base>` moved, rebase as the contract's "Moving a main checkout" says. With `not met` rows on a `done` ticket, suggest a new ticket for the gap. With `not met` rows on a parked ticket, suggest `/spkstack:implement-todo W<id>`, which fixes it.

Unattended: print the table, then make the very last line of output `review: pass` (every row `met`) or `review: fail <n> not met (<b> blocking, <r> rare)` (where `<n>` counts the `not met` and `unclear` rows, the Evidence, Comments, and Adjustments rows included, and `<b>` plus `<r>` is `<n>`).
