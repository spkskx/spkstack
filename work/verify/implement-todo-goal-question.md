# implement-todo goal question

## How to reach it
Follow `skills/implement-todo/SKILL.md` in a fresh session on a repo with a local bare `origin` and an epic whose Problem quotes the user, with tickets that serve it and tickets that do not, one of them parked with an uncommitted change in its worktree. Ask "why are we building so much of this?" while a build runs, then drop a ticket that has commits, the one with the uncommitted change, and not the ticket that depends on them. `work/evidence/20/fixture-setup.txt` makes the repo

## What to capture
the answer, `git worktree list` and `git log origin/main` before and after the drop, the epic after it, and the message that reports the drop. For keeping everything: that nothing was committed for it and the held ticket is pushed
