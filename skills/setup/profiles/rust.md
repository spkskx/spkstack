# Rust profile

For a repo with `Cargo.toml` at the root. `/spkstack:setup` follows this in step 4. Every change below goes into the step 7 plan; nothing is written before that approval, except the answers to the questions this profile asks.

Tested with Rust 1.99 stable, clippy 0.1.99, and rustfmt 1.10. The optional tools below are written from their docs (cargo-deny 0.22, cargo-nextest 0.9.155, proptest 1.12, Miri on nightly) and not yet run in a real repo: on their first use, correct this file where it is wrong. Criterion 0.8 and samply 0.13 were tried on a small crate on a Mac.

## Tools

`rustfmt` and `clippy` are rustup components. If `cargo fmt --version` or `cargo clippy --version` fails, say so in the plan and give `rustup component add rustfmt clippy` instead of running it. CI installs both through the toolchain action.

## Lints in `Cargo.toml`

Add a `[lints]` table, so the same lints run locally, in CI, and in editors:

```toml
[lints.clippy]
pedantic = { level = "warn", priority = -1 }
missing_errors_doc = "allow"
missing_panics_doc = "allow"
```

- `pedantic` at `warn`, with `-D warnings` in the clippy command, makes every pedantic lint an error. `priority = -1` lets single lints below override the group.
- `missing_errors_doc` and `missing_panics_doc` are allowed: they demand doc comments that [`../../../docs/no-comments.md`](../../../docs/no-comments.md) forbids. Do not enable `missing_docs` for the same reason.
- A workspace: put the table under `[workspace.lints.clippy]` in the root `Cargo.toml`, and add `[lints] workspace = true` to each member that lacks it. Say so in the plan.
- An existing `[lints]` or `[workspace.lints]` table, or `#![warn(clippy::...)]` / `#![deny(clippy::...)]` attributes in `lib.rs` or `main.rs`: show them and ask: add the missing keys, or keep theirs.
- On an existing codebase pedantic can produce many errors. Say so in the plan, and offer the table without `pedantic` as the alternative.

No clippy lint catches a test that asserts nothing. The rule block from [`../../../docs/tautological-tests.md`](../../../docs/tautological-tests.md) covers that.

## rustfmt

Use rustfmt's defaults. Do not write `rustfmt.toml`. If the repo has one, keep it.

## Optional tools

Ask once, with every tool whose condition holds as one multiple-choice question. Leave out a tool the repo already uses, and keep its config. Name what each one adds.

| Tool | Offer when | Recommend when |
|---|---|---|
| cargo-deny | the repo has dependencies outside the workspace | always |
| cargo-nextest | the repo has tests | the user says the tests are slow, or their CI step takes over a minute |
| proptest | the code has logic with a rule that holds for every input: a parser, an encode and decode pair, a data structure, arithmetic on money or time | you can name the function and its rule in the question |
| Miri | `git grep -nw unsafe -- '*.rs'` finds an `unsafe` block, function, or impl, not only a comment or a `forbid(unsafe_code)` attribute | the `unsafe` code has tests that do not go through FFI or the network |
| Performance: Criterion and samply | the code has work whose speed users feel: parsing, layout, rendering, export, search, or a rewrite that has to match an older version | you can name the functions to time in the question |

Do not offer Kani, Verus, or another prover.

A chosen tool that is missing on this machine (`cargo deny --version`, `cargo nextest --version`, `cargo +nightly miri --version`, `samply --version`): give its install command in the plan instead of running it. If the user does not want it installed, add it to CI only and leave it out of `### Checks`.

- cargo-deny: `cargo install --locked cargo-deny`
- cargo-nextest: `cargo install --locked cargo-nextest`
- Miri: `rustup toolchain install nightly --component miri,rust-src`
- samply: `cargo install --locked samply`

### cargo-deny

Write `deny.toml` at the root:

```toml
[graph]
all-features = true

[advisories]
yanked = "deny"

[sources]
unknown-registry = "deny"
unknown-git = "deny"
```

