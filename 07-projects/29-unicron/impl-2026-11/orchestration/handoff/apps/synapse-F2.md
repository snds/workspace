# Synapse F2: places, addresses, moves, shared data, the screen and sample tools, decision rows

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice F2 of the Synapse rebuild. For the orchestrator and the agents who run F3 to F7 and the lanes._

## Summary

- **Done.** Two commits on `claude/keen-ritchie-q2hgb2` in `/home/user/synapse`, on top of `317757f`. **Not pushed.**
  - `a7bb725` the code.
  - `7f5e407` the docs: decision rows D216 to D231, plan 17, the app plan's link, `app/README.md`, the name ledger.
- **No screen was redesigned.** Today's screens look as in F1. Three things differ on screen: the rail has Personas and Agents, Settings' list has 14 sections (it had 16), and there is a first Search page.
- **The gate is green on the tip**: build, test, a11y, ledger, allow-list all 0; `NOT CHECKED` count 0.
- **No pictures for Sean.** Nothing was built to a drawn frame or a brief. Working pictures are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/synapse-F2/` (232 of 232).
- **Three things later slices must know first:**
  1. `npm run shots -- --sean` needs `--out`. See "Pictures for Sean" below.
  2. The design-system ratchet was not run (the task forbids running `dsa` here). See "Not verified".
  3. I changed seven files outside my listed paths, each by a few lines. See "Outside the listed paths".
- **Commit trailer.** `Co-Authored-By: Claude Fable 5.2`, as in F1: the session's own attribution rule names the model that wrote it.

## The gate, on the tip (`7f5e407`)

| Check | Result |
|---|---|
| `npx tsc --noEmit` | 0 |
| `npm run build` | 0 |
| `npm test` | 0: 213 tests, 212 passed, 1 skipped (126 passed before; 86 new) |
| `npm run a11y` | 0: 56 screens and 2 interruptions × stone and graphite, 0 serious or critical, 0 `NOT CHECKED`. 4 `heading-order` notes, all in Projects, as before |
| `python3 scripts/name-ledger.py` | 0 ("name ledger: OK"; counts refreshed with `--write` for the two plan pages) |
| `python3 -I …/tools/sy-allowlist.py /home/user/synapse` | 0: 94 called, 101 allowed, 0 missing |
| `python3 scripts/check-schemas.py` | 0 |
| `npm run shots` | 232 of 232 (58 states) |
| Look-alikes (`lookalikes.cjs`) | 3, the same three: `CountBadge`, `Field` in Create, `ItemLine`. The baseline says 3 |
| `npm run ds:ratchet` | **Not run** (forbidden here). CI runs it |
| cargo | Not run. No Rust file changed |

Logs: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse-F2/`.

**Against F1's pictures** (`pxdiff`, then a bounding box per pair): every picture differs by the rail's two new items (about 815 pixels at x 17 to 100, y 355 to 405). Beyond that, only these differ: Settings' section list (two rows fewer, so the rows below moved up), the three entries that now land on a place (`settings-personas-and-access`, `settings-agent-apps`, `settings-an-agent-apps-sheet`), and the three new entries. Nothing else.

## What was built

### 1. Places

One folder per place under `app/src/places/`: `overview`, `checks`, `skills`, `knowledge`, `graph`, `harnesses`, `personas`, `agents`, `projects`, `history`, `settings`, `search`, `workspaces`, `welcome`.

- `route.ts`: the path and the parameters, as plain functions. No React, no `@unicron/ui`, imports by relative `.ts` path. `npm test` runs its `route.test.ts` in plain Node.
- `index.ts`: re-exports `route.ts` and names the view. A lane swaps the view here.
- `router.tsx` only wires them. It holds no parameter. It still exports the types `HealthSearch` and `ImportSearch`, because `HomeView` imports the first.

**How a lane changes an address:** edit `places/<place>/route.ts` and its test. Never `router.tsx`.

**Links that say more than the place reads.** Three places have a `LinkSearch` type beside `Search`. The router checks `<Link search>` against `LinkSearch`, and `useSearch` returns `Search`.

| Place | A link may also say | It reads as |
|---|---|---|
| `/health` | `tab: "checks"` or `"issues"` | no tab (the first view) |
| `/harnesses` | `tab: "harnesses"`; `tab: "checks"` | no tab; `"checkers"` |
| `/settings` | `section: "workspace"` or `"agent-tools"` | `"workspaces"`; `"costs"` |

