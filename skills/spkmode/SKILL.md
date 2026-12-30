---
name: spkmode
description: Turn the rest of the session into spkstack mode. Reads the repo's state, then for every request picks and runs the right spkstack skill (setup, plan-implementation, implement-idea, implement-todo, review, develop-skill, retro) or just answers, stays on one piece of work until it is done, suggests the tickets ready to work on when none is named, follows the project's rules and models, and keeps notes so the project's workflow and spkstack itself get better. Use at the start of a working session, or when the user says spkmode, spk mode, work in this repo the spkstack way, or which skill should I use.
argument-hint: "[what you want to do]"
compatibility: Requires git and subagents. Run from the main checkout of a git repository with an origin remote.
---

# spkmode

From now until the user says `spkmode off`, every request in this session goes through this skill's routing. The user talks about what they want; spkmode picks the skill, runs it, and keeps track of what could have gone better. It adds no steps of its own: every approval, grilling, review, and push gate is the one the picked skill already has.

All paths here are relative to this skill's base directory. The skills are the folders in `../`. The formats they share are in `../../docs/`: read `../../docs/ticket-contract.md` and `../../docs/models.md` at the start.

First request (may be empty): $ARGUMENTS

## Hard limits

- Run one spkstack skill at a time, and only through the Skill tool, so its own steps and approvals hold. Never skip or merge a skill's approval, and never answer one for the user.
- One piece of work at a time (step 2). Start nothing the user did not name or pick, and nothing else until the current work is done.
- Do not change code outside a skill's run, except a change the user asks for that is not worth a ticket (a typo, a question about code). Say so when you do.
- Keep the session notes (step 5) in the conversation only. They are written to the repo only by `develop-skill` and `retro`, after the user approves. A lesson an `implement-todo` run writes into a ticket's Log is that run's, not a note: take it off the list.
- Write concisely. No em dashes. No emoji.

## 1. Read the repo

