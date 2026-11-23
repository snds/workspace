# SESSION-STATE — Lockdown

_Last updated: 2026-10-29 — flagged decisions reviewed on Sean's say-so (D375–D378); D346 status line building_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Lockdown is Sean's cross-platform password manager, passkey provider and authenticator (`snds/lockdown`). Desktop, CLI, web vault, browser extension and self-host server are built (83 of 122 v1 rows done); native mobile and OS-level integration are deferred (D122). One status page: https://claude.ai/artifact/662Gqj3VZUFpjSnvsfgEqp.
- **Current focus**: Sean ran the real Mac app (2026-10-29) and found it short. **His notes, the brief now:** (1) no icons draw (WebKit; every check so far ran Chromium); (2) Print does nothing; (3) save the recovery kit as a file; (4) first run must not start with a server: a local-only account with a name and master password that unlock the vault, the app acts as its own server out of sight, servers are detected (pick or type to override), self-hosting is the advanced case; users range from 1Password to Vaultwarden; (5) a roomy first run and a comfy default density, compact by setting. Builds: CI ad-hoc seal (D450, PR #29, https://claude.ai/artifact/662Gqj3VZUFpjSnvsfgEqp#next-mac-build); Mac fixes slice 37 (prompt `scratchpad/wave6/mf-prompt.md`, D451–D459, #next-mac-fixes); first run slice 38 (`fr-prompt.md`, D460–D479, checkpoint before building, #next-first-run). The CLI and popup builder (D440–D449) finishes first.
- **Working set**: Repos `~/Projects/lockdown` (`docs/plan/` 00–07, decisions, Rust workspace) and `~/Projects/ecosystem-identity` (the shared crate), `docs/research/2026-10-15/` (brief, matrix, verification, report, seven reports). Readable copy: https://claude.ai/artifact/PT8FzNxTVLzrUr3AdVWHry.
- **Last action**: 2026-11-22 — cleanup on Sean's ask before archiving the coordinator session (Claude Opus / Claude Code web / cloud). lockdown, workspace and ecosystem-identity are clean: no uncommitted work, no open PRs, no worktrees. main-build pre-release is current (0.1.0-main.20261117021118 at lockdown d3d2215, pre-release, not latest). lockdown's 56 merged branches were already pruned elsewhere. Two merged ecosystem-identity branches (fix/macos-socket-handshake = #1 head 00bd4be, hardening/windows-peer-and-locked-keys = #2 head bfc3c9a) are left, because this session's pushes that delete refs keep being disconnected; delete them from GitHub's UI or another session. Session archived after this.
- **Open decisions**: D138 only — whether crown jewels go into locked backups (https://claude.ai/artifact/662Gqj3VZUFpjSnvsfgEqp#ask-crown-jewel-backups; recommendation: include them by default). Everything else is decided or waits for a public release (D377).
- **Blocked on**: nothing. (Sean confirmed via the Mailbird session that Mailbird Phase 37, shared notes, waits for the identity crate: D12 sequencing accepted.)
- **Status page (2026-10-19):** https://claude.ai/artifact/662Gqj3VZUFpjSnvsfgEqp is Lockdown's one status page (asks, next builds, every feature, flagged and audit decisions, slices; 401 linkable items). Source `roadmap.html`, rebuilt by `python3 07-projects/28-lockdown/build-roadmap.py --repo ~/Projects/lockdown` after every fold, then republished to the same URL. Ids: `ask-*`, `next-*`, feature ids as in `feature-status.json`, `d<n>`, `slice-<n>`. Replies link items as `…/662Gqj3VZUFpjSnvsfgEqp#<id>`. The dashboard (https://claude.ai/artifact/9gVWpq3tPqx83JZDjBtk4a) stays for charts.
- **Builder rules (learned 2026-10-18), for the next parallel wave:**
  - **Disk rule (learned 2026-10-18):** parallel builders must all export `CARGO_PROFILE_DEV_DEBUG=line-tables-only` with the shared target and `CARGO_INCREMENTAL=0`. Full debug info made test binaries up to 400 MB, and three builders wrote about 13 GB in ten minutes. To free space, pause every builder, check `pgrep rustc` is empty, then prune or clear `target/debug` and resume. The top-level binaries in `target/debug` are shared, so copy them aside before end-to-end runs.
  - **Shared-target rule (learned 2026-10-18):** cargo hashes workspace path crates by their workspace-relative path, so worktrees sharing one target link each other's `lockdown-*` artifacts when another branch built them more recently. Before every cargo run, touch the worktree's crate roots in the same command (`touch crates/*/src/lib.rs bins/*/src/main.rs apps/desktop/src-tauri/src/{lib,main}.rs`). This explains the earlier unexplained local failures. CI on a clean checkout is the real check.
  - **Desktop-shell builds (learned 2026-10-18):** `cargo test -p lockdown-desktop --features shell` builds the whole Tauri and GTK stack under its own feature hash. Two builders running it at once took the shared target from 8.6 GB to 24 GB in 15 minutes and filled the disk. Run one shell-feature or bundle build at a time, coordinated by the coordinator.
  - **End-to-end runs:** use private binary copies and ports: `LOCKDOWN_SERVER_BIN`, `LOCKDOWN_CLI_BIN`, `LOCKDOWN_E2E_PORT` for the web vault; `LOCKDOWN_TEST_BINS` for the extension. Extension suites run Chromium with `--no-proxy-server`, so pages can't reach the internet.
- **In-flight / do-not-touch**: one builder on `slice/cli-popup` (`/home/user/ld-cp`, D440–D449 reserved): the CLI opens shared vaults like the app (doc 36 §6) and extension popup polish (R16, R17). Shared vaults in step merged (#28, slice 35, D430–D435; main `9ba8edf`).
- **History**: the identity-crate, slice 2a–5 and Unicron-bump fields moved to [history/2026-10.md](history/2026-10.md) on 2026-11-23.
- **Redesign on Unicron 2.0 (2026-11-23, design only, Claude Opus / Claude Code cloud):** review canvas https://claude.ai/artifact/XHHyN91yrivLmPGiraWkQT (14 boards: read-me with guesses G1–G8, theme, unlock, first run, vault, editor, Health, codes, Sharing, Settings, extension, three phone). Answers R8–R13, R15 and shows the flagged words (D563–D566, D572–D577, D633–D635, D680, D688). Lockdown's `lockdown/*` primitives in Figma `nmLJwY8cugquuZqs8xyZr9` (Unicron Theme Studies v0.2) tuned to the 2.0 neutrals plus a quieter green (fill #1D7A45 / #17703C, text #6FD39A / #17703C); unpublished. No code until Sean reviews.
- **Next action**: Sean: run packaging/macos/make-self-signed-identity.sh and add MACOS_SELFSIGNED_CERTIFICATE + _PASSWORD (not confirmed); live-app review of R8–R15 and the words (D563–D566, D572–D577, D633–D635, D680, D688). Open gaps: D689 (CLI `lockdown update`, stable channel, Linux self-update, release notes), D668/D676 identity repo, D617 remainder, D576, D628, `open_or_create_plain`, plain-join symbol check on release.
- **Agent thread**: Claude Fable 5.1/Claude Code cloud (2026-10-15): research and scaffold. Claude Opus/Claude Code cloud (2026-10-17 → 2026-10-29): slices 2–28, waves 1–5, status page, delegated decision review.

### Environment
- **Context profile**: `personal-solo`
- **Machine**: cloud VM (`vm`, unknown host, most restrictive rules). The next session is likely a Mac.
- **Workspace root**: the checkout containing `AGENTS.md`
- **Project root**: `07-projects/28-lockdown/` (vault baton); research in the repo `~/Projects/lockdown`

### VCS state
- **Branch**: workspace `main` (vault docs only)
- **Repos**: `snds/lockdown` main @ `faf2331`+; `snds/ecosystem-identity` main @ `96434d1`; `snds/Mailbird` main @ `480db92` (#47 merged)
- **Uncommitted changes**: no
- **Test state at last check**: lockdown 187/187, clippy and cargo-deny clean, extension CI job green; ecosystem-identity 37 tests green on ubuntu + macos; Mailbird #47 CI green before merge

### Active tooling / MCP bridges
- **Filesystem access**: native (this checkout)
- **Figma MCP**: not connected this session (proxy refused the tunnel)
- **Playwright**: local Chromium used for the report screenshots; not an MCP bridge

### Open work and paused threads
- **Currently in progress**: nothing
- **Pending questions**: team and timeline for a feature-complete v1
- **What's needed to resume**: read `docs/plan/decisions.md` and `00-ecosystem.md`, then start the plan set. The matrix is the feature backlog; under D9 treat every parity row as v1.

---

## Session history (append-only)

_Older entries are in [history/README.md](history/README.md), the long-term tier, by month; the app's Projects timeline joins them with this file._

### 2026-10-15 — checkpoint (seeded)

**Focus this session**: deep competitive research on password managers and the vendor-login idea (Steam QR, Battle.net, Adobe).
**Machine**: cloud VM
**Stopped because**: research complete; decisions need Sean.

**Accomplishments**:
- Seven research reports, 45 fact-checked claims, a 201-feature matrix, an 11,600-word brief, and a published report page.
- Repo `snds/lockdown` initialised with the research as its first commit.
- Project folder seeded and registered in the workspace.

**Decisions made** (later the same day):
- D1–D9 in the repo decision log: all three positioning layers; ecosystem with Mailbird that works alone; vendor bridges parked; feature-complete v1.
- Earlier: none. The brief recommends: lead with breadth, prove with security, keep open source and free export as policy; Steam opt-in in v1.x; decline Battle.net, Adobe, Discord, and all vendor push emulation.

**Next resumption needs**:
- Sean's answers to the three questions. Then the plan set, modelled on Synapse's `docs/plan/`.

_Seeded by Claude Fable 5.1 on 2026-10-15. Initial state reflects the research dossier and the first repo commit._
