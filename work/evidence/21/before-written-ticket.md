---
id: 2
kind: ticket
title: Add --shout flag
status: ready
epic: 1
type: feature
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
`greet.py` takes a `--shout` flag that prints the greeting in upper case, so it can be piped into a banner as is.

## Acceptance criteria
- [ ] `python3 greet.py --shout Ada` prints `HELLO, ADA`.
- [ ] `python3 greet.py Ada --shout` prints `HELLO, ADA`.
- [ ] Without the flag nothing changes: `python3 greet.py Ada` and `python3 greet.py Ada Bob` both print `Hello, Ada`.
- [ ] A unit test in `test_greet.py` fails if `--shout` is ignored on the command line, and the existing test passes unchanged.
- [ ] `README.md` shows the flag with an example.
- [ ] Only the Python standard library is imported.

## Evidence
- `python3 -m unittest` passes, with the name of the new test.
- Output of the four commands in the acceptance criteria, before and after the change, as text.

## Out of scope
- Other styles, config files, packaging.
- New error handling for a missing name or unknown flags.

## Hints
- `greet.py` reads `sys.argv[1]` under `__main__`, so the test has to reach the argument handling, not only `greet()`.
- `argparse` rejects extra arguments by default, which today's command ignores.
- Copy: `test_greet.py`

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 plan-implementation: filed
