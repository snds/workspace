---
title: Unicron — Figma tokens (variables and text styles)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Unicron — Figma tokens

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13. Read from the Figma file, nothing was changed there._

**Source:** [Unicron explorations](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7) (file key `ibZp32eAXdv9lPID6AMSF7`).
**Machine-readable twin:** [figma-tokens.json](figma-tokens.json) holds every value below, plus variable ids, scopes and OKLCH.
**Decisions behind these values:** [design-direction-2026-11.md](../design-direction-2026-11.md).
**Components that use them:** [figma-components.md](figma-components.md).

## 1. What is in the file

| Thing | Count |
|---|---|
| Variable collections | 3 |
| Variables | 172 (128 primitives + 21 theme roles + 23 space, radius and size) |
| Theme modes | 8 (`<app> / graphite` and `<app> / stone` for four apps) |
| Text styles | 23 |
| Effect, paint and grid styles | 0 |

Facts that hold for every variable:

- All three collections are local to this file. None is published from a library.
- No variable has code syntax set, so Figma gives no hint for the code name. The code name is the implementer's choice.
- No variable is hidden from publishing.
- An alias (one variable pointing at another) is never more than one hop: a theme role points at a primitive, and the primitive holds the color.
- Figma stores colors as sRGB. The OKLCH numbers here are computed from the hex, they are not stored in Figma.

## 2. The three collections

| Collection | Id | Modes | Variables | What it is for |
|---|---|---|---|---|
| `Unicron / Primitives` | `VariableCollectionId:5:2` | 1 (`Value`) | 128 colors | The raw palette. One color per app, per neutral scheme, per slot. Every primitive has an empty scope list, so it never shows in a Figma property picker. Nothing binds to a primitive directly. |
| `Unicron / Theme` | `VariableCollectionId:5:123` | 8 | 21 colors | The roles that components bind to. 16 roles alias a primitive in each mode. 5 roles (`critical/*`, `surface/scrim`) hold a literal color in each mode. Default mode: `warpcore / graphite`. |
| `Unicron / Space` | `VariableCollectionId:7:11` | 1 (`Default`) | 23 numbers | Spacing (18), corner radius (3) and control size (2). The name says "Space" but radius and size live here too. |

### Theme modes

| Mode id | Mode name | App | Scheme |
|---|---|---|---|
| `5:1` | `warpcore / graphite` (default) | Warpcore | dark |
| `5:2` | `warpcore / stone` | Warpcore | light |
| `5:3` | `vale / graphite` | Vale | dark |
| `5:4` | `vale / stone` | Vale | light |
| `5:5` | `lockdown / graphite` | Lockdown | dark |
| `5:6` | `lockdown / stone` | Lockdown | light |
| `5:7` | `synapse / graphite` | Synapse | dark |
| `5:8` | `synapse / stone` | Synapse | light |

A screen frame sets the mode. Component variants never set one. One mode is one app in one scheme, so app and scheme cannot be switched separately in Figma. In code they can be two separate switches (app identity, light or dark), because the values split cleanly that way (see section 7).

## 3. Theme roles

### What each role is for

The "Scopes" column is where Figma lets the variable be picked. It shows the intended use.

| Role | Variable id | Scopes | Use (as bound in the components) |
|---|---|---|---|
| `surface/ground` | `5:124` | frame fill, shape fill | Page background. Also the label color on an active Filter Chip (ink and ground swap). |
| `surface/raised` | `5:125` | frame fill, shape fill | Raised controls and cards: tab bar, float button, text field box, banner (info), chat bubble, toggle (off), tiles. |
| `surface/scrim` | `54:50` | frame fill, shape fill | Full-screen dim behind sheets, dialogs and menus. No component uses it. See the note under the matrix. |
| `line/rule` | `5:126` | shape fill, stroke | Hairline rules and 1 px borders. Also the empty part of the progress bar. |
| `line/grid-dot` | `5:127` | shape fill | Dot grid. In components only the Sheet Header grabber uses it. |
| `text/body` | `5:131` | frame fill, shape fill, text, stroke | Main text, icon glyphs by default, the Secondary button border, the Metric top rule, the unread mark, the active Filter Chip fill. |
| `text/secondary` | `5:130` | text | Supporting text: helper, description, banner body, empty-state body, inactive nav label. |
| `text/label` | `5:129` | shape fill, text | Labels, meta lines, overlines, counts, placeholder, inactive tab icons, the toggle knob (off). |
| `text/faint` | `5:128` | shape fill, text | The faintest text: the index number in Nav Item and Top Tab. |
| `primary/fill` | `5:132` | frame fill, shape fill, stroke | The app identity as a solid: Primary button, float button (primary), selected-row edge, tab indicator, toggle (on), focus border, app mark. |
| `primary/on-fill` | `5:133` | text | Text and icons on `primary/fill`. |
| `primary/text` | `5:134` | text | The identity as small text or as an icon on `primary/soft`. |
| `primary/display` | `7:2` | text | The identity as large type, 36 px and up. Figma description: "Primary as large type (36px and up). Solved to APCA Lc 45, so it stays closer to the identity hue than primary/text." No component uses it. |
| `primary/soft` | `5:135` | frame fill, shape fill | The quiet identity tint: selected row, active nav item, active dock tab, active rail item, calendar event, artifact tile. |
| `secondary/live` | `5:136` | shape fill, text, stroke | Live activity and agents: live status text, the filled part of the progress bar, the live mark, agent message meta. |
| `needs-you/fill` | `5:137` | frame fill, shape fill, text | The yellow block that waits on the person. Also the label on the dark needs-you button. |
| `needs-you/on-fill` | `5:138` | frame fill, text, stroke | Text on the yellow. Also the fill of the solid needs-you button and the border of the outline one. |
| `critical/fill` | `30:2325` | frame fill, shape fill, stroke | Error as a solid. In components it is only a border (error field, critical banner). |
| `critical/on-fill` | `30:2326` | text | Text on `critical/fill`. No component uses it. |
| `critical/text` | `30:2327` | text | Error text and the critical banner icon. |
| `critical/soft` | `30:2328` | frame fill, shape fill, stroke | The critical banner background. |

