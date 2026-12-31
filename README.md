# spkstack

My personal AI stack for building software with Claude Code. It starts small and grows only when a real project needs a new step.

Inspired by [pstack](https://github.com/cursor/plugins/tree/main/pstack) and [gstack](https://github.com/garrytan/gstack).

## The loop

Start a session with `/spkstack:spkmode` and say what you want. It picks the skill.

```
a repo        --/spkstack:setup--------------->  one commit on main: CLAUDE.md rules, models per kind of work, formatter, linter, CI, work/verify.md
idea          --/spkstack:plan-implementation->  work/ files (epic + tickets) pushed to main
planned work  --/spkstack:implement-todo------>  every ticket built, reviewed, fixed, and pushed to main
idea          --/spkstack:implement-idea------>  both of the above in a row
a ticket      --/spkstack:review-------------->  one table: each criterion, the evidence, and comments met, not met, or unclear
a session     --/spkstack:develop-skill------->  new or updated skills for this project, installed to its AI tools
a session     --/spkstack:retro--------------->  tickets that improve spkmode and the spkstack skills
```

No GitHub issues, no branches, no pull requests. Work is tracked as files in each repo's `work/` folder, builds happen in detached worktrees under `../<repo>-worktrees/`, and each ticket lands as commits pushed straight to the base branch once its push gate passes: the checks for the slice it changed, a review by an agent that did not write it, the evidence its ticket names, and no `hold`.

| Skill | When to use it |
|---|---|
| [`/spkstack:spkmode`](skills/spkmode/SKILL.md) | At the start of a session. The rest of the session runs in spkstack mode: it reads the repo, suggests the tickets ready to work on when you name none, stays on one piece of work until it is done, picks and runs the right skill for each request, and keeps notes on what could go better, for `develop-skill` and `retro`. |
| [`/spkstack:setup`](skills/setup/SKILL.md) | Once per repo, or to change its rules or models. Writes a `## spkstack` section into `CLAUDE.md` with the no-comments, no-tautological-tests, and working-together rules, the checks (one line for a ticket's slice, one for everything at the end), and which model and reasoning level runs each kind of work (analysing, researching, scoping, scouting, implementing, reviewing, test/QA, retro). Adds the language's formatter, strictest linter, and CI (JS/TS: oxlint, oxfmt, `tsc`, hollow-test lint rules, a lint check for comments, StrykerJS mutation testing on changed files; Go: gofmt, go vet, golangci-lint; Rust: rustfmt, clippy pedantic, and on request cargo-deny, cargo-nextest, proptest, Miri, and Criterion and samply for performance; Python: uv, ruff with all rules, Pyright strict; empty repos: a minimal TypeScript skeleton first), starts `work/` with a `verify.md` map, and pushes it all as one commit after one approval. |
| [`/spkstack:plan-implementation`](skills/plan-implementation/SKILL.md) | You have an idea and want it planned before anything is built. Grills you until every decision that shapes the tickets is made, agrees an MVP cut, then writes an epic file (the spec) and ordered ticket files to `work/`, each with the evidence that will prove it done, and pushes them to main. Was `idea-to-tickets`. |
| [`/spkstack:implement-todo`](skills/implement-todo/SKILL.md) | Tickets are planned and you want them built. After one approval, builds each in its own worktree, has a fresh agent review it, fixes what fails (after two fix rounds, it asks whether to push when only rare cases are left, and files those as a ticket; after three, it asks what to do with whatever still fails), and pushes each to main once its gate passes, then builds the tickets that waited on it. Each ticket is tested on its own slice, and the full checks run once, when the queue is done. The queue does not grow by itself: bugs found on the way and ideas for features are filed as tickets, and ideas are never built in the session that filed them. A flaky test it meets gets a bug ticket the first time. Picks up parked tickets, fixes a red main first, and asks a `needs-info` ticket's questions while the rest are built. Mid-run, a change typed in chat becomes an adjustment, and `hold W12` / `unhold W12` holds a push. Ask why something is being built, and no new build starts until you have seen each remaining ticket against your goal and said which to drop. At the end it lists the lessons the run noted and asks once whether to run `develop-skill` and `retro` on them. Unless you say to leave it alone, your main checkout is fast-forwarded after each push, when it is clean and only behind. Replaces `ticket-to-main`, `next`, `autopilot`, and `ship`. |
| [`/spkstack:implement-idea`](skills/implement-idea/SKILL.md) | You have an idea or a fix and want it built now. Runs `plan-implementation` then `implement-todo` with one approval, skipping none of their steps. |
| [`/spkstack:review`](skills/review/SKILL.md) | You want a ticket's work checked. Judges its commits against the acceptance criteria and evidence, flags work outside its scope, tests that would pass with the behavior broken ([`docs/tautological-tests.md`](docs/tautological-tests.md)), and comments outside the keep list ([`docs/no-comments.md`](docs/no-comments.md)). Reports one table. For bugs, use `/code-review`. |
| [`/spkstack:develop-skill`](skills/develop-skill/SKILL.md) | After a piece of work. Finds what was done by hand or corrected, and turns it into a new or updated skill installed where the project's AI tools read it (Claude Code, Codex, and others), a ticket for a check or code change, or a workflow rule for spkmode in this project. |
| [`/spkstack:retro`](skills/retro/SKILL.md) | After a session in spkmode. Files tickets in spkstack's own `work/` that improve spkmode's routing and the spkstack skills, each placed as high up the pyramid in [`docs/constraints.md`](docs/constraints.md) as it goes. |

The skills agree on one format: [`docs/ticket-contract.md`](docs/ticket-contract.md) (the `work/` folder, ticket and epic files, statuses, sizing, eligibility, the scope of a run, worktrees, commits, the push gate, slice checks and the final check, evidence and `work/verify.md`, adjustments, lessons, unattended runs). The line every message of a run starts with is in [`docs/status-line.md`](docs/status-line.md). How a subagent builds or fixes one ticket is in [`docs/build-ticket.md`](docs/build-ticket.md) and [`docs/fix-ticket.md`](docs/fix-ticket.md), and which model runs each kind of work in [`docs/models.md`](docs/models.md). Where a correction should live, and how prose rules get pruned, is in [`docs/constraints.md`](docs/constraints.md), after xAI's [Reinvent the SDLC around superintelligence](https://grok.com/news/reinvent-the-sdlc-around-superintelligence): the codebase is the agents' memory, so a lesson becomes an API change, a check, or a verification step before it becomes a line of prose. The rules `/spkstack:setup` writes into a repo are defined once in [`docs/no-comments.md`](docs/no-comments.md), [`docs/tautological-tests.md`](docs/tautological-tests.md), and [`docs/working-together.md`](docs/working-together.md). When an idea or a ticket needs your decisions, they interview you the same way: [`docs/grilling.md`](docs/grilling.md), derived from Matt Pocock's [grilling skill](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling).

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
/spkstack:spkmode
/spkstack:setup
/spkstack:plan-implementation a habit tracker that pings me on Telegram when I skip a day
/spkstack:implement-todo
/spkstack:implement-todo W12
/spkstack:implement-todo W13 W14
/spkstack:implement-idea add a dark mode toggle to settings
/spkstack:review W14
/spkstack:develop-skill
/spkstack:retro
```

## Roadmap

Not built yet. Each gets added when a real project hits the need.

- `triage`: take feedback (a bug report, a user's note, a failed check after release), reproduce it with `work/verify.md`, and file a ticket with the reproduction as its Evidence, then check the fix after it lands. The article's "loop you can trust".
- `prune`: ablate the prose rules in a repo's `CLAUDE.md` and skills one at a time against a few recent tickets, and propose deleting the ones whose removal changes nothing.

## Contributing to it

See [CLAUDE.md](CLAUDE.md) for how skills are written here.
