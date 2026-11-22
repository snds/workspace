# ADR-002 — Colour roles: what each colour means

Date: 2026-11-09
Status: **draft for Sean's ruling.** Nothing here is decided. Every numbered ruling in §5 is open.
Drafted by: Claude Fable 5 · Claude Code · Personal MBP

## Context

Sean, 2026-11-09: LCARS is illustrative, but real software needs colour to mean something. Some
colour use is not arbitrary (red alert, yellow alert, default). Some is aesthetic direction. The
original TNG panels carry a good deal of arbitrary colour that would have to be homogenised in a
real product while keeping the look. That choice needs judgement, not a pixel count.

So this record separates three things a reference cannot separate for us:

| Kind | Meaning | Must be |
|---|---|---|
| Meaningful | The colour carries state or identity | Exact and consistent |
| Aesthetic | The colour is part of the look | Inside the family's measured envelope |
| Arbitrary | The colour varies for interest, as on a prop | Homogenised, or given a job |

**Scope.** Generative and product surfaces. The Literal northstar keeps its measured fills
([ADR-001](ADR-001-sys47-measured-fills.md)); nothing here changes its cue matrix.

## 1. Evidence

Three sources. None of them decides anything.

**1.1 The reference library** ([reference-library/README.md](../reference-library/README.md)):
102 stills reviewed in native-size crops, 26 independent Picard-era designs measured.

- One slate ramp leads: four tonal steps, a median 83% of the coloured area.
- A warm accent appears in all 26, on a median 2.5% of the screen. Reviewers put it at about one
  cell per group, between 1 in 6 and 1 in 8.
- 13 screens use exactly one warm colour, 10 use two, 1 uses three, 2 use none at a countable
  size. Reviewers saw "two or three reds with no clear rule" independently in two batches.
- The warm colours match a published palette almost exactly: `#E7442A` in 14 screens and
  `#FF6753` in 13 (within a colour difference of about 1). `#FF977B` appears in 3.
- A cool data colour (`#37A6D1`, `#2A7193`) appears in 17 of 26, on schematics, healthy status,
  meter fills and the word "ONLINE". Nine screens use none.
- The three alert-state screens keep the layout and recolour existing parts. Two drain the frame
  to greys and spend one red on keylines, the headline and the emblem. Cool data colour drops
  out of all three.
- The strongest screens give each colour one job. One classic screen holds "flat fills mean
  structure, gradients mean energy" without exception.
- Classic TNG and Voyager: five screens, six hue families between them. Hue changes between
  like elements with no state change.

**1.2 What reviewers saw the warm accent spent on.** This is where meaning and look collide:

| Use | Seen on | Kind (my reading) |
|---|---|---|
| One cell per group needing attention; alert rows; damaged sections | Most screens | Meaningful |
| Selected item; active wedge of a dial | Several | Meaningful, but a different meaning |
| Screen titles and section headings | At least four | Aesthetic, and it collides with the two above |
| Outlined value boxes, leader lines, callouts | Many | Aesthetic |
| A ship's outline; routing lines | Several | Aesthetic |

**1.3 The pack's own tokens** (`src/constitution/tokens.ts`, roles `frame`, `action`, `data`,
`alert`, `neutral`, `ink`):

- `frame.amber` and `action.amber` are the same value (`#FFCC66`). Structure and control cannot
  be told apart in amber.
- `frame.mauve` and `action.mauve` differ by a colour difference of 4.5: nearly identical.
- There is one alert token, `alert.orange` (`#FFCC33`), in the same hue as the amber frame.
  There is no separate caution and critical, and no token for attention or selection.
- Hue lives in the token name (`.mauve`, `.amber`, `.bluegrey`) with no stated meaning. The
  arbitrary variety of the classic panels is built into the names.
- The token comment says the palette is "TNG peach/mauve + Picard cool greys". The reference
  library is mostly Picard-era slate. The two have not been reconciled.

## 2. Proposed principle

A colour has one job, and a job has one colour, within a mode. Where the references vary colour
with no reason, the product does not copy the variation: it either gives the variation a job or
removes it. Tonal steps inside one hue stay free for hierarchy. The existing spec rule stands:
colour is never the only channel for status.

## 3. Proposed roles

Era-neutral. Each role says what a colour is *for*. Which palette fills them is ruling R-1.

| Role | Job | Reference behaviour it comes from |
|---|---|---|
| `ground` | The field everything sits on | Black in every screen |
| `structure` | Frames, rails, inactive cells. Tone steps show hierarchy; they carry no state | The slate ramp, four steps |
| `control` | Things that can be pressed, at rest | Pills and cells in mid tones |
| `selected` | The one chosen item in a group | One screen brightens an existing band; others use the accent |
| `data` | Measurement, schematics, nominal status | The cool blues |
| `attention` | The one item in a group that needs the eye, in normal operation | Warm accent at about 1 in 6 to 8 |
| `caution` | Yellow alert | Not evidenced in the library |
| `critical` | Red alert | Red on keylines, headline, emblem; frame drained to grey |
| `title` | Names the screen or subject | White, peach or the accent, inconsistently |
| `ink.onFill`, `ink.onGround` | Text | Label ink flips dark or light with the fill's brightness |
| `variety` | Passive density with no meaning (the existing `chrome.aesthetic` group) | Stepped bars, hairlines, classic hue variety |

