---
type: decision
description: Claude is an employer-approved surface (2026-10-06) — identity and conduct follow the repo remote and the device like Cursor and Codex; the personal-content, conduct and credential walls stay.
created: 2026-10-06
confidence: high
relations:
  refutes: ["[[feedback-credential-scoping]]"]
  builds-on: ["[[decision-llm-inclusive-harness]]", "[[decision-plain-language-is-standing]]"]
  relates-to: ["[[fact-workspace-repos]]", "[[decision-vendor-surface-artifacts]]"]
---

## For future agent
- **TL;DR:** Claude may do Centric work. A Claude session in a Centric repo runs under
  `centric-engineering` (branch → PR → human review), on the Work MBP, with the repo's Centric
  identity. Claude follows the same device and identity rules as Cursor and Codex. The walls that
  keep personal content, credentials and conduct apart did not move.
- **As of:** 2026-10-06 · **Status:** current

## Context — what forced a choice

Centric moved its agent tooling from ChatGPT to Claude in the week of 2026-10-06. The workspace
still said every Claude surface was personal-only and that Cursor and Codex were the only
employer-approved surfaces ([[feedback-credential-scoping]], 2026-09-22). That rule was enforced
mechanically, not just written down:

- The Claude env overlay rewrote every Centric remote to an unresolvable scheme, so fetch and push failed.
- The Claude git floor blocked every commit in an employer repo (invariant I2).
- Identity rule IR1 pinned every Claude family to `snds` on every device.
- The action policy routed Claude's employer reads and writes to Cursor or Codex (P10–P14).
- The wall guard routed employer vault folders, employer connectors and employer browser hosts away from Claude (R1).

So the rule blocked real work in the tool the employer now provides.

## Decision — what we chose

1. **Claude is an employer-approved surface.** It joins Cursor and Codex in the employer rules
   (P30–P32). It works in employer repos on the Work MBP only (P40 still denies employer authoring
   on the Personal MBP; an unknown or cloud device falls to the default deny). _(2026-10-24: P40 is
   retired by [[decision-employer-work-any-device]]; employer work runs on every declared device.)_
2. **Conduct follows the repo remote, for every surface.** `snds/*` is `personal-solo`. Centric
   owners, and any owner that is not declared, are `centric-engineering`: no auto-commit, no
   self-merge, no push to the default branch. Work goes branch → PR → human engineer review. The
   Claude git floor enforces the default-branch rule for Claude at `pre-push`, beside the policy rules.
3. **Identity follows the device, like every other family, with one belt.** IR1 now applies only
   to personal repos: Claude in an `snds/*` repo commits as `snds` on every device (the "personal key
   for snds work" wall). Everywhere else Claude falls under IR2 (Work MBP → Centric; a mismatch is a
   flag; an express override suppresses it on non-employer repos) and IR3 (Personal MBP → `snds`).
   Claude overrides are no longer refused. The overlay applies this with two includes:
   - an `snds/*` remote gets `claude-identity.inc` (the personal identity);
   - every employer remote form gets `claude-employer-identity.inc` (the Centric identity, with
     `useConfigOnly`), included after the personal one. A fork that carries both remotes therefore
     commits as Centric, never as `snds`. This replaced the blank-identity include that kept Claude
     from committing in employer repos at all.
4. **The walls that stay:**
   - **Personal content never lands in an employer repo, and employer content never lands in a
     personal surface.** _(2026-10-24: amended by [[decision-memory-helpers-mirrored]]. Employer
     project memories and context may live in the private workspace; employer code, files and paths
     still stay in their repo; customer or critical data never enter the workspace.)_ This covers personal claude.ai memory, Projects, artifacts and this
     public vault. I1 still blocks a personal identity on any employer commit or push. The overlay
     still withholds the `snds` identity from any repo with an employer remote, and the
     employer-substance check (H25) still guards this vault.
   - **`centric-engineering` binds Claude exactly as it binds Cursor and Codex** (P30, P31, and the floor).
   - **Credentials stay scoped by repo:**
     - `snds/*` goes over HTTPS with Claude's own gh config, which names only `snds`.
     - Centric remotes go over the `github-work` SSH alias.
     - `gh` calls on a Centric repo use the device-default gh account (`lift_env(needs_employer_gh=True)`; by hand, `env -u GH_CONFIG_DIR gh …`).
     - One session never pushes one repo's work with the other identity's credential.