**Every address** (plan 17 section 7 has the same table for Sean):

| Address | Parameters |
|---|---|
| `/` | — |
| `/health` | `issue`, `severity`, `tab` (`fixes`, `tools`, `scores`), `fix`, `run`, `remedy=decision`, `from=decision` |
| `/skills`, `/skill` | `skill`; `path` |
| `/library` | `file`, `item`, `view` (`list`, `folders`: new, nothing reads it yet) |
| `/graph` | `node`, `view=list`, `flat`, `height=recency` |
| `/harnesses` | `harness`, `run`, `tab` (`runs`, `checkers`, `gates`, `review`), `proposal` (new) |
| `/projects` | `project`, `resume`, `item` |
| `/history` | `override`, `kind` (`overrides`, `runs`, `checks`: new, nothing reads it yet) |
| `/settings` | `section`, `tab`, `details=upkeep` (new) |
| `/import` | `id`, `finding`, `filter`, `new=1` (new: opens today's "New import" dialog) |
| `/merge` | `path` (new, nothing reads it yet) |
| `/create` | — |
| `/search` | `q`, `kind` (new) |
| `/personas` | `persona` (new) |
| `/agents` | `app` (new) |
| `/welcome` | goes to `/` until C8 |
| `/$place` | the address with no place; it lives in `places/welcome` |

Every place inside the shell also reads `peek` and `focus` (`shared/search-params.ts`: `layers`, `parsePeek`, `formatPeek`, `peekParam`). The peek parser takes any `<kind>:<id>` whose kind is a lowercase word (`[a-z][a-z0-9-]*`); the id may hold colons. Nothing shows a peek yet: that is F5.

**Redirects**, each carrying its parameters, checked in tests and in a browser:

| From | To |
|---|---|
| `/apps?app=x` | `/agents?app=x` |
| `/settings?section=apps&app=x`, `?section=agents` | `/agents?app=x` |
| `/settings?section=personas` | `/personas` |
| `/welcome` | `/` |

The redirect reads `location.search` in `beforeLoad` (the raw parameters), through each place's `moved()`.

### 2. `lib/settings.ts`

- `SettingsSection` and `SETTINGS_SECTIONS` lost `personas` and `apps`. Fields keep their shape: a group, and `id`, `label`, `icon`, `keywords` per item.
- `settingsSection(section, details?)` takes current ids, the older names (`general`, `security`, `setup`), the two names to come (`workspace` lands on `workspaces`, `agent-tools` on `costs`), and `details=upkeep` (lands on `upkeep`, from Workspace, Workspaces, Upkeep or no section).
- New: `settingsPlace(section)` returns `/personas` or `/agents` for a section that is a place now. `settingsDetails()`, and the types `ForwardSection` and `SettingsDetails`.
- An older bug went with it: `settingsSection("constructor")` used to return a function. Unknown names return nothing now.

### 3. Moves (no change in what they do)

| What | From | To |
|---|---|---|
| `PersonasSection` → `PersonasView`, `PersonaDialog` | `settings/YouSections.tsx` | `places/personas/` |
| The agent apps section's page | `SettingsView.tsx` | `places/agents/AgentsView.tsx`. It renders `AgentAppsSection`, which stays in `components/AgentAppsView.tsx` (C6's file) |
| `FileEditor`, with its merge dialog and save words | `LibraryView.tsx` | `places/knowledge/FileEditor.tsx`. `RuleEditor.tsx` imports it there. Props unchanged |
| `initials` | `YouSections.tsx` | `shared/initials.ts` |

Two small differences, both on purpose:

- **The persona being edited is in the address** (`/personas?persona=acme`). It was component state. "Add persona" is still state: there is nothing to link to.
- **The Accounts group on Personas has an `h2`**, where Settings' `Group` gives an `h3`. On the place it sits right under the page's `h1`, and the `h3` raised a `heading-order` note. Same look.

`Rail.tsx`: `Place` gained `personas`, `agents`, `search`, `welcome`. `PLACES` gained Personas (`user--avatar`) and Agents (`bot`) after History, so the command menu's "Go to" offers both.

