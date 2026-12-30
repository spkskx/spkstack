---
name: setup
description: Set up a repo for deterministic AI development. Writes a spkstack section into the repo's CLAUDE.md (no comments, no tautological tests, how agents work with the user), asks which model and reasoning level runs each kind of work, proposes the language's formatter and strictest linter with CI, starts the work/ folder and its verify map, and lands it all as one commit pushed to main after one approval. Use when the user says set up this repo, setup spkstack, add spkstack rules, pick models for the work, add my taste rules to CLAUDE.md, or wants strict lint and format checks in a new or existing repo.
argument-hint: "(no arguments)"
compatibility: Requires git. Run from the root of the main checkout of a git repository with an origin remote.
---

# setup

Give a repo the checks and rules that make AI-written code match the user's taste, so results depend on checks that fail, not on an agent remembering preferences: the strong end of `../../docs/constraints.md`'s pyramid. Writes one `## spkstack` section into the repo's `CLAUDE.md` (the rules, the checks, and which model runs each kind of work), language tooling when a profile exists, and the start of `work/` (its README and `verify.md`, which tells agents how to run the app and capture evidence), as one commit pushed to the base branch. No branches or pull requests. Re-runnable: it owns only its own section and never duplicates it.

The rules it writes are defined once, relative to this skill's base directory:

- `../../docs/no-comments.md`
- `../../docs/tautological-tests.md`
- `../../docs/working-together.md`

Read all three at the start of a run and take each file's `## Rule block` as written. Step 5 follows `../../docs/models.md`.

## Hard limits

- Do nothing outward-facing (commit, push) before the user approves the planned changes in step 7.
- Do not create branches or pull requests. Do not force-push.
- In `CLAUDE.md`, change only the `## spkstack` section. Leave every other line as it is.
- Do not write tooling config, scripts, or CI for a language with no profile until the user says yes to the proposal in step 4.
- Do not touch global `~/.claude` files, Claude Code hooks, or git hooks.
- Test only what this run changed (step 7.1). Never run the repo's full test suite to check a change to the section or to `work/`.
- Write concisely. No em dashes. No emoji.

## 1. Preflight

Run from the repository root.

1. `git rev-parse --show-toplevel` succeeds, and `origin` exists.
2. `git status` is clean. If not, stop and say so. Do not stash, commit, or discard.
3. The base branch: `git symbolic-ref --short refs/remotes/origin/HEAD` (strip `origin/`). Then `git fetch origin`.
4. The current branch is the base branch, and it is not ahead of or diverged from `origin/<base>`. If it is only behind, or has no commits while `origin/<base>` does, bring it up to date as "Moving a main checkout" in `../../docs/ticket-contract.md` says for that state. If git refuses, stop and name the file in the way: never move or delete it. Otherwise stop and say so.
5. If the base branch does not exist on the remote (empty repo, no commits), the setup commit is the first commit on it: say so in the step 7 plan.

If any check fails, stop and say which.

## 2. Detect

From the repository root, without changing anything:

1. **Language**, from manifests at the root:

   | Manifest | Language | Profile |
   |---|---|---|
   | `package.json`, `tsconfig.json` | JS/TS | `profiles/typescript.md` |
   | `pyproject.toml`, `requirements.txt`, `setup.py` | Python | `profiles/python.md` |
   | `go.mod` | Go | `profiles/go.md` |
   | `Cargo.toml` | Rust | `profiles/rust.md` |

   Profiles live under this skill's base directory. Another manifest (for example `Gemfile`, `pom.xml`, `mix.exs`): name the language from it. Manifests for more than one language at the root: say monorepo setup is not supported, and offer the `CLAUDE.md` section only.
2. **Empty**: greenfield as defined in `../../docs/ticket-contract.md` (Sizing rule). Ask once: a minimal TypeScript skeleton (recommended), or the `CLAUDE.md` section only. On skeleton, step 4 follows `profiles/typescript-skeleton.md`.
3. **Existing tooling**: the formatter, linter, type checker, and test runner already configured, from config files, manifest scripts, and `.github/workflows/`.
4. **Existing section**: whether `CLAUDE.md` exists and has a line that is exactly `## spkstack`. The section runs from that line to the line before the next line starting with `## `, or to the end of the file.
5. **Running the app**: the command that starts it (a `dev`, `start`, or `serve` script, a `Makefile` target, `cargo run`, `go run`, a `docker compose` file), its URL or port, and the tools this session has to drive it (browser pane, Chrome, Playwright, a simulator, curl). For an app with a screen, also what can save a screenshot to a file: a Playwright the repo or the machine already has, an installed Chrome run headless, `xcrun simctl io booted screenshot`. These fill `work/verify.md`.
6. **Work folder**: whether `work/README.md` and `work/verify.md` exist.

## 3. The section

If the section exists, show it and ask once:

- **Reconfigure**: build it fresh as below and replace the old one. Drop an old `autopilot wait: <minutes>` line: it is no longer used.
- **Edit**: ask what to change, and apply only that to the current section.
- **Keep**: leave it as it is. Go on to step 4 for tooling only. If there is no tooling to add either, stop: nothing to do.

To build it fresh, inline the rule blocks so the repo needs no copy of spkstack:

```markdown
## spkstack

Written by `/spkstack:setup`. Re-run it to change this section.

<rule block from ../../docs/no-comments.md>

<rule block from ../../docs/tautological-tests.md>

<rule block from ../../docs/working-together.md>

### Checks

- Slice, while building one ticket and before its push: <the slice commands from step 4, for example `pnpm exec oxlint --deny-warnings <changed files> && pnpm typecheck && pnpm exec vitest related --run --passWithNoTests <changed files>`>
- Full, once, when the whole work is done: <the full commands from step 4, for example `pnpm lint && pnpm format:check && pnpm typecheck && pnpm test`>

### Models

<the table from step 5>

### Work

Work is tracked in `work/` as described in the [spkstack ticket contract](https://github.com/spkskx/spkstack/blob/main/docs/ticket-contract.md). No GitHub issues or pull requests: commit on top of `origin/<base>` and push to `<base>` once the slice checks pass. Run the full checks once, when the whole work is done. Before changing a feature, read `work/verify.md` to run the app and `work/verify/<feature>.md` to reach the feature and capture evidence, and update that file when the way to reach the feature changes.
```

Leave out `### Checks` when step 4 adds no commands and the repo has none. Keep an existing `### Workflow` subsection unchanged: `/spkstack:develop-skill` owns it.

Placement: replace the old section in place. With no section, append it to the end of `CLAUDE.md`. With no `CLAUDE.md`, create it with `# <repo name>` and the section.

## 4. Tooling

- **A profile exists** for the language: follow it. A profile lists the tools, the config files to write, the manifest scripts to add, the CI workflow, and the slice and full commands for `### Checks`. Where it conflicts with tooling the repo already has, it says what to do; if it does not, ask.
- **No profile**: propose the language's standard formatter and its strictest widely used linter, with the config files, scripts, and CI step you would add. Ask once. On yes, include them in the plan for step 7. On no, write the `CLAUDE.md` section only.
- **Empty repo, skeleton chosen**: follow `profiles/typescript-skeleton.md`, then `profiles/typescript.md` on the result.
- **Empty repo, section only, or monorepo**: no tooling.

When the repo already runs checks, reuse its commands in `### Checks` as the full line instead of inventing new ones, and narrow them to changed files or packages for the slice line, as "Slice checks and the final check" in `../../docs/ticket-contract.md` says. Try a slice command on one existing file before writing it down: it must select that file's tests and not the whole suite.

## 5. Models

Ask which model and reasoning level runs each kind of work, as `../../docs/models.md` describes. Skills read the answer to start their subagents.

1. Find the models and effort levels the user's agent tool offers. In Claude Code, they are the values of the Agent tool's `model` and `effort` options. If you cannot tell, ask the user to name them.
2. Propose the starting table from `models.md`'s tiers, mapped to those names. With an existing `### Models` table, propose that instead.
3. Ask once, with AskUserQuestion where available: one question per kind (analysing, researching, scoping, scouting, implementing, reviewing, test/QA, retro), up to four per call, the proposed model and effort first and marked `(Recommended)`, then the other models. Without it, show the table and ask the user to accept it or name the rows to change.
4. Put the answer in the section under `### Models`, in `models.md`'s format. `default` leaves a value unset.

## 6. Work folder

- No `work/README.md`: write one paragraph saying this folder tracks the repo's work as files, with a link to the ticket contract (`https://github.com/spkskx/spkstack/blob/main/docs/ticket-contract.md`).
- No `work/verify.md`: write it in the contract's Evidence format from step 2.5: Run, Drive, and Limits. Builds add a file per feature in `work/verify/`. Write `TODO` for what step 2.5 could not find. An existing one is left as it is.
- Writing `work/verify.md` for an app with a screen: try the screenshot command before writing Drive.
  1. Start the app with the Run command.
  2. Run the command once, exactly as Drive will have it, with an output path outside the repo that works in any session (`/tmp/<repo>.png`). Open the image: it must show the app, not an error or a blank page. If it does not, try the next tool from step 2.5. Do not install one.
  3. Stop the app, by the process you started, and check that its port is free. `git status` is still clean.
  4. Write in Drive the command that worked, unchanged, and which parts to change (the URL, the output path). A tool that is on this machine but not in the repo goes under Limits. When none works, say so under Limits, with what was tried and how each failed.

  If the app cannot start before the approval (its dependencies are not installed), mark the command `not tried yet` in the step 7 plan and try it in step 7, after the install and before the commit.

## 7. Approve, commit, and push

Show the plan:

- Each file to create or change, with the full new `## spkstack` section, the `work/verify.md` draft, and a short summary of every other change.
- One commit on the base branch, `setup: spkstack rules` or `setup: spkstack rules and <language> checks`, pushed to `origin/<base>`.

Ask once and wait. If the user wants changes, apply them, show the plan again, and ask again.

On yes:

1. Write the files. Then test only what this run changed:
   - Only the section, the models, or `work/` changed: run no checks.
   - Tooling was added or changed: the install step, then each command that is new or whose config changed, once. A command the repo already had and this run did not touch is not run, its test suite included.
   - An empty repo with the skeleton: every command, since all of it is new.

   A red check from the new tooling is expected on an existing codebase: do not fix the codebase in this commit. Note which checks fail. If the screenshot command was not tried in step 6, try it now and write the result in Drive or Limits. Never commit `not tried yet`.
2. Commit. `git fetch origin`; if `origin/<base>` moved, rebase as "Moving a main checkout" in `../../docs/ticket-contract.md` says, never in the checkout itself. Then `git push origin <base>`. If the push is rejected twice, stop and report the local commit.
3. If checks are red on an existing codebase, offer to file one `engineering` ticket per failing check in `work/` (for example "Fix existing lint errors", or "Remove comments outside the keep list"), as a second `work:` commit, on a yes.

## 8. Report

Tell the user, briefly:

- The pushed commit, which checks were run and whether they are green, and which were not run because this setup did not touch them.
- What the section holds, which tooling was added or proposed and declined, what `work/verify.md` still has as `TODO`, and the screenshot command that worked, or that none did.
- Any check that fails, with the command that shows it, and any ticket filed for it.
- The models table.
- Next: `/spkstack:spkmode` to work in the repo. Re-run `/spkstack:setup` to change the section or the models later.
