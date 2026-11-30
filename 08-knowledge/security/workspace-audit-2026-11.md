---
tags: [security, audit, agents, python-gate, supply-chain, ci]
created: 2026-11-30
updated: 2026-11-30
status: working
confidence: high
sources: [02-shared-references/review-harness.json, 09-tools/python_gate.py, 01-frameworks/16-security-operating-model.md, 02-shared-references/security-harness-guide.md]
related_skills: [sec-agent-code, sec-supply-chain, lead-security-architect]
related_projects: [03-omni]
relations:
  exemplifies: ["[[sec-agent-code]]", "[[16-security-operating-model]]"]
  relates-to: ["[[security-harness-guide]]", "[[decision-security-harness-agent-code]]", "[[security-pipeline-baseline]]", "[[safe-anything-vetting]]"]
---

# Workspace security audit (2026-11-30): what the harness missed, and why

## For future agent
- **TL;DR:** The first full audit of the workspace with the review harness found no leaked secrets
  (1,401 commits). It found 12 issues. The worst one no scanner could see: an agent could write,
  commit and run a Python script with no prompt, because the Python gate trusted "committed" and
  committing is pre-approved. A script now counts as reviewed only when it matches `origin/main`.
- **As of:** 2026-11-30 · **Status:** working (decisions D1 to D4 open with Sean)

## Lessons that transfer

1. **Check what an approval *chains* into, not each approval alone.** `git add`, `git commit` and
   `python3 <committed script>` were each reasonable. Together they made "write and run anything".
   When a gate trusts some state (committed, signed, in a folder), ask who can create that state
   without a prompt. Test: write a planted case that reaches the state only through pre-approved
   steps (`python_gate.py --self-test`, "a script an agent committed itself asks").
2. **A reviewed script that runs its arguments is a trampoline.** `externals.py exec <id> -- …`
   passes anything to third-party code. Launcher subcommands are listed in `LAUNCHERS` and ask.
3. **An allow-list `.gitignore` needs a deny list last.** `!dir/**` tracks whatever lands in a
   folder, `.env` and `id_rsa` included. Later rules win, so the secret patterns go at the end
   (test `TestGitignoreSecretFiles`).
4. **A stale code copy carries live risk into every scan.** Omni's code was moved to its own repo in
   2026-09, then re-committed into the vault by an auto-commit. Its lockfile made the whole-repo
   dependency check red. Pointer stubs must be enforced by `.gitignore`, not by a comment there.
5. **`VITE_*` variables are public.** Vite copies them into the shipped JavaScript. An API key read
   that way is published with the app.
6. **The cloud container cannot reach `api.osv.dev` or `api.deps.dev`.** Use osv-scanner's offline
   database (`--offline-vulnerabilities --download-offline-databases`, which downloads from
   `osv-vulnerabilities.storage.googleapis.com`) and `--no-resolve`. This sees direct requirement
   floors only, not Python transitive packages.
7. **The "3 baseline failures" are environmental.** `test-validators` fails in the container
   because `ssh-keygen` is missing and git is 2.43 (the floor fixtures need 2.54; under `CI=true` a
   skip is a failure). `git_lanes` and `profile_resolve` skip for the same git reason.

## Where the detail lives
- Report (findings table, decisions): the Claude Doc "Workspace security audit, 2026-11-29".
- Fixes: the PR from branch `claude/project-thread-2cg5p6`.
