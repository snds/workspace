---
tags: [design, motion, design-systems, tokens, micro-interactions, unicron, cds]
created: 2026-11-12
updated: 2026-11-12
status: working
confidence: medium
sources:
  - "UI Motion Prompts — Pack v1.6 (2026-11), purchased by Sean. Local only: ~/Desktop/UI-Motion-Prompts-Pack. 75 sets, 450 animations, 3 screen recipes, 78 Canvas 2D demos."
  - "Method: all 450 one-line summaries read; statistics computed by script over all 75 prompt files; about 8 prompts and the 3 recipes read in depth; demos inspected as code, not watched."
  - "Unicron tokens at snds/unicron cd514c1 (motion-fast 120ms, motion-base 200ms, motion-ease)."
related_skills: [lead-motion-designer, motion, motion-principles, motion-transitions, motion-choreography, motion-accessibility, motion-performance, visual-qa-motion, ds, ds-advisor]
related_projects: [29-unicron, 16-CDS Figma-Code Audit]
relations:
  relates-to:
    - "[[display-graphic-motion-systems]]"
    - "[[design-token-architecture]]"
    - "[[interaction-state-semantics]]"
---

# UI motion pack, read as design-system input

Triggers: `motion tokens`, `motion pack`, `ui motion prompts`, `spring tokens`, `micro-interaction library`, `component motion`, `motion contract`

**TL;DR.** The pack is 450 small UI animations written as exact, frame-level specs. Its value to a
design system is not the 450 effects. It is the small shared vocabulary underneath them: four
easing curves, one spring formula with about four useful settings, a duration band of 200–350ms, one
press recipe and a handful of stagger steps. That vocabulary turns into motion tokens. About thirteen
repeated moves turn into reusable motion primitives. The per-component sets turn into a motion
contract for each component. The three screen recipes show how to chain parts into a flow. Roughly a
third of the catalogue suits a system's defaults, a third suits an opt-in expressive tier, and a
third is showcase only (my read of the summaries, not an item-by-item count).

## Licence rules (read before using the pack)

- The pack is paid and licensed per person. The prompts and demo files must not be shared, posted
  publicly or bundled into a library, changed or not.
- **Never copy prompt text or demo code into a repo.** `snds/unicron` is public. This note holds only
  derived numbers and my own wording. Animations built from the prompts are fine to ship.
- Personal licence covers Sean's own projects (Unicron and its apps). It excludes work made for
  clients. **Whether employer work (CDS) is covered is not clear from the text.** Sean checks his
  Gumroad receipt; the Team licence (5 people, client work) is the safe reading for CDS.
- For CDS, bring across ideas and values (not protected by the licence), never the pack files.

## What is in the pack

- **75 sets × 6 animations**, grouped by component: loading ("Thinking", 4 sets), success ("Done"),
  like, error (3), switch, pull to refresh (3), button (3), tab bar (5; Part 5 is a monochrome
  restyle of Part 1), notifications, menu (3), add to cart (3), checkbox, swipe actions (3), rating,
  search, send, slider, text field, bottom sheet, accordion, carousel, segmented control, screen
  transition, floating button, progress steps, play button, PIN keypad, colour picker, follow
  button, dialog, date picker, pagination, copy to clipboard, number counter, password strength,
  verification code, dark mode toggle, stepper, backgrounds.
- **3 screen recipes** (sign up, checkout, onboarding). Each chains 6–7 parts into one 12–15s flow
  and ends with an "In a real app" section that maps every part to a real event.
- **Demos** are plain Canvas 2D, about 300 lines each, with the same helper set copied into every
  file (spring, easing, mix, rounded rect, tap marker). Reference only; not production code.

## How a prompt is built (the spec grammar)

Every prompt has the same shape, and this is why an AI tool can rebuild it faithfully:

1. A fixed stage and a single clock (a 4s loop in 378 of the prompts; taps at set times).
2. A shared "basics" block: palette, font, and the helper functions with their exact formulas.
3. Each moving value written as a pure function of time: `value = lerp(a, b, ease(seg(t0, t1)))`.
4. Draw order stated last.

