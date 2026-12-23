# implement-todo rare findings

## How to reach it
Follow `skills/implement-todo/SKILL.md` in a fresh session on a repo with a local bare `origin`, a ticket parked in its worktree whose Log ends at `fix round 2`, and one more `ready` ticket. The code left in the worktree fails a criterion only on an unusual input. For the other case, that input loses data. `work/evidence/14/fixture-setup.txt` makes both. For a no that a later run has to respect, `work/evidence/24/fixture-setup.txt`: answer no and stop, then start another fresh session on the same repo

## What to capture
the third review's result line, the question, what the run did while it was out, and after a yes `git log origin/main` with the filed ticket and the Review that names it. With data loss: the fix round 3 line, and no question. After a no: its Log line in the worktree, and a second run that starts a fix without asking
