# Models

Which model, and how much reasoning, each kind of work gets, defined once. `/spkstack:setup` asks the user and writes the choice into the repo's `CLAUDE.md`. Every skill that starts a subagent reads it and passes the model and effort to that subagent. Change this file first when the kinds change, then update the skills.

## Kinds of work

| Kind | What it covers | Where it happens |
|---|---|---|
| analysing | Understanding a bug, a failure, or a requirement before acting | reproducing a bug in a build, reading a red CI run in a fix |
| researching | Finding facts outside the repo: docs, APIs, prices, prior art | planning, and builds that need sources |
| scoping | Grilling, the MVP cut, writing tickets and their evidence | `plan-implementation`, `implement-idea` |
| scouting | Reading the repo to find conventions, the example to copy, where a change goes | the start of a plan or a build |
| implementing | Writing code and tests | builds and fixes |
| reviewing | Judging commits against a ticket | `review` |
| test/QA | Running the app, driving it, capturing evidence | the evidence steps of a build or fix |
| retro | Lessons from a run: skills, checks, prose | `develop-skill`, `retro` |

## The table

`/spkstack:setup` writes it under `### Models` in the `## spkstack` section:

```markdown
### Models

| Work | Model | Effort |
|---|---|---|
| analysing | <model> | <effort> |
| researching | <model> | <effort> |
| scoping | <model> | <effort> |
| scouting | <model> | <effort> |
| implementing | <model> | <effort> |
| reviewing | <model> | <effort> |
| test/QA | <model> | <effort> |
| retro | <model> | <effort> |
```

- Model is a name the user's agent tool accepts (in Claude Code, a value of the Agent tool's `model` option). Effort is one of the reasoning levels that tool offers (in Claude Code, the Agent tool's `effort` option). `default` in either column means leave it unset.
- Setup proposes a starting point by tier, not by name, then maps each tier to the names the tool offers: the strongest model for scoping, implementing, reviewing, and analysing; a fast model for scouting and test/QA; a balanced one for researching and retro. Effort high for scoping, analysing, and reviewing; medium otherwise.

## How skills use it

- A subagent that does one kind of work gets that row's model and effort. A build covers scouting, implementing, and test/QA: it runs on the implementing row.
- Work the main session does itself runs on the session's own model. When the table asks for a different model for that kind, the skill does the work in a subagent instead, if it does not need the user mid-way.
- No table, or a row missing: leave both unset.