Two of these are new against today's tokens (`attention`, `selected`), `alert` splits in two, and
`variety` gives the arbitrary colour a named, fenced home.

## 4. Proposed modes

A mode rebinds roles. It never moves layout.

| Mode | What changes |
|---|---|
| Default | As §3 |
| Yellow alert | `caution` takes the keylines and the headline. Everything else holds |
| Red alert | `critical` takes keylines, headline and emblem. `structure` drains to greys. `data` recedes |

The red-alert row follows the three reference screens. The yellow-alert row is my inference from
it; there is no reference for it.

## 5. Open rulings

Each needs Sean. My recommendation is given where I have one, with the reason.

- <a id="r-1"></a>**R-1 Which palette is the pack's.** Classic Okuda families (today's tokens),
  Picard-era slate (most of the reference library), or both as themes over the same roles.
  *Recommendation:* both, as themes over one role set. The roles are what must not vary.
- <a id="r-2"></a>**R-2 Is the warm accent "attention" or "alert"?** The references use it for
  both, which is the main collision. *Recommendation:* two values, two jobs. The lighter
  `#FF6753` for `attention` in normal operation; the stronger `#E7442A` only for `critical`. The
  references already hold both values; they just do not assign them.
- <a id="r-3"></a>**R-3 May titles use the accent hue?** Four reference screens do.
  *Recommendation:* no. A title in the alert hue trains the eye to ignore it. Titles take a
  neutral or their own role.
- <a id="r-4"></a>**R-4 Is the cool blue `data`?** Seventeen screens use it that way.
  *Recommendation:* yes, and it means nominal, so it leaves the screen in red alert as the
  references show.
- <a id="r-5"></a>**R-5 How to homogenise classic hue variety.** Three options: (a) one hue per
  role, tone for hierarchy; (b) hue names the content group, so `frame.spine`, `support.bay` and
  the rest each own a hue; (c) keep variety but fence it into the `variety` role, seeded and
  meaningless by rule. *Recommendation:* (a) for anything interactive or stateful, (c) for
  passive chrome. I would not pick (b) without seeing it: it gives hue a job, but a classic
  screen has more hues than content groups.
- <a id="r-6"></a>**R-6 Fix the token collisions in §1.3.** `frame.amber` equals `action.amber`;
  the two mauves are 4.5 apart; the one alert sits in the frame's hue. *Recommendation:* fix
  regardless of the other rulings. A control must be distinguishable from structure.
  **Status 2026-11-09: Sean said fix it. Two of three parts are changed, staged and not yet
  committed**, on branch `fix/token-collisions` of the app repo (a separate checkout at
  `~/Projects/lcars-r6-token-collisions`). A workspace guard refused the commit until the repo
  is confirmed as personal from a plain terminal.
  - `action.amber` `#FFCC66` → `#FFDA8A`: 13.9 from `frame.amber`, Lc 86.9 under dark ink.
  - `action.mauve` `#F0C0D8` → `#F4BCEA`: 13.3 from `frame.mauve`, Lc 77.2.
  - New gate: every light fill at least 12 (CIE76) from every other, and dark ink clears the
    body-label floors on every light fill. 67 tests pass; lint clean.
  - **The values are Claude's pick and are easy to change.** The fills sit in a narrow band
    because dark ink must clear Lc 75, so the room to move is small: a darker, richer control
    fails the floor, and the most colourful legal options are garish. These two are lighter or
    slightly pinker tints of the same family.
  - **Not changed:** `alert.orange` still shares the amber frame's hue (19.8 away, so it passes
    the gate). Moving its hue is R-2 and R-9, which are open.
  - **Not verified by eye.** No capture was taken. The Literal surface uses its own measured
    values, so it should not move, but that was not proved.
  - Found in passing: `alert.orange` is used as a plain gauge colour for healthy readings in
    `idle-demo.ts` ("Shields 100", "Neural 88"). That is the arbitrary use this record is about.
- <a id="r-7"></a>**R-7 How selection shows.** A brightness step on the same hue, or a colour.
  *Recommendation:* brightness, so selection can never be read as attention.
- <a id="r-8"></a>**R-8 The accent budget.** The references hold a median 2.5% of the screen and
  about one cell per group. Adopt as a default-mode limit, or leave to judgement?
  *Recommendation:* adopt as an advisory range, not a hard gate. It is an observation of taste,
  not a safety rule.
- <a id="r-9"></a>**R-9 Yellow alert.** No reference exists. Sean supplies one, or §4's
  inference stands until one does.

## 6. What would enforce it, once ruled

Not built. These follow from the rulings; none can be written before them.

- One role, one colour, per mode. One colour, one role. A check on the token file.
- No role colour outside its role in a rendered screen, where the scene description names roles.
- The `critical` hue absent from default mode. The census can already count a hue's area.
- `variety` colours never on an interactive or stateful element.
- Label ink chosen by fill brightness, checked by the existing contrast gate.

## 7. Limits of this draft

- The classification in §1.2 is my reading of reviewers' notes. Sean may read the same screens
  differently, and his reading wins.
- The reference library is fan-made and production art mixed. None of it was designed as
  working software, so "what a colour meant" there is partly my inference.
- The measured colour counts cluster colours at a fixed tolerance on a scaled copy. A subtle
  third red could be merged into its neighbour.
- Nothing here has been tried on a build.
