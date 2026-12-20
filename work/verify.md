# Verify

## Run
This repo is the spkstack Claude Code plugin. Validate with `claude plugin validate .`. Try locally with `claude --plugin-dir .`.

## Drive
CLI: `claude`. Skill text is in `skills/<name>/SKILL.md`.

## Features
| Feature | How to reach it | What to capture |
|---|---|---|
| plan-implementation removed-code check | `/spkstack:plan-implementation` with `claude --plugin-dir .` on a repo whose needed tool sits in a removed-tools list. If `claude` cannot authenticate, follow `skills/plan-implementation/SKILL.md` in a fresh session on that repo | grilling question and approval table findings, or "none found" |

## Limits
A `claude --plugin-dir .` run needs a signed-in `claude`. When auth fails, record the error and capture a fresh session that follows the skill on a fixture whose needed tool sits in a removed-tools list, stopping at the grilling question and approval table.