### 4. Search: a first page

`places/search/SearchView.tsx`, in today's `Page`. A `SearchField` with `q` in the address (replaced as you type, so Back skips it), the command menu's ranking (`lib/palette.ts`) over skills, files, projects and Settings' sections, groups under `SectionHeader`s with counts, the best group first, each row a `ListRow` that links to its item, `Highlight` on the title, `Skeleton` rows while a list loads, `EmptyState` "Search // 00 / Nothing matches." The ranking is `places/search/results.ts`, a plain function with tests.

Not in it, for B5: chips by kind (`kind` in the address narrows the groups, but no control sets it), checks and harnesses as kinds, "Opened lately", the last row "What does … load?", arrow keys through results, and a way in from the shell (F3's sidebar item, `/`).

### 5. Shared data (`app/src/shared/`), frozen after this slice

Each is a pure function in a `.ts` file with tests. `hooks.ts` holds the four thin hooks.

| File | Function | What it gives |
|---|---|---|
| `nav-counts.ts` | `navCounts(input)` → `{ counts, marks, agents, update }` | `counts`: skills, knowledge (`coverage.files`), harnesses, checks (yours, not upkeep), personas, projects, imports (not yet written). `marks`, present only above zero: checks (critical and high that are yours), harnesses (proposals + checkers waiting for trust), projects (runs held for you in a project that is here). `agents`: the apps found, in order. No counts while `overview` is absent or the workspace has no files |
| `needs-you.ts` | `needsYou(waiting, own?)` → `{ first, rest, more }` | Y-04's priority: `call`, `proposals`, `setup`, `runs`. `more` is the `// +n`: how many things of the other kinds wait. `own` says what the place on screen already lists (`calls`, `fixes`, `harnessChanges`, `setup`, `run: <id>`); those are left out of the block and of `more`. Also `waitingCount`, `heldReason`, `waitingOnYou` |
| `live.ts` | `live(input)` → `Live[]`; `share(l)` | In order: `fix` (`done`, `of`, `stopping`, `left`), `scan` (`pass`, `of`, `name`), `tool` (`tool`, `run`), `read` (`workspace`). `share` is 0 to 1 for the segmented bar, or null |
| `activity.ts` | `activity(input, filter?)`; `activityCounts`, `since`, `startOfDay`, `byDay` | Overrides, agent fix runs, tool runs and check runs as one list, newest first; each row carries its whole record. `filter` is History's `kind` |
| `hooks.ts` | `useNavCounts()`, `useNeedsYou(own?)`, `useLive()`, `useActivity(filter?)` | The same, fed from the reads the app already makes |
| `queries.ts` | `harnessesQuery`, `setupQuery`, `agentAppsQuery` | Reads the shell shares with a place |

Notes for F3 and F4:

- **These return data, not words.** `FIXING // 12 OF 55` and `AGENT ASKS // 01:58` are the shell's to write (Unicron's `formatListCount`, `formatPromptCountdown`).
- **A harness change is in two lists** (`proposals` and Harnesses' own). `needsYou` counts it once, as a harness change.
- **A tool's label** (`Doctor`, `Harness`) is in `lib/tools.ts` `HEALTH_TOOLS`. `live` gives the tool's and the run's names only.
- **"Opening a workspace"** (`OPENING // {name}`) is not in `live`: it is the switcher's own pending state (F3).
- **The hooks are not mounted anywhere yet.** They type-check. No screen runs them until F3. See "Not verified".

### 6. Sample cases (browser build only)

- `window.syDev.sample("<case>")` sets the case and resets the query cache (`resetQueries`), with no reload. `sample()` clears it. `calls()` lists the methods asked since the case was last set.
- `mock/data.ts` passes each answer through `mock/cases.ts`, then `lane-a.ts`, `lane-b.ts`, `lane-c.ts`: `patch(method, params, answer, sampleCase)`. Return another answer, return `forever()` (still loading), or throw (a failed read). The lane files pass everything through for now. `data.ts` is frozen.
- **The foundation's cases:** `loading` and `failed` hold back the workspace's reads (`WORKSPACE_READS`: overview, projects, skills, files, harnesses, history, overrides, proposals, tools, tool_jobs, agent_fix_jobs, imports). `loading:overview,skills` and `failed:overrides` name methods.
- **A method the sample has no answer for** reaches the patches with `answer` undefined, so a lane can answer a new `sampleOnly()` method from its own file.
- **Not covered:** the Ask first list and the update status. They come from `mock/approvals.ts` and `mock/updates.ts`, not from `sampleApi`.
- **In the walk:** an entry with `sample: "<case>"` is shown under that case and the case is cleared after. Checked with a scratch entry (History under `loading`: three `Skeleton` rows), then removed.

### 7. Tools

- **Screens.** `scripts/screens/<place>.mjs` for the 14 places, plus `shell.mjs`. `screens.mjs` keeps `INTERRUPTIONS` and `THEMES` and joins the 15 in this order: overview, checks, harnesses, history, knowledge, graph, projects, skills, personas, agents, settings, search, workspaces, welcome, shell. Every old name is there. Within a file the order is as before; across files it changed, since entries were interleaved.
- **New entries:** `Personas`, `Agents`, `Search: palette`. Each has `sean` metadata, so `--sean` can be tried.
- **Three Settings entries stay in `settings.mjs`** although they land on a place: `Settings: Personas & access`, `Settings: Agent apps`, `Settings: an agent app's sheet`. They are the standing check of the redirects.
- **`headless.mjs`** now exports `press`, `pressInSheet`, `has` and `sample` for writing an entry's `open`.
- **`shots.mjs`:** `--viewport medium` (768×1024), `--viewport short` (844×390, touch), `--size WxH`, `--reduced-motion`, `--sean`. A plain run is still desktop and phone. All five were run.

### Pictures for Sean: pass `--out`

```sh
cd /home/user/synapse/app && npm run shots -- --sean --only <area> --out /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/synapse
```

- It writes `<out>/<drawn|undrawn>/<area>--<screen>__<phone|desktop>__<graphite|stone>.png` at scale 2.
- **Without `--out` the pictures go to `app/.shots/built/`**, and the tool says so. The plan's verify lines leave `--out` off and expect the scratchpad folder. I did not put a session's `/tmp` path into a script in Sean's repo. Later slices must add `--out`.
- `--only` matches `sean.area` whole, in any case (`--only Personas` matches `personas`; `--only persona` matches nothing and exits 2).
- An interruption can carry `sean` too (F3's `prefs--question`, F4's `ask-first--dialog`).
- **`Personas`, `Agents` and `Search: palette` carry `drawn`** (phone and desktop; desktop only for Search), because Figma draws them. The screens are not built as drawn yet. **C6 and B5 own those entries**: do not run `--sean` for them before then.

### 8. Tests

- `npm test` runs `src/lib/*.test.ts`, `src/shared/**/*.test.ts` and `src/places/**/*.test.ts`. The patterns are in double quotes, which also work in Windows' shell; the task's single quotes would not.
- `grammar.test.ts` and `controls.test.ts` read every `.tsx` under `src`. Each asserts it found a file under `places/` and one under `components/`.
- **`controls.test.ts` found ten sized buttons** it had never read, all in `components/settings/` (it read only the files directly in `components/`). They are in a list, `KNOWN_SIZES`, that the test compares exactly: a new sized control anywhere fails, and so does removing one without updating the list. **F3 owns the height rule** (D231); **lane C** removes entries as it rebuilds each section.

### 9. Docs

- `docs/plan/decisions.md`: D216 to D231, each "Proposed 2026-11-13, for Sean's review", with its anchor and what it replaces.

  | Rows | What |
  |---|---|
  | D216 to D228 | The 13 rows of the briefs' section 6.1, in its order |
  | D229 | The look (R4) |
  | D230 | The app's layer and status colours (R5) |
  | D231 | Control heights |

- `docs/plan/17-redesign-2026-11.md`: section 4 says what the build does until each question is answered; Q3 is Y-03's rule; Q22 (small text, from F1) and Q23 (control heights) are new; R8; section 7 has the navigation table and the slices; section 6 says what F2 built; sections 3 and 8 link the rows.
- `docs/plan/03-app-experience.md`: one line linking plan 17.
- `app/README.md`: the screenshot options, sample cases, tests, places.

## Outside the listed paths

Each was needed for something the scope asked for. Later owners should know.

| File | Change | Why |
|---|---|---|
| `app/src/main.tsx` (F4's) | Two lines: `installSyDev(queries)` | `syDev.sample()` must reset the query cache, and the query client is made here |
| `app/src/components/HarnessesView.tsx` (lane A's) | The Checks tab's value is `checkers`; `tab=review` shows the first view | "Today's checks lands on checkers." The tab's label is still "Checks" |
| `app/src/components/ImportView.tsx` (lane C's) | `new=1` opens "New import"; closing clears it | The scope's `/import?new=1` |
| `app/src/lib/links.ts` | `SHOWS` gained `agents`, `personas`, `search`; `settings` gained `tab` and `details` | Copy link on Agents would have made a link the app refuses |
| `app/src/lib/harness-summary.ts`, `lib/harnesses.ts` (lane A's) | `heldReason` and `waitingOnYou` now come from `shared/needs-you.ts`; `harnessesQuery` from `shared/queries.ts`. Both libs re-export them | The scope's rule for shared code |
| `app/src/components/SettingsView.tsx` | One more line than asked: `activeOptions={{ exact: true }}` on the section links | The router marked Profile's link `aria-current="page"` on every section, so two links were current. Found while checking the forward ids |
| New files not in the list | `shared/hooks.ts`, `shared/queries.ts`, `places/search/results.ts`, and the tests | The thin hooks need a file with React in it; the shared reads; the ranking as a testable function |

`shared/queries.ts` imports two **types** from lane-owned files (`Harnesses` from `lib/harnesses.ts`, `SetupStatus` from `lib/setup.ts`). No code. If a lane removes a field the shell reads, `tsc` fails there.

## Left out, and why

- **Peeks and focus on screen.** Only the address reads them. F5 builds them.
- **`view` on the Library, `kind` on History, `path` on Merge, `proposal` on Harnesses.** Parsed and typed; today's views ignore them. Their lanes use them.
- **Search's chips, extra kinds, keys and way in.** B5 and F3.
- **`/welcome`.** A redirect until C8.
- **Pictures for Sean.** None: nothing was built to a design.

## Unicron gaps

None new. No part was missing for this slice. F1's three stand.

One note for B5, not a gap: a compact `ListRow` with no index still starts its title 16 px to the right of its `SectionHeader`'s edge. Search shows it.

## Questions for Sean

1. **Rows D216 to D231** are written as proposals. Each needs his yes or no.
2. **Control heights (D231, plan 17 Q23).** The old rule stays in the test until he answers. Ten buttons in Settings already break it and were never checked.
3. **Small text (plan 17 Q22).** F1's question, now in section 4.
4. **Where Personas and Agents sit in today's rail.** I put them after History, in the one group. F3 replaces the rail, so this lasts one slice.
5. **`History`'s kinds.** `kind` takes `overrides`, `runs` (agent fixes and tools together) and `checks`, as the brief's chips. The brief's question 11 (merge runs into History at all) is still open.

## Not verified

- **The design-system ratchet.** Not run. By reading: no `className` or `style` on a Unicron part was added (`SearchView`, `PersonasView`, `AgentsView`, `PersonaDialog`), and the look-alike count is 3 by the scratch tool. CI's `dsa` is the real check.
- **The four hooks** (`shared/hooks.ts`). They compile; nothing mounts them. Their pure functions are tested. F3 is the first to run them in a browser.
- **`setupQuery` on every screen.** `useNeedsYou` reads `setup` wherever the shell mounts it. Today only Settings reads it. Not measured in the real app.
- **The Tauri app.** Only the browser build on sample data ran. `sy names .` and `cargo test -p sy-app` (the allow-list test) run in CI; the scratch allow-list tool passes.
- **WebKit.** Still not checked; it needs a Mac.
- **Windows.** `npm test`'s quoted patterns were run on Linux only.
- **Medium, short and 960×600 pictures** were taken and sized right; I did not study them. They show today's layout.
- **Reduced motion.** The flag sets the media feature; the Graph pictures were taken, not compared.
- **Rules section 12** (the visual self-check). Not run: no screen was built to a design.

## Servers

Every server and browser I started is stopped, including one probe browser a cut pipe left behind and the `vite preview` child each `npm run a11y` left (F1's note: it stops the `npx` wrapper only). I stopped none that I did not start.
