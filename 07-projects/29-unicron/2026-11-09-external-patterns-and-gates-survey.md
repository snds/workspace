---
title: External patterns, AI chat components and gates for Unicron (eight-source survey)
type: report
created: 2026-11-09
status: for-review
related_projects: [29-unicron, 32-warpcore, 26-synapse, 28-lockdown, 24-vale]
---

# External patterns, AI chat components and gates for Unicron

**Surveyed 2026-11-09** by Claude Fable 5 · Claude Code · Personal MBP. Eight sources, read through
web fetches. Read-only: nothing was installed, and nothing changed in `snds/unicron` or `snds/dsa`.
Unicron was read at `cd514c1`. The workspace was read at `dbc8b014`.

Every item has an id (`C-`, `K-`, `V-`, `S-`, `G-`, `M-`, `X-`, `N-`) so a later session can point
at it. Every item also carries a **fit** mark:

- **Have** — Unicron or the workspace already does this. Nothing to add.
- **Part** — the rule exists, but only as prose or only in some places. The gain is enforcement.
- **New** — additive. Nothing here covers it.
- **Clash** — it contradicts something we already decided. §6 lists each and says which side wins.

## Bottom line

- **Most of what these sources teach, we already hold.** The workspace has the laws (off-system
  values must be inexpressible, same-model critique is not a gate, measure with assistance off).
  Unicron has the tokens, the type roles, the contrast gate and the ratchet. The survey adds
  little new doctrine.
