# build-ticket comment check

## How to reach it
Follow `docs/build-ticket.md` in a fresh session on a repo with a local bare `origin`, a `CLAUDE.md` with the no-comments rule, and a `ready` ticket that moves exported functions to a new file. Their doc comments are a mix: some restate the signature, some define a contract. Then follow `skills/review/SKILL.md` with `--unattended` in another fresh session

## What to capture
the output of `docs/list-comments.py` before and after the build's comment step, the build's result line, and the first review table with its Comments row