5. **The Claude login account is not an identity key** (Sean, 2026-10-06). Centric issues a
   separate Claude account. Sean may still use his personal Claude account for Centric work when
   the work is clearly marked as Centric and its information stays in Centric repos and Centric
   project directories. The git and GitHub credentials decide who authors; the content wall decides
   where things are written.

## Rationale — why, and what we rejected

The old exception existed because Sean could not use Claude for employer work. That reason ended
on 2026-10-06. The walls Sean named as still mattering are about content, conduct and credentials.
None of them depends on which vendor's model is typing.

- **Rejected: keep the Claude family as a stricter belt.** It would keep blocking the work Centric now expects to happen in Claude.
- **Rejected: key Claude's identity by the logged-in Claude account.** Sean said the account does not decide this. Keying on it would also put a vendor login into the git identity model, and the harness keeps that model tool-neutral.
- **Rejected: drop the overlay's employer handling entirely.** The no-identity include for repos with employer remotes is what keeps `snds` off a mixed repo. It stays.

## Consequences — what this commits us to

- **Machines must reinstall the overlay.** `render_shims.py` no longer emits the employer
  transport block. Each machine needs `workspace-doctor.sh --install-claude-overlay` run by a human, plus a
  fresh Claude session. Until then the installed v5 overlay keeps blocking employer remotes.
  `context-remotes.json` keeps `blocked_scheme` only as the legacy marker, so tools can recognise
  and strip blocks from overlays installed before this change.
- **What changed in the harness** (so the next agent does not re-derive it):
  - `action-policy.json`: P11–P14 retired; P30–P33 cover `claude`; P21 is scoped to third-party
    and unknown owners, so an employer checkout off the Work MBP stays denied.
  - `devices.json`: IR1 gains `repo_class: personal`; I2 is now the all-agent feature-branch rule.
  - `profile_resolve.py`: `identity()` and the floor follow the rules above. The floor's employer
    branch checks I1 and refuses default-branch, unreadable-default and non-branch pushes. The
    Claude-chain read rule now also reads checkouts a human scan cached, so a feature branch can
    be seen.
  - `wall_guard.py`: R3 (I1) runs for Claude too. Employer vault folders, employer MCP channels
    and employer browser hosts are refused for Claude only off the work device. R7 is a notice.
  - `render_shims.py`: Claude's per-device permission denies for employer checkouts and folders
    are not expanded on the work device.
  - `session-status.py`, `closure.py` and `intent-run.py`: the restricted family is now
    `unknown-agent` only, so Claude gets the full card, closes employer work by branch and PR,
    and gets the neutral render path like Cursor.
- **Declared gap:** the surface-trajectory harness does not yet prove that Claude Code's prompt
  routes reach it in an employer-shaped working folder. Its sandbox has no brain pointer for the
  dispatcher. Cursor, Codex and the Cursor hook are proven there. Claude Code is proven in the
  workspace only.
- **Transport caveat:** Claude's Centric pushes go over the `github-work` SSH alias. ^pc-09 records
  that SSH to github.com can time out on the Work MBP. The overlay's HTTPS credential helper names
  only `snds`, so Claude has no HTTPS fallback for Centric yet. Tracked as ^pc-50.
- **Every beacon changes.** `beacons.json` replaces the Claude line. The claude.ai profile copy of
  `BEACON.md` lives outside the repo, so it must be re-pasted by hand.
