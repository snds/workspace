---
tags: [unicron, cds, motion, plan-prompt]
created: 2026-11-12
status: ready-to-send
---

# Motion plan prompts — Unicron and CDS

Two prompts for Sean to paste into the Unicron session and the CDS session. Each asks for a
**plan only**. Source synthesis: [[ui-motion-pack-for-design-systems]]
(`08-knowledge/design/ui-motion-pack-for-design-systems.md`). The CDS prompt lives here because the
CDS project folder is employer-scoped; nothing from the pack goes into that repo.

**Before sending the CDS prompt:** confirm which licence the Gumroad receipt shows. The Personal
licence excludes client work and does not clearly cover employer work.

---

## Prompt 1 — Unicron

```text
Plan (do not build yet) a motion layer for Unicron. Work in plan mode and give me a plan I can approve.

Background
- I bought a library of 450 UI micro-interactions (75 component sets, 3 screen recipes). It is at
  /Users/snds/Desktop/UI-Motion-Prompts-Pack. A synthesis of it, written for design-system use, is
  in the workspace at 08-knowledge/design/ui-motion-pack-for-design-systems.md. Read the synthesis
  first. Open the pack itself only for the sets you are planning (prompts/NN-<set>-partN.md and the
  matching demos/<set>-partN.html).
- Licence: the pack is paid and must not be shared. Unicron is a public repo. Never copy prompt text
  or demo code into the repo, a PR, an issue or the docs. Build from the ideas and the values, in
  our own code and words.

Where Unicron is today
- Motion tokens: --motion-fast (120ms), --motion-base (200ms), --motion-ease. One curve, two
  durations. Tailwind's default transition is mapped to them.
- Components animate through Tailwind classes on shadcn / Base UI parts, plus sonner and cmdk.

What the plan must cover, in this order
1. Audit. List every transition and animation in packages/ui today: component, trigger, property,
   duration, curve. Flag literals that bypass the tokens.
2. Tokens. Propose the widened set, tier 1 values and tier 2 roles. Candidates from the synthesis:
   - durations around 100 (press), 120, 200, 280 (state change), 400 (move across space)
   - curves: enter (ease-out cubic), exit (ease-in cubic), move (ease-in-out cubic), emphasis (back,
     about 12% overshoot)
   - springs as stiffness/damping at mass 1: settle (about 225 / 19), firm (about 300 / 26), pop
     (484 / 19.8, expressive only)
   - stagger step (50ms), press depth (about 4% large, 10% small)
   Say which become CSS custom properties, how springs are expressed (CSS linear() easing or a
   library), and what changes in build.mjs, check.mjs and the token lint.
3. Primitives. A small set of named recipes built only from tokens: press, pop-in, slide-in,
   collapse, stagger-in, draw-check, shake, ripple, roll-number, rubber-band, shared-element. For
   each: CSS-only or needs JS, and where it lives.
4. Component motion contracts. For each existing primitive in packages/ui, one row: trigger →
   properties → primitive and tokens → stagger → behaviour when interrupted → reduced-motion
   fallback. Use the "Core picks" column of the synthesis component map. Keep the Expressive column
   out of defaults; propose how an app opts in (a variant, a data attribute or an app-level layer).
5. App-driven priorities. Rank by what the consumers need:
   - Lockdown: verification code, PIN entry, password strength, password reveal, copy to clipboard,
     hold to confirm, countdown ring (CodeDisplay already has a ring).
   - Mailbird: swipe actions, send and undo send, search, command palette, toasts.
   - Synapse: dialogs, sheets, select and dropdown lists, command items.
6. Gaps the pack leaves open. The plan must answer each: prefers-reduced-motion for every contract;
   interruption and reversal; release velocity for drags; keyboard, hover and focus paths; cost of
   blur, glow and particles in the DOM; how often a user meets each effect.
7. Dependency decision. Recommend one: CSS only; CSS plus the Motion library inside @unicron/ui;
   or CSS in the system and physics left to the apps. Give bundle and API consequences.
8. Verification. How each contract is tested: unit tests on tokens, visual QA captures of start,
   middle and end frames, a reduced-motion run, and the DSA ratchet staying green.
9. Docs and playground. A motion page in docs, a playground view that plays each contract, and the
   DESIGN.md update.
10. Slices. Break the work into small PRs with changesets, tokens first, and name the first three.

Constraints
- Transform and opacity by default. Anything else needs a stated reason.
- No motion ships without a reduced-motion fallback.
- Nothing longer than 400ms in a default, and no visible bounce on a control used many times a
  minute.
- Follow docs/06-contributing.md and the token tiers already in place.

Output: the plan, the open questions for me, and the first slice you would start with.
```