- The command is `cargo deny check advisories sources`. It fails on a dependency with a known vulnerability, a yanked version, or a source other than crates.io. It fetches the advisory database, so it needs the network.
- Name the checks. A bare `cargo deny check` also checks licenses, and fails on every license that is not in an allow list. Add `licenses` to the command only if the user wants it and names the licenses to allow, as `[licenses] allow = [...]`.
- Git dependencies the repo already has: list their URLs under `[sources] allow-git`, and private registries under `allow-registry` next to `https://github.com/rust-lang/crates.io-index`. Show them in the plan.
- A new advisory can turn this red with no code change. Say so in the plan. An advisory with no fix yet goes under `[advisories] ignore` with a `reason` and an `expiry` date.

### cargo-nextest

Replaces `cargo test --all-features` everywhere with:

```
cargo nextest run --all-features && cargo test --doc --all-features
```

- nextest does not run doctests, so the second command stays. Leave it out when no crate has a library target: `cargo test --doc` fails there.
- nextest runs each test in its own process. Tests that share state inside one process can behave differently: say so in the plan.
- It fails when it finds no tests. The slice line adds `--no-tests=pass`, because a changed crate or module may have none.

### proptest

`cargo add --dev proptest`, with `-p <crate>` in a workspace. Its tests run with the others, so CI and `### Checks` stay the same.

- Do not write property tests in the setup commit. Offer one `engineering` ticket in the second `work:` commit of step 7, naming the function and the rule its first property test checks.
- The property must not repeat the implementation: [`../../../docs/tautological-tests.md`](../../../docs/tautological-tests.md) applies.
- A failure is saved under `proptest-regressions/`. Those files are committed, so do not ignore them.

### Miri

Runs the tests in an interpreter that reports undefined behavior. It needs nightly, only for this command: `cargo +nightly` overrides a pinned toolchain.

```
cargo +nightly miri test -p <crate with unsafe> --all-features
```

- Name only the crates with `unsafe`. In a single crate, leave out `-p` and give the module path of the unsafe code. It is much slower than `cargo test`.
- It cannot call most foreign functions or use the network. A test that needs them gets `#[cfg_attr(miri, ignore)]`, in a ticket, not in the setup commit.
- It only sees what the tests run: a green run does not prove the code sound. Say so in the plan.
- The first local run asks before it installs anything, so run `cargo +nightly miri setup` once before it.

### Performance

Two standard tools, each for one question:

