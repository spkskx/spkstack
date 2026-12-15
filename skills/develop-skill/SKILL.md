---
name: develop-skill
description: After a piece of work, find what in it should become a new skill or an update to an existing one, and install it to the AI agent tools the project uses (Claude Code, Codex, and others), plus any lesson better fixed as a check or code change, filed as a ticket. Improves the workflow of the current project. Use when the user says turn this into a skill, make a skill from this session, update the skill, we keep doing this by hand, improve how we work in this project, or after a run is done.
argument-hint: "[W<epic>]"
compatibility: Requires git. Run from the main checkout of the project repo, in the session where the work happened.
---

# develop-skill

Turn what a session taught into lasting changes to how this project is worked on. A procedure that was done by hand, or a skill that was followed with corrections, becomes a new or updated skill installed where the project's agent tools read it. A correction that a check or a code change could enforce becomes a ticket instead, because that sits higher in the pyramid in `../../docs/constraints.md` (relative to this skill's base directory). How the user likes spkmode to route work here becomes a line in the project's `### Workflow`. Lessons about spkmode or the spkstack skills themselves belong to `/spkstack:retro`, not here.

Read `../../docs/constraints.md` before step 2, and `../../docs/ticket-contract.md` (same base) before writing a ticket. A subagent that drafts skills or reads the repo runs on the retro row of the `### Models` table, as `../../docs/models.md` describes.

Epic argument (may be empty): $ARGUMENTS

## Hard limits

- Write nothing before the user approves the table in step 3.
- Write only: skill folders in the tools' skill locations (step 1), new ticket files under `work/`, and the `### Workflow` subsection of the `## spkstack` section in `CLAUDE.md`.
- A skill outside the repo (a user-level folder like `~/.claude/skills/`) is installed only when the user picks that row's location in step 3.
- Never put a secret, token, password, or personal data into a skill.
- Every row cites evidence: a quoted line from this session, a ticket's Log or Review line, or a commit.
- Push only to the base branch, after the approval. No branches, issues, or pull requests. Never force-push.
- Write concisely. No em dashes. No emoji.

## 1. Find the tools and skills

1. The repo: `git rev-parse --show-toplevel`, clean, on the base branch, not ahead of `origin/<base>` (`git pull --ff-only` when only behind). Otherwise stop and say so.
2. Which agent tools the project uses, from what is in the repo:
   - Claude Code: `CLAUDE.md` or `.claude/`. Project skills go in `.claude/skills/<name>/SKILL.md`.
   - Another tool with its own instructions file or skills folder (`AGENTS.md`, `.agents/`, `.codex/`, `.cursor/`, `.github/copilot-instructions.md`, and similar): look up that tool's current docs for where project skills or instructions go, and use that folder. If it takes the same `SKILL.md` format, write the same file there. If it only reads an instructions file, add a short pointer to the skill file in the repo instead of copying it.
   - A chat app with no project folder (ChatGPT, claude.ai): it cannot read the repo. Write the skill in the repo and tell the user how to add it there by hand.
   - None found: ask which tools they use.
3. The skills that exist: every `SKILL.md` in those locations, and the user-level ones (`~/.claude/skills/`) by name and description only.

## 2. Gather

Read this session, and, when given or recent, the epic's tickets (Logs, Reviews, Adjustments) and the lessons implement-todo's report named.

For each candidate, decide what it is:

- **New skill**: a procedure with three or more steps that was done by hand, or asked for twice, and will come back in this project.
- **Skill update**: an existing skill that was followed with a correction, a missing step, or a wrong default. Name the file and the step.
- **Ticket**: a correction a lint rule, a type, a test, a verification step, or a code change would enforce. File it in the project's `work/`, at the level `constraints.md` gives.
- **Workflow**: how the user wants spkmode to route work in this project (for example "bugs go straight to implement-idea"), only when they said it or overrode spkmode's pick twice.

Keep a candidate only if it would have saved a step, a question, or a correction. Merge duplicates. Drop one-offs. Drop a candidate an existing skill or open ticket already covers, and name it.

## 3. Approve the table

| Row | Lesson | Evidence | Kind | Change | Where |
|---|---|---|---|---|---|
| 1 | release notes written by hand each time | this session, 3 times | new skill | `release-notes`: read commits since the last tag, group by ticket, draft notes | `.claude/skills/`, `.agents/skills/` |
| 2 | deploy skill missed the cache purge | W14 Log | skill update | `.claude/skills/deploy/SKILL.md` step 4: purge the CDN cache | `.claude/skills/` |
| 3 | agents keep adding bare catch in api | W12, W14 Review | ticket | lint rule, fix existing | `work/` |

For a new skill, show its name, one-line description, and the steps in outline. Ask once. The user can drop, reword, or move rows, or pick other locations. Show the table again after edits and ask again. If no rows are left, go to step 5.

## 4. Write and install

1. **Skills**: one folder per skill, `SKILL.md` with frontmatter `name` and `description` (what it does and when to use it, with the words the user actually says), then the steps, a short Hard limits list, and what to report. Write the steps from what was actually done in the session, not from general knowledge. Keep it as short as the procedure allows. For an update, change only the step named.
2. Copy each skill to every location its row names. For a user-level location, write outside the repo only now, after the approval.
3. **Tickets**: write each in the contract's ticket format with the next ids, `status: ready`, a Log line `- <date> develop-skill: filed`.
4. **Workflow**: add or edit lines under `### Workflow` in the `## spkstack` section, creating the subsection if missing. One line per rule, in the user's words.
5. Check each new skill loads: its frontmatter parses, and in Claude Code it shows in the skill list after a restart. Say so if you cannot check it here.
6. Commit the repo changes: `skill: <names>` for skills and `### Workflow`, `work: develop-skill tickets` for tickets. `git fetch origin`, rebase if it moved, run the repo's checks if anything outside `work/` changed, and `git push origin <base>`. If the push is rejected twice, stop and report the local commits.

## 5. Report

Tell the user, briefly:

- Each skill added or updated, with where it is installed, and the command or phrase that triggers it.
- Each ticket filed, with `W<id>` and level.
- Workflow lines added.
- Anything to do by hand: a chat app to add a skill to, a tool to restart.
- Lessons about spkmode or spkstack itself, if any: `/spkstack:retro` files them.
