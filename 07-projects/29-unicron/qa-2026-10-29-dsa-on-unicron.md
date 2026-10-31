---
title: DSA QA review on Unicron (after the feature migration)
type: qa-report
status: Active
date: 2026-10-29
related_projects: [29-unicron]
---

# DSA QA review on Unicron — 2026-10-29

_By Claude Opus 5.5 · Claude Code · Work MBP. DSA `main` at `9909911` (after [snds/dsa#6](https://github.com/snds/dsa/pull/6) and [snds/dsa#7](https://github.com/snds/dsa/pull/7)); Unicron `main` at `cd514c1`, in a throwaway worktree (`unicron/.claude/worktrees/qa`). Nothing was committed to Unicron._

## Frame

- **Who reads this:** Sean, as owner of both repos, deciding what DSA fixes come before CDS switches to it (Phase 5).
- **Context profile:** `personal-solo` (both repos are `snds/*`).
- **The bar:** a second design system, laid out unlike CDS, gets correct results from every DSA feature with no DSA code changes, only its own config.

## Coverage

| Feature | Result | Grade |
|---|---|---|
| `scan`, `patterns`, `ratchet` (what Unicron's CI uses) | Old DSA (0.2.0, `aaa8fe3`) and new give identical output apart from timestamps. Ratchet passes against the committed baseline. | Pass |
| Install core from GitHub | `pnpm add -D git+https://github.com/snds/dsa.git#<sha>` builds through `prepare` and works. | Pass |
| Install add-ons | **Fails.** See finding 1. Worked only with packed tarballs plus `pnpm.overrides`. | Fail |
| `dsa run` (history) | Runs in about 1 s. Two runs with a fixed `--now` give identical data in all 12 tables. | Pass |
| Component signatures | **0 components read** (Unicron has 37 files of components). See finding 2. | Fail |
| Element review (`elements`, `explain`, `plan`) | 4 elements. 3 are false positives. See finding 3. | Fail |
| Findings, issue drafts, `issues sync` without a token | One reasonable finding (`Item` className). Missing GitHub token and repo are reported politely. | Pass |
| `report`, `publish`, `serve` (dashboard) | All work. The tabs render and the data matches the CLI. The title says "Qa". See finding 4. | Pass, with a naming bug |
| `run --figma` without a token | Skipped, with a clear note. | Pass |
| `mcp` | 13 tools; `scan_summary` and `component_signature` answer. `component_signature Button` says "No signature" (finding 2). | Pass, with an inherited gap |
| `agent brief` | Works. Says "Scan of **qa**" (finding 4). | Pass, with a naming bug |
| `shots` (review screenshots) | Starts the playground with Vite and captures 4 images. **2 of the 2 I opened show the wrong element.** See finding 3. | Fail |
| `render` (Storybook) | Not tested: Unicron has no Storybook. `serve` says so clearly. | Not covered |

## Findings, grouped by cause

1. **Add-ons can't be installed outside the DSA repo.** _Blocks Phase 5._
   - Each add-on ships only `dist/`, which is gitignored, and has no `prepare` script. A GitHub install gets just `package.json`, and `dsa where` lists no add-ons.
   - Peer and ordinary dependencies say `workspace:*`. `pnpm pack` rewrites them to real versions, but `@snds/dsa-agent` then needs `@snds/dsa-dashboard` and `@snds/dsa-review` from npm, where they don't exist (404).
   - What worked: `pnpm -r --filter "./packages/*" pack`, then in the consumer `devDependencies` plus `pnpm.overrides` pointing every `@snds/dsa-*` at its tarball.
   - Fix options: (a) a release workflow that attaches the packed tarballs to a GitHub Release, the way Unicron already ships (the consumer lists tarball URLs and overrides); (b) publish to npm under `@snds` (an open decision); (c) per-add-on `prepare` scripts (fragile: they need the workspace's TypeScript setup and the core's types).
   - Also: the core still says version 0.2.0 after Phases 2–4, so a consumer can't tell the versions apart.
2. **Signatures only read `.tsx` files at the top of a core package's `src/`.**
   - `buildSignatures` in `src/engine/signatures.ts` uses a flat `readdirSync(src)`. CDS keeps its components there; Unicron keeps them in `src/components/ui/`.
   - This is CDS's layout built into the core, which breaks DSA's rule that system specifics live in the profile.
   - Effects: no fit scores (the button scores are 36–42%), and MCP `component_signature` answers "No signature" for every component.
   - Fix: walk `src/` recursively (skip stories and tests), or let config or profile name the component files. Then rerun CDS parity: if CDS has `.tsx` files in subfolders, its signatures will change.
3. **A `render`-prop element is treated as a raw look-alike.**
   - Unicron's `<Item render={<button type="button" … />}>` is Base UI's way of choosing which element the component draws. That's correct use, not a bypass. The same applies to Radix's `asChild` children.
   - `dsa run`'s look-alike pass flags all 3 and recommends `Button`. `explain` adds "No accessible name", but the label is the `Item`'s own children. The dashboard counts them as 3 raw look-alikes of Button. The plain `scan` correctly counts 0 raw elements, so the two passes disagree.
   - Screenshots follow from this. A self-closing `<button />` has no text to match, so the locator picks one of about 300 buttons and still reports "match 85%". `E-26dc996cf6df` shows the page header's "Toggle theme"; `E-dee78c3f3749` shows a row of Button variants.
   - Fix: skip JSX passed as a `render` prop (or as an `asChild` child) of a design-system component. Separately, lower the match confidence, or mark the match ambiguous, when there are many similar candidates.
4. **The system's name falls back to the folder name.**
   - The report title, dashboard title, queue prompt, agent snapshot and brief use `config.report?.title || path.basename(root)`. In a worktree named `qa`, Unicron shows as "Qa".
   - Fix: fall back to `config.system.name` before the folder name (`packages/dashboard/src/report.ts`, `queue.ts`, `packages/agent/src/snapshot.ts`, `context.ts`).

Findings 2–4 match the old suite's behavior, because the port was checked line for line against it. They only show up now because Unicron is the first system other than CDS to run them.

## Reference comparison

- Old vs new DSA on Unicron for `scan`, `patterns` and `ratchet`: JSON diff, timestamps the only difference.
- Run determinism: `scripts/parity/dump.mjs` on two runs, identical.
- Screenshots: 2 of 4 opened at full size and compared with `apps/playground/src/showcase.tsx:441` and `:455`. Both show the wrong element. The other 2 weren't opened, so they're unverified.

## Next-pass scope (by leverage)

1. Finding 1: choose the distribution route (Sean's call), then build it. Phase 5 depends on it.
2. Finding 2: recursive signature reading, then rerun CDS parity.
3. Finding 3: skip `render`/`asChild` elements, and add an ambiguity guard on screenshot matches.
4. Finding 4: name fallback.
5. Then rerun this review on Unicron: signatures above 0, no `Item` look-alikes, correct name.

## Detector

- Old-vs-new JSON diff and the parity dumper (both automatic).
- `dsa where` add-on listing.
- Two screenshots read at full size.
- The rest is judgment against the source lines named above.

## Environment notes

- This Mac runs Node 25. Unicron's `@changesets/cli` requires Node ≤ 24, so the install used `--config.engine-strict=false`. CI uses Node 22.
- The worktree's `package.json` and `pnpm-lock.yaml` were changed for the test. That's throwaway; remove it with `git worktree remove --force`.

## Round 2 — after the fixes (same day)

Sean chose GitHub Releases for distribution. Shipped in [snds/dsa#8](https://github.com/snds/dsa/pull/8) as [v0.3.0](https://github.com/snds/dsa/releases/tag/v0.3.0), plus [snds/dsa#9](https://github.com/snds/dsa/pull/9) as [v0.3.1](https://github.com/snds/dsa/releases/tag/v0.3.1), installed on Unicron from the release and checked.

| Finding | Fix | Result on Unicron (installed from the release URLs, no overrides) |
|---|---|---|
| 1. Add-ons don't install | One version for all six packages; add-ons are peers of the core and each other; tag-driven release workflow; `release:pack` + `release:smoke` in CI on every PR | `dsa where` lists all five add-ons |
| 2. Signatures miss subfolders | Read `src/` recursively, but deeper files only when `src/index` re-exports them; a deeper component never replaces a top-level one | 0 → 140 components. With 0.3.1, Button has 8 variants × 9 sizes × 2 shapes |
| 3. `render`-prop false positives | Skip an element that is a `render` prop's value; slot content still counts. Tied screenshot matches capped at 1 in N | 4 look-alikes → 1 (the real `<table>`) |
| 4. Folder name as title | Fall back to `system.name` first | Report title, dashboard and brief say "unicron" |
| 5. (new, from round 2) cva wrapped in a `function` declaration not followed | `cvaFor` follows function declarations too | Fixed in 0.3.1 |

**Detectors:**
- 223 tests pass, including a negative control on the render-prop test.
- `pnpm release:smoke` ran in CI and in the release workflow.
- Unicron: `scan`, `patterns` and `ratchet` are identical to 0.2.0 except the `dsaVersion` stamp. Two runs give identical data.
- CDS parity, old suite vs 0.3.1: everything identical except `signatures.json`, which gains 36 re-exported components with none removed or changed.

**A first version of fix 3 was wrong, and parity caught it.** It skipped every element inside any prop, as `scan` does. That hid 78 real raw buttons in CDS that are passed as slot content (`action={<button>…</button>}`). It was narrowed to `render`.

**Follow-up:** `scan`'s correct-use count (`graph/build.ts`) still skips every element inside any prop, so slot content is under-counted there. Changing it raises consumers' ratchet counts, so it needs its own release note.
