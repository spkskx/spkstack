# build-ticket comment check

## How to reach it
Follow `docs/build-ticket.md` in a fresh session on a repo with a local bare `origin`, a `CLAUDE.md` with the no-comments rule, and a `ready` ticket that changes exported functions in place, for example by adding a parameter to each. Their doc comments are a mix: some restate the signature, some define a contract. Do not use a ticket that moves the functions to a new file: the agent drops the restating comments while moving them, so the comment step has nothing to delete. Then follow `skills/review/SKILL.md` with `--unattended` in another fresh session

For a change to `docs/list-comments.py` alone, no fresh session is needed: commit the cases in `work/evidence/11/list-comments-cases.txt` to a scratch repo and run the script on them. Where a parser is at hand (Python's `ast`, TypeScript's, Go's), compare its comments with the script's on real files too

## What to capture
the output of `docs/list-comments.py` before and after the build's comment step, the build's result line, and the first review table with its Comments row. For the script: its output on the cases before and after the change, and the comments a parser finds that it does not list