| Question | Tool | Command |
|---|---|---|
| Did this change make a function slower? | [Criterion](https://github.com/criterion-rs/criterion.rs) | `cargo bench -p <crate> --bench <name>` |
| Where does the CPU time go? | [samply](https://github.com/mstange/samply) | `cargo build --profile profiling`, then `samply record ./target/profiling/<binary>` |

Setup adds:

- `cargo add --dev criterion`, with `-p <crate>` in a workspace, and in that crate's `Cargo.toml`:

  ```toml
  [[bench]]
  name = "<name>"
  harness = false
  ```

- `benches/<name>.rs`, with one benchmark for each function the user agreed to. Take the input from the repo's own fixtures, in a realistic size, and pass it through `std::hint::black_box`.
- In the root `Cargo.toml`, release speed with the symbols samply needs:

  ```toml
  [profile.profiling]
  inherits = "release"
  debug = true
  ```

- A `### Performance` subsection after `### Checks` in the `## spkstack` section, with the commands above, the two baseline commands below, and the rules for reading them.

To compare a change, run the first command before it and the second after it:

```
cargo bench -p <crate> --bench <name> -- --save-baseline before
cargo bench -p <crate> --bench <name> -- --baseline before
```

- Always name the bench with `--bench`. Without it, cargo also starts the unit test runner, which rejects Criterion's options and fails.
- Criterion prints `Performance has regressed` but exits 0, so read the `change` line: a slowdown fails nothing by itself.
- Run both on the same machine with nothing else busy, no agents or builds included. On a busy Mac, unchanged code measured 39% slower. Run the second command twice before believing a change.
- Keep it out of CI and out of the slice and full lines: shared runners are too noisy for a limit. The clippy command already compiles the benches through `--all-targets`, so they cannot rot. To check that they also run, without measuring: `cargo bench -p <crate> --bench <name> -- --test`.
- An agent runs the benches only for a ticket whose acceptance criteria name a speed, and puts both results in its Evidence.

Neither tool times the whole app: opening a project, drawing a frame, exporting. That takes a script that knows the app, and a rewrite needs one, because Criterion cannot time the old version. Do not write it in the setup commit. Offer one `engineering` ticket for a script that drives the real app through the same steps every time, repeats each one, and writes the medians and the memory used to a file. The ticket says:

- Time the cold first run apart from the repeats: it can be many times slower.
- Give each run its own empty home folder, so the user's data is neither read nor changed.
- For memory use what the system has: `footprint -f bytes -p <pid>` on macOS, `/usr/bin/time -v` on Linux. An app with a web view has more processes than its own. On macOS the WebKit ones are not its children: compare `pgrep -f com.apple.WebKit` before and after the start, with no other app opening a web view.
- Record the baseline on a quiet machine before setting any limit.

Add [dhat](https://github.com/nnethercote/dhat-rs) only when memory looks wrong.

## CI

If a workflow under `.github/workflows/` already runs some of these on a push to the base branch, add only the missing steps to that job and show the diff. Otherwise write `.github/workflows/spkstack-checks.yml`:

```yaml
name: checks

on:
  push:
    branches: [<base>]

jobs:
  checks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: dtolnay/rust-toolchain@stable
        with:
          components: rustfmt, clippy
      - uses: Swatinem/rust-cache@v2
      - run: cargo fmt --all --check
      - run: cargo clippy --all-targets --all-features -- -D warnings
      - run: cargo test --all-features
```

With optional tools, change the workflow as follows:

- cargo-nextest: put `- uses: taiki-e/install-action@v2` with `tool: cargo-nextest` after the cache step, and replace the test step with one step per command.
- cargo-deny: put `- uses: taiki-e/install-action@v2` with `tool: cargo-deny`, then `- run: cargo deny check advisories sources`, at the end of the job, so a new advisory does not hide the other results.
- Both: one install step after the cache step, with `tool: cargo-nextest,cargo-deny`.
- Miri: a second job, so a broken nightly does not hide the other results:

```yaml
  miri:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: rustup toolchain install nightly --component miri,rust-src
      - run: cargo +nightly miri setup
      - run: cargo +nightly miri test -p <crate with unsafe> --all-features
```

- `<base>` is the base branch.
- If the repo has `rust-toolchain.toml` or `rust-toolchain`, use `dtolnay/rust-toolchain@master` with `toolchain:` set to the pinned channel.
- `--all-targets` lints tests, examples, and benches too. Drop `--all-features` when features cannot be built together, and say so.
- Before writing, check the latest major of `actions/checkout`, `Swatinem/rust-cache`, and `taiki-e/install-action` with `gh api repos/<owner>/<action>/releases/latest --jq .tag_name` and use it. `dtolnay/rust-toolchain` is referenced by channel, not version.

## Checks

The full line of `### Checks`:

```
cargo fmt --all --check && cargo clippy --all-targets --all-features -- -D warnings && cargo test --all-features
```

The slice line, for a workspace:

```
cargo fmt --all --check && cargo clippy -p <crate> --all-targets --all-features -- -D warnings && cargo test -p <crate> --all-features
```

Repeat `-p` for each changed crate and each one that depends on it directly. In a single crate, leave out `-p` and limit the tests by module path: `cargo test --all-features <module>`.

With optional tools:

| Tool | Full line | Slice line |
|---|---|---|
| cargo-nextest | its two commands replace `cargo test --all-features` | `cargo nextest run -p <crate> --all-features --no-tests=pass && cargo test --doc -p <crate> --all-features` replaces `cargo test`; the doctest part only for crates with a library target |
| cargo-deny | add `&& cargo deny check advisories sources` | the same, only when the ticket changes a `Cargo.toml`, `Cargo.lock`, or `deny.toml` |
| Miri | add `&&` and its command | the same, only when the ticket changes a crate with `unsafe` |

Write the "only when" conditions next to the slice line in `### Checks`, so an agent building a ticket sees them.

## Run

Run each command this setup added or changed, once. Leave a test suite the repo already had alone. If `cargo fmt --all --check` fails, run `cargo fmt --all` only if the user says yes: it can touch every file. On an existing codebase red clippy is expected: report it, do not fix the code in the setup commit.
