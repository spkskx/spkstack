# Constraints

Where a rule about how code should be written belongs, defined once. Taken from xAI's [Reinvent the SDLC around superintelligence](https://grok.com/news/reinvent-the-sdlc-around-superintelligence). Agents learn from the code they read, so the codebase is their memory. A correction typed in chat is gone next session. A correction that lives in the code, a check, or a test is applied every time. Change this file first when the rule changes, then update the skills that read it.

## The inverted pyramid

From strongest to weakest hold on what an agent writes:

1. **Codebase**: API design, types, module structure. A bad approach that cannot be written at all is never written.
2. **Static checks**: lint rules, the type checker, tests, CI. They fail on every push, whoever wrote the code.
3. **Verification**: evidence from the running app (`ticket-contract.md`, Evidence) and model checking (below).
4. **Prose**: `CLAUDE.md`, `AGENTS.md`, skills. Read when the agent remembers to, and weighed against everything else it read.
5. **Human review**: the slowest and the least repeatable.

Put each rule as high as it can go. A rule in prose that a lint could enforce is a lint ticket waiting to be filed.

## Where a correction goes

When the same correction comes up twice (in chat, in a review, in a retro), move it up the pyramid instead of repeating it:

1. **Find the example an agent copied.** Bad code usually has a parent: an old workaround, a suppression, a helper used the wrong way. Fix or delete the parent first, or the next agent copies it again. A ticket's `Copy:` hint names the good example to follow.
2. **Make it hard to write.** Change the API, the type, or the structure so the bad approach does not fit.
3. **Else make it fail.** A lint rule, a type, or a test that fails on the bad shape. Turn it on, fix every existing violation in the same ticket or one straight after, and remove the old suppressions instead of leaving them in place. Enforce it in CI.
4. **Else make it visible.** An evidence item every similar ticket captures, or a feature's file in `work/verify/`.
5. **Only then write prose.** One line in `CLAUDE.md` or a skill, with the reason.

## Verification

For a flow with many states and transitions (payments, sync, retries, concurrent edits, permissions) or an intricate algorithm, tests check the cases someone thought of. A model checks every reachable state.

- Write a small model of the flow's rules in a checker the team can run: TLA+, P, or Alloy for flows and protocols; Dafny, Verus, Kani, or Lean for algorithms and code-level proofs. A property-based test is the lighter option for a single function.
- Render the model as a statechart (Mermaid `stateDiagram-v2` in the ticket or the epic) so the user reviews states and transitions, not the model's syntax.
- Run the checker in CI next to the other checks, and keep the model in the repo next to the code it describes.
- It layers on top of the existing checks. Simple code rarely needs it.

`/spkstack:plan-implementation` files a model ticket before the build tickets of such a flow. Its evidence is the checker's output and the statechart.

## Pruning prose

Prose rules pile up, contradict each other, and keep describing code that no longer exists. Prune them:

- Delete a rule that names files, functions, or flags that are gone.
- Delete a rule a check now enforces. The check is the rule.
- When two rules disagree, keep the one the code follows and delete the other.
- When it is unclear whether a rule does anything, test it: run a representative task with and without it, and compare. Delete a rule that changes nothing.
- Ask what you would delete with a week and no feature work. File it.

## Who reads this

- `/spkstack:develop-skill`: sorts each lesson about the project by the level it should land at: a skill for a repeated procedure, a ticket for a code change, a check, or a verification step, and prose last.
- `/spkstack:retro`: does the same for lessons about spkmode and the spkstack skills.
- `build-ticket.md`: follows the `Copy:` hint and never copies a suppression or workaround.
- `/spkstack:spkmode`: notes a correction the user makes twice, for develop-skill.
- `/spkstack:review`: says when a finding is one a check could catch next time.
- `/spkstack:plan-implementation`: files model tickets for state-heavy flows.
- `/spkstack:setup`: puts the rules it can into checks, not prose.
