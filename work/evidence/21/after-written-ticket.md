---
id: 2
kind: ticket
title: Add the --shout flag
status: ready
epic: 1
type: feature
priority: p1
size: s
depends_on: []
hold: false
---

## Goal
`greet.py` can print the greeting in upper case, so it can be piped into a banner as is.

## Acceptance criteria
- `python3 greet.py --shout Ada` prints `HELLO, ADA`.
- `python3 greet.py Ada` still prints `Hello, Ada`, and any other call that does not start with `--shout` behaves as before.
- A unit test in `test_greet.py` runs the command with `--shout` and checks its output. It fails when the flag is not handled.
- `README.md` shows the `--shout` command.
- `greet.py` and `test_greet.py` import only the Python standard library and each other.

## Evidence
- Output of `python3 greet.py --shout Ada`: `HELLO, ADA`.
- Output of `python3 greet.py Ada`: `Hello, Ada`.
- `python3 -m unittest` passes, with the new test named in the Log.

## Out of scope
- Other styles, config files, packaging.
- `--shout` after the name.

## Hints
- The change belongs in the main block of `greet.py`, which reads `sys.argv[1]` today.
- `argparse` rejects extra arguments and names that start with a dash, which work today. Reading `sys.argv` directly keeps them working.
- Copy: `test_greet.py`

## Plan

## Questions

## Adjustments

## Review

## Log
- 2026-12-23 plan-implementation: filed
