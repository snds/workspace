---
tags: [security, vetting, agents, supply-chain, why-check]
created: 2026-11-30
updated: 2026-11-30
status: working
confidence: medium
sources: [https://github.com/erkamyaman/safe-anything, 02-shared-references/review-harness.json, 01-frameworks/16-security-operating-model.md, 03-skills/why-check/SKILL.md]
related_skills: [sec-agent-code, sec-supply-chain, lead-security-architect, why-check]
related_projects: []
relations:
  exemplifies: ["[[sec-agent-code]]", "[[why-check]]"]
  relates-to: ["[[security-harness-guide]]", "[[decision-security-harness-agent-code]]", "[[security-pipeline-baseline]]"]
---

# safe-anything vetting (2026-11-30): take the agent rules, not the tool (yet)

## For future agent
- **TL;DR:** [safe-anything](https://github.com/erkamyaman/safe-anything) (MIT, Rust) is a fast
  pattern scanner for code, secrets, config, dependencies and **AI agent setups**. Only the agent
  rules are new to us: the review harness already covers secrets (gitleaks), code (opengrep),
  dependencies (osv-scanner, same OSV data) and workflows (zizmor). We rewrote its ten agent-rule
  classes as the workspace's own `agent-setup` check, and left the tool itself on probation because
  the project was **8 days old** when vetted. Look again on or after **2026-12-30**.
- **As of:** 2026-11-30 (tag v1.1.0, main at 16418ff) · **Status:** probation

## What was checked

| Question | Finding |
|---|---|
| Age, people, pace | First commit 2026-11-22. 152 commits, 32 authors, 4 releases (v1.0.0 to v1.1.0) in 8 days. One maintainer reviews; CodeRabbit sponsors the project and reviews its PRs |
| Code that runs on install | No `build.rs`. `Cargo.lock` committed; releases build with `--locked`. The npm wrapper only runs a bundled binary |
| What it reaches | Reads files; runs no programs it scans. One network call: package names and versions to `api.osv.dev` (turned off by `--offline`) |
| Release chain | Built in GitHub Actions; `SHA256SUMS` published beside the archives; npm and crates.io use trusted publishing (OIDC). Actions are pinned by tag, not SHA. No signed build provenance |
| Its own GitHub Action | Defaults to `version: latest` and does not check `SHA256SUMS` before running the download |
| Its plugin | `.mcp.json` runs `safe-anything mcp` from `PATH`: whatever binary is installed there |
| Digests (v1.1.0, matched `SHA256SUMS`) | linux-x64 `8364f838b09ee48df93744ca46008c6c0e50ba869828a00b8af14526de1000be` · darwin-arm64 `3a882fbd340c5f413fad1e6a8bb5ed600b6dee4b95f4bc4041a97bee235a993f` |
| Run here | Not run. An unvetted binary is not executed to see what it does; the agent's own sandbox refused it too, correctly |

## Why check

**User job.** Sean wants every piece of agent-written code, and the agent setup that writes it,
checked by gates he can trust without being a security specialist, using free tools, with one
place to change policy.

| Choice in the source | Why it likely exists | Whose reason | Holds for us? | Verdict |
|---|---|---|---|---|
| One binary that does code, secrets, config, deps and agent setups | One command is easy to adopt and demo | Their adoption | Partly: we already run four pinned specialist tools for four of those | change → take only the missing part (agent setups) |
| Ten agent-setup rule classes (bypass, auto-approve, blanket shell, unpinned MCP, plaintext MCP secret, http MCP, piped download, injection text, key reads, hidden Unicode) | These are the real ways agent configs go wrong | Universal need | Yes: no tool in our harness reads these files | keep → rewritten as `agent-setup-scan.py`, plus an interpreter rule they lack |
| Quoted text is not a finding | Docs that warn about a phrase must not fail | Universal need | Yes: our skills discuss these phrases | keep |
| Regex patterns, no data flow | Speed (0.03 s on 1,000 files) | Their design goal | Partly: fine for config files; opengrep already does code better | keep for agent files only |
| Action defaults to `latest`, no checksum check | Easiest upgrade path for users | Their convenience | No: framework 16 bans unpinned gates; our harness pins by digest | drop → if adopted, pin v-tag + digest in `review-harness.json` |
| Exit 1 on high or critical | Works as a gate out of the box | Universal need | Yes | keep (our checks use the same bar) |
| Dependency check sends names to OSV.dev | Free, public advisory data | Universal need | Yes, but osv-scanner already does it | drop (duplicate) |
| Baseline file of hashed lines | Adopting on a repo that already has findings | Universal need | Partly: our waivers carry a reason, an owner and an expiry, which a baseline lacks | change → dated waivers in `.security-waivers.json` |

## Verdict and the next look

- **Adopted now:** the agent-rule ideas, as the workspace's own `agent-setup` check (blocking at
  commit and in CI). No outside code was copied.
- **On probation:** the tool. On or after 2026-12-30, if the project is still active and has
  started pinning its own actions by SHA, it can enter `review-harness.json` as an **advisory**
  (non-blocking) check in `full` mode only, using the digests above or newer ones from
  `review-harness.py pin`. Its mobile rules (Android and iOS settings) are the main reason to add it.
- **Not adopted:** its plugin and MCP server (they run an unpinned binary from `PATH`), and its
  GitHub Action (unpinned download).
- **Change ledger row:** `sec-safe-anything-probation` (Sean closes it).

## The general lesson

A brand-new tool that overlaps four tools you already trust is a source of rules, not a gate. Take
the idea that fills a real gap, rewrite it under your own review, and put the tool itself on a
dated probation.