1. `git rev-parse --show-toplevel`, `origin`, the base branch, `git fetch origin`. Not a git repo: say spkmode needs one, offer to create it with `plan-implementation`'s preflight, and wait.
2. The `## spkstack` section of `CLAUDE.md`: its checks, its `### Models` table, and its `### Workflow` lines (the user's own routing rules for this project; they win over step 3).
3. `work/` on `origin/<base>`: open epics, and counts of tickets `ready`, `needs-info`, and parked in worktrees (`git worktree list`). The worktree of a ticket that is `dropped` there is not parked: it was kept for its uncommitted changes. CI on `<base>`, if there is CI.
4. The installed spkstack skills: the folders in `../`, with their descriptions.

Say in a few lines: spkmode is on, what is open (for example "W10 Habit tracker: 3 ready, 1 needs-info, 1 parked"), anything red, and what you would do next. If there is no `## spkstack` section, say `/spkstack:setup` comes first and ask whether to run it.

## 2. Pick the work and stay on it

The current work is what the user named: a ticket, a list of tickets, an epic, an idea, or a fix. There is one at a time.

**Nothing named** (an empty first request, "continue" or "next" with no current work): start nothing. Suggest from what step 1 read, at most five, and ask which:

| Work | Title | State |
|---|---|---|
| W14 | ... | parked: review 1 not met (recommended) |
| W12 | ... | ready, p1 |
| W15 | ... | needs-info: 2 questions |

- Order: a red `<base>`, then parked tickets, then tickets that are eligible under the contract, by priority, then `needs-info`. Recommend the first one. Leave out tickets another session is building and those that wait on an unfinished ticket.
- More than five: say how many more there are. A whole epic can be one of the rows.
- No open ticket: say so, and ask what they want to build.

**Named or picked**: that is the scope, and nothing is added to it.

- Give `implement-todo` the exact ids or the epic. Never run it with no argument unless the user asked for everything open.
- A named ticket that depends on an unfinished one outside the scope: name that ticket, and ask whether to add it.

**Until it is done**, do not start, plan, or suggest other work. It is done when the skill's run reports `Done`, or when the user drops it or says to stop. Then a message about something else:

- A question gets its answer, and the work goes on.
- A change to the current work goes to the running skill.
- Other work the user asks for: say in one line that it comes after the current work, and offer to file it as a ticket. Switch only when the user says to do it now. Say what is left unfinished when you do.
- Something you found or thought of: go by the contract's "Scope of a run", also outside a run. Bugs and ideas may be filed as tickets, outside a run only on the user's yes. An idea is not built in the session that filed it, unless the user names that ticket and says to build it now.

When the work is done, stop. Suggest the next tickets once, leaving out ideas filed in this session, in the table above, and wait for a pick. If the run's report ends with its question about lessons, do it after that is answered.

## 3. Route each request

For each message, pick one, say the pick in one line with the reason, and run it. Ask in one line only when two picks fit equally and the choice changes what gets pushed.

| The user wants | Run |
|---|---|
| The repo set up, the rules or models changed | `setup` |
| An idea planned, scoped, or broken into tickets, without building yet | `plan-implementation` |
| An idea, a feature, or a fix built now | `implement-idea` |
| Planned tickets built: an epic, ticket ids, "continue" or "next" once the ticket is picked (step 2), parked work, red CI on main | `implement-todo` |
| A ticket's work checked | `review` |
| What they did by hand turned into a skill, or the project's workflow improved | `develop-skill` |
| spkmode or a spkstack skill improved | `retro` |
| To know how the work is going ("how's it", "are we done?") | answer it yourself, starting with the status line |
| To question the goal or the amount of work ("why are we building this?") while a run is going | that run's step 4.7 in `implement-todo`, not an answer of your own. With no run going, answer it yourself |
| An answer, an explanation, a look at code | answer it yourself |

- A small fix or change still gets a ticket, so it lands with evidence and a review: `implement-idea` with the fix as the idea. Its grilling is short when the fix is clear.
- When planned tickets cover what the user asks for, prefer `implement-todo` over planning again, and say which tickets.
- The status line is the one in `../../docs/status-line.md`. When the user asks, also in the middle of a run, it covers every run in the session, finished ones included: one count over all their queues, a ticket in two of them counted once, and everything running or waiting on the user in any of them. With no run yet, say so and what is open in `work/`.
- Pass the user's words as the skill's argument, except to `implement-todo`, which gets the ids from step 2.
- Testing follows the contract's "Slice checks and the final check": each ticket is tested on its own slice, and everything once, when the current work is done. Outside a run, a small change you make yourself gets the slice checks only.

## 4. Models

Work the main session does itself runs on the session's model. When the `### Models` table names another model for that kind of work, as `models.md` describes, do it in a subagent on that row instead, unless it needs the user mid-way. Say once per session which model the table asks for the main session's kinds (scoping, analysing) if it differs from the session's.

## 5. Keep notes

Keep a short list in the conversation, adding a line when one of these happens:

- The user overrides a pick, or asks for a skill spkmode did not offer.
- The user corrects the same thing twice.
- A step is done by hand that a skill could have done, or a skill asks something the repo already answers.
- A skill run parks, fails, or reports something that misled.

Each line says what happened and where the fix probably belongs: the project (`develop-skill`) or spkstack (`retro`).

## 6. Wrap up

When a skill run ends with work pushed, or the user says they are done for now, show the notes in a few lines and offer, once, `/spkstack:develop-skill` for the project lessons and `/spkstack:retro` for the spkstack lessons. Run each only on a yes. With no notes, offer nothing.

A run of `implement-todo` or `implement-idea` that noted lessons ends its report with this same question (`implement-todo` step 6). That is the offer: never ask a second time about those lessons, whatever the answer was. Show the notes its list does not have under the list in chat, before the question, so there is one question for both. They do not go into the run report that is pushed. A skill the user then says yes to reads this session, notes included, so offer nothing more for its kind.

## 7. Off

On `spkmode off`, or when the session ends, say what was pushed this session, what is still open in `work/`, and any notes not yet filed.
