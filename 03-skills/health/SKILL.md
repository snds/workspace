---
name: health
description: >
  Graph hygiene for the vault. Runs the deterministic validators (vault-health.py for the
  epistemic/freshness layer, validate-links.py for the skill graph) and reports orphan notes,
  #stale claims, and dangling typed edges. Faster and narrower than /optimize (which is
  the full brain audit). Invoked as /health or triggered by "check the graph", "vault health",
  "find orphans", "find stale notes".
aliases:
  - health
metadata:
  synapse.triggers: "/health, vault health, check the graph, find orphans, find stale notes"
  synapse.tier: "cross-cutting"
  synapse.domain: "workspace"
  synapse.related: "optimize, self-improve"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# /health — vault graph hygiene

> Canonical home for every surface. The `.claude/skills/health/` and `.agents/skills/health/` copies (and the snds plugin's) are generated pointer wrappers (`09-tools/build-local-skill-plugin.py`); edit this file, never a wrapper.

## When to invoke

- User runs `/health`, or says "check the graph", "vault health", "find orphans/stale notes"
- As a quick pre-commit or pre-`/optimize` hygiene pass
- Periodically alongside `/optimize` (health is the narrow, deterministic graph check; `/optimize`
  is the broad, judgment-heavy brain audit)

## Why this exists

The vault rots quietly: notes lose their inbound links and become unreachable; dated facts age
past their horizon; `relations:` edges point at notes that moved or were renamed. This is the
deterministic check for that decay — the input-time twin of `/optimize`. It complements, not
replaces, `validate-links.py` (which owns the **skill** `## Related` graph).

## Protocol

### Step 1 — Run the validators (deterministic; no judgment)

```bash
python3 09-tools/vault-health.py         # epistemic layer: orphans · #stale · dangling relations
python3 09-tools/validate-links.py       # skill graph: dangling / reciprocity / foundation
python3 09-tools/check-terminology.py    # recorded word rules from 06-context/memory/
python3 09-tools/evaluate-skill-routing.py --check   # Layer 0 corpus + stopword trigger lint
```

`vault-health.py` scopes to `06-context/memory`, `08-knowledge`, `02-shared-references` and
exits non-zero on any **dangling typed edge** (an error); `#stale` tags and
orphans are warnings. An `as of` date is counted and shown, never a warning: age alone doesn't make
knowledge stale. Add `--strict` to fail on warnings too. Conventions it enforces live in
[vault-graph-conventions](../../02-shared-references/vault-graph-conventions.md) and
[epistemic-standards](../../02-shared-references/epistemic-standards.md) §2 (the freshness rule).

### Step 2 — Triage the findings (this is where judgment enters)

For each finding, decide the disposition — don't just relay the script output:

- **Dangling typed edge** (error) → the target was renamed/removed. Fix the `relations:` link, or
  drop it. If the target was *superseded*, the edge should probably be `refutes` pointing at the
  replacement.
- **`#stale` claim** → re-verify the fact. If still true, remove the tag and refresh the `as of` date; if
  wrong, `refutes` it from the newer note and mark the old one `status: superseded`; if unknowable,
  archive it.
- **Orphan note** → either it genuinely belongs (add an inbound `[[wikilink]]` from the natural
  parent — a MOC, a framework, an `_INDEX`), or it's dead (move to an `_archive/` subfolder — never
  delete). A shared-reference reached only via markdown-path links from a framework is *not* an
  orphan (the script counts both link styles).
- **Terminology violation** (error) → a recorded word rule from `06-context/memory/` was broken.
  Fix the wording; the rule's own memory entry (cited in the output) gives the correct term. If the
  hit is legitimate — domain vocabulary, or a historical/immutable file — don't reword it; add the
  exemption to `check-terminology.py` instead, so the rule stays high-precision.

### Step 3 — Apply mechanical P0; sign-off the rest

**Dangling typed edges and skill-graph reciprocity holes** that validators already fail: fix via [[self-improve]] on `personal-solo` without waiting, then log.

**`#stale` / orphan disposition, archive, terminology exemptions:** present the triaged list; apply after Sean agrees (same as `/optimize` for judgment).
Append a one-line entry to `06-context/audit-log.md`:
`YYYY-MM-DD /health — N orphans, M stale, K dangling; {what was fixed / deferred}`.

For anything out of scope to fix now, prefer a background task (Claude: `spawn_task`; elsewhere an Open Engine `Agent Todo`) over silently
carrying it forward.

## Boundary

- Health is **deterministic graph hygiene**, not a content audit. Contradictions of *meaning*,
  consolidation, and convention drift are `/optimize`'s job.
- Never delete a note — archive it. Never rewrite a claim's history — `refutes` it forward.

## Related
- peer ↔ [[optimize]]
- peer ↔ [[self-improve]]