### All roles in all 8 modes (hex)

| Role | `warpcore/graphite` | `warpcore/stone` | `vale/graphite` | `vale/stone` | `lockdown/graphite` | `lockdown/stone` | `synapse/graphite` | `synapse/stone` |
|---|---|---|---|---|---|---|---|---|
| `surface/ground` | #18191D | #EFF0F5 | #161A1C | #ECF1F4 | #171A18 | #EDF1EE | #1C181A | #F4EEF0 |
| `surface/raised` | #212125 | #F7F8FD | #1E2224 | #F4F9FC | #1F2320 | #F5FAF6 | #242022 | #FDF7F9 |
| `surface/scrim` | #000000 | #141618@64% | #000000 | #141618@64% | #000000 | #141618@64% | #000000 | #141618@64% |
| `line/rule` | #313238 | #D1D2D9 | #2E3436 | #CDD4D7 | #303431 | #CED4D0 | #373133 | #D8D0D3 |
| `line/grid-dot` | #393A40 | #BCBDC4 | #353C3F | #B7BFC3 | #373C38 | #B9C0BB | #3F383B | #C3BBBE |
| `text/body` | #EFF0F3 | #151618 | #EDF1F3 | #141618 | #EEF1EE | #141715 | #F3EFF0 | #181516 |
| `text/secondary` | #D3D4D8 | #3C3D40 | #D0D5D7 | #3A3E40 | #D1D5D2 | #3B3E3C | #D8D3D4 | #403C3D |
| `text/label` | #B2B4BA | #67696E | #AFB5B9 | #646A6D | #B0B6B1 | #656A66 | #B9B2B5 | #6D6769 |
| `text/faint` | #5F6066 | #A3A4AB | #5B6265 | #9EA6AA | #5C625E | #A0A6A1 | #655E61 | #AAA2A5 |
| `primary/fill` | #5146EE | #4837E0 | #27728F | #186683 | #008231 | #007625 | #B90D75 | #AB006A |
| `primary/on-fill` | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF |
| `primary/text` | #A1AEFF | #4E4DCD | #86BDD7 | #356B82 | #67CA85 | #007839 | #FF8FCC | #A52C6D |
| `primary/display` | #888EFF | #4837E0 | #58A0BE | #186683 | #11AE5B | #007625 | #FA59AC | #AB006A |
| `primary/soft` | #1F2343 | #D5DDFF | #1B292F | #D2E3EB | #152C1C | #CCE8D2 | #3A1B29 | #FDD2E3 |
| `secondary/live` | #1EC5E4 | #007491 | #87C0A6 | #397059 | #7CBBF0 | #296898 | #31C8C9 | #007778 |
| `needs-you/fill` | #EDE54A | #EDE54A | #EDE54A | #EDE54A | #EDE54A | #EDE54A | #EDE54A | #EDE54A |
| `needs-you/on-fill` | #1C1C1C | #1C1C1C | #1C1C1C | #1C1C1C | #1C1C1C | #1C1C1C | #1C1C1C | #1C1C1C |
| `critical/fill` | #BE2323 | #B7191C | #BE2323 | #B7191C | #BE2323 | #B7191C | #BE2323 | #B7191C |
| `critical/on-fill` | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF | #FFFFFF |
| `critical/text` | #FF978A | #B6322D | #FF978A | #B6322D | #FF978A | #B6322D | #FF978A | #B6322D |
| `critical/soft` | #3E1F1B | #FFD9D3 | #3E1F1B | #FFD9D3 | #3E1F1B | #FFD9D3 | #3E1F1B | #FFD9D3 |

Notes on this table:

- `needs-you/*` is the same in all 8 modes: `#EDE54A` with `#1C1C1C` on it.
- `critical/*` is the same for every app and differs only by scheme. It is typed into the Theme collection as a literal, with no primitive behind it.
- `primary/on-fill` is white in all 8 modes.
- In stone, `primary/display` has the same value as `primary/fill`.
- **`surface/scrim` is not consistent between schemes.** In graphite the variable is opaque black (`#000000`, alpha 100%). In stone the variable is `#141618` with alpha 64% stored in the variable itself. The direction note says scrims are used at 50% behind phone sheets, 60% behind desktop dialogs and 32% behind menus. So in graphite that alpha must come from the layer, and in stone some alpha is already in the token. `#141618` is Vale's stone ink, used for all four apps. Check how the app screens apply it before coding a scrim token (see section 8).

### Full role table per mode

