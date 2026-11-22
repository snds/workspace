---
title: Doc pack gap audit
type: report
status: current
created: 2026-11-21
author: Claude Opus 5.5 / Claude Code (web) / cloud session
relations:
  builds-on: [doc-pack-standard]
---

# Doc pack gap audit — 2026-11-21

**Bottom line.** No project passes G0. The workspace's own intent rule (`PROJECT.md` in the repo)
is missing from all six code repos I could read. Below that, the pattern is consistent: the
architecture docs are strong, the build plans exist but their exit tests are prose, and nothing ties
the large test suites to a critical journey or a ship list. Lockdown is the one to fix first: it
already ships signed releases and has 12 release-blocking readiness items with no tracking.

**How this was made.** `09-tools/project-docs-check.py audit --map doc-pack-audit-map.json` over the
vault's `07-projects/` (workspace `c833cfc`) and shallow clones of six repos: fontface `63ea6f6`,
lockdown `d3d2215`, synapse `2c7dec4`, unicron `204eaa3`, vale `cd5fda9`, warpcore `757bd8a`. No
project has a `DOC-PACK.md` yet, so kind, flags and which existing file fills each role come from
[doc-pack-audit-map.json](doc-pack-audit-map.json). Those are my judgments from each README and docs
tree. Correct the map and re-run; a project's own `DOC-PACK.md` always wins.

**Caveats first.**
- The checker reads structure, not truth. A ✓ means a file fills the role, not that it is right.
- Mapped docs were not written to the template, so missing *sections* are WARN, not FAIL.
- Not read: `12-MCS` (employer; its pack lands in the employer repo by PR), and the repos for
  legion, LCARS, omni, picard, app-updates and dsa (not cloned this session).

## Cross-project gaps

<a name="gap-01"></a>**GAP-01 — No repo has `PROJECT.md`.** All six code repos fail G0. Fontface's
intent lives in the vault README, which the routing map says should move to the repo with a pointer
left behind. Fix: `python3 09-tools/intent-run.py init --frame --repo <path>` per repo. It is the
cheapest fix here and it unblocks every later gate.

