# Verify

## Run
This repo is the spkstack Claude Code plugin. Validate with `claude plugin validate .`. Try locally with `claude --plugin-dir .`.

## Drive
CLI: `claude`. Skill text is in `skills/<name>/SKILL.md`.

## Features
| Feature | How to reach it | What to capture |
|---|---|---|
| plan-implementation removed-code check | `/spkstack:plan-implementation` with `claude --plugin-dir .` on a repo whose needed tool sits in a removed-tools list | grilling question and approval table findings, or "none found" |

## Limits
A live plan-implementation run needs a signed-in `claude` and the user for grilling and approval. An unattended build records why that run could not finish and captures the skill text, a dry check, and `claude plugin validate .`.