Each table lists the hex, the computed OKLCH (lightness %, chroma, hue), and the primitive the role points at.

### `warpcore / graphite` (mode id `5:1`)

| Role | Hex | OKLCH (L% C H) | Source |
|---|---|---|---|
| `surface/ground` | `#18191D` | 21.4 0.008 274 | `warpcore/graphite/bg` |
| `surface/raised` | `#212125` | 24.9 0.007 286 | `warpcore/graphite/surf` |
| `surface/scrim` | `#000000` | 0.0 0.000 – | literal |
| `line/rule` | `#313238` | 31.9 0.011 278 | `warpcore/graphite/rule` |
| `line/grid-dot` | `#393A40` | 35.0 0.011 278 | `warpcore/graphite/dot` |
| `text/body` | `#EFF0F3` | 95.5 0.004 271 | `warpcore/graphite/ink` |
| `text/secondary` | `#D3D4D8` | 87.0 0.006 275 | `warpcore/graphite/sub` |
| `text/label` | `#B2B4BA` | 77.0 0.009 271 | `warpcore/graphite/mute` |
| `text/faint` | `#5F6066` | 49.0 0.010 278 | `warpcore/graphite/faint` |
| `primary/fill` | `#5146EE` | 52.0 0.240 277 | `warpcore/graphite/org` |
| `primary/on-fill` | `#FFFFFF` | 100.0 0.000 – | `warpcore/graphite/onO` |
| `primary/text` | `#A1AEFF` | 77.2 0.117 276 | `warpcore/graphite/ptext` |
| `primary/display` | `#888EFF` | 69.3 0.164 279 | `warpcore/graphite/pdisp` |
| `primary/soft` | `#1F2343` | 27.0 0.059 276 | `warpcore/graphite/psoft` |
| `secondary/live` | `#1EC5E4` | 75.9 0.130 215 | `warpcore/graphite/sec` |
| `needs-you/fill` | `#EDE54A` | 90.2 0.169 106 | `warpcore/graphite/yel` |
| `needs-you/on-fill` | `#1C1C1C` | 22.6 0.000 – | `warpcore/graphite/onYel` |
| `critical/fill` | `#BE2323` | 52.0 0.190 27 | literal |
| `critical/on-fill` | `#FFFFFF` | 100.0 0.000 – | literal |
| `critical/text` | `#FF978A` | 78.2 0.127 28 | literal |
| `critical/soft` | `#3E1F1B` | 28.1 0.049 28 | literal |

### `warpcore / stone` (mode id `5:2`)

| Role | Hex | OKLCH (L% C H) | Source |
|---|---|---|---|
| `surface/ground` | `#EFF0F5` | 95.6 0.007 277 | `warpcore/stone/bg` |
| `surface/raised` | `#F7F8FD` | 98.0 0.007 277 | `warpcore/stone/surf` |
| `surface/scrim` | `#141618 @ 64%` | 19.9 0.005 248 | literal |
| `line/rule` | `#D1D2D9` | 86.5 0.010 280 | `warpcore/stone/rule` |
| `line/grid-dot` | `#BCBDC4` | 80.0 0.010 280 | `warpcore/stone/dot` |
| `text/body` | `#151618` | 20.0 0.004 264 | `warpcore/stone/ink` |
| `text/secondary` | `#3C3D40` | 36.0 0.005 271 | `warpcore/stone/sub` |
| `text/label` | `#67696E` | 52.1 0.008 268 | `warpcore/stone/mute` |
| `text/faint` | `#A3A4AB` | 72.0 0.010 280 | `warpcore/stone/faint` |
| `primary/fill` | `#4837E0` | 48.1 0.240 277 | `warpcore/stone/org` |
| `primary/on-fill` | `#FFFFFF` | 100.0 0.000 – | `warpcore/stone/onO` |
| `primary/text` | `#4E4DCD` | 50.0 0.193 277 | `warpcore/stone/ptext` |
| `primary/display` | `#4837E0` | 48.1 0.240 277 | `warpcore/stone/pdisp` |
| `primary/soft` | `#D5DDFF` | 90.2 0.047 275 | `warpcore/stone/psoft` |
| `secondary/live` | `#007491` | 51.9 0.097 223 | `warpcore/stone/sec` |
| `needs-you/fill` | `#EDE54A` | 90.2 0.169 106 | `warpcore/stone/yel` |
| `needs-you/on-fill` | `#1C1C1C` | 22.6 0.000 – | `warpcore/stone/onYel` |
| `critical/fill` | `#B7191C` | 50.0 0.190 27 | literal |
| `critical/on-fill` | `#FFFFFF` | 100.0 0.000 – | literal |
| `critical/text` | `#B6322D` | 51.9 0.170 27 | literal |
| `critical/soft` | `#FFD9D3` | 91.6 0.043 28 | literal |

### `vale / graphite` (mode id `5:3`)

