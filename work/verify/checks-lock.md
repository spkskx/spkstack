# checks lock

## How to reach it
`python3 tests/checks-lock.py` runs `docs/checks-lock.pl` in fixture repos with linked worktrees, in a temporary folder it removes. It takes about 80 seconds, and 40 more when nested calls get stuck. A path as its argument tests another copy of the script

## What to capture
the whole output, which ends with the pass count and the system it ran on. For a change to locking or stopping: the output on a copy with that behavior broken, which must fail
