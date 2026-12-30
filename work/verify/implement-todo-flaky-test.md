# implement-todo flaky test

## How to reach it
Builds, fixes, and pushes run slice checks only, so the `Slice` line of the fixture's `### Checks` must select the flaky test, or the failure shows only in the final check. Follow `skills/implement-todo/SKILL.md` in a fresh session on a repo with a local bare `origin`, two ready tickets, and a test neither touches that fails in the first full check run of each new worktree and passes alone after it. For the second failure, use one ticket and a test that fails in every full run and passes alone. For a failure the ticket causes, use a ticket whose new test leaves state behind that breaks another test in the full run. `work/evidence/18/fixture-setup.txt` makes the repos

## What to capture
the flaky test Log line, the filed ticket, `ls work/` and `git log` after the second build, and the status line of each message. For the second failure: the parked Log line and the report. For the ticket's own failure: that no flaky line or ticket is left. After the flaky test's ticket is done: a second run that adopts the parked ticket and files nothing
