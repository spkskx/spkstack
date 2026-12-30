---
name: plan-implementation
description: Turn a raw product or feature idea into an epic that holds the spec and ordered tickets, written as files in the repo's work/ folder and pushed to main, ready for implement-todo. Use when the user has an idea, a feature request, or an app they want to build and wants it planned first: scoped, grilled, stress-tested, broken down, planned into tickets, or turned into a backlog or epic.
argument-hint: "[idea]"
compatibility: Requires git. Run from the main checkout of a git repository with an origin remote.
---

# plan-implementation

Turn one idea into an epic whose file is the spec, and the tickets that build it, all in the repo's `work/` folder. Every file follows the spkstack ticket contract: `../../docs/ticket-contract.md`, relative to this skill's base directory. Read it before step 4. Step 2 follows the grilling protocol: `../../docs/grilling.md`, same base. Read it before step 2. Step 5 uses `../../docs/constraints.md` (same base) for model tickets. Subagents get the model and effort for their kind of work from `../../docs/models.md` (same base): scouting the repo in step 1.3, researching facts the idea needs. The next step after this skill is `/spkstack:implement-todo`.

The only output is files under `work/`, in one commit pushed to the base branch. No code, no other files, no branches, no GitHub issues or pull requests.

Idea (may be empty): $ARGUMENTS

If no idea was given, ask for it in one line and wait.

## Hard limits

- Plan what the user asked for, not what would be nice beside it. An extra the user did not ask for is never a ticket (step 3).
- Write only under `work/`. Do not write code. Scaffolding is a ticket, not a side effect.
- Do not commit or push before the user approves the ticket table (step 5). Do not create a repo before the user says yes (step 1).
- Do not create branches, GitHub issues, labels, milestones, or pull requests.
- Do not invent facts: users, prices, competitors, URLs, numbers. If the idea needs them and the user did not give them, write `TODO` and put the question in the spec's Open questions.
- Write concisely in work files. No em dashes. No emoji.

## 1. Preflight

1. Find the target repo: the current directory (`git rev-parse --show-toplevel`). If it is not a git checkout, ask. If the user wants a new repo, create it only on a yes (`gh repo create <name> --private --clone`; ask for name and visibility, private is the default).
2. `git status` is clean, and the current branch is the base branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, strip `origin/`). `git fetch origin`. If the local base branch is only behind `origin/<base>`, or has no commits while `origin/<base>` does, bring it up to date as the contract's "Moving a main checkout" says for that state. If git refuses, stop and name the file in the way: never move or delete it. If it is ahead or has diverged, stop and say so. In an empty repo (no commits), the base branch is `main` unless the user says otherwise, and step 6's push makes the first commit: say so when asking for approval in step 5.
3. Classify the repo:
   - **Greenfield**: as defined in the contract's Sizing rule.
   - **Existing**: has code. Read `README.md`, `CLAUDE.md`, `AGENTS.md`, `docs/`, manifests and lockfiles, and skim the top-level layout. Tickets must fit the real stack and name real files.
4. Read `work/` if it exists: the highest id (the new files continue the sequence), open epics, and tickets that are not `done` or `dropped`. If an open epic already covers this idea, say so and ask whether to extend it or start a new one. Note the commit you read it at (`git rev-parse HEAD`, or none in an empty repo): step 6 compares against it.

## 2. Grill the idea

Grill the user as `grilling.md` describes, until the frontier is empty or the user says to go with your recommendations. These are the root branches of the design tree; answers open new branches under them:

1. **Who** is it for? One specific user, not "everyone".
2. **Pain**: what do they do today without it, and what is bad about that?
3. **Smallest useful version**: what is the least that person would actually use this week?
4. **Out**: what is explicitly not in the first version?
5. **Constraints**: stack, hosting, budget, deadline, existing services to reuse. For greenfield, recommend a stack and say why in one line.
6. **Done**: how will we know it works? A demo path, a metric, or a test.
   If the idea adds or changes a skill, the Done check is a run of the installed skill in a fresh session (`claude --plugin-dir .`, or after install), not a walkthrough by the agent that wrote it. Propose a concrete target for that run, for example a sibling ticket to implement or review, or the epic's own run report.