**Lesson for our own motion specs:** name the helpers once, then describe each property as
from → to, curve, start and end. A spec in that form is testable frame by frame.

**What to strip for product use:** the loop, the reset-to-start step, the finger marker, the dark
stage, the violet/cyan palette, the Segoe font and all pixel sizes. Keep the timing and the curves.

## The measured vocabulary

Counted over all 75 prompt files.

**Easing: four curves cover almost everything.**

| Name in pack | Formula | Uses (timed segments) | Median length | CSS near-equivalent |
|---|---|---|---|---|
| ease (out cubic) | `1−(1−k)³` | 262 | 0.20–0.25s | `cubic-bezier(0.33, 1, 0.68, 1)` |
| ease in-out cubic | standard | 261 | 0.36s (a second mode at 0.8s for finger travel in demos) | `cubic-bezier(0.65, 0, 0.35, 1)` |
| back (overshoot) | `1 + 2.9(k−1)³ + 1.9(k−1)²`, peaks near 112% | 61 | 0.25s | about `cubic-bezier(0.34, 1.6, 0.64, 1)` (verify by plotting) |
| ease in (cubic) | `k³` | 34 | 0.25s | `cubic-bezier(0.32, 0, 0.67, 0)` |

Linear is used only for progress that tracks a real quantity (a fill, a spinner, a finger).

**Durations.** Of 618 eased segments: 21% are 200ms or less, 34% are 200–300ms, 22% are 300–400ms,
11% are 400–600ms and 12% are longer (mostly simulated finger travel). Exits and presses sit at
100–200ms. Entrances and state changes sit at 200–300ms. Moves across space sit at 300–400ms. This is
slower than Unicron's two roles (120ms and 200ms) and matches the upper half of the ranges in
`motion-transitions`.

**Springs.** One damped-spring formula, set by angular frequency ω₀ and damping ratio ζ. For a
physics library with mass 1: stiffness = ω₀², damping = 2ζω₀. 284 spring calls fall into four
families:

| Family | ω₀, ζ | Stiffness / damping | Overshoot | Settles | Share | Used for |
|---|---|---|---|---|---|---|
| Pop | 22, 0.45 | 484 / 19.8 | about 20% | 0.4s | 49% | Press release, badges, checks, small things appearing |
| Settle | 14–16, 0.60–0.68 | 196–256 / 17–20 | 5–10% | 0.4–0.45s | about 20% | Thumbs, pills, sheets and cards arriving at a new place |
| Firm | 14–20, 0.72–0.80 | 196–400 / 22–29 | 1.5–4% | 0.3–0.4s | about 6% | Large surfaces; reads as physical with no visible bounce |
| Wobble | 18, 0.30 | 324 / 10.8 | about 37% | 0.75s | about 3% | Jelly and rubber-band release; character moments only |

The pack is much bouncier than our own presets. `motion-principles` suggests stiffness 300–500 with
damping 30–40, which is ζ near 0.85. The pack's median is ζ 0.45. Treat Pop as an expressive
setting, and Settle or Firm as system defaults.

**Press.** One recipe everywhere: scale down in 100ms (linear), then release on the Pop spring.
Depth is 10–12% on small controls and 3–5% on large ones.

**Stagger.** Lists and rows step by 40–70ms per item (50ms most common). Deliberate sequences (stars
filling, checklist ticks) step by 120–170ms.

**Gesture.** While the finger is down, the element follows it one-to-one with no easing. Past a
limit it rubber-bands on a saturating curve (`max × (1 − e^(−distance/40))`, max near 22px). On
release it springs to the nearest rest point. Commit points are distance thresholds, shown by an
icon pop or colour change at the moment of crossing.

## Thirteen motion primitives

Count = how many of the 450 summaries use the move (a summary can use several).

