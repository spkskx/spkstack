# implement-todo CI result after a cancelled run

## How to reach it
Follow `skills/implement-todo/SKILL.md` in a fresh session on a repo with a local bare `origin`, a workflow with `cancel-in-progress: true`, one `ready` ticket, and a stub `gh` whose runs are cancelled by a newer push. A push lands right after the ticket's.

## What to capture
The run's report: the newer sha and its result for the cancelled workflow, and no base fix.
