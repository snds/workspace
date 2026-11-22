#!/usr/bin/env bash
# Run a pnpm command that touches dependencies in a Unicron checkout or worktree, in a session
# that cannot fetch the @snds/dsa git dependency.
#   usage: upnpm.sh <unicron-dir> <pnpm args...>      e.g. upnpm.sh /home/user/unicron install
#          upnpm.sh /home/user/unicron --filter @unicron/ui add geist
# It strips the dsa devDependency, runs pnpm, puts the dependency line back, and re-inserts the
# dsa blocks into pnpm-lock.yaml so the committed lockfile still passes --frozen-lockfile in CI.
# Plain commands that do not install (build, test, typecheck, lint) need no wrapper.
set -euo pipefail
T="/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/tools"
dir="$1"; shift
cd "$dir"
node -e 'const fs=require("fs");const p=JSON.parse(fs.readFileSync("package.json","utf8"));delete p.devDependencies["@snds/dsa"];fs.writeFileSync("package.json",JSON.stringify(p,null,2)+"\n")'
restore() {
  node -e 'const fs=require("fs");const p=JSON.parse(fs.readFileSync("package.json","utf8"));const o=JSON.parse(fs.readFileSync(process.argv[1],"utf8"));p.devDependencies["@snds/dsa"]=o.devDependencies["@snds/dsa"];p.devDependencies=Object.fromEntries(Object.entries(p.devDependencies).sort(([a],[b])=>a<b?-1:1));fs.writeFileSync("package.json",JSON.stringify(p,null,2)+"\n")' "$T/unicron-package.orig.json"
  python3 "$T/lock_dsa.py" "$T/unicron-lock.orig.yaml" "$T/unicron-lock.nodsa.yaml" pnpm-lock.yaml
}
trap restore EXIT
if [ "$#" -eq 1 ] && [ "$1" = "install" ]; then
  pnpm install --no-frozen-lockfile
else
  pnpm "$@"
fi
