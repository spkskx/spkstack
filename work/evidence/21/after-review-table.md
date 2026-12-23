## Review

Ticket: W2 Add the --shout flag. Reviewed: 4823df5 (2 commits)

| Criterion | Verdict | Evidence |
|---|---|---|
| `python3 greet.py --shout Ada` prints `HELLO, ADA` | met | `greet.py:9-10`; run at the head: `HELLO, ADA` |
| `python3 greet.py Ada` still prints `Hello, Ada`, and other calls not starting with `--shout` are unchanged | met | `greet.py:11-12`; base and head gave the same last output line for `Ada`, `Ada extra`, `Ada --shout`, `-x`, an empty name, and no arguments (`IndexError` on both) |
| A unit test runs the command with `--shout`, checks its output, and fails when the flag is not handled | met | `test_greet.py:13` `test_shout_flag_prints_upper_case`; passes at the head, fails in a scratch copy with the base `greet.py` |
| `README.md` shows the `--shout` command | met | `README.md:5` |
| `greet.py` and `test_greet.py` import only the standard library and each other | met | `greet.py:1` (`sys`); `test_greet.py:1-6` (`subprocess`, `sys`, `unittest`, `pathlib`, `greet`) |
| Evidence | met | `work/evidence/2/output.txt` has both command outputs and the passing `python3 -m unittest -v` run; the ticket's Log names the new test; both reproduced at the head |
| Comments | met | `list-comments.py origin/main...HEAD`: 0 comments; `README.md`, which it did not read, adds none in the diff |

Scope: in scope. `greet.py`, `test_greet.py`, `README.md`, and `work/` updates only. Not counted as a finding: `python3 greet.py --shout` with no name now ends in `IndexError`, where the base printed `Hello, --shout`. The second criterion and the epic's Decisions keep today's behavior only for calls that do not start with `--shout`, and the base fails the same way when the name is missing.

Tautological tests: 1 test added or changed. None found. It also fails in a scratch copy with `.upper()` removed.

Result: all met (0 blocking, 0 rare), no tautological tests. For bugs and security, run `/code-review`.

review: pass
