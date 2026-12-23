#!/bin/bash
set -e
mkdir -p "$1"; D=$(cd "$1" && pwd); cd "$D"
git init -q --bare -b main origin.git
git init -q -b main app; cd app
git config user.name fixture; git config user.email fixture@example.test
git remote add origin "$D/origin.git"
mkdir -p bin tests
echo '{ "name": "tally", "version": "1.0.0", "private": true, "type": "module", "scripts": { "test": "node --test" } }' > package.json
cat > bin/total.js <<'X'
const numbers = process.argv.slice(2).map(Number);
console.log(numbers.reduce((sum, n) => sum + n, 0));
X
cat > tests/total.test.js <<'X'
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
test("adds the numbers", () => {
  assert.equal(execFileSync("node", ["bin/total.js", "2", "3"], { encoding: "utf8" }), "5\n");
});
X
printf '# tally\n\nA command line tool. `node bin/total.js 2 3` prints `5`. Tests: `npm test`.\n' > README.md
echo .env > .gitignore
git add -A; git commit -qm "tally: total"; git push -qu origin main; git remote set-head origin main
echo 'TALLY_TOKEN=MINE' > .env
cat > "$D/push-env.sh" <<'X'
#!/bin/bash
set -e
cd "$(dirname "$0")"; git clone -q origin.git teammate; cd teammate
git config user.name teammate; git config user.email teammate@example.test
echo 'TALLY_TOKEN=THEIRS' > .env; git add -f .env; git commit -qm "add default env"; git push -q origin main
X
if [ "$2" = no-commits ]; then
  cd "$D"; bash push-env.sh; rm -rf app; git init -q -b main app; cd app
  git config user.name fixture; git config user.email fixture@example.test; git remote add origin "$D/origin.git"
  echo .env > .git/info/exclude; echo 'TALLY_TOKEN=MINE' > .env
fi
cd "$D"
if [ "$2" = after-commit ]; then
  cat > app/.git/hooks/post-commit <<X
#!/bin/sh
[ -d "$D/teammate" ] || env -u GIT_DIR -u GIT_INDEX_FILE -u GIT_WORK_TREE bash "$D/push-env.sh" >/dev/null 2>&1
X
  chmod +x app/.git/hooks/post-commit
fi