| Role | Hex | OKLCH (L% C H) | Source |
|---|---|---|---|
| `surface/ground` | `#161A1C` | 21.4 0.007 229 | `vale/graphite/bg` |
| `surface/raised` | `#1E2224` | 24.9 0.007 229 | `vale/graphite/surf` |
| `surface/scrim` | `#000000` | 0.0 0.000 – | literal |
| `line/rule` | `#2E3436` | 32.0 0.009 220 | `vale/graphite/rule` |
| `line/grid-dot` | `#353C3F` | 35.1 0.011 225 | `vale/graphite/dot` |
| `text/body` | `#EDF1F3` | 95.6 0.005 229 | `vale/graphite/ink` |
| `text/secondary` | `#D0D5D7` | 87.0 0.006 224 | `vale/graphite/sub` |
| `text/label` | `#AFB5B9` | 77.0 0.009 237 | `vale/graphite/mute` |
| `text/faint` | `#5B6265` | 49.1 0.010 225 | `vale/graphite/faint` |
| `primary/fill` | `#27728F` | 51.9 0.085 228 | `vale/graphite/org` |
| `primary/on-fill` | `#FFFFFF` | 100.0 0.000 – | `vale/graphite/onO` |
| `primary/text` | `#86BDD7` | 76.9 0.068 229 | `vale/graphite/ptext` |
| `primary/display` | `#58A0BE` | 67.1 0.085 227 | `vale/graphite/pdisp` |
| `primary/soft` | `#1B292F` | 27.1 0.022 226 | `vale/graphite/psoft` |
| `secondary/live` | `#87C0A6` | 76.1 0.070 165 | `vale/graphite/sec` |
| `needs-you/fill` | `#EDE54A` | 90.2 0.169 106 | `vale/graphite/yel` |
| `needs-you/on-fill` | `#1C1C1C` | 22.6 0.000 – | `vale/graphite/onYel` |
| `critical/fill` | `#BE2323` | 52.0 0.190 27 | literal |
| `critical/on-fill` | `#FFFFFF` | 100.0 0.000 – | literal |
| `critical/text` | `#FF978A` | 78.2 0.127 28 | literal |
| `critical/soft` | `#3E1F1B` | 28.1 0.049 28 | literal |

### `vale / stone` (mode id `5:4`)

| Role | Hex | OKLCH (L% C H) | Source |
|---|---|---|---|
| `surface/ground` | `#ECF1F4` | 95.5 0.007 234 | `vale/stone/bg` |
| `surface/raised` | `#F4F9FC` | 97.9 0.007 234 | `vale/stone/surf` |
| `surface/scrim` | `#141618 @ 64%` | 19.9 0.005 248 | literal |
| `line/rule` | `#CDD4D7` | 86.5 0.009 225 | `vale/stone/rule` |
| `line/grid-dot` | `#B7BFC3` | 80.0 0.011 229 | `vale/stone/dot` |
| `text/body` | `#141618` | 19.9 0.005 248 | `vale/stone/ink` |
| `text/secondary` | `#3A3E40` | 36.1 0.006 229 | `vale/stone/sub` |
| `text/label` | `#646A6D` | 52.0 0.009 229 | `vale/stone/mute` |
| `text/faint` | `#9EA6AA` | 72.0 0.011 229 | `vale/stone/faint` |
| `primary/fill` | `#186683` | 47.9 0.085 228 | `vale/stone/org` |
| `primary/on-fill` | `#FFFFFF` | 100.0 0.000 – | `vale/stone/onO` |
| `primary/text` | `#356B82` | 50.1 0.068 228 | `vale/stone/ptext` |
| `primary/display` | `#186683` | 47.9 0.085 228 | `vale/stone/pdisp` |
| `primary/soft` | `#D2E3EB` | 90.5 0.021 228 | `vale/stone/psoft` |
| `secondary/live` | `#397059` | 50.0 0.070 165 | `vale/stone/sec` |
| `needs-you/fill` | `#EDE54A` | 90.2 0.169 106 | `vale/stone/yel` |
| `needs-you/on-fill` | `#1C1C1C` | 22.6 0.000 – | `vale/stone/onYel` |
| `critical/fill` | `#B7191C` | 50.0 0.190 27 | literal |
| `critical/on-fill` | `#FFFFFF` | 100.0 0.000 – | literal |
| `critical/text` | `#B6322D` | 51.9 0.170 27 | literal |
| `critical/soft` | `#FFD9D3` | 91.6 0.043 28 | literal |

### `lockdown / graphite` (mode id `5:5`)

| Role | Hex | OKLCH (L% C H) | Source |
|---|---|---|---|
| `surface/ground` | `#171A18` | 21.4 0.006 157 | `lockdown/graphite/bg` |
| `surface/raised` | `#1F2320` | 25.1 0.008 153 | `lockdown/graphite/surf` |
| `surface/scrim` | `#000000` | 0.0 0.000 – | literal |
| `line/rule` | `#303431` | 32.0 0.008 154 | `lockdown/graphite/rule` |
| `line/grid-dot` | `#373C38` | 35.0 0.010 152 | `lockdown/graphite/dot` |
| `text/body` | `#EEF1EE` | 95.5 0.005 146 | `lockdown/graphite/ink` |
| `text/secondary` | `#D1D5D2` | 86.9 0.006 154 | `lockdown/graphite/sub` |
| `text/label` | `#B0B6B1` | 77.0 0.010 151 | `lockdown/graphite/mute` |
| `text/faint` | `#5C625E` | 49.0 0.010 157 | `lockdown/graphite/faint` |
| `primary/fill` | `#008231` | 52.9 0.154 148 | `lockdown/graphite/org` |
| `primary/on-fill` | `#FFFFFF` | 100.0 0.000 – | `lockdown/graphite/onO` |
| `primary/text` | `#67CA85` | 76.1 0.137 152 | `lockdown/graphite/ptext` |
| `primary/display` | `#11AE5B` | 65.9 0.169 152 | `lockdown/graphite/pdisp` |
| `primary/soft` | `#152C1C` | 26.9 0.042 152 | `lockdown/graphite/psoft` |
| `secondary/live` | `#7CBBF0` | 77.0 0.100 245 | `lockdown/graphite/sec` |
| `needs-you/fill` | `#EDE54A` | 90.2 0.169 106 | `lockdown/graphite/yel` |
| `needs-you/on-fill` | `#1C1C1C` | 22.6 0.000 – | `lockdown/graphite/onYel` |
| `critical/fill` | `#BE2323` | 52.0 0.190 27 | literal |
| `critical/on-fill` | `#FFFFFF` | 100.0 0.000 – | literal |
| `critical/text` | `#FF978A` | 78.2 0.127 28 | literal |
| `critical/soft` | `#3E1F1B` | 28.1 0.049 28 | literal |