- **The real additions are three.** A chat component layer, which Unicron lacks and Warpcore
  needs. A set of structural gates that turn rules we already wrote into machine checks. And one
  shared way to run every check and hand the agent a fix ([§5](#5-mechanical-scripts)).
- **The survey found drift inside Unicron itself.** Its docs say components never use a raw
  duration. The source has ten raw durations and six `transition-all`. A gate from this list
  would have caught both ([X-9](#x-9)).
- **Eleven findings clash with what exists.** Most are landing-page rules meeting a dense app
  system. Unicron wins nearly all of them, but each needs a recorded exception so a detector does
  not flag it forever.
- **Three sources are mostly not for Unicron.** taste-skill and TasteCode are built for marketing
  pages. hue generates design systems, which framework 18 bans when one exists. Take their
  mechanics; leave their taste.
- **designeer.xyz is a discovery list, not a reference.**

## 1. Source verdicts

| Source | What it is | Licence | Take | Leave |
|---|---|---|---|---|
| [shadcn AI Elements](https://ui.shadcn.com/docs/ai-elements) | 21 chat and agent patterns built from shadcn parts. Base UI, Radix and React Aria variants | Not verified | Pattern list, part names, tool-state mapping, per-pattern `.md` pages for agents | AI SDK coupling in the examples |
| [assistant-ui](https://www.assistant-ui.com) | Headless chat primitives on npm plus about 120 copy-in elements | Not verified | Behaviour contracts, anatomy, state names, data attributes | Its runtime as a direct Warpcore dependency ([X-7](#x-7)) |
| [Impeccable](https://impeccable.style) | Design skill with 24 commands and a Rust detector with 62 rules. v4.8.2 | Apache-2.0 | `detect` as a consumer check. The workspace already wraps Impeccable through `/qa` | Its font and eyebrow rules, by recorded exception |
| [jakub.kr skills](https://jakub.kr/skills) | 15 interface-craft skills with exact values | MIT (label only) | Values as tokens and lint rules; `state-machine` and `break` as test shapes | `afk` (writes branches unattended) |
| [taste-skill](https://github.com/Leonxlnx/taste-skill) | Landing-page skill with a headless-Chrome checker and a Stop-hook finish gate | MIT | The gate design: check ids, viewport matrix, bounded rounds, waiver file | Its layout, font and copy rules |
| [TasteCode](https://github.com/Leonxlnx/tastecode) | Electron app wrapping coding agents, with a phased Design Mode. v0.1.1 beta | Apache-2.0 | Baseline scan, tamper check, bounded repair | The app. Its model-reviews-screenshots step ([X-5](#x-5)) |
| [hue](https://hueapp.io) | One long skill that writes a brand design-language skill folder. v1.2 | MIT | Its validator's check list; a few schema field names | Using it to author anything ([X-6](#x-6)) |
| [designeer.xyz](https://designeer.xyz/resources) | Curated link catalogue, about 206 resources and 150 tools | n/a | A scan feed ([§8](#8-designeerxyz-evaluation)) | Treating a listing as an endorsement |

## 2. Component candidates

### 2.1 AI chat layer

Unicron has 28 primitives and six security components, and no chat components. The workspace does
hold the UX doctrine for them: `03-skills/ux-ai-product-design` covers streaming, human-in-the-loop,
confidence, AI error states and disclosure. So the *why* exists. The *parts* do not. Names below
follow shadcn AI Elements, the vocabulary agents will already know.

| Id | Component | Purpose | First consumer | Fit |
|---|---|---|---|---|
| <a id="c-1"></a>C-1 | Chat + Message Scroller | The thread. Keeps the reader's place while a reply streams | Warpcore | New |
| <a id="c-2"></a>C-2 | Message (+ Bubble, actions, branch) | One turn. Copy, rate, retry, edit, switch between regenerated versions | Warpcore | New |
| <a id="c-3"></a>C-3 | Prompt Input (+ Attachment) | Text field, attach, model menus, send | Warpcore, Vale | New. Builds on Unicron's `input-group` and `dropdown-menu` |
| <a id="c-4"></a>C-4 | Trigger popover | A picker opened by a typed character: `@`, `/` | Warpcore, Vale | New. Unicron's `command` covers the list half |
| <a id="c-5"></a>C-5 | Suggestion | A one-click prompt | Warpcore, Vale | New |
| <a id="c-6"></a>C-6 | Shimmer, Code Block, Markdown response | Streaming text | Warpcore | Part. `skeleton` and `CodeDisplay` are near neighbours; check before adding |
| <a id="c-7"></a>C-7 | Reasoning, Chain of Thought | The model's thinking, collapsed to a summary | Warpcore | New |
| <a id="c-8"></a>C-8 | Tool (on Trace) | One tool call from input to output, with a status line | Warpcore, Synapse | New |
| <a id="c-9"></a>C-9 | Confirmation | Approve or deny a tool before it runs | Warpcore, Lockdown | **Part.** `ApprovalSheet` and `RiskTierBadge` own this contract already |
| <a id="c-10"></a>C-10 | Task, Plan, Queue, Subagent | Agent steps, plan and progress, todo list, a child run | Warpcore, Synapse | New |
| <a id="c-11"></a>C-11 | Terminal, Test Results, Stack Trace, File Tree | Output from coding work | Warpcore, Synapse | New |
| <a id="c-12"></a>C-12 | Sources, Inline Citation | Links a reply used | Warpcore | New |
| <a id="c-13"></a>C-13 | Context, Model Selector, Checkpoint | Context-window meter, model menus, a point to return to | Warpcore | New |
| <a id="c-14"></a>C-14 | Questionnaire | A short set of questions from the agent | Warpcore | New |

Extras only assistant-ui names, for later: thread list and sidebar, tool group, code diff,
connection state, quota banner, guardrail notice, stopped run, message timing, cost meter.

**C-9 is the clearest shared win.** Confirmation must be the inline form of the approval contract
Unicron already ships for Lockdown, not a second approval design.

**These go through promotion, not import.** Unicron's rule (D17) is that a component arrives with a
spec and DSA evidence from a consumer. Warpcore is that consumer. Its own D3 says gaps go through
Unicron's process, never a fork.

### 2.2 Gaps already on the baton

Lockdown and Synapse asked for popover, slider, meter, stepper, timeline, radio cards and file
input. Base UI ships popover, slider and meter. Trace (under C-8) is a timeline with status, so one
component can serve Lockdown's signed history and Warpcore's tool calls. Context (C-13) is a meter.
Build each once.

### 2.3 Behaviour contracts for the specs (from assistant-ui)

All six are **New** as written contracts. `ds-component-spec` already says a spec must state
behaviour; these are the content.

- <a id="k-1"></a>**K-1 Scrolling.** Follow the stream only while the reader is at the bottom.
  Measure the sticky footer so the last line is never hidden. Show a "scroll to bottom" pill when
  the reader scrolls up.
- <a id="k-2"></a>**K-2 Keyboard.** Enter sends, Shift+Enter adds a line, Escape cancels a run or
  an edit. On touch-first devices Enter adds a line. Focus returns to the composer after a
  cancelled edit, on run start and on thread switch.
- <a id="k-3"></a>**K-3 Trigger popover a11y.** While open, the textarea carries `aria-controls`,
  `aria-expanded`, `aria-haspopup` and `aria-activedescendant`.
- <a id="k-4"></a>**K-4 Streaming.** Smooth reveal is off under `prefers-reduced-motion`. A tool's
  UI may render nothing until its arguments are complete.
- <a id="k-5"></a>**K-5 Action bar.** Hidden while a reply runs; always shown on the last reply.
- <a id="k-6"></a>**K-6 Generated UI is an allowlist.** **Have** as law: framework 18 requires
  "catalog JSON + recipe … no unexplained custom components". assistant-ui shows the mechanism: an
  unknown component name throws unless a fallback is set.

### 2.4 One state vocabulary

**New.** The two libraries name tool states differently. Unicron should publish one enum, map both
onto it, and expose it as `data-status`.

| Unicron (proposed) | AI SDK part state | assistant-ui status |
|---|---|---|
| `running` | `input-streaming`, `input-available`, `approval-responded` (approved) | `running` |
| `needs-approval` | `approval-requested` | `requires-action` |
| `done` | `output-available` | `complete` |
| `failed` | `output-error` | `incomplete` (reason `error`) |
| `denied` | `output-denied`, `approval-responded` (denied) | approval `approved: false` |
| `cancelled` | n/a | `incomplete` (reason `cancelled`) |

One trap from the shadcn docs: a client-side tool left at `input-available` after the chat stops is
waiting, not failed.

## 3. Craft values, checked against Unicron

Values come from Jakub Krehel's `better-ui`, `better-typography` and `better-accessibility` skills,
with Impeccable and taste-skill where they add or differ. "Unicron today" is what the repo holds.

| Id | Rule | Unicron today | Fit |
|---|---|---|---|
| <a id="v-1"></a>V-1 | Concentric radius: outer = inner + padding + border, up to 24px padding | One base radius, scale derived from it. No nesting rule. The workspace has a note for another system only (`density-radius-xxs-alignment`) | New, as a check on padded nested surfaces |
| <a id="v-2"></a>V-2 | Elevation as a faint ring plus a layered shadow; transparent 1px border for forced-colors mode | Same idea in `DESIGN.md` ("1px `ring-foreground/10` and a soft shadow"). No shadow tokens; six raw `shadow-sm/md/lg` in source | Part. Tokenise it |
| <a id="v-3"></a>V-3 | Press: `scale 0.96`, 150ms, never when disabled | No press scale anywhere | New, and a choice: adopt it or stay still |
| <a id="v-4"></a>V-4 | Named durations per job | `--motion-fast` 120ms, `--motion-base` 200ms, `--motion-ease` | Have. See [X-2](#x-2) for the range clash |
| <a id="v-5"></a>V-5 | Never `transition: all`; animate transform, opacity, filter, colour | "Don't animate layout" is in `DESIGN.md`. Six `transition-all` in source | Part. Rule unenforced |
| <a id="v-6"></a>V-6 | No bounce | "Quiet motion" in `DESIGN.md`; no explicit ban | Part. See [X-3](#x-3) |
| <a id="v-7"></a>V-7 | Hover styles only on hover devices | Tailwind v4 does this by default | Have |
| <a id="v-8"></a>V-8 | Reduced motion: no movement, scale or blur | Six `motion-reduce` uses; security specs name it per component | Part. Not checked for every primitive |
| <a id="v-9"></a>V-9 | `tabular-nums` on changing numbers | `type-meta` is tabular; 13 uses | Have |
| <a id="v-10"></a>V-10 | `text-wrap: balance` on headings, `pretty` on paragraphs | Three `text-balance` uses; no `pretty` | Part |
| <a id="v-11"></a>V-11 | Hit area 24×24 minimum; 44 on touch | Buttons 28, 32 and 36px. Passes 24. The workspace's own a11y skill recommends 44 on touch-first surfaces | Part. See [X-10](#x-10) |
| <a id="v-12"></a>V-12 | Icon weight tracks text weight | Icons are variable-font axes; weight 300 inside secondary text | Have |
| <a id="v-13"></a>V-13 | Switch transitions off for two frames on theme change | Not present | New |
| <a id="v-14"></a>V-14 | `@starting-style` for overlay enter and exit | Not checked | New, or already inside Base UI. Check first |
| <a id="v-15"></a>V-15 | `overscroll-behavior: contain` on scrollable overlays | One use | Part |
| <a id="v-16"></a>V-16 | 16px minimum input text on iOS, to stop page zoom | Body and inputs are 14px | New, and it matters: Vale and Warpcore run on iPhone |
| <a id="v-17"></a>V-17 | Line length 45–75 characters | `type-measure` caps at 72ch; workspace says 45–75 | Have |
| <a id="v-18"></a>V-18 | Every size from a named role, on a ratio | Eight text roles stepping by about 1.2 | Have. Stricter than the sources |
| <a id="v-19"></a>V-19 | Contrast floors | APCA-first, 119 gated recipes | Have. Stricter than the sources, which use WCAG 2 ratios |

## 4. Vocabulary and schema ideas

- <a id="s-1"></a>**S-1 Unicron as a shadcn registry. New, with a limit.** A `registry.json` lets
  shadcn's MCP server search and install Unicron parts by name with no extra code. But a registry
  copies source into the consumer, and Unicron's rule is "contribution open, ownership not". So the
  registry may carry **recipes and blocks** that import `@unicron/ui`. It must not carry the
  primitives themselves ([X-8](#x-8)).
- <a id="s-2"></a>**S-2 DESIGN.md as checkable data. Have.** Unicron's `DESIGN.md` already has
  token frontmatter (colours, type, radius, spacing, motion, icons). The missing piece is a check
  that this frontmatter equals what the token build emits. Nothing ties them today, so it is a
  second copy that can drift ([G-1](#g-1)).
- <a id="s-3"></a>**S-3 A markdown page per component for agents. Part.** Framework 18 already
  bans leaving agents with HTML-only docs. shadcn shows the form: every pattern has a `.md` URL.
  Unicron's specs exist for the six security components only.
- <a id="s-4"></a>**S-4 Per-surface mode. New.** Impeccable tags each page Persuade, Operate, Read
  or Experience. Warpcore's chat is Operate; a Vale message is Read. A mode per surface gives
  density and motion defaults a stated reason.
- <a id="s-5"></a>**S-5 Named anti-patterns. Part.** Impeccable names 68. The workspace already
  keeps a `visual-failure-mode-ledger`. Add a crosswalk from their names to ours; do not start a
  second vocabulary.
- <a id="s-6"></a>**S-6 hue's schema fields. Mostly Have.** Unicron's three-tier DTCG files are
  stricter than hue's token block. Two field names are worth borrowing as documentation: an
  elevation strategy (Unicron's is "mostly flat") and a provenance flag that separates a component
  observed in a product from one that was derived.

## 5. Mechanical scripts

The ask: scripts that guide an agent and correct it during any design work. The workspace law for
this already exists in `agentic-error-correction-foundations`: correction only starts when a layer
that is **not** the authoring model can refuse. A model re-reading its own work is polish.

So each script below is deterministic, returns an exit code, and says what to do next. None asks a
model for a verdict.

**What exists already (do not rebuild):**

| Tool | Job | Home |
|---|---|---|
| `token-audit.py` | Three-tier token rules: aliases, tiers, themes, Figma parity | `09-tools/` |
| `shadcn-lint/` | Wraps `@shadcn/lint` with a tier-leakage rule and a ratchet | `09-tools/` |
| `vqa.py` | Capture, prove against a cue spec, compare, motion, interaction, planted-defect calibration | `03-skills/visual-prove-engine/` |
| `figma-bind-probe.py` | Checks Figma work is bound to library components | `09-tools/` |
| `close-out-dispatch.py` | Picks the detector for a kind of work. 19 of its rows are honest skips: design work with no machine check yet | `09-tools/` |
| `ds-source-watch.py` | Reports when an upstream spec changes | `09-tools/` |
| `dsa scan / patterns / ratchet` | Inventory, pattern candidates, a count that may not rise | `snds/dsa` |
| `lint.mjs`, `contrast.mjs`, `check.mjs` | Token tier lint, APCA contrast, token build check | `snds/unicron` |

**What is missing is the join.** Each tool has its own output and its own way to be called. An
agent has to know which to run. Nothing hands back a fix.

| Id | Script | What it does | Fit |
|---|---|---|---|
| <a id="m-1"></a>M-1 | **One findings format** | Every detector emits the same record: rule id, file, line, what was found, what was expected, the fix, a link to the rule's doc. DSA already has a suggestion-record schema; extend that | New. The keystone |
| <a id="m-2"></a>M-2 | **`dsa check`** | One command that reads a repo's gate manifest, runs every listed detector, and merges findings into the M-1 format. Exit 0 clean, 1 findings, 2 could not run. `vqa` already treats 2 as "unknown, never a pass"; keep that | New. A runner, not a new detector |
| <a id="m-3"></a>M-3 | **Gate manifest per repo** | A small file naming the design system, its token source, and the commands that check it. This is what makes "the context" a fact the script reads, not something the agent guesses | New |
| <a id="m-4"></a>M-4 | **Preflight card** | `dsa context` prints, before any design work, the resolved system, the token values in force, the roles to use, and the checks that will run. The same input gives the same card | New. The guide half |
| <a id="m-5"></a>M-5 | **Fix codemods** | For rules with one right answer, the finding carries a fix a script applies: raw duration to `--motion-*`, `transition-all` to named properties, raw shadow to a token. Each codemod is tested by running it twice and requiring no second change | New. The self-correct half |
| <a id="m-6"></a>M-6 | **Changed-files mode** | `dsa check --changed` runs the fast subset on files just edited. Any harness can call it after a write. Claude Code and Cursor each need only a thin adapter, so the logic stays portable | New. Impeccable's hooks show the pattern |
| <a id="m-7"></a>M-7 | **Finish gate** | Before an agent says "done": run the full set, at most three rounds, then stop and report what is still open. Open items need a written waiver with a reason | New. From taste-skill |
| <a id="m-8"></a>M-8 | **Planted-defect test for every rule** | A rule ships with a fixture that breaks it. If the rule does not catch its own fixture, it is not a gate. `vqa planted` and `vqa calibrate` already do this for pixels | Part. Extend to source rules |
| <a id="m-9"></a>M-9 | **Fixed-point runner** | Run a generator twice; fail on any diff. One small script, used by [G-1](#g-1) | New |
| <a id="m-10"></a>M-10 | **Spec-to-code checker** | Read a component spec's parts, states and tokens; assert the rendered component exposes exactly those. The machine form of `ds-component-spec` | New. Feeds G-3, G-4, G-8 |
| <a id="m-11"></a>M-11 | **Detectors for the skipped classes** | The 19 skip rows are the list of design work that still relies on judgment: motion sequences, type contrast on delivered glyphs, redesign comparison, and others. IA has none at all. A first IA check is cheap: lint a sitemap for depth, duplicate labels and label length | New. Mint one at a time |
| <a id="m-12"></a>M-12 | **Watch these eight sources** | Add them to `ds-source-watch.json`. AI Elements renamed several parts this year; Impeccable ships often | Part. New entries in an existing tool |

**Order matters.** M-1 and M-3 first, because M-2, M-4, M-6 and M-7 are all thin once the format
and manifest exist. M-5 next, because a fix the script applies is worth more than one it describes.

**Where they live.** DSA, per the standing decision that every design-system detection piece lives
there so any system can consume it. The workspace keeps the law and the dispatch table. Product
repos keep their manifest.

**What these scripts must not become.** A second critic model, a wizard that walks props, or a
per-project `prove_*.py` with a hard-coded pass. `agent-output-rails` already refuses all three.

## 6. Structural gates

"Idempotent" here means two things. Running a step twice changes nothing the second time. And a
component's output depends only on its props and the tokens of the context it sits in.

### 6.1 In `snds/unicron` CI

CI today runs: token build, typecheck, oxlint, token lint, build, tests, DSA ratchet, pack dry-run.

| Id | Gate | Fit |
|---|---|---|
| <a id="g-1"></a>G-1 | **Fixed-point builds.** Run `tokens:build`, `regen` and `dsa scan` twice; fail on a diff. Also assert `DESIGN.md` frontmatter equals the token build (S-2) | New |
| <a id="g-2"></a>G-2 | **No orphan selectors, no undefined variables.** Every `data-[…]` variant in a class string must be emitted by its primitive in some state. Every `var(--x)` must resolve. This bug class has shipped twice: `data-horizontal` matched nothing (0.10.0); `data-selected="false"` highlighted every item (0.11.1) | New |
| <a id="g-3"></a>G-3 | **Token footprint.** A component declares the tokens it reads. A test compares that list with what it resolves when rendered. This is what makes it safe in any consumer: context can only reach it through the listed tokens | New |
| <a id="g-4"></a>G-4 | **State matrix as data.** Render component × state × light and dark × direction × reduced motion. Store computed styles as sorted JSON. The diff must be empty unless a changeset says otherwise. Contrast pairs can then be derived from the matrix, not listed by hand | New. `ds-component-spec` already asks for the matrix on paper; DSA reads source and `vqa` reads pixels, and this is the layer between |
| <a id="g-5"></a>G-5 | **Literal bans beyond colour.** Token lint bans colour literals. Extend to durations, easings and shadows, plus V-5 and V-15 | Part. The docs state the rule; lint does not hold it |
| <a id="g-6"></a>G-6 | **Use the workspace's `shadcn-lint` here.** Unicron runs oxlint and its own token lint. It does not run `lint:ds`, the wrapper built for shadcn-bound repos | Part. Check whether the overlay fits before adding rules elsewhere |

### 6.2 For the chat layer

All **New**; they arrive with the components.

- <a id="g-7"></a>**G-7 Chunking invariance.** Feed the same recorded reply in one chunk and in
  many. The final DOM must be equal.
- <a id="g-8"></a>**G-8 Exhaustive states.** The §2.4 enum is a closed union. Each member needs a
  fixture; a `never` check fails the build when one is added without it.
- <a id="g-9"></a>**G-9 Allowlist rendering.** A generated component name outside the catalogue
  renders the fallback and logs it (K-6).
- <a id="g-10"></a>**G-10 Scroll and focus tests.** K-1 and K-2 as tests. `vqa interact` already
  verifies declared action effects between captures; use it.

### 6.3 Around the agents

| Id | Gate | Fit |
|---|---|---|
| <a id="g-11"></a>G-11 | **Baseline, then only new findings.** | Have. This is the DSA ratchet and `shadcn-lint`'s `baseline.json` |
| <a id="g-12"></a>G-12 | **Protected constraint files.** Token files, `DESIGN.md` and installed `@unicron/*` sources are read-only to a feature task. CI fails a PR that changes them without a promotion label | New. `CODEOWNERS` covers people; this covers agents |
| <a id="g-13"></a>G-13 | **Waivers as a file with reasons.** | Part. Unicron's contrast waivers were prose; the ratchet could refuse new ones if they were data |
| <a id="g-14"></a>G-14 | **Impeccable `detect` in consumer CI, advisory.** Emits JSON; exits 0, 2 or 1. Its four drift rules read `DESIGN.md`, which Unicron already has | New, but it needs the §7 exceptions recorded first or it will flag Unicron's own choices. Confirm its rule list and JSON shape before wiring |
| <a id="g-15"></a>G-15 | **Isolation when scoring the docs.** | Have. `agent-output-rails` law 1. Every style skill surveyed here counts as assistance |

## 7. Where the sources clash with what exists

| Id | Clash | Who wins, and what to do |
|---|---|---|
| <a id="x-1"></a>X-1 | **Font.** Unicron uses Inter for everything. Impeccable flags Inter as overused and flags one font for everything. taste-skill and hue ban it | Unicron. It is a utility app system that defers to the platform. Record the exception in the detector's ignore list |
| <a id="x-2"></a>X-2 | **Durations.** Unicron: 120 and 200ms. Krehel: 150ms feedback, 300ms entrances. Impeccable: up to 500ms for overlays. The workspace's own `motion-principles`: 250–350ms for a sheet | Unicron, for now. It sits at the fast end, which fits tools used all day. But note it is faster than the workspace skill says a sheet should be. Worth one look on a real sheet |
| <a id="x-3"></a>X-3 | **Bounce.** Krehel, Impeccable and taste-skill ban it. `motion-principles` allows about 10% overshoot in enterprise UI | Both stand. The skill is general; Unicron may be stricter. Say so in `DESIGN.md` so the skill's allowance is not read as Unicron's |
| <a id="x-4"></a>X-4 | **Small text.** Unicron body is 14px, meta 12px, overline 11px. The sources set a 16px body floor and flag text under 12–13px | Unicron, on evidence: every pair is APCA-gated. Record the exception. V-16 is the one part to accept |
| <a id="x-5"></a>X-5 | **A model reviewing screenshots as the gate** (TasteCode review and repair, hue's self-review) | The workspace. Same-model critique is not a prove-gate. `vqa judge` allows a cross-model read for intent only, never for the literal verdict |
| <a id="x-6"></a>X-6 | **Generating a design system** (hue's whole purpose) | The workspace. Framework 18: do not generate a design system when one exists |
| <a id="x-7"></a>X-7 | **A consumer importing a chat library directly** (Warpcore using `@assistant-ui/react`) | The workspace. Framework 18: a product repo must not name a design system's private libraries. If assistant-ui is used at all, it sits behind `@unicron/ui` |
| <a id="x-8"></a>X-8 | **Copy-in distribution** (shadcn registry, assistant-ui elements) | Unicron. A copied primitive is a fork. Registry for recipes only (S-1) |
| <a id="x-9"></a>X-9 | **Unicron against its own docs.** `docs/02-tokens.md` says components never use a raw duration. Source has `duration-100` ×3, `duration-150`, `duration-200` ×2, `duration-1000` ×3, and `transition-all` ×6 | The docs. Fix in source, then G-5 holds the line. Some of the 1000ms uses may be countdown rings; check each |
| <a id="x-10"></a>X-10 | **Touch targets.** Unicron's default button is 32px. The workspace's a11y skill recommends 44px where touch is primary. Vale is mobile-first | Open. This is a clash between two things we own, not with a source. Needs a decision: a touch density, or a larger hit area on coarse pointers |
| <a id="x-11"></a>X-11 | **Overline labels.** Unicron has `type-overline`, "a short label above what it names". Impeccable bans an eyebrow above a heading. taste-skill bans tracked caps labels | Unicron. The ban targets marketing heroes. A group label in an app is a different job. Record the exception |

## 8. designeer.xyz evaluation

- **What it is.** A catalogue run by one person (Dhruv Jaradi): resources, tools, inspiration,
  portfolios. He says every listing is reviewed by hand. Featured placement is sold at $49 a week
  and labelled.
- **Quality.** Mixed. About 206 resources, but only 24 show a description in the page source. No
  licence, price or tags in the list. Near-duplicates are common. One sponsor is also a listed
  resource. One sponsor sells research peptides.
- **The link you sent.** The `category` and `pricing=free` filters did not change what the server
  returned, so I could not confirm which entries are free. The filter probably runs in the browser.
- **Verdict.** Good for finding things. Not evidence that a thing is good, maintained or licensed.

Shortlist worth a look, by what it would feed:

| For | Entries |
|---|---|
| Primitives on Unicron's stack | Base UI (already the base), coss ui, Kibo UI |
| Chat components | Prompt Kit, plus `agentcn`, `mcpcn` and `termcn` (names only; not read) |
| Naming and anatomy cross-checks | Component Gallery |
| Motion | Motion Primitives, NumberFlow, Easing Wizard, Transitions |
| Colour and contrast | OKLCH, Huetone, APCA, Ramps, Atmos |
| Type | Utopia, Wakamai Fondue, Fontsource |

None of the AI tools it lists adds anything the other seven sources do not cover.

## 9. Cautions

- **Do not install these skills blind.** taste-skill registers a Stop hook and launches headless
  Chrome. Krehel's `afk` writes branches while you are away. Impeccable's live mode can run an
  agent with permissions bypassed; the workspace already uses it, deliberately, through `/qa`.
- **Licences not verified:** assistant-ui and shadcn AI Elements. Unicron is Apache-2.0 and public.
- **Style skills disagree with each other.** Loading several gives an agent contradicting numbers.
  Unicron's `DESIGN.md` and tokens stay the only source of values. Doctrine precedence already
  ranks workspace frameworks above plugins.
- **Fast-moving sources.** Impeccable released v4.8.2 on the survey date. Re-read before building.

## 10. Not verified

- AI Elements: 15 of 21 pattern pages, and how it uses theme variables.
- assistant-ui: thread list, modal, error and queue primitives; persistence and model adapters.
- Impeccable: the full rule-id list, the JSON output shape, touch-target numbers.
- jakub.kr: 12 of 15 skills read from descriptions only, including `state-machine` and `break`.
- taste-skill: the scripts themselves; the older dial-driven skills.
- TasteCode: the scanner's code. hue: `validate.mjs` and the second half of its skill.
- designeer.xyz: pricing of any entry.
- Unicron: whether Base UI already covers V-14; whether `shadcn-lint` fits as is (G-6); what each
  `duration-1000` is for (X-9).
- Workspace: I read the heads of the matched notes and skills, not every design skill in full.
  A value in a skill I did not open could add to §7.

## 11. Proposed next steps

Nothing here is started. Each needs Sean's go-ahead and lands through the owning repo's normal PRs.

1. <a id="n-1"></a>**N-1** Fix X-9 in Unicron and add G-5, so the system matches its own docs.
2. <a id="n-2"></a>**N-2** Define the findings format and gate manifest (M-1, M-3) in DSA.
3. <a id="n-3"></a>**N-3** Add G-1 and G-2 to Unicron CI. Both are small.
4. <a id="n-4"></a>**N-4** Write the chat-layer spec: C-1 to C-14, the §2.4 enum, K-1 to K-6.
5. <a id="n-5"></a>**N-5** Decide the chat runtime for Warpcore: Unicron-owned state, or
   assistant-ui behind `@unicron/ui`. Sean's call. I would start with Unicron-owned state.
6. <a id="n-6"></a>**N-6** Decide X-10 (touch targets) and V-3 (press scale).
7. <a id="n-7"></a>**N-7** Build `dsa check`, `dsa context` and the first three codemods (M-2,
   M-4, M-5).
8. <a id="n-8"></a>**N-8** Build the state matrix (G-4), then G-3 on top.
9. <a id="n-9"></a>**N-9** Record the X-1, X-4 and X-11 exceptions, then trial G-14 in one
   consumer, advisory only.
10. <a id="n-10"></a>**N-10** Workspace upkeep: add the eight sources to source-watch (M-12), add
    the anti-pattern crosswalk (S-5), and note in `motion-principles` that a system may be
    stricter than its overshoot allowance (X-3).
11. <a id="n-11"></a>**N-11** Build the composition census (A-4) and run it on a first exemplar
    set (A-5).
12. <a id="n-12"></a>**N-12** Set up the LCARS and Legion litmus tests (A-9) before trusting any
    aesthetic tool or script with a verdict.

## 12. Making aesthetic decisions more reliable

Added 2026-11-09 after Sean's follow-up. His concern: the workspace is strong on theory (process,
type, colour) and weakest on the **mix and application** of it, and on advanced UI work.

None of the sources makes a model "have taste". The ones that work turn aesthetic choices into
things that can be written down, narrowed and checked. Mixing is a problem of choosing between
valid options and keeping the choices consistent with each other, so that is where these help.

| Id | Idea | From | Fit |
|---|---|---|---|
| <a id="a-1"></a>A-1 | **Commit to a direction before pixels, as data.** Five to seven principles that a screenshot can prove false, plus a short list of "No…" rules. "One accent per surface" can be checked later; "clean and modern" cannot | hue, TasteCode, Impeccable `shape` | Part. `DESIGN.md` has do's and don'ts; not all are checkable |
| <a id="a-2"></a>A-2 | **Pick from small closed sets.** Choose a bundle known to go together, with a table of banned pairings. For app UI: surface mode (Operate, Read, Persuade), density, elevation style, motion character | taste-skill's "deals", hue's pairing matrix | New |
| <a id="a-3"></a>A-3 | **Encode relations, not only values.** Outer radius = inner + padding. Icon weight follows text weight. Shadow or border, declared once. A relation is the mix made explicit | Krehel | Part. Unicron does this for ink levels and type steps |
| <a id="a-4"></a>A-4 | **Composition census.** Count, on the rendered screen: distinct sizes, weights, radii and colours; accent area; emphasis levels; nesting depth; filled buttons per view; spacing variety. Catches a muddy mix even when every value is on-token | Impeccable and taste-skill budgets | New. Sits on the state matrix (G-4) and `vqa perceive` |
| <a id="a-5"></a>A-5 | **Calibrate against screens Sean picks.** Run the census on a small exemplar set per surface mode. The measured ranges become the norm. This yields his taste as numbers, not a stranger's landing-page taste | TasteCode's cited references | New |
| <a id="a-6"></a>A-6 | **Bounded variants, then a recorded pick.** Vary one named axis, measure each, Sean chooses, the choice is stored. The workspace's own research says extra samples beat a model revising itself | Krehel `variant`, Impeccable `generate` | New. The record of picks is the new part |
| <a id="a-7"></a>A-7 | **A subtract pass.** Remove before adding | Impeccable `distill`, `quieter` | Have, through `/qa` |
| <a id="a-8"></a>A-8 | **Stress with real content.** Long names, empty lists, dense data. Much weak design is fine design holding the wrong content | Krehel `break` | Part. Same render as G-4 |

<a id="a-9"></a>**A-9 Litmus tests: LCARS and Legion** (Sean, 2026-11-09). Both projects hold a
full aesthetic reference, and both sit far from the look a model produces by default. That makes
them a fair test for any aesthetic tool, skill or script before it is trusted. They test two
different things:

- **LCARS is the known-answer test.** It has a measured reference library, cue specs that
  `vqa prove` scores, and a pack catalogue. Its project law already says "looks better" and
  "captures the vibe" are not done. A tool passes if its output scores against the cues, and if
  its checks flag planted defects in a correct LCARS screen. A tool that calls correct LCARS
  "wrong" because it breaks generic rules (colour blocks, caps labels, pill shapes) has shown that
  it encodes one house style, not judgment. Run with assistance off, per the isolation law.
- **Legion is the direction test.** It has stated pillars (clean NASA-industrial hard sci-fi) and
  named film references, not a pixel answer. A tool passes if it can hold that direction across
  several screens without sliding back to the default look, and if A-1's falsifiable principles
  can be written for it at all.

Two cautions. First, a litmus only means something if it can fail, so each needs a planted-defect
case (M-8). Second, neither is an app UI. Passing both shows the apparatus can follow a direction
that is not its own. It does not show the result is good for Vale or Warpcore; A-5's exemplar set
does that job.

### 12.1 Built 2026-11-09: the census and both litmus tests

A-4 and A-9 now exist as a command in the visual prove engine, `vqa census`
(`03-skills/visual-prove-engine/scripts/census.py`). It lives there, not in DSA, because it reads
pixels and reuses the engine's region inventory. The DOM-level counts (type sizes, radii from
computed styles) still belong with the state matrix (G-4) and are not built.

- **What it counts.** Chromatic share, hue families, distinct colours, tone levels, density, empty
  space, left-right and top-bottom balance, how much area the five largest shapes hold, and shared
  left edges. Corner radii are reported but never fail a screen: that estimate has no
  planted-defect proof yet.
- **Profiles.** `--profile-from` turns exemplar screens into bands. `--against` checks a screen
  and returns each miss with a plain fix. A profile can also be written by hand from a stated
  direction, carrying only what the direction states.
- **Self-test: 9 of 9.** Four planted defects caught by the rule that names them, two clean
  variants pass, same pixels give the same bytes, and a double-size copy still passes.
- **LCARS litmus: holds, 10 of 10** on this machine (7 of 7 from vault files alone). The clean
  reference sits within. Hue rotation, desaturation and a light ground are each caught by the
  right rule. Unicron, Synapse and Legion screens all sit outside.
- **Legion litmus: holds, 4 of 4.** Two Legion builds keep to the stated hue set; a hue-rotated
  copy of each is caught. Its images are machine-local, so on another machine it reports unknown.

What the first run taught:

- **LCARS has one composed exemplar, not four.** `_t30s` is the same frame as the reference;
  `_t2s` and `_t12s` are boot frames. The profile is tolerance around a single screen until more
  composed LCARS screens are added.
- **The census gives an independent read on builds.** Both LCARS builds sit outside the
  reference's profile: v4 has less drawn area and less colour; v3 has fewer distinct colours and
  looser edge alignment. Both already score Partial under `prove`, so the two methods agree.
- **App screens expose a limit.** On the Unicron playground the off-white page ground reads as one
  huge shape. The census needs a ground-layer rule before an app profile means much.
- **Legion's test is thin.** The pillars state hues and little else that pixels can check.
  "Material honesty" and "industrial scale" have no detector. A real Legion profile needs
  reference frames Sean picks.
- **Not done:** the half of A-9 that runs an outside tool (such as Impeccable's detector) on
  correct LCARS to see whether it wrongly objects. That needs the LCARS app checkout and a
  download.

### 12.2 Full-resolution pass over Sean's reference libraries (2026-11-09)

Sean pointed at his LCARS and Legion reference folders and asked that every image be judged at
full resolution, because fidelity lives in the details. The first pass had used thumbnails and a
census that shrinks every image to 1280 pixels wide.

**What was done**

- Every still was viewed whole and then in three crops at native pixel size: 102 LCARS, 29
  curated Legion, and 24 sampled video frames (the other 625 are consecutive frames of two
  videos). About 450 crops. Notes per image: line weights, corners, gaps, type, where the accent
  is spent, flaws.
- The census gained a **detail layer** read from source pixels, never scaled: the commonest thin
  stroke and small gap, how consistent each is, edge crispness, and fill cleanliness. Self-test
  13 of 13, with blur, grain and thicker strokes each caught by the rule that names it.
- One reviewer's image viewer failed on five images and it wrote notes anyway. It reported this
  itself. Those five were discarded and re-reviewed with a rule to record "not seen" on failure.

**What changed from the thumbnail pass**

- **49 "Picard-era screens" became 26 independent designs.** Nine files were the same art at
  another size, four carry a card margin or bezel, and the rest were alert states, idle variants
  or device formats. One design must count once.
- **The LCARS folder is several families.** Detail and results:
  [reference-library/README.md](../20-lcars-generative-interface/docs/reference-library/README.md).
  The Picard-era family is tight: one slate-blue lead hue, a warm accent on a median 2.5% of the
  screen in all 26, hairlines of 1 or 2 source pixels. Classic TNG is not tight: five screens,
  six hue families.
- **The Legion references serve different layers** (interface chrome, tactical map, strategic
  map, 3D world, backdrop), each with its own colour behaviour. One Legion profile would be
  wrong. The written pillars' hue list (blue, orange, yellow) fits the 3D renders. The interface
  references are mostly hue-free with a red, teal or cyan signal. Five of them are photographed
  or blurred and cannot be measured: mood, not specification.
- **The census cannot see what the reviewers saw.** Shared row heights and gaps inside a group,
  label text at a steady 0.43 to 0.46 of its cell, long edges drifting 2 to 5 pixels, a sharp
  frame around soft artwork, two or three reds with no rule.

**Three rulings from Sean that shape what comes next**

1. **Detail at full resolution is the point.** Done for viewing and for four measures; not done
   for relations.
2. **Grid and spatial tooling must not be tied to LCARS.** It measures general relations: how
   content fits its container, alignment within a local context, shared modules, neighbour
   relations. It reports geometric and optical readings side by side, and judges consistency
   within a context, not absolute values. What a family expects lives in its profile, as data.
3. **A reference shows the look, not the meaning.** Some colour is meaningful (alert states),
   some is aesthetic direction, some is arbitrary (much classic TNG) and would need homogenising
   in real software. The tool cannot tell these apart. Profiles hold the aesthetic envelope only;
   meaning goes in a colour-role decision record that a person writes. The tool may point at
   candidates, such as colour that changes between like elements with no state change.

**Not built**

- <a id="a-10"></a>**A-10 Relations layer** (built the same day; see §12.3). Per ruling 2, with a planted-defect test per
  relation and a run on four unlike things (an LCARS screen, a Legion linework screen, a Unicron
  app screen, a document page).
- <a id="a-11"></a>**A-11 Colour-role record and its check.** Per ruling 3: same state, same
  colour; one colour, one meaning. Modes (default, yellow alert, red alert) as separate palettes.
- <a id="a-12"></a>**A-12 Per-region measurement.** Sharpness and noise by region, and cropping
  a file to its screen before whole-image numbers.
- Legion layer profiles. Too few clean, measurable references per layer today.

### 12.3 Relations layer built (2026-11-09)

A-10 exists: `03-skills/visual-prove-engine/scripts/relations.py`, reached through `vqa census`.

**It is not tied to any system.** The code sees three things: elements (shapes, and runs of
small marks in a row, which is how text reads), containers (a shape with something inside,
filled or outlined) and neighbours. It has no word for a bar, a pill or a header.

**What it measures, on source pixels**

| Relation | Numbers |
|---|---|
| Fit | Share of the container's local thickness the content takes; share of content that sits centred; the usual offset and its spread; the ink's centre of weight beside the geometric centre |
| Alignment | Share of edges on a line a neighbour also uses; share that sit a few pixels off a close neighbour's line (the near miss) |
| Module | Share of row or column neighbours with the same size; how often gaps repeat |
| Beside | For a run next to a shape in its row: run height against the shape's thickness where they meet; share flush top and bottom |

"Local thickness" answers Sean's curve-bar point in general form: a stepped or L-shaped container
is read at the arm the content sits in, not at its bounding box.

**Proof**

- Self-test 22 of 22. Eight relation defects planted on a neutral scene of buttons, outlined
  boxes and a table, each caught by its own measure. One intent case: move every label 4 pixels
  low and the median moves while the spread stays at zero, so a consistent offset reads as
  intent, not error.
- Runs unchanged on eight unlike screens: Picard-era and classic LCARS, two Legion linework
  pieces, the Unicron playground, a Synapse screen, a typeset document page, a Legion game build.
  Under 3 seconds each.
- On the real LCARS northstar, shifting alternate bands 3 pixels sideways is caught by the
  near-miss measure. All three litmus files hold.

**Sean's observation about header text and bars, measured**

Across 26 Picard-era and 5 classic screens:

- **Text beside a shape in the same row is the shape's height.** Median run height against
  shape thickness: 0.97 Picard-era, 1.04 in alert states, 1.22 classic. It is flush top and
  bottom in a median 59% of cases on classic screens and 33% on Picard-era ones.
- **Text inside a cell is about half the cell.** Picard-era median 0.48; 42% of 2,960 measured
  fits fall between 0.4 and 0.5. Classic screens cluster at 0.5 to 0.6 and 0.7 to 0.8.

So the observation holds for a header sitting in line with a bar, and not for a label inside a
cell. They are two different relations, and my first single reading (0.56) was the second kind.

**What the first run taught**

- **Relations are local, as Sean said.** Across 26 different layouts the ranges are too wide to
  discriminate (near-miss share 0.07 to 0.60). Against one reference they are sharp. So a family
  profile records relation bands but checks composition and detail by default; a
  single-reference profile checks all three.
- **Near misses must be judged against the closest few neighbours.** Against everything within
  reach, a dense screen always has something a few pixels off by chance.
- **Both LCARS builds differ from their reference in relations.** For example, text beside
  shapes is full height in the builds and about half in the reference. The reference is a soft
  video capture, so this needs a look by eye before it is called a defect.

**Not done**

- Optical corrections beyond ink weight: overshoot of round shapes, gaps judged by visible space.
- Rotated text. Relations inside photographs.
- Colour-role record (A-11): drafted for LCARS as [ADR-002](../20-lcars-generative-interface/docs/adr/ADR-002-colour-roles.md), nine rulings open, no check built. Per-region measurement (A-12) is still open.

**The limit.** These methods verify coherence and catch known failures. They do not verify
beauty. The choice between two coherent options stays Sean's. A-5 and A-6 matter most because they
capture his choices so they repeat.