---

## Prompt 2 — CDS

```text
Plan (do not build yet) how CDS should gain a motion foundation. Work in plan mode. This is
employer work: feature branch, PR, human engineer review, no direct pushes, no self-merge.

Background
- I studied a commercial library of 450 UI micro-interactions and reduced it to a design-system
  vocabulary. The findings below are my own summary. The library itself is personally licensed and
  must not enter this repo in any form: no prompt text, no demo code, no file names. Use only the
  values and ideas written here.

Findings to plan from
- Almost all good UI motion uses four curves: enter (ease-out cubic), exit (ease-in cubic), move
  (ease-in-out cubic) and a rare emphasis curve with slight overshoot.
- Durations cluster in three bands: 100–200ms for presses and exits, 200–300ms for entrances and
  state changes, 300–400ms for moves across space.
- Springs suit consumer apps. For a dense enterprise product use a firm spring with no visible
  bounce (damping ratio 0.75 or more), or timed curves only.
- Lists stagger by 40–70ms per item, capped so a long list does not wait.
- A press is a fast scale-down (100ms) and a quick return; 3–5% on large controls.
- Motion that earns its place in a product: press and focus feedback; open and close for dialog,
  side panel, menu and accordion; a selection indicator that slides (tabs, segmented control);
  inline validation and error; loading that resolves into success or failure in the same control;
  skeleton and progress; toast enter, stack and dismiss; tri-state checkbox and select-all cascade;
  filter chips re-flowing a grid; numbers that count or roll to a new value; chart bars and lines
  that grow or morph between ranges.
- Every flow step waits for a real event. Pending states can last any length. Failure has its own
  path back.

What the plan must cover, in this order
1. Audit what exists. Every transition, animation and keyframe in CDS code, and any motion values in
   the Figma library: component, trigger, property, duration, curve. Count literals and distinct
   values. This is the baseline.
2. Tokens. Propose a motion token set that fits the CDS token tiers and naming: durations, curves,
   stagger, and whether a spring is in or out. Map every audited literal to a token or mark it for
   removal.
3. Component motion contracts. For each CDS component that should move, one row: trigger →
   properties → tokens → behaviour when interrupted → reduced-motion fallback. Start with the list
   in the findings. Say which components should not animate, and why.
4. Density and frequency. CDS screens are dense and used all day. State the rule for when motion is
   dropped or shortened (for example in tables, on repeated row actions, at compact density).
5. Accessibility. prefers-reduced-motion for every contract, no flashing, focus never lost during a
   transition, live-region behaviour for validation and toasts.
6. Performance. Transform and opacity by default; a rule for large tables and long lists; how it is
   measured.
7. Figma. How motion tokens and contracts are recorded for designers (variables, documentation
   page, prototype settings) and how parity with code is checked.
8. Rollout. Small PRs, tokens first, then two or three pilot components. Name reviewers and what
   each PR must show (before and after capture, reduced-motion capture).
9. Out of scope. Decorative effects, particles, liquid and 3D flips. Touch-only patterns unless a
   CDS mobile surface needs them.

Output: the plan, the open questions for me and for the engineering reviewers, and the first PR you
would open.
```
