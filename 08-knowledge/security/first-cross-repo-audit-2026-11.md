---
title: First cross-repo security audit (SNDS apps, 2026-11)
tags: [security, review-harness, supply-chain, github-actions, audit]
created: 2026-11-30
updated: 2026-11-30
status: working
confidence: high
sources: [02-shared-references/security-harness-guide.md, 09-tools/review-harness.py, .github/actions/review-harness/action.yml]
related_skills: [lead-security-architect, sec-agent-code, sec-supply-chain]
related_projects: [32-warpcore, 26-synapse, 28-lockdown, 24-vale, 25-fontface]
relations:
  builds-on: ["[[security-pipeline-baseline]]"]
  exemplifies: ["[[16-security-operating-model]]"]
  relates-to: ["[[safe-anything-vetting]]", "[[threat-model-before-controls]]"]
---

# First cross-repo security audit (SNDS apps, 2026-11)

## For future agent

- **TL;DR:** the first full run of the review harness over all 11 personal repos (2026-11-30). No
  real secret had leaked and no sign-in bypass was found. The lessons below are about running the
  harness itself, and about fixes that look safe but break builds. The report for Sean is the
  Claude Doc "SNDS Apps security audit"; the fixes are one PR per repo on
  `claude/project-thread-ly7s2x`.
- **As of:** 2026-11-30.

Triggers: `security audit`, `review harness`, `wire the harness`, `zizmor fix`, `persist-credentials`,
`osv offline`, `gitleaksignore`, `cargo vet`

## What we learned

1. **The shared check can't serve public repos.** The caller workflow uses
   `snds/workspace/.github/actions/review-harness`, and snds/workspace is private. GitHub lets a
   private repo's action run only in other private repos of the same owner, and only after the owner
   turns on Settings, Actions, General, Access ("Accessible from repositories owned by the user").
   Public repos (Vale, Lockdown, app-updates, dsa, unicron, fontface, releases) can't use it at all.
   `review-harness.py wire` doesn't warn about this. Decision pending with Sean (audit D3).
2. **osv.dev is blocked from cloud containers; the offline database is not.** The `dependencies`
   check fails there with a proxy 403 to `api.osv.dev`. The same scanner works with
   `osv-scanner scan source -r --offline-vulnerabilities --download-offline-databases .`, which
   downloads from storage.googleapis.com. Treat the harness's failure there as "could not run",
   never as a pass.
3. **`zizmor --fix=all` breaks jobs that push or fetch later.** It adds `persist-credentials: false`
   to every checkout. Before accepting it, grep each job for `git push`, `git fetch`,
   `git ls-remote origin` and tools that push with the checkout's token (changesets). In a private
   repo, give the one later fetch its token directly
   (`git -c "http.https://github.com/.extraheader=AUTHORIZATION: basic …" fetch`, with
   `GH_TOKEN: ${{ github.token }}` on that step). `gh` commands use `GH_TOKEN` and are unaffected.
   Simpler where it fits: `fetch-depth: 0` on the checkout, so no later fetch is needed (what
   workspace `main` chose for validator-fixtures).
4. **zizmor flags `setup-node` in release workflows even without `cache:`.** Add
   `package-manager-cache: false` in release jobs; it also documents the intent.
5. **Pinning actions is mechanical.** `git ls-remote https://github.com/<owner>/<repo>` works from
   the container (the REST API does not), so a script can resolve every `uses:` tag to its commit
   and write `@<sha> # vX.Y.Z`. 319 references across 9 repos were pinned this way.
6. **Two library defaults that framework 16 bans.** `jose`'s `jwtVerify` accepts a token with no
   `exp` unless `requiredClaims: ["exp"]` is set, and takes the algorithm from the token unless
   `algorithms` is set. Node's `createDecipheriv("aes-256-gcm", …)` accepts a cut-short tag unless
   `authTagLength` is set; an empty plaintext sealed and cut to IV + 4 tag bytes reproduces it.
   Both are now pinned in Warpcore, with tests that fail before the fix.
7. **Lockdown gates every crate version with `cargo vet`.** A lockfile bump there needs its audit
   or exemption, so routine patch bumps go through that flow, not a drive-by `cargo update`.
8. **Secret-scan hits in these repos are fixtures.** 74 hits across 5 repos, every branch, were all
   test values, demo data or public keys. They are listed by fingerprint in each repo's
   `.gitleaksignore` with the reason, so a new real secret in the same file still fails.
9. **Suppressing a scanner finding is a waiver.** Inline ignores (`# zizmor: ignore[…]`,
   `nosemgrep`) need Sean's OK like any `.security-waivers.json` entry; agents propose them, they
   don't add them.

## Look again

- When Sean decides D1 to D6 in the audit doc.
- Before wiring any new repo: check its visibility first (lesson 1).