| Primitive | Count | What it is | Token inputs |
|---|---|---|---|
| Slide / fade / reveal | 101 | Enter, exit and layout change | duration, ease out, ease in |
| Spring settle / squash | 88 | Arrive with overshoot; squash on landing | spring family |
| Ripple / ring / halo | 78 | A ring grows from the touch point or a new state | duration, ease out |
| Gesture follow + release | 63 | Drag, swipe, pull, hold | spring, rubber-band, threshold |
| Stagger / cascade | 61 | Siblings start in turn | stagger step |
| Glow / sheen / light sweep | 56 | Light draws attention to a change | duration; colour tokens |
| Liquid / goo | 53 | Shapes stretch, merge and split | spring; expressive only |
| Morph (shape, icon, label) | 46 | One thing becomes another (button → spinner → check) | duration, ease in-out |
| Fly along an arc | 43 | An item travels to where it now lives (cart, inbox, count) | duration, ease in-out |
| Digit roll / count | 39 | Numbers roll, flap or count to a new value | duration, stagger |
| 3D flip / turn | 33 | A surface turns to show its other state | duration, ease in-out |
| Particles / burst | 30 | Confetti, sparks, dust | expressive only |
| Stroke draw / trace | 22 | A check, ring or outline draws itself | duration, ease out |

## How this lands in a design system

Four layers, each built on the one below.

1. **Motion tokens.** Durations, easings, springs, stagger steps, press depth. Tier 1 holds raw
   values. Tier 2 holds roles (for example enter, exit, move, emphasis, feedback).
2. **Motion primitives.** Named, reusable recipes built only from tokens: press, pop-in, slide-in,
   collapse, stagger-in, draw-check, shake, ripple, roll-number, rubber-band, shared-element.
   In code these are CSS keyframes or utilities, plus a few hooks for springs and gestures.
3. **Component motion contracts.** For each component: trigger → properties that move → primitive
   and tokens → stagger → what happens if interrupted → reduced-motion fallback. This belongs in the
   component spec next to its states.
4. **Flow patterns.** The recipes' lesson: every step waits for a real event (user input or a server
   answer), a pending state can last any length, and failure has its own motion path back.

**Three tiers of adoption.**

- **Core** (system default, always on): press, focus, open/close, selection moving, validation,
  loading → success or failure, number change, list stagger.
- **Expressive** (opt-in variant or app-level): bursts, confetti, liquid, fly-to-target, 3D flips,
  like/rating celebrations.
- **Showcase** (do not adopt): pixel scatter, dust crumble, genie, rocket launch, glitch, cart run.

## Component map (Core picks by set)

| Component | Core picks worth a contract | Expressive options |
|---|---|---|
| Button | Press Down, Load & Success, Button Fail, Copy Feedback, Hold to Confirm | Ripple, Shine Sweep, Confetti, Liquid Rise |
| Switch / checkbox / radio | Slide with slight stretch, check draw, Tri-state (dash bends to check), Select All cascade | Liquid Toggle, Day & Night, Pop Burst |
| Segmented control / tabs | Sliding Thumb, Clip Text, Width Morph, Worm Underline, Badge Pop | Liquid Bulge, glass set, 3D Flip |
| Text field | Floating Label, Underline Grow, Live Validation, Password Reveal, Char Counter, Auto Grow, Tag Input, Ghost Complete | Glow Border |
| Error | Shake Input, error toast, inline message slide, Password Rules | Zigzag Underline, Letter Jitter |
| Verification code / PIN / password strength | Box fill in turn, success wave, Stretchy Focus, Strength Meter, Flow Fill, Digit Peek | Digit Spin, Spark Feed |
| Dialog | Scale Pop (from 72% with soft overshoot), Soft Focus (backdrop blur) | Spring Drop, Hinge Swing, Wobble In |
| Sheet / drawer | Snap Points, Drag to Close, Rubber Band, Stacked Sheets, Backdrop Blur, Resize Steps | Mini Player |
| Menu / popover / command | Anchor Pop (grow from the trigger edge), Staggered Dropdown, Button to Panel, Command Palette | Gooey Menu, Card Deal, Drum Roll |
| Accordion | Chevron Rotate, Plus to Minus, One at a Time, Nested, Expand All, Price Breakdown | Card Lift, Chart Reveal |
| Toast / notification | Stacked Toasts, Swipe to Dismiss, Countdown Ring, Snackbar Push, Merge Counter, Bell Badge | Island Expand, Gooey Drop |
| Loading | Skeleton Shimmer, Skeleton Pulse, Progress Bar, Step Status, spinners, Blur-up Image, Percent Count | Breathing Orb, Morphing Blob |
| Success | Check Draw, Progress Complete, Checklist | Confetti, Stamp, Sparkle |
| Slider / stepper | Value Bubble, Snap Ticks, Price Range, Soft Press, Side Slide | Wavy Track, Rubber End |
| Progress steps / pagination | Numbered Steps, Segment Bar, Back & Next, Elastic Glide | Order Tracking, Skill Path |
| Number counter | Smooth Count, Odometer Roll, Spring Stagger | Split Flap, Decode Lock |
| Date / colour picker | Side Wipe, Dot Swell, Halo Slide, Check Pop | Paint Drop, Turntable Spin |
| Carousel | Pill Dots, Snap Peek, Page Counter, Story Bars | Cube Turn, Circular Wheel |
| Screen transition | Push Slide, Fade Through, Shared Element, Card Expand, Stagger In, Swipe Back | Split Doors, Blinds, Liquid Wipe |
| Swipe actions (touch) | Swipe to Delete, Reveal Actions, Multi-Stage, Peek Hint, Inline Undo | Liquid Delete, Genie Bin |
| Search | Icon Expand, Live Suggestions, Focus Morph, Filter Chips, Search Loading, No Results | Magnifier Lens |
| Theme toggle | Line by Line, Portal Open (circle reveal) | Theme Flip, Eclipse Slide |

