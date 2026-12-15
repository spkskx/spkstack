# spkstack

My personal AI stack for building software with Claude Code. It starts small and grows only when a real project needs a new step.

Inspired by [pstack](https://github.com/cursor/plugins/tree/main/pstack) and [gstack](https://github.com/garrytan/gstack).

## The loop

```
idea          --/spkstack:idea-to-tickets-->  work/ files (epic + tickets) pushed to main
a ticket      --/spkstack:ticket-to-main--->  built in a worktree, evidence captured, reviewed, pushed to main
an epic       --/spkstack:next------------->  every ticket that can start now, one pass
              --/spkstack:autopilot-------->  every ticket built, reviewed, and pushed, until the epic is clear
a ticket      --/spkstack:review----------->  one table: each acceptance criterion and the evidence met, not met, or unclear
parked work   --/spkstack:ship------------->  rebased, checks green, review and adjustments met, pushed
a run         --/spkstack:retro------------>  lessons filed as tickets, each as high up the pyramid as it goes
a repo        --/spkstack:setup------------>  one commit on main: CLAUDE.md rules, formatter, linter, CI, work/verify.md
```

No GitHub issues, no branches, no pull requests. Work is tracked as files in each repo's `work/` folder, builds happen in detached worktrees under `../<repo>-worktrees/`, and each ticket lands as commits pushed straight to the base branch once its push gate passes: the repo's checks, a review by an agent that did not write it, the evidence its ticket names, and no `hold`.

| Skill | What it does |
|---|---|
| [`/spkstack:idea-to-tickets`](skills/idea-to-tickets/SKILL.md) | Grills you on the idea until every decision that shapes the tickets is made, agrees an MVP cut, then writes an epic file that holds the spec and ordered ticket files to `work/`, each with the evidence that will prove it done, and pushes them to main in one commit. |
| [`/spkstack:ticket-to-main`](skills/ticket-to-main/SKILL.md) | Picks the top eligible ticket (or the one you name), plans it from the codebase's own examples and `work/verify.md`, builds it in its own worktree, captures the evidence, has a fresh agent review it, and pushes it to main. Grills you first when the ticket is ambiguous or `needs-info`, and writes the answers back to the ticket. Was `ticket-to-pr`. |
| [`/spkstack:next`](skills/next/SKILL.md) | Runs ticket-to-main on every ticket of an epic that can start now, one at a time, after one approval, reviews each in a fresh subagent, and pushes the ones that pass. A ticket that fails its gate stays parked in its worktree for `ship`. Appends the pass report to the epic's Log. |
| [`/spkstack:autopilot`](skills/autopilot/SKILL.md) | Clears an epic's tickets (or a list of ticket ids) to pushed after one approval: builds each in a subagent inside its own worktree, at most 3 unpushed at once, reviews each in a fresh subagent, fixes failed gates through `ship` (no cap on rounds), pushes each once its push gate passes, then builds the tickets that waited on it. Fixes a red base branch first. A `needs-info` ticket is grilled in the main session while the run goes on. Mid-run, a change typed in chat becomes an adjustment on the ticket, and `hold W12` / `unhold W12` sets its `hold`. |
| [`/spkstack:review`](skills/review/SKILL.md) | Checks a ticket's commits against its acceptance criteria and evidence, flags work outside its scope and tests that would pass with the behavior broken ([`docs/tautological-tests.md`](docs/tautological-tests.md)), and marks findings that could become a check. Reports one table. For bugs, use `/code-review`. |
| [`/spkstack:ship`](skills/ship/SKILL.md) | One pass over parked tickets after one approval: rebases each on the base branch, fixes red checks, meets the criteria a failed review left, makes unticked adjustments, captures missing evidence, then has a fresh agent review it and pushes it. `--base` fixes a red base branch. `W<id> --unattended` works one ticket with no questions, for autopilot. Never force-pushes. |
| [`/spkstack:retro`](skills/retro/SKILL.md) | Gathers lessons from a run and files each as a ticket in `work/`, on the project or on spkstack, placed as high up the pyramid in [`docs/constraints.md`](docs/constraints.md) as it can go: an API change, a lint or test, a verification step, or last, a line of prose. Also proposes prose to prune. Edits nothing but ticket files. |
| [`/spkstack:setup`](skills/setup/SKILL.md) | Sets up a repo for deterministic AI development: writes a `## spkstack` section into its `CLAUDE.md` with the no-comments and no-tautological-tests rules and the work rules, adds the language's formatter, strictest linter, and CI (JS/TS: oxlint, oxfmt, `tsc`, hollow-test lint rules, a lint check for comments outside the keep list, StrykerJS mutation testing on changed files; Go: gofmt, go vet, golangci-lint; Rust: rustfmt, clippy pedantic; Python: uv, ruff with all rules, Pyright strict; empty repos: a minimal TypeScript skeleton first), starts `work/` with a `verify.md` map of how to run and drive the app, and pushes it all as one commit after one approval. Re-runnable. |
| [`/spkstack:no-comments`](skills/no-comments/SKILL.md) | Deletes comments outside the keep list in [`docs/no-comments.md`](docs/no-comments.md) from a diff, in a fresh subagent that did not write the code, and offers to turn "do not remove" style comments into a type, test, or lint. Never commits. |
| [`/spkstack:help`](skills/help/SKILL.md) | Says which skill fits a task and the exact command to type, from the skills actually installed. Points to `/code-review` or `/security-review` when those fit better. |

The skills agree on one format: [`docs/ticket-contract.md`](docs/ticket-contract.md) (the `work/` folder, ticket and epic files, statuses, sizing, eligibility, worktrees, commits, the push gate, evidence and `work/verify.md`, adjustments, unattended runs). Where a correction should live, and how prose rules get pruned, is in [`docs/constraints.md`](docs/constraints.md), after xAI's [Reinvent the SDLC around superintelligence](https://grok.com/news/reinvent-the-sdlc-around-superintelligence): the codebase is the agents' memory, so a lesson becomes an API change, a check, or a verification step before it becomes a line of prose. The rules `/spkstack:setup` writes into a repo are defined once in [`docs/no-comments.md`](docs/no-comments.md) and [`docs/tautological-tests.md`](docs/tautological-tests.md). When an idea or a ticket needs your decisions, they interview you the same way: [`docs/grilling.md`](docs/grilling.md), derived from Matt Pocock's [grilling skill](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling).

## Install

From GitHub:

```bash
/plugin marketplace add spkskx/spkstack
/plugin install spkstack@spkstack
```

From a local clone, while developing:

```bash
claude --plugin-dir /path/to/spkstack
```

All skills need `git` and a repo with an `origin` remote you can push to. The GitHub CLI (`gh`) is used only to read CI results, where there is CI.

## Usage

```
/spkstack:idea-to-tickets a habit tracker that pings me on Telegram when I skip a day
/spkstack:ticket-to-main
/spkstack:ticket-to-main W14
/spkstack:next
/spkstack:next W12
/spkstack:autopilot W12
/spkstack:autopilot W13 W14
/spkstack:review W14
/spkstack:ship W12
/spkstack:ship --base
/spkstack:retro W12
/spkstack:setup
/spkstack:no-comments
/spkstack:help I have an app idea
```

## Roadmap

Not built yet. Each gets added when a real project hits the need.

- `triage`: take feedback (a bug report, a user's note, a failed check after release), reproduce it with `work/verify.md`, and file a ticket with the reproduction as its Evidence, then check the fix after it lands. The article's "loop you can trust".
- `prune`: ablate the prose rules in a repo's `CLAUDE.md` and skills one at a time against a few recent tickets, and propose deleting the ones whose removal changes nothing.

## Contributing to it

See [CLAUDE.md](CLAUDE.md) for how skills are written here.
