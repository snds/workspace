---
name: self-improve
description: >
  Leave the workspace better than this session found it. Use when the user says
  "self-improve", "self-healing", "self-correcting", "connective tissue",
  "transferable process", or "corollary" access, and after close-out or
  session-end when the session hit a vault gap (missed route, broken edge,
  transferable process, missing spoke, research-worthy skillset). Correct with
  independent detectors; heal broken connective tissue; improve by minting the
  smallest layer and pushing here. Not /optimize (periodic full audit). Not a
  parallel brain. Do not mint to launder over-grading.
aliases:
  - self-improve
metadata:
  synapse.triggers: "self-improve, self-improving, self-heal, self-healing, self-correcting, connective tissue, transferable process, corollary access"
  synapse.tier: "cross-cutting"
  synapse.rigor_role: "command-hub"
  synapse.domain: "workspace"
  synapse.related: "close-out, plan-ahead, mission-fit, harness-map, failure-mode-premortem"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# Self-improve — correct, heal, then leave the vault better

One home for vault evolution through **normal use** across surfaces, agents, and
devices. Command hubs and session-end **invoke** this; they do not copy it.

Doctrine homes: [[agentic-error-correction-foundations]] (independent refuse) ·
[[08-workspace-contribution-framework]] (where a write belongs) · [[close-out]]
(QA detector mint) · [[11-anticipatory-failure-analysis]] (ledger from real
misses) · [[experiment-validity-baseline]] (decision rule before minting).

Git is the sync. A mint that is not committed here does not exist on the other
machine. Never employer repos. Never a parallel brain.

## Three modes (run only the ones this session evidenced)

1. **Correct** — an independent detector already exists. Run it. Refuse false
   `done`. Same-model critique is polish. Home: [[close-out]] steps 1–3, #06,
   validators, `vqa calibrate`.
2. **Heal** — connective tissue is broken: dangling wikilink, empty hub
   triggers, registry drift, reciprocity hole, Layer-0 under-fire on a real
   utterance, silent skip. Fix the **smallest edge**. Rebuild
   (`build-related.py` → `build-registry.py` → `build-trigger-routes.py` →
   validators). Push. Do not wait for Sean on mechanical P0.
3. **Improve** — the next cold agent would miss what this session learned.
   Mint the smallest layer, wire corollary access, push.

`/optimize` remains the periodic seven-surface audit. `/health` remains
epistemic hygiene. Nightly remains opt-in fold/rebuild. This skill is the
**per-session** path so those jobs are not the only time the vault moves.

## Name the cause first

One owner per gap, before picking a class. The owner decides the fix:

| Cause | Fix |
|---|---|
| **Knowledge missing** — nothing in the vault says it | Mint (classes below) |
| **Route did not fire** — it exists, the sentence didn't reach it | A trigger, hint or `related` edge. Never a new skill |
| **Check missing** — it was loaded, nothing refused the miss | Detector ([[close-out]]) |
| **Baton wrong** — the handoff said something stale | Fix the baton. No mint |
| **Model or surface fault** — a skipped read, a dead tool, a harness limit | No mint. Report it; don't compensate with skills |

Then `python3 09-tools/change-ledger.py find <words>`. A regressed or dead row for the same fix
means it was tried: don't repeat it. A rename or a narrower scope is not a new fix.

## Improve classes (smallest first)

Write the decision rule before minting: *If I add X, the next cold agent on
another device will load / find / prove Y.* If adding vs not-adding does not
change that, do not mint ([[experiment-validity-baseline]]).

| Class | Mint | Do not |
|---|---|---|
| **Corollary access** | `related`, knowledge-hint, one Layer-0 key, routing fixture | A new file whose only job is a link |
| **Transfer** | Adapt the *process* (order, done-gate, interrupt) from hub A to cluster B | Clone the toolkit / GPU / scripts (photoreal/#12 is the attach template) |
| **Detector** | [[close-out]] capability mint + planted fixture | VLM "looks good" as a skill |
| **Knowledge** | `08-knowledge/` + `_INDEX` from a real miss | How-to that belongs in a skill |
| **Research** | Survey into knowledge, then decide | Invent a hub from training-set vibes; fetch before the next framework integer |
| **Spoke** | `00-bootstrap/templates/skill.md` under an existing hub | Hair-trigger `triggers`; empty `triggers` on a hub |
| **Hub / foundation / framework** | Only if a command surface is missing, or 3+ hubs re-derive the same principle | Volume for its own sake |
| **Artifact** | `05-artifacts/` or the owning project | Vault sprawl of one-off canvases |

**Graph expediency.** Prefer a reciprocal `related` + hint + route over a new
spoke. Corollary means the sibling is findable without Sean naming it. Do not
densify the graph past token value.

**Rule of three.** A repeated gap earns a row before it earns a layer:
`python3 09-tools/rule_of_three.py add --pattern <slug> --evidence <path-or-sha>` (stamps surface,
family, device; no shell: emit the row as copy-ready JSON). On the third, mint the smallest class
above and add that row with `--target <path>`; the harness (`check_rule_of_three`) fails an
unresolved third instance and a new hub, foundation or framework without that evidence.

## Record the guess (the change ledger)

A mint isn't done until its decision rule is on record with a test that can prove it later
(Synapse plan 16). One row per mint, after the commit:

`python3 09-tools/change-ledger.py add --id <slug> --ref <sha-or-path> --class <class> --guess "<the decision rule>" --test '<json>'`

Pick the cheapest test that proves the guess: `route` (the missed sentence now loads the right
skills, in order, and nothing in `forbid`), `check` (a `09-tools` script exits 0, e.g. the
detector's planted fixture), `repeat` (the rule-of-three pattern doesn't come back), or `cost`
(a token metric such as `session_floor` stays within `max_increase` of today; use it for any
change to an auto-loaded file). Add `--fires <path>` when the change should be used, such as a
new route's `SKILL.md`: a change nothing reaches comes back **dead**. Use
`{"type":"none"}` only when no test can prove it; then only Sean can close the row. No shell:
add `--print` elsewhere, or emit the row as copy-ready JSON. Session end runs the due verdicts;
a regressed change becomes an ask for Sean, never a silent revert. Don't edit a test or window to
make a verdict pass: that is a proposal for Sean.

## When to invoke

After [[close-out]] when the gap was not only a visual detector. On session-end
if this session missed a route, broke an edge, borrowed a process, or learned a
durable pattern. On `/optimize` P0 mechanical heals. Explicit: "self-improve",
"self-healing", "connective tissue", "transfer this process."

## When NOT to use

- Honesty / over-grading failure — page Sean; do not mint a "looks good" skill.
- Archive, rename, consolidation that shrinks, new foundation/framework —
  still sign-off ([[mission-fit]]).
- Nightly cron inventing skills. Nightly folds and rebuilds; it does not research.
- Intent #17 N-agent coordination. This is single-agent vault evolution.

## Push

`personal-solo`: commit + push without waiting when the mint is calibrated
(fixture if detector) and validators are green. Report class + SHA. Never
`--no-verify`, never force-push. Page Sean only if self-critique is failing or
the mint still cannot hit the bar.

## Related
- peer ↔ [[close-out]] · [[plan-ahead]] · [[mission-fit]] · [[harness-map]] · [[failure-mode-premortem]] · [[research-retro]]
- peer ↔ [[optimize]]
- peer ↔ [[health]]
