# implement-todo main checkout updates

## How to reach it
Follow `skills/implement-todo/SKILL.md` in a fresh session on a repo with a local bare `origin` and one `ready` ticket that changes a manifest and lockfile. Approve with a plain "yes". For the dirty case, edit a tracked file in the main checkout after the approval. `work/evidence/15/fixture-setup.txt` makes the repo

## What to capture
the approval text, every message of the run, and `git log -1` and `git status` in the main checkout before the approval and after the push. For the merge command alone, `work/evidence/15/ignored-files-setup.txt` runs it against ignored files the push also adds
