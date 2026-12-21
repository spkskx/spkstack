# No comments

The no-comments rule, defined once. Adapted from pstack's `no-comments` skill and its Comment Sicko agent. `/spkstack:setup` writes the rule block below into a target repo's `CLAUDE.md`. The build in `build-ticket.md` deletes every comment outside the keep list in a ticket's commits before it says `built`, `/spkstack:review` flags any that are left, and the fix in `fix-ticket.md` deletes them. Change this file first when the rule changes, then update those.

## Rule block

Paste this into the `## spkstack` section of a repo's `CLAUDE.md`:

```markdown
### No comments

Code says what it does through names, types, and structure. Do not write comments, except these:

- License or legal headers.
- Doc comments that define a public API contract.
- Behavior forced by an external dependency, platform, vendor, or protocol we cannot change.
- Issue or RFC links that explain a constraint the code cannot express.
- Lint or formatter pragmas whose rule is style-only.

No narration, banners, section dividers, commented-out code, or workaround explanations. If code needs a comment to be understood, rename, extract, or retype it instead. A comment that claims a constraint ("do not remove", "IMPORTANT") becomes a type, test, or lint rule where possible, and is then deleted.
```

## Keep list

A comment survives only if it is one of these. When it is unclear whether a comment qualifies, delete it.

| Keep | Example | Not a keep |
|---|---|---|
| License or legal header | SPDX line, copyright notice | Author or date banners |
| Doc comment that defines a public API contract | JSDoc, docstring, or rustdoc on an exported function: parameters, return value, errors, guarantees | Doc comments on private helpers, or ones that restate the signature |
| Behavior forced by something we cannot change | A vendor API that returns 200 on failure, a platform bug, a protocol quirk | Surprising behavior in our own code |
| Issue or RFC link explaining a constraint code cannot express | `See RFC 7231 section 6.5.1` next to the code it governs | A link used as a TODO or a to-read note |
| Lint or formatter pragma whose rule is style-only | `prettier-ignore` on a hand-aligned table, disabling a line-length or naming-style rule | A suppression of a rule that catches bugs |

Surprising behavior in our own code is not a keep. Delete the comment and change the code so the behavior is obvious without it: rename, extract, add a type, or restructure. If that change is out of scope, report the symbol as open work.

## List a ticket's comments

`list-comments.py`, in this folder, prints every comment a range of commits adds or changes, as `file:line: text`, then their count. Doc comments, docstrings, and suppressions are included. Run it from the ticket's worktree, after committing:

```
python3 <absolute path of this folder>/list-comments.py origin/<base>...HEAD
```

For one commit, the range is `<sha>^..<sha>`. It reads JS, TS, Go, Rust, and Python, the languages setup has profiles for. Look through each file it prints as `not read` in the diff itself. Without `python3`, read the whole diff for comments, and say so.

It finds comments and does not judge them. A false line costs a glance and a missed one is silent, so it leans to listing too much:

- Python is read with Python's own parser, so the list is exact. A string on its own as a statement counts, docstring or not. A file the parser rejects, for example one with syntax newer than the `python3` that runs the script, is printed as `not read`.
- In JS, TS, Go, and Rust, every `//`, and every `/*` with a `*/` after it, is listed, also inside a string, a regex, a template literal, or JSX text. Only the `//` of a quoted URL is left out. A `/*` after code with another `/*` before its end is usually a glob or a route in a string: it is cut to its first line and `... to line <n>`, and anything inside it is listed on its own.
- In Rust, attributes that contain `doc`, `allow`, `expect`, or `rustfmt` are listed, on one line or several, `cfg_attr` included.

Limits: it does not see `<!--` comments in old browser scripts, Rust attributes that a macro builds, or commented-out code kept in a string that is assigned or passed. A comment the ticket left as it was is not listed, even when the code next to it changed.

Skip a line that is not a comment. Give every other line a verdict against the keep list, one by one: a lint check that passes does not settle it. For a doc comment, name what it tells a caller that the name, the parameters, and the types do not. Nothing to name: it is not a keep.

## Claimed constraints

Comments like `do not remove`, `do not change this wording`, `IMPORTANT`, or `talk to X before changing` claim a constraint without enforcing it.

1. Check whether the claim is true today. Read the nearby code and the history of the symbol it names.
2. If the constraint comes from something we cannot change, it may stay as a keep.
3. Otherwise, replace the claim with the cheapest enforcement in scope: a type, a runtime check, a test, or a lint rule. Then delete the comment.
4. If no enforcement fits in scope, delete the comment anyway and report the constraint as open work.

A long justification without a keep-list reason does not earn a keep.

## Suppressions

`eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `# noqa`, `#[allow(...)]`, `//nolint`, and similar are comments too. Look up the rule each one suppresses:

- Style-only, pedantic, or a known false positive: keep.
- Catches real bugs or protects correctness or safety: delete the suppression and fix the code it was hiding.

## Enforced by lint (JS/TS)

`/spkstack:setup` writes an oxlint JS plugin into JS/TS repos (`skills/setup/profiles/typescript/no-comments.js`). Its rule `spkstack/no-comments` fails `lint` on every comment except these, which it recognizes by shape:

| Keep | What the check allows |
|---|---|
| License or legal header | A comment before the first token of the file that contains `SPDX-License-Identifier`, `Copyright`, `@license`, or `(c) <year>` |
| Doc comment on a public API | A `/** */` block directly before an `export` declaration, or before a member of an exported class, interface, or enum |
| Issue or RFC link | A comment containing an issue, PR, or merge request URL (`/issues/N`, `/pull/N`, `/merge_requests/N`, `/browse/KEY-N`), `RFC N`, or an rfc-editor.org or datatracker.ietf.org link |
| Lint, formatter, and tool pragma | `eslint-*`, `oxlint-*`, `prettier-ignore`, `oxfmt-ignore`, `@ts-expect-error`, `@ts-ignore`, `@ts-nocheck`, `@ts-check`, coverage ignores (`c8`, `v8`, `istanbul`), `@vitest-environment`, `@jest-environment`, `@__PURE__`, `@__NO_SIDE_EFFECTS__`, `global`, and `/// <reference>` |

These stay review-only, for `/spkstack:review`:

- Behavior forced by something we cannot change. A check cannot tell a vendor quirk from narration, so these comments fail lint. Make them an issue or RFC link, or suppress the line with a reason.
- Whether a doc comment defines a contract or only restates the signature.
- Whether a suppression's rule is style-only or catches bugs. The check allows every pragma.
- Whether a link explains a constraint or is a to-read note.
- Claimed constraints (`do not remove`, `IMPORTANT`): they fail lint like any other comment.

## Who reads this

- `build-ticket.md`: lists the ticket's comments before `built`, and deletes the ones outside the keep list.
- `/spkstack:setup`: writes the rule block into a target repo's `CLAUDE.md`, and in JS/TS repos the lint check above.
- `/spkstack:review`: lists the same comments, and flags the ones outside the keep list.
- `fix-ticket.md`: deletes them, and turns a claimed constraint into a type, test, or lint rule when that is cheap.
