Before: `git show origin/main:<file>` at 3e9d5f8, the text without this ticket. After: this ticket's text. A script checked that each quote is on its line, and that no "after" text is anywhere in the old file.
Where a gap is something the old text does not say, the "before" is the line that should have said it.

The behavior for the first W14 gap and the lessons question, on the old text: `before-runs.txt`. For W18, `last-done-ticket.txt` shows both answers: the old command took one ticket's file, and with W9's, the wrong one, it exits 0 and would file a new ticket. The other gaps are shown as text only.

| Gap | Before | Words there | After | Words there |
|---|---|---|---|---|
| W14: a no is recorded and a later run does not ask | `skills/implement-todo/SKILL.md:118` | No: it needs a fix. Rounds go on until the review passes, without asking about this ticket again, unless the user brings it up. | `:118` | No: write the contract's Log line for it in its worktree and commit `work: W<id> rare findings: no`, before the fix starts. |
| W14: same, asking | `skills/implement-todo/SKILL.md:116` | Its review ended with `0 blocking`, its round count is 2 or more, and nothing else above holds | `:116` | its Log has no line with the user's no, and nothing else above holds |
| W14: same, the shared rule | `docs/ticket-contract.md:192` | asks the user whether to push and file the rare findings as a ticket. | `:196` | A no is a line in the ticket's Log, in its worktree |
| W14: same, adopting | `skills/implement-todo/SKILL.md:49` | with the user's yes if it has the `Rare findings:` line. Step 4 then decides | `:49` | A no to pushing with rare findings in its Log still holds. Step 4 then decides |
| W14: send the question as soon as the review ends | `skills/implement-todo/SKILL.md:116` | file the rare findings as one ticket. Give each finding | `:116` | Send the question as soon as the review ends |
| W14: implement-idea names the question | `skills/implement-idea/SKILL.md:26` | reviewed by a fresh agent, fixed until it passes, and pushed | `:26` | when only rare findings are left, the user is asked once whether to push and file them as a ticket |
| W18: which of several done tickets | `skills/implement-todo/SKILL.md:103` | Only a `done` one found: its fix may be newer than the failing run. | `:103` | With more than one, compare with the ticket that became `done` last |
| W19: naming one kind drops the rest, unless later | `skills/implement-todo/SKILL.md:219` | "yes" runs both, or name one. | `:219` | the rest are marked dropped, unless you say "later" for them. |
| W19: remove the lessons worktree after a failed push | `docs/ticket-contract.md:343` | remove the worktree. If the push fails, say so | `:344` | remove the worktree, after a failed push too. |
| W19: same, in the skill | `skills/implement-todo/SKILL.md:225` | mark each one `dropped: user said no`, as the contract's Lessons section says. | `:228` | When the push of the marks fails, say so and remove the `lessons` worktree all the same |
| W19: spkmode's notes stay in chat | `skills/spkmode/SKILL.md:73` | Put the notes its list does not have under the list, before the question | `:73` | They do not go into the run report that is pushed. |
| W19: yes to one, later to another | `skills/develop-skill/SKILL.md:38` | every `project` line in the repo is a candidate | `:38` | take only the lines they said yes to |
| W19: same, the shared rule | `docs/ticket-contract.md:341` | marks the `project` ones it used or dropped, and `/spkstack:retro` the `spkstack` ones. Only lines | `:342` | takes only the lines with a yes |
| W19: same, retro | `skills/retro/SKILL.md:36` | Each is a candidate, and its line is the evidence. | `:36` | After a yes to some lines and later to others, only the ones with a yes |
| W19: retro 4.4, a swapped line | `skills/retro/SKILL.md:69` | `dropped: <why>` for the rest. Do it from | `:69` | change its `spkstack` to `project` |
| W20: Drop waits for a subagent | `skills/implement-todo/SKILL.md:152` | stop it, or where the harness cannot, let it finish. | `:152` | wait until it ends before going on |
| W20: a stopped review runs again | `skills/implement-todo/SKILL.md:157` | add it to the open set as `parked: stopped`, so a fix finishes it. | `:157` | A ticket whose review was stopped, with nothing uncommitted and no fix stopped, is not `parked: stopped` |
| W20: Stop ends with one question | `skills/implement-todo/SKILL.md:157` | put the ticket at the front of Runs. | `:157` | end the message that says what was stopped with one question: what goes on. |
| W20: spkmode does not count a dropped ticket's worktree | `skills/spkmode/SKILL.md:27` | and parked in worktrees (`git worktree list`). CI on | `:27` | The worktree of a ticket that is `dropped` there is not parked |