- **Open risk, Sean's call, recorded rather than decided:** Centric's agreement with Anthropic
  probably covers the Centric account only. Centric work done under the personal account falls
  under consumer terms. The claude.ai memory pass can file Centric facts into personal memory
  unless memory is off for those chats. The content wall above is the rule. Whether that is enough
  is open.
- **Amendment 2026-10-12 (Sean: "fix the workspace rules and guards so that you can work in
  employer repos").** P20 still denied Claude in any repo under `projects_root` whose owner was
  not declared, including local folders with no remote. That contradicted point 2 above
  ("any owner that is not declared is `centric-engineering`"). New rules P34–P36 give Claude,
  Cursor and Codex the P30–P32 conduct there, on the Work MBP only: merge denied; writes and
  pushes denied on the default branch or with no branch (a folder without git); everything else
  allowed. Declared third-party owners under the root, and every undeclared owner off the Work
  MBP, still fall to P20. Takes effect only after a human `--install-pin`.
- **Amendment 2026-10-12 (Sean: "update the workspace rules so you can merge after my review as well
  as access the repo PRs, their status, and inquire about any fixes"; "I would be the engineer that
  would be reviewing this").** Claude reads employer PRs and merges them after Sean's review, only
  through the vetted script `09-tools/pr-desk.py` (status, checks, failed-run logs, comments, merge).
  - **Why a script:** `gh` on an employer repo needs the device's default account, and the walls never
    let an agent unset GH_CONFIG_DIR by hand (R6). The vetted runner lifts it per registered action,
    with an intent line and a receipt, so the wall stays.
  - **Merge gate (in the script):** Sean's approval in his words (`--approved`, kept in the receipt);
    the PR open, not a draft, mergeable, not blocked; every check passed or skipped; base is the
    default branch and head is not. Squash, merge, or rebase only (no `--admin`).
  - **Policy:** P29 allows the merge class for Claude on the Work MBP, employer owner, via vetted
    only, with a receipt. Every other merge stays human-only (P30). The beacon line now reads "merge
    only on Sean's OK; never push to the default branch".
  - Takes effect after a human `--install-pin` (the guard and the script check the pinned bytes).
- **Amendment 2026-10-13 (Sean: "build 1 and 2 but for CDS and the prototype repos, in specific, allow
  the ability to pin and merge as I am the only engineer reviewing this code directly").**
  - **Push and open PRs:** `pr-desk push` (the checked-out feature branch only; never the default
    branch, `main`, `master` or `develop`; never `--force`; no refspecs) and `pr-desk create` (into the
    default branch, title + body file). Credential: `gh auth git-credential` under the device's default
    gh account, set per call; publish class, so P31/P32 judge it by the checked-out branch (policy()
    now computes target_ref for publish as it does for author and merge).
  - **Scope:** push, create and merge act only in the two repos prune-our-branches already names
    (read from that file, so no new repo name lands in this public vault). Reads stay open to any
    employer checkout.
  - **Agent pin:** `pin_lib.py agent-pin --approved "<Sean's words>"`, run from the pinned lib. Refused
    unless the checkout is on main, the pinned paths are committed, HEAD descends from the current pin
    (forward only), and every self-test in AGENT_PIN_CHECKS passes at HEAD. Each pin is logged with
    its approval in control/pin-log.jsonl. The pin is the guard's trust anchor; these checks, the
    forward-only rule and Sean's per-pin OK are what keep an agent from pinning a weaker guard.
- **Amendment 2026-10-13 (Sean: "yes let you run it yourself", on registering new worktrees).**
  `profile_resolve.py scan-worktrees` is agent-allowed: it adds only linked worktrees of checkouts a
  human scan already cached (their remotes and owner class copied), and drops cached worktrees that
  are gone. The full `scan` stays human-only, so the set of repos an agent may read never grows
  without Sean.
- **Amendment 2026-11-24 (Sean: "Let's fix this", on letting Claude commit on `claude/*` branches
  itself).** A new worktree did not need a scan to be safe, but it was not read until one ran, so its
  branch came out "unknown" and P31 denied every commit on it. The branch-rule read
  (`_may_read_repo_files`) now also accepts a linked worktree of a cached checkout, using the same
  proof as `scan-worktrees` (its `.git` names `<common>/worktrees/<name>`, that entry points back,
  and `<common>` is cached). Commits on a feature branch there now pass. P30 (merge is human-only) and
  P31 (no commit or push on the default branch, or on a branch the guard cannot read) did not change.
- **WALL-C1 narrows.** The employer connector is no longer limited to movement-only use for Claude,
  so H15's "deny the employer connector to Claude" is retired as a goal.
- **Amendment 2026-10-13 (Sean: "I need to be able to push both Centric and Personal work from my work
  laptop ... regardless of agentic surface"; "I am constantly fighting with ... the workspace gating";
  he chose "Build all four" and "merge after a GitHub rule change", no admin override).**
  - **One GitHub route for every surface.** `09-tools/gh_route.py` (pinned) picks the gh account from
    the repo's owner: `snds/*` gets `snds`, `cpes-software/*` gets the employer account, any other owner
    gets nothing. Git reaches it as the credential helper `bin/git-credential-ws` (the lanes include for
    Terminal, Cursor and Codex; overlay v6 for Claude). `gh` reaches it through `bin/gh`, linked first on
    PATH as `~/.local/bin/gh`. SSH forms of both owners fetch over HTTPS, which retires the
    `github-work` timeout (^pc-09) and the missing HTTPS fallback (^pc-50) once installed. No surface
    switches accounts by hand. The credential wall holds by construction: a repo can only receive its
    own owner's token, and a gh call that names two owners is refused.
  - **File edits are their own class (`edit`).** Writing a file is never branch-checked, so Claude,
    Cursor and Codex can edit an employer checkout on its default branch. Committing and pushing there
    stay denied (P31), and P40 keeps `edit` off the Personal MBP. `gh` comments, reviews and issues were
    already allowed by P32 from a checkout; they failed only because Claude's gh knew one account.
  - **Merge list unchanged in code.** Claude merges only in the two repos pr-desk names, only after
    Sean's OK, only through pr-desk. Every other employer repo stays human-merge. Sean changes those two
    repos' GitHub rules so his own PRs can merge without a second approver (GitHub never lets an author
    approve their own PR, and Claude opens PRs as him).
  - **Still blocked:** pushing or committing on an employer default branch, force pushes, hook skips,
    a personal identity on employer commits, `gh api` writes and `gh repo` admin verbs on employer repos.
  - Takes effect after a human `--install-pin`, `--install-git-hooks` and `--install-claude-overlay`.

- **Amendment 2026-10-23 (Sean: "allow for remote sessions to allow for both kinds of work").** Cloud
  sessions are no longer an unknown device for employer work. Each attached repo's owner decides its
  rules there (P37–P39, IR5–IR6), a mixed session is allowed, and employer work may read the workspace
  but never writes employer content into it. Remote Control follows the machine it drives, as before.
  Full record: [[decision-remote-sessions-both-contexts]].

- **Amendment 2026-11-24 (Sean: "I'd like you to merge going forward with my ok").** Claude may merge a
  PR in any employer repo, not only the two repos pr-desk names, once Sean gives an explicit OK for
  that PR in chat. It never merges on its own initiative.
  - **Route unchanged:** only `pr-desk merge --approved "<Sean's words>"` (P29). The merge gate still
    needs Sean's words in the receipt, an open non-draft PR GitHub calls mergeable, every check passed
    or skipped, base on the default branch, and no `--admin`. Every other merge stays denied (P30).
  - **Scope:** merge now acts in any checkout whose owner resolves to employer. Push and create keep
    the two-repo scope. No new repo name is written into the workspace.
  - **Walls unchanged:** no commit or push on the default branch (P31), the cloud still never merges
    employer PRs (P37), and the personal-content, identity and credential walls stand.
  - Takes effect after a human or agent pin of the new sha.
