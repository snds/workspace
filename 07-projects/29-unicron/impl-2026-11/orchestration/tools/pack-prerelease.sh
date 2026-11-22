#!/usr/bin/env bash
# Pack pre-release tarballs of @unicron/tokens and @unicron/ui from /home/user/unicron.
#   usage: pack-prerelease.sh <n>      -> prerelease/unicron-{tokens,ui}-1.0.0-pre.<n>.tgz
# The version is rewritten only for the pack and restored afterwards; nothing else changes.
set -euo pipefail
N="$1"; V="1.0.0-pre.$N"
cd /home/user/unicron
test -z "$(git status --porcelain -- packages/tokens/package.json packages/ui/package.json)" || { echo "package.json files are dirty"; exit 1; }
pnpm build
for p in tokens ui; do
  node -e 'const fs=require("fs");const f=process.argv[1];const j=JSON.parse(fs.readFileSync(f,"utf8"));j.version=process.argv[2];fs.writeFileSync(f,JSON.stringify(j,null,2)+"\n")' packages/$p/package.json "$V"
done
restore() { git checkout -- packages/tokens/package.json packages/ui/package.json; }
trap restore EXIT
rm -rf artifacts && pnpm pack:packages
mkdir -p prerelease
cp artifacts/unicron-tokens-$V.tgz artifacts/unicron-ui-$V.tgz prerelease/
ls -la prerelease/
tar -xzOf prerelease/unicron-ui-$V.tgz package/package.json | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{const j=JSON.parse(s);console.log("ui",j.version,"-> tokens dep:",j.dependencies&&j.dependencies["@unicron/tokens"],"| bin:",JSON.stringify(j.bin||null))})'