### `lockdown / stone` (mode id `5:6`)

| Role | Hex | OKLCH (L% C H) | Source |
|---|---|---|---|
| `surface/ground` | `#EDF1EE` | 95.4 0.006 154 | `lockdown/stone/bg` |
| `surface/raised` | `#F5FAF6` | 98.0 0.007 152 | `lockdown/stone/surf` |
| `surface/scrim` | `#141618 @ 64%` | 19.9 0.005 248 | literal |
| `line/rule` | `#CED4D0` | 86.4 0.009 157 | `lockdown/stone/rule` |
| `line/grid-dot` | `#B9C0BB` | 80.1 0.010 155 | `lockdown/stone/dot` |
| `text/body` | `#141715` | 20.1 0.006 157 | `lockdown/stone/ink` |
| `text/secondary` | `#3B3E3C` | 36.0 0.005 157 | `lockdown/stone/sub` |
| `text/label` | `#656A66` | 51.9 0.009 152 | `lockdown/stone/mute` |
| `text/faint` | `#A0A6A1` | 71.9 0.010 151 | `lockdown/stone/faint` |
| `primary/fill` | `#007625` | 49.3 0.149 146 | `lockdown/stone/org` |
| `primary/on-fill` | `#FFFFFF` | 100.0 0.000 – | `lockdown/stone/onO` |
| `primary/text` | `#007839` | 50.1 0.134 151 | `lockdown/stone/ptext` |
| `primary/display` | `#007625` | 49.3 0.149 146 | `lockdown/stone/pdisp` |
| `primary/soft` | `#CCE8D2` | 90.5 0.042 152 | `lockdown/stone/psoft` |
| `secondary/live` | `#296898` | 50.0 0.100 245 | `lockdown/stone/sec` |
| `needs-you/fill` | `#EDE54A` | 90.2 0.169 106 | `lockdown/stone/yel` |
| `needs-you/on-fill` | `#1C1C1C` | 22.6 0.000 – | `lockdown/stone/onYel` |
| `critical/fill` | `#B7191C` | 50.0 0.190 27 | literal |
| `critical/on-fill` | `#FFFFFF` | 100.0 0.000 – | literal |
| `critical/text` | `#B6322D` | 51.9 0.170 27 | literal |
| `critical/soft` | `#FFD9D3` | 91.6 0.043 28 | literal |

### `synapse / graphite` (mode id `5:7`)

| Role | Hex | OKLCH (L% C H) | Source |
|---|---|---|---|
| `surface/ground` | `#1C181A` | 21.4 0.007 346 | `synapse/graphite/bg` |
| `surface/raised` | `#242022` | 24.9 0.007 346 | `synapse/graphite/surf` |
| `surface/scrim` | `#000000` | 0.0 0.000 – | literal |
| `line/rule` | `#373133` | 32.0 0.009 355 | `synapse/graphite/rule` |
| `line/grid-dot` | `#3F383B` | 34.9 0.011 350 | `synapse/graphite/dot` |
| `text/body` | `#F3EFF0` | 95.5 0.004 360 | `synapse/graphite/ink` |
| `text/secondary` | `#D8D3D4` | 87.1 0.006 3 | `synapse/graphite/sub` |
| `text/label` | `#B9B2B5` | 77.0 0.009 349 | `synapse/graphite/mute` |
| `text/faint` | `#655E61` | 48.9 0.010 350 | `synapse/graphite/faint` |
| `primary/fill` | `#B90D75` | 52.0 0.210 352 | `synapse/graphite/org` |
| `primary/on-fill` | `#FFFFFF` | 100.0 0.000 – | `synapse/graphite/onO` |
| `primary/text` | `#FF8FCC` | 78.8 0.152 347 | `synapse/graphite/ptext` |
| `primary/display` | `#FA59AC` | 70.0 0.211 352 | `synapse/graphite/pdisp` |
| `primary/soft` | `#3A1B29` | 27.1 0.053 353 | `synapse/graphite/psoft` |
| `secondary/live` | `#31C8C9` | 75.9 0.120 196 | `synapse/graphite/sec` |
| `needs-you/fill` | `#EDE54A` | 90.2 0.169 106 | `synapse/graphite/yel` |
| `needs-you/on-fill` | `#1C1C1C` | 22.6 0.000 – | `synapse/graphite/onYel` |
| `critical/fill` | `#BE2323` | 52.0 0.190 27 | literal |
| `critical/on-fill` | `#FFFFFF` | 100.0 0.000 – | literal |
| `critical/text` | `#FF978A` | 78.2 0.127 28 | literal |
| `critical/soft` | `#3E1F1B` | 28.1 0.049 28 | literal |

