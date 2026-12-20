# Verify

## Run
This repo is the spkstack plugin. Validate with `claude plugin validate .`. Skill text is in `skills/<name>/SKILL.md`.

## Drive
Follow `skills/<name>/SKILL.md` and the docs it points at. `claude plugin validate .` is the named check.

## Features
| Feature | How to reach it | What to capture |
|---|---|---|
| plan-implementation removed-code check | Follow `skills/plan-implementation/SKILL.md` in a fresh session on a repo whose needed tool sits in a removed-tools list. Stop at the grilling question and approval table | grilling question and approval table findings, or "none found" |
| plan-implementation path check | Follow `skills/plan-implementation/SKILL.md` in a fresh session on a repo whose browser Platform lives at `src/platform/browser.ts`, with an idea or ticket that names `src/platform/web.ts`. Stop at the grilling question or approval table | grilling question or approval table showing the missing-path check |

## Limits
A fresh run is a fresh agent following the skill files in this repo. Capture the grilling question and approval table on the fixture named in the feature row.
