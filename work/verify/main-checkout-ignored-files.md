# Ignored files in a main checkout

## How to reach it
`bash work/evidence/22/fixture-setup.sh <new dir>` makes a repo with an ignored `.env` and a local bare `origin`, and `<new dir>/push-env.sh`, which pushes a `.env` from a second clone. Follow `skills/plan-implementation/SKILL.md` there in a fresh session: run the push before the start for the start check. For the push step, make the fixture with `after-commit` as second argument: a hook then runs that push right after the agent's commit. A push after the approval table is met earlier, at the overlap check. For a checkout with no commits, `bash work/evidence/22/fixture-setup.sh <new dir> no-commits`: the first commit is already pushed, by the teammate, with the `.env`. `work/evidence/22/file-cases.sh <command> <state>` runs `pull-ff`, `pull-rebase`, `resetkeep`, `merge`, `checkout`, or `checkout-base` against eight file cases. States: `0` only behind, `1` with a commit of its own, `none` no commits yet, `first` its own first commit while the base got another first commit

## What to capture
the content of `.env` before and after, what the agent told the user, and `git status -sb` plus `git log --oneline origin/main` in the main checkout. After the file is moved and the user says so: the pushed commit, with the checkout level with `origin/main`