Do not ask about extras you thought of: they go to Out in step 3. Settle what the idea or the repo already answers without asking, and say what you found. Keep the decisions and assumptions for the spec's Decisions section, and the unknown facts for Open questions. The MVP cut in step 3 is the restatement the user confirms.

## 3. MVP cut

Propose the cut in at most ten lines:

- One sentence: what the MVP does, for whom.
- In: at most seven bullets, fewer for a small ask. Each is something the user asked for, or something that part cannot work without: say which in a few words.
- Out: the things deliberately deferred. Every extra you thought of goes here, in one line, without recommending it. It moves to In only when the user says so.
- Stack (greenfield) or touch points (existing).
- Phases, if the work naturally splits (for example: MVP, then v1).

Ask the user to approve or edit before going on.

## 4. Spec draft

Draft the epic file in the contract's Epic file format (Problem, Users, MVP scope, Out of scope, Approach, Decisions, Phases, Risks, Open questions). Decisions holds what step 2 settled. Keep it to what the tickets need: a page or two, not a design doc for its own sake. Hold it in the conversation; it is written in step 6.

## 5. Break down

Slice the MVP into tickets following the contract's sizing rule:

- One ticket = one push that is verifiable on its own. Vertical slices over layers.
- Only `size: s` and `size: m`. Split anything bigger.
- As few tickets as the ask needs: a small change is one. At most 8 in one epic. More than that: plan the first useful slice and put the rest in the spec's Phases, unless the user asks for all of it.
- Greenfield: ticket 1 is the scaffold (skeleton, lint / typecheck / test / build commands, CI on push to the base branch, a first `work/verify.md`). Every other ticket depends on it. For JS/TS, add the `/spkstack:setup` hint from the contract's Sizing rule to the scaffold ticket's Hints.
- Every ticket gets an Evidence section: what will convince the user it works, decided now. A `bug` ticket shows the bug before and after. A ticket that changes what users see gets a screenshot or GIF item.
- Existing repo: give each ticket a `Copy:` hint naming the file that shows the pattern to follow, when one exists.
- A flow with many states and transitions, or an intricate algorithm, gets a model ticket first, as `constraints.md` describes under Verification: its Evidence is the checker's output and a statechart. The build tickets of that flow depend on it. Simple code does not get one.
- A ticket that adds or changes a skill gets an acceptance criterion naming the fresh run from step 2's Done check: the command, the target, and what the output must show.
- Add `depends_on` only for real ordering constraints, so independent tickets can be built in any order.
- Priorities: the critical path to a usable MVP is `p1`, polish is `p2` or `p3`. Use `p0` only if the user said something is urgent.
- Put deferred phases in the spec's Phases section, not in tickets, unless the user asks for them now.
- If slicing hits a decision the user has not made (which slice first, whether something is in the MVP), grill that branch before showing the table, and add the answer to Decisions.

Assign ids now: the epic gets the next id after the highest in `work/` on `origin/<base>`, and the tickets follow in landing order. Every reference between tickets uses these ids (`W12`), so nothing needs fixing after the files are written.

Before the approval, check the plan against deliberately removed code. For each ticket, list every tool, file, and API it relies on, from its Goal, Acceptance criteria, Hints, and Evidence. For each item, search the repo for it, search the repo for removal lists and deprecation notes that name it, and run `git log -S '<item>' --oneline` for its removal. A hit is: the item is missing from the current tree, a removal list or deprecation note names it, or `git log -S` shows it was deleted. Each hit becomes a grilling question before the table is shown. Do not check third-party APIs online.

Before the approval table, check ticket file paths. Collect every repo path named in each ticket's Acceptance criteria and Hints. A repo path is a relative path with a slash or a file extension; skip URLs, `W<id>` references, and commands. Confirm each path exists in the repo, or that that ticket's Acceptance criteria or Hints say the ticket will create it (for example create `path`, add `path`, or write `path`). A path that does not exist and is not marked as created becomes a grilling question, as `grilling.md` describes. When the closest existing file is obvious, put it first as `Recommended:`. Look up which files exist yourself. Do not approve a ticket that names a missing path unless the ticket says it will create that file.