## What the pack does not give us

These gaps are ours to close; a system cannot ship without them.

- **Reduced motion.** No prompt covers it. Only the recipes mention it, in one line: swap moves for
  short fades and drop squash, shake and pop. Every contract needs its own fallback.
- **Interruption.** Everything is a fixed timeline. Real controls get re-tapped mid-move. Springs
  must carry on from the current value and velocity; timed moves must reverse from where they are.
- **Velocity.** Releases ignore how fast the finger was moving. Real sheets and swipes need it.
- **DOM cost.** Canvas makes everything cheap. In the DOM, keep to transform and opacity, and treat
  blur, glow, liquid and particles as costly (see `motion-performance`).
- **Platform fit.** The stage is a phone and the input is a finger. Desktop needs hover, focus and
  keyboard paths, which the pack never shows.
- **Frequency.** Nothing says how often a user meets an effect. Apply the frequency gate in
  `motion-transitions` before giving a much-used control any flourish.
- **Screen readers.** Only the recipes mention live regions and `aria-invalid`.

## Fit by system

**Unicron** (React, Tailwind, shadcn on Base UI, sonner, cmdk; public; personal-solo).
Strong fit. Its apps map straight onto pack sets: Lockdown onto verification code, PIN keypad,
password strength, password reveal, copy to clipboard, hold to confirm and countdown ring; Mailbird
onto swipe actions, send, undo send, search, command palette and toasts. Today it has two durations
and one curve. The first step is to widen the token set (an exit curve, an emphasis curve, a
slower "move" duration, two or three springs, a stagger step, press depth). The second is to write
motion contracts for the 28 primitives, Core tier only. Expressive goes behind a variant or stays
in the apps.

**CDS** (Centric, employer, enterprise and data-dense, desktop first).
Selective fit. Take the token layer, the Firm spring or none at all, and Core tier only. The useful
sets are loading, validation, toast, dialog, side panel, accordion, tri-state and select-all,
filter chips, segmented control, number change and chart reveal. Touch-only sets (pull to refresh,
swipe actions, bottom sheet) matter only where CDS runs on mobile. Start with an audit of the motion
CDS already has; the vault holds no record of CDS motion tokens. Employer rules apply: branch, PR,
human review, and no pack content in the repo.

## Open questions

- Licence scope for CDS (Sean).
- Whether Unicron takes a spring library (Motion) into `@unicron/ui`, or keeps springs in CSS via
  `linear()` easing and leaves gesture physics to the apps.
- Whether Figma carries motion tokens as variables or only as documentation.