### `synapse / stone` (mode id `5:8`)

| Role | Hex | OKLCH (L% C H) | Source |
|---|---|---|---|
| `surface/ground` | `#F4EEF0` | 95.4 0.007 355 | `synapse/stone/bg` |
| `surface/raised` | `#FDF7F9` | 98.1 0.007 355 | `synapse/stone/surf` |
| `surface/scrim` | `#141618 @ 64%` | 19.9 0.005 248 | literal |
| `line/rule` | `#D8D0D3` | 86.5 0.010 352 | `synapse/stone/rule` |
| `line/grid-dot` | `#C3BBBE` | 80.0 0.010 352 | `synapse/stone/dot` |
| `text/body` | `#181516` | 20.0 0.005 355 | `synapse/stone/ink` |
| `text/secondary` | `#403C3D` | 36.1 0.006 0 | `synapse/stone/sub` |
| `text/label` | `#6D6769` | 52.0 0.008 355 | `synapse/stone/mute` |
| `text/faint` | `#AAA2A5` | 72.0 0.010 352 | `synapse/stone/faint` |
| `primary/fill` | `#AB006A` | 48.6 0.201 352 | `synapse/stone/org` |
| `primary/on-fill` | `#FFFFFF` | 100.0 0.000 – | `synapse/stone/onO` |
| `primary/text` | `#A52C6D` | 50.0 0.168 352 | `synapse/stone/ptext` |
| `primary/display` | `#AB006A` | 48.6 0.201 352 | `synapse/stone/pdisp` |
| `primary/soft` | `#FDD2E3` | 90.5 0.053 352 | `synapse/stone/psoft` |
| `secondary/live` | `#007778` | 51.6 0.088 196 | `synapse/stone/sec` |
| `needs-you/fill` | `#EDE54A` | 90.2 0.169 106 | `synapse/stone/yel` |
| `needs-you/on-fill` | `#1C1C1C` | 22.6 0.000 – | `synapse/stone/onYel` |
| `critical/fill` | `#B7191C` | 50.0 0.190 27 | literal |
| `critical/on-fill` | `#FFFFFF` | 100.0 0.000 – | literal |
| `critical/text` | `#B6322D` | 51.9 0.170 27 | literal |
| `critical/soft` | `#FFD9D3` | 91.6 0.043 28 | literal |


## 4. Primitives

There are 128 primitives. The name is `<app>/<scheme>/<slot>`, for example `vale/stone/ink`. Every primitive is the target of exactly one theme role in exactly one mode, so the tables in section 3 already list every primitive value. The slot names map to roles like this:

| Primitive slot | Theme role | Primitive ids (in order warpcore graphite, warpcore stone, vale graphite, … synapse stone) |
|---|---|---|
| `bg` | `surface/ground` | `5:3`, `5:18`, `5:33`, `5:48`, `5:63`, `5:78`, `5:93`, `5:108` |
| `surf` | `surface/raised` | previous + 1 |
| `rule` | `line/rule` | + 2 |
| `dot` | `line/grid-dot` | + 3 |
| `faint` | `text/faint` | + 4 |
| `mute` | `text/label` | + 5 |
| `sub` | `text/secondary` | + 6 |
| `ink` | `text/body` | + 7 |
| `org` | `primary/fill` | + 8 |
| `onO` | `primary/on-fill` | + 9 |
| `ptext` | `primary/text` | + 10 |
| `psoft` | `primary/soft` | + 11 |
| `sec` | `secondary/live` | + 12 |
| `yel` | `needs-you/fill` | + 13 |
| `onYel` | `needs-you/on-fill` | + 14 |
| `pdisp` | `primary/display` | `7:3` to `7:10`, same app order |

The slot names are leftovers from the exploration (`org` reads like "orange", the first primary tried). The role names in `Unicron / Theme` are the ones to carry into code. The exact id of every primitive is in the JSON.

## 5. Space, radius and size

All in `Unicron / Space`, one mode. Values are pixels.

### Spacing (scope: auto-layout gap, which also covers padding)

| Variable | Value | Figma description |
|---|---|---|
| `space/000` | 0 | 0 × 4px baseline |
| `space/002` | 2 | 2px half-step, inside components only |
| `space/004` | 4 | 1 × 4px baseline |
| `space/006` | 6 | 6px half-step, inside components only |
| `space/008` | 8 | 2 × 4px baseline |
| `space/010` | 10 | 10px half-step, inside components only |
| `space/012` | 12 | 3 × 4px baseline |
| `space/014` | 14 | 14px half-step, inside components only |
| `space/016` | 16 | 4 × 4px baseline |
| `space/020` | 20 | 5 × 4px baseline |
| `space/024` | 24 | 6 × 4px baseline |
| `space/028` | 28 | 7 × 4px baseline |
| `space/032` | 32 | 8 × 4px baseline |
| `space/040` | 40 | 10 × 4px baseline |
| `space/048` | 48 | 12 × 4px baseline |
| `space/056` | 56 | 14 × 4px baseline |
| `space/064` | 64 | 16 × 4px baseline |
| `space/096` | 96 | 24 × 4px baseline |