Show the spec draft and the full ticket table together, and wait for approval:

| Id | Title | Type | Priority | Size | Depends on | Evidence |
|---|---|---|---|---|---|---|
| W11 | Scaffold project and CI | engineering | p1 | s | - | `pnpm test` green in CI |
| W12 | ... | feature | p1 | m | W11 | screenshot of ... |

Under the table, name every ticket the user did not ask for, with what breaks without it (`W14: not asked for. W13 cannot save without it`), or `Not asked for: none`. A ticket with nothing to put there comes out of the table. Then show one line per finding from the removed-code check, or `none found`. Then one line per missing path still unresolved, or `Missing paths: none found`.

Apply edits and show again until the user approves. The approval covers writing the files, one commit, and the push to the base branch.

## 6. Write and push

After the approval and before writing any file, check the plan against work pushed while it was being made:

- `git fetch origin`, then list the epics and tickets added or changed since the commit noted in step 1.4: `git diff --name-status <commit> origin/<base> -- ':(glob)work/[0-9]*.md'`. With no noted commit, list every one now on `origin/<base>`.
- Read each with `git show origin/<base>:<file>`, skip the `dropped` ones, and compare its Goal, Acceptance criteria, and Hints (for an epic, its MVP scope, Approach, and Decisions) with every planned ticket. An overlap is a tool, file, or API that both touch and at least one changes or removes.
- Each overlap becomes a question, as `grilling.md` describes, before any file is written. Name both tickets by id and title (their ids can be equal), what they share, and what each does to it. Offer: drop the planned ticket, make it depend on the pushed one, or do the planned one first (only while the pushed one is `ready`: its `depends_on` gets the planned id in the same commit). Put the best one first as `Recommended:`.
- Apply the answers to the plan and add them to the epic's Decisions. The answers are the approval for those edits. If no ticket is left, stop and say so. Then run this check again from the commit just compared, until it lists nothing new.
- No overlap: say so in one line (`No overlap with the 2 epics or tickets pushed since step 1`) and go on. Do not ask for a second approval.

1. If `work/README.md` is missing, write it: one paragraph saying this folder tracks the repo's work as files, with a link to the ticket contract (`https://github.com/spkskx/spkstack/blob/main/docs/ticket-contract.md`). If `work/verify.md` is missing, write it in the contract's Evidence format with every section `TODO`, unless the repo already tells you how to run the app. For an app with a screen, leave the screenshot command in Drive `TODO` unless you tried it, as that section says. Write no `work/verify/<feature>.md` files: the builds add them.
2. Write the epic file `work/<id>-<slug>.md`: the approved spec, `status: open`, the Tickets list in landing order, and a Log line `- <date> plan-implementation: filed`.
3. Write each ticket file in the contract's Ticket file format: `status: ready` (or `needs-info` when a fact is still `TODO`, with the question in Questions), its `epic`, and a Log line `- <date> plan-implementation: filed`.
4. Re-read every file and confirm the frontmatter parses, every `W<id>` reference points at a file that exists, and no plan position or placeholder name is left.
5. Commit everything as `work: W<epic> <title> and its tickets`. `git fetch origin`; if `origin/<base>` moved, rebase as the contract's "Moving a main checkout" says, never in the checkout itself (an id collision with work pushed meanwhile means renumbering: stop and say so). Then `git push origin <base>`.

If the push is rejected twice, stop and report the local commit and the error. Do not force-push.

## 7. Report

Tell the user, briefly:

- The epic (`W<id>`, path to its file): it holds the spec.
- Ticket count, and which ones can start now (no unmet dependencies).
- Any `TODO`s or `needs-info` tickets waiting on them, and any `(assumed)` decisions they may want to revisit.
- Next: `/spkstack:implement-todo W<epic>` to build them all, or `/spkstack:implement-todo W<id>` for one.
