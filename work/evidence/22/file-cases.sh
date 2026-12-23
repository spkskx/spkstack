#!/bin/bash
export GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=Dev GIT_AUTHOR_EMAIL=dev@example.com GIT_COMMITTER_NAME=Dev GIT_COMMITTER_EMAIL=dev@example.com GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=init.defaultBranch GIT_CONFIG_VALUE_0=main
how=$1
run() {
  local d; d=$(mktemp -d "${TMPDIR:-/tmp}/w22.XXXXXX"); cd "$d"
  git init -q --bare o.git; git clone -q o.git main 2>/dev/null; cd main
  printf '.env\ncache\nlocal/\n' > .git/info/exclude
  git clone -q ../o.git ../other 2>/dev/null
  if [ "$2" = 0 ] || [ "$2" = 1 ]; then
    cp .git/info/exclude .gitignore; echo app > app.txt; eval "$3"; git add -A; git commit -qm base; git push -q origin main; git -C ../other pull -q
  else
    ( cd ../other; echo app > app.txt; eval "$3"; git add -A; git commit -qm base )
  fi
  eval "$4"
  [ "$2" = 1 ] || [ "$2" = first ] && { mkdir -p work; echo t > work/0001-x.md; git add work; git commit -qm "work: own"; }
  ( cd ../other; eval "$5"; git add -fA; git commit -qm "theirs"; git push -q origin main )
  git fetch -q origin
  old=$(git rev-parse -q --verify HEAD); before=$(cat "$6")
  case $how in
    pull-ff) out=$(git pull --ff-only 2>&1);;
    pull-rebase) out=$(git pull --rebase 2>&1);;
    merge) out=$(git merge --ff-only --no-overwrite-ignore origin/main 2>&1);;
    checkout-base) out=$(git checkout --no-overwrite-ignore -B main origin/main 2>&1);;
    checkout) git worktree add -q --detach ../wt HEAD; (cd ../wt; git rebase -q origin/main); new=$(git -C ../wt rev-parse HEAD)
      out=$(git checkout --no-overwrite-ignore -B main $new 2>&1);;
    resetkeep) git worktree add -q --detach ../wt HEAD; (cd ../wt; git rebase -q origin/main); new=$(git -C ../wt rev-parse HEAD)
      out=$(git reset --keep $new 2>&1);;
  esac
  rc=$?; after=$(cat "$6" 2>/dev/null || echo '<gone>')
  moved=no; [ "$(git rev-parse -q --verify HEAD)" = "$old" ] || moved=yes
  echo "$1 | exit $rc | $before -> $after | HEAD moved: $moved | status: $(git status --porcelain | tr '\n' ' ')| branch $(git symbolic-ref --short HEAD)"
  [ -n "$V" ] && echo "$out" | sed 's/^/    /'
}
own=${2:-0}
run "same path" $own : 'echo MINE>.env' 'echo THEIRS>.env' .env
run "ignored dir, same path" $own : 'mkdir local;echo MINE>local/a' 'mkdir local;echo THEIRS>local/a' local/a
run "pushed file over ignored dir" $own : 'mkdir cache;echo MINE>cache/a' 'echo THEIRS>cache' cache/a
run "pushed dir over ignored file" $own : 'echo MINE>cache' 'mkdir cache;echo THEIRS>cache/a' cache
run "tracked dir becomes file" $own 'mkdir d;echo x>d/x' 'mkdir -p d;echo MINE>d/.env' 'git rm -rq d;echo THEIRS>d' d/.env
run "same name, other case" $own : 'echo MINE>.env' 'echo THEIRS>.ENV' .env
run "untracked, not ignored" $own : 'echo MINE>new.txt' 'echo THEIRS>new.txt' new.txt
run "nothing in the way" $own : 'echo MINE>.env' 'echo THEIRS>other.txt' .env