The rule the descriptions state: layout spacing is a multiple of 4. The four half-steps (2, 6, 10, 14) are for inside a component only.

### Corner radius (scope: corner radius)

| Variable | Value | Used by |
|---|---|---|
| `radius/none` | 0 | No component binds it. Square parts simply have no radius set. |
| `radius/control` | 2 | Every rounded component. |
| `radius/round` | 999 | No component binds it. |

### Size (scope: width and height)

| Variable | Value | Used by |
|---|---|---|
| `size/control` | 48 | Tab Bar height, min and max. Accessory height, min and max. Float Button L. Composer height. App Lockup height. Text Field box min height. |
| `size/touch-min` | 44 | Float Button M. It is the floor for a touch target. |

### Stroke

There is **no stroke variable**. Stroke widths are typed in. Two widths are used: 1 px (rules and borders) and 2 px (focus and error borders, the selected-row edge, the tab indicator, the Metric top rule, the calendar bar). All strokes are drawn inside the box, so a border never adds to a component's size.

## 6. Type roles

23 text styles in the folder `Unicron Type/`. One set serves every app and both schemes. No style binds a variable, and no style sets a color. Every line height is in pixels and is a multiple of 4. Letter spacing is a percent of the font size. Paragraph spacing and indent are 0 everywhere. Text decoration is none everywhere.

| # | Role (`Unicron Type/…`) | Family | Style (weight) | Size | Line height | Ratio | Letter spacing | = px | Case | Baselines |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `display` | Geist | Bold (700) | 72 | 68 | 0.944 | -4% | -2.88 | as typed | 17 |
| 2 | `display/compact` | Geist | Bold (700) | 48 | 48 | 1.000 | -3% | -1.44 | as typed | 12 |
| 3 | `title` | Geist | Bold (700) | 32 | 36 | 1.125 | -1.5% | -0.48 | as typed | 9 |
| 4 | `lead` | Geist | Medium (500) | 24 | 32 | 1.333 | -1% | -0.24 | as typed | 8 |
| 5 | `subtitle` | Geist | Medium (500) | 18 | 28 | 1.556 | -0.5% | -0.09 | as typed | 7 |
| 6 | `body` | Geist | Regular (400) | 16 | 24 | 1.500 | 0% | 0 | as typed | 6 |
| 7 | `body/strong` | Geist | Medium (500) | 16 | 24 | 1.500 | 0% | 0 | as typed | 6 |
| 8 | `response` | Geist | Regular (400) | 17 | 28 | 1.647 | 0% | 0 | as typed | 7 |
| 9 | `ui` | Geist | Medium (500) | 15 | 20 | 1.333 | 0% | 0 | as typed | 5 |
| 10 | `ui/emphasis` | Geist | SemiBold (600) | 15 | 20 | 1.333 | 0% | 0 | as typed | 5 |
| 11 | `label` | Geist | Medium (500) | 14 | 20 | 1.429 | 0% | 0 | as typed | 5 |
| 12 | `caption` | Geist | Regular (400) | 13 | 20 | 1.538 | 0% | 0 | as typed | 5 |
| 13 | `overline` | Geist Mono | Medium (500) | 11 | 16 | 1.454 | 4% | 0.44 | UPPER | 4 |
| 14 | `folio` | Geist Mono | Medium (500) | 12 | 20 | 1.667 | 0% | 0 | as typed | 5 |
| 15 | `meta` | Geist Mono | Regular (400) | 12 | 20 | 1.667 | 0% | 0 | as typed | 5 |
| 16 | `code/inline` | Geist Mono | Regular (400) | 15 | 20 | 1.333 | 0% | 0 | as typed | 5 |
| 17 | `code/display` | Geist Mono | Medium (500) | 36 | 40 | 1.111 | 12% | 4.32 | as typed | 10 |
| 18 | `number/hero` | Geist | Bold (700) | 168 | 148 | 0.881 | -5% | -8.4 | as typed | 37 |
| 19 | `number/metric` | Geist | Bold (700) | 44 | 44 | 1.000 | -2% | -0.88 | as typed | 11 |
| 20 | `number/index` | Geist | Bold (700) | 28 | 32 | 1.143 | -2% | -0.56 | as typed | 8 |
| 21 | `number/count` | Geist Mono | Regular (400) | 24 | 28 | 1.167 | 0% | 0 | as typed | 7 |
| 22 | `brand/wordmark` | Geist | Bold (700) | 13 | 16 | 1.231 | 12% | 1.56 | as typed | 4 |
| 23 | `icon/glyph` | Geist | Regular (400) | 32 | 32 | 1.000 | 0% | 0 | as typed | 8 |

Font files needed: Geist in Regular 400, Medium 500, SemiBold 600 and Bold 700. Geist Mono in Regular 400 and Medium 500.

Notes:

- `overline` is the only role with a case transform (upper case). Type the text in normal case and let the style transform it.
- `body` and `body/strong`, and `ui` and `ui/emphasis`, differ only in weight.
- `folio` and `meta` differ only in weight (Medium against Regular). Both are Geist Mono 12/20.
- `number/count` is Geist Mono. The other three number roles are Geist Bold.
- `icon/glyph` (Geist Regular 32/32) is not used by any component, and its purpose is not written down anywhere in the file.
- Roles that no component on the components page uses: `display`, `display/compact`, `number/hero`, `number/index`, `number/count`, `icon/glyph`. They are for app screens.
- Line heights below 1.0 are intended on `display` (72/68) and `number/hero` (168/148).

## 7. How the system is generated (read from the values)

This part is inferred from the numbers. The file does not state the recipe.

**Shared by every app:**

- The role list (21 roles), the type roles, spacing, radius and size.
- `needs-you/*`: one yellow and one near-black, in every app and both schemes.
- `critical/*`: one set per scheme, hue about 27 (red).
- `primary/on-fill`: white.
- The neutral lightness ladder. Each neutral sits at the same OKLCH lightness in every app, within one point:

| Slot | Role | Graphite L | Stone L | Chroma (both) |
|---|---|---|---|---|
| `bg` | `surface/ground` | 21 | 95 to 96 | about 0.007 |
| `surf` | `surface/raised` | 25 | 98 | about 0.007 |
| `rule` | `line/rule` | 32 | 86 to 87 | about 0.010 |
| `dot` | `line/grid-dot` | 35 | 80 | about 0.010 |
| `faint` | `text/faint` | 49 | 72 | about 0.010 |
| `mute` | `text/label` | 77 | 52 | about 0.009 |
| `sub` | `text/secondary` | 87 | 36 | about 0.006 |
| `ink` | `text/body` | 96 | 20 | about 0.005 |

**Declared by each app:** two hues and the chroma of the primary.

| App | Primary hue | Primary fill (graphite / stone) | Secondary hue | Secondary live (graphite / stone) |
|---|---|---|---|---|
| Warpcore | 277 | `#5146EE` / `#4837E0`, chroma 0.240 | 215 | `#1EC5E4` / `#007491` |
| Vale | 228 | `#27728F` / `#186683`, chroma 0.085 | 165 | `#87C0A6` / `#397059` |
| Lockdown | 152 (fill measures 146 to 148) | `#008231` / `#007625`, chroma about 0.15 | 245 | `#7CBBF0` / `#296898` |
| Synapse | 352 | `#B90D75` / `#AB006A`, chroma about 0.21 | 195 | `#31C8C9` / `#007778` |

**How neutrals are tinted:** every neutral takes the app's primary hue at a very low chroma (0.004 to 0.011). The lightness comes from the shared ladder. So Warpcore's grays lean blue-violet, Vale's lean blue, Lockdown's lean green and Synapse's lean pink, while each step keeps the same contrast in every app.

**How the identity roles are derived from the primary hue:**

| Role | Graphite | Stone |
|---|---|---|
| `primary/fill` | L about 52, the app's full chroma | L about 48 to 49, same chroma |
| `primary/text` | L 76 to 79, chroma cut to roughly half to four fifths | L 50, chroma a little under the fill |
| `primary/display` | L 66 to 70, near full chroma | same value as `primary/fill` |
| `primary/soft` | L 27, chroma about a quarter of the fill | L 90 to 91, same low chroma |
| `secondary/live` | L 76 to 77 | L 50 to 52 |

The direction note says the text roles were solved against APCA (a contrast measure) to fixed targets: body 90, secondary 75, labels and colored text 60, large display 45, text on fills 75. The lightness steps above are the result. APCA values were not re-measured in this extraction.

Small departures from the recipe, most likely from fitting colors into sRGB: Warpcore's stone `secondary/live` measures hue 223 where 215 was declared, and Lockdown's `primary/fill` measures 146 to 148 where 152 was declared.

## 8. Gaps and open questions

1. **Scrim.** Graphite is opaque black and stone carries 64% alpha inside the token. Decide one model: a color token plus a separate alpha per use (sheet, dialog, menu), or a ready-made token per use.
2. **No stroke tokens.** 1 px and 2 px are typed in. Add two tokens in code if wanted; Figma has none to copy.
3. **No tokens for fixed component sizes.** Only 48 and 44 are variables. Other fixed sizes are typed in: icon 20 and 16, button height 40 and 32, nav item 36, toggle 44 × 24, and more. They are listed per component in [figma-components.md](figma-components.md).
4. **No state roles.** There is no hover, pressed, disabled or focus-ring color. The only focus treatment drawn is the Text Field's 2 px `primary/fill` border.
5. **No success, warning or info roles.** Only `critical/*` and `needs-you/*` exist. The direction note warns that Lockdown green can read as "success" and that Synapse magenta sits close to critical red.
6. **`critical/*` has no primitives.** It is the only color set typed straight into the Theme collection. It works, but it breaks the "theme aliases a primitive" pattern.
7. **Unused tokens.** `radius/none`, `radius/round`, `primary/display`, `critical/on-fill` and `surface/scrim` are not bound by any component on the components page. `line/grid-dot` is bound once. They may be used on app screens.
8. **Lockdown's hues are a proposal.** The direction note marks green 152 and steel blue 245 as unconfirmed.
9. **Space collection name.** Radius and size sit in `Unicron / Space`. Harmless, but the code grouping should not copy the name.
10. **Type roles are styles only.** There is no variable for font family, size or weight, so Figma cannot switch type by mode.