<a name="gap-02"></a>**GAP-02 — Exit tests are prose, so no one can tick them.** Synapse's roadmap has
eight stages with Deliverables and Exit lists, but the exits are bullets, not
`- [ ] … -- measure:` lines. Stages 4 and 6 give their exit only by reference ("as in the access
phases"). Stage 7 has none yet (it waits on the go decision). Lockdown keeps exit criteria in a
milestone table. Both are good content in a shape the gates cannot read. Fix: keep the docs, convert
each stage's exit bullets to checkboxes with a measure, and add a `Status:` line per stage.

<a name="gap-03"></a>**GAP-03 — Many tests, no "what proves it" doc.** The repos hold real suites
(by a rough count of test files and folders: about 130 in lockdown, 120 in synapse, 111 in unicron, 90 in warpcore, 42 in fontface).
None has a `TESTING` role that names the critical journey, the release blockers, and which suite
covers permissions, failure states and accessibility. Synapse's `05-measurement.md` is closest; it
lacks a critical journey, release blockers, and permission and a11y checks.

<a name="gap-04"></a>**GAP-04 — Shipping without a ship list.** Lockdown (signed, attested,
reproducible releases) has 36 applicable readiness items, 12 of them blockers: auth on every
endpoint, server-side validation, user isolation, backups and a tested restore, rollback, signing,
signed updates, password reset, account deletion, and secrets. Some will close as `n/a` by design (a zero-knowledge vault cannot reset a master password). `24-release.md` covers the signing and
supply-chain half well. Unicron publishes packages and has 9 applicable items (3 blockers). Fix:
`init <repo> --kind … --flags … --readiness-only`, then mark what `24-release.md` already proves
with evidence links.

<a name="gap-05"></a>**GAP-05 — UI apps without a flow doc.** Vale, Warpcore and Fontface have
screens but no journey, state list or recovery paths written down. Synapse (`03-app-experience`,
`18b-journeys`) and Lockdown (`39-first-run`) are the models; both still lack an entry-point list and
a full state list (loading, empty, error).

<a name="gap-06"></a>**GAP-06 — Plans live outside the repo.** Warpcore's README says its plans are in
the vault and Linear. Vale, Fontface and Unicron have no build plan in the repo; their phases sit in
vault batons, `checklist.md` and `roadmap.html`. That splits the source of truth. The standard now
says the repo plan is the source and the status page is a rendering of it.

<a name="gap-07"></a>**GAP-07 — Open questions have no dates.** Synapse (`14-open-decisions.md`) and
Lockdown (roadmap §7) both keep open questions, which is the right habit. None carries `decide by:`,
so nothing stops an agent from quietly answering one.

<a name="gap-08"></a>**GAP-08 — Vault-only projects.** The research and planning projects (media
player, browser, session monitor, mediaservices) need only a plan under the standard, and none has
one. `01-mediaservices` has no README at all. The two courses pass G0 and G1; their curricula need
phase headings to count as plans.

## Per-project table

| Project | Kind (flags) | Gate | trd | app_flow | plan | testing | readiness | Fails | First blocker |
|---|---|---|---|---|---|---|---|---|---|
| fontface | app (desktop,ui) | none | ✓ docs/ARCHITECTURE.md | ✗ | ✗ | ✓ docs/AUTO-ACTIVATION-TEST.md | — | 3 | G0 no project intent (PROJECT.md or README '## Project intent') |
| lockdown | app (accounts,data-store,deployed,desktop,ui) | none | ✓ docs/plan/03-architecture.md, docs/pl… | ✓ docs/plan/39-first-run.md | ✓ docs/plan/06-roadmap.md | ✗ | ✓ docs/plan/24-release.md | 6 | G0 no project intent (PROJECT.md or README '## Project intent') |
| synapse | app (ai,desktop,ui) | none | ✓ docs/plan/02-architecture.md, docs/pl… | ✓ docs/plan/03-app-experience.md, docs/… | ✓ docs/plan/07-roadmap.md | ✓ docs/plan/05-measurement.md | — | 4 | G0 no project intent (PROJECT.md or README '## Project intent') |
| unicron | library (deployed) | none | ✓ DESIGN.md, docs/01-principles.md, doc… | — | ✗ | ✗ | ✗ | 5 | G0 no project intent (PROJECT.md or README '## Project intent') |
| vale | app (accounts,data-store,desktop,email,mobile,ui) | none | ✓ docs/architecture.md | ✗ | ✗ | ✗ | — | 4 | G0 no project intent (PROJECT.md or README '## Project intent') |
| warpcore | app (accounts,ai,mobile,ui) | none | ✓ README.md | ✗ | ✗ | ✗ | — | 4 | G0 no project intent (PROJECT.md or README '## Project intent') |
| 00-obsidian | tool (-) | G0 | ✗ | — | ✗ | ✗ | — | 3 | G1 trd: missing (TRD.md) |
| 01-mediaservices | research (-) | none | — | — | ✗ | — | — | 2 | G0 no project intent (PROJECT.md or README '## Project intent') |
| 03-omni | app (ai,desktop,ui) | none | ✗ | ✗ | ✗ | ✗ | — | 5 | G0 no project intent (PROJECT.md or README '## Project intent') |
| 04-claude-figma-plugin | plugin (ai,ui) | none | ✗ | ✗ | ✓ README.md | ✗ | ✗ | 9 | G0 no project intent (PROJECT.md or README '## Project intent') |
| 13-legion | game (ui) | none | ✗ | ✗ | ✗ | ✗ | — | 5 | G0 no project intent (PROJECT.md or README '## Project intent') |
| 18-bootstrap-generator | tool (ai) | G1 | ✓ SPEC.md | — | ✗ | ✓ VALIDATION.md | — | 1 | G2 plan: missing (IMPLEMENTATION_PLAN.md) |
| 19-workspace-brain | tool (-) | G0 | ✗ | — | ✓ docs/INTENT.md | ✗ | — | 3 | G1 trd: missing (TRD.md) |
| 20-lcars-generative-interface | app (ai,ui) | none | ✓ SPEC.md | ✗ | ✗ | ✗ | — | 4 | G0 no project intent (PROJECT.md or README '## Project intent') |
| 21-shadegraph | tool (ui) | none | ✓ docs/DESIGN-PLAN.md | ✗ | ✗ | ✗ | — | 4 | G0 no project intent (PROJECT.md or README '## Project intent') |
| 22-ai-design-systems-course | content (-) | G1 | — | — | ✓ CURRICULUM.md | — | — | 1 | G2 plan: no phases (## Phase N — Name) |
| 23-subatomic-design-tokens-course | content (-) | G1 | — | — | ✓ CURRICULUM.md | — | — | 1 | G2 plan: no phases (## Phase N — Name) |
| 30-media-player | research (-) | none | — | — | ✗ | — | — | 2 | G0 no project intent (PROJECT.md or README '## Project intent') |
| 31-browser | research (-) | none | — | — | ✗ | — | — | 2 | G0 no project intent (PROJECT.md or README '## Project intent') |
| 33-session-monitor | research (-) | none | — | — | ✗ | — | — | 2 | G0 no project intent (PROJECT.md or README '## Project intent') |

Re-run: `python3 09-tools/project-docs-check.py audit --map 07-projects/19-workspace-brain/reports/doc-pack-audit-map.json <repos…> 07-projects/*`

## Recommended order

1. **Lockdown readiness (GAP-04).** It ships today. Generate the list, mark what `24-release.md`
   already proves, and schedule the rest. Blockers cannot be deferred.
2. **`PROJECT.md` in every repo (GAP-01).** Use `intent-run.py init --frame`. Under an hour each.
3. **`DOC-PACK.md` for Synapse and Lockdown.** Map the roles onto the existing `docs/plan/` files
   (as the audit map does). Do not copy anything. Then convert exit bullets to checkboxes (GAP-02).
4. **Vale, Warpcore, Fontface.** `init` the pack in each repo, then write `APP_FLOW` and the plan
   first (GAP-05, GAP-06). Bring phases in from the vault batons.
5. **Unicron.** A library pack: plan, testing and readiness (the release path).
6. **Vault-only projects.** A plan each (GAP-08). Nothing else is required.

## Limits of the harness found while auditing

- A role cannot point into another repo, so Warpcore's vault-held plan cannot be mapped. Moving the
  plan into the repo is the better fix (GAP-06).
- Flag hints are keyword matches. They are WARN only, and they produce false alarms on large doc
  sets (for example "payment" in Lockdown's research notes).
- The audit map is a stand-in. Each project should own its `DOC-PACK.md`, after which the map entry
  can go.

## Related

- Standard: [[doc-pack-standard]] · Skill: [[project-doc-pack]]
