---
title: App redesign contract — rules every app build agent follows
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [24-vale, 26-synapse, 28-lockdown, 32-warpcore, 29-unicron]
---

# App redesign contract

_By Claude · Claude Code (cloud), 2026-11-13. Written by the orchestrating session for the agents
that rebuild Vale, Warpcore, Lockdown and Synapse on Unicron 1.0. It applies Sean's
[decision record](../design-direction-2026-11.md) and [rules.md](rules.md) to the facts the four
discovery specs found (`app-<name>.md`). Sean was away when it was written; every choice here that
is not his is listed as a question for him in section 8._

## 1. What "redesign" means here

1. **The look and the shell change everywhere.** Every screen in the app moves onto Unicron 1.0:
   the app's theme (`data-theme="<app>"`, graphite and stone), Geist, Carbon icons, the new
   components, the new desktop shell and the phone floating chrome.
2. **Drawn screens are built as drawn.** The Figma frames for the app are the target for layout,
   content hierarchy and flow. The app spec has a subsection and a screenshot for each.
3. **Undrawn areas are redesigned too** (Sean, 2026-11-13: "It would be a good idea to redesign
   areas of each app that were not part of the original Figma redesign"). The designs cover part
   of each product. Every screen and flow the Figma page does not draw gets a real redesign in the
   same direction, not a re-skin: its place in the navigation, its flow, phone and desktop
   layouts, both themes, and its empty, loading and error states. The design for each is written
   first as a brief in `app-<name>-undrawn.md` (this folder) and built from that brief.
   **Nothing that exists today becomes unreachable or stops working:** a redesign may move,
   merge or re-order a feature, but may not drop one. These designs are made in code; Figma has
   no frames for them (section 8).
4. **No fake data in product UI.** Where the design shows something the code has no data for, build
   the "smallest honest version" the spec names: leave the element out, or show what is true. Never
   hard-code the design's sample values. Never add a control that does nothing.
5. **No new backend features** in this pass (endpoints, core fields, schema). They are listed for
   Sean instead. A small read of data that already exists is fine.
6. **Recorded product decisions stand** (ADRs, D-numbers) unless the design visibly replaces them;
   then record the change the way the repo records decisions, as a proposal with the question for Sean.

## 2. Unicron only

- Components, tokens and icons come from `@unicron/ui` and `@unicron/tokens` 1.0. No hard-coded
  color, spacing, radius or font. No local look-alike of a Unicron component.
- Do not style a Unicron component through `className` (each repo's DSA ratchet counts it). Layout
  wrappers are plain elements in app code; looks belong in Unicron.
- A missing piece is a Unicron gap. Write it in your hand-off with the screen that needs it; build
  the app-level version in the app's extension layer only when the contract says the piece is
  app-level (Vale's calendar grids and pickers, Lockdown's card art, Warpcore's diagram theme).
- Secrets, codes and approvals in Lockdown are drawn only with Unicron's security components
  (`SecretField`, `CodeDisplay`, `ApprovalSheet`, `CrownJewel`). Never compose them from generic parts.
- Icons: run `unicron-codemod icons` first, then fix what `tsc` reports. Use the Carbon name the
  Figma frame shows for a place.
- `text-primary` and `bg-primary` now mean the app's identity color. Where the old code used them
  for "strongest ink", change to `text-foreground` (or `text-primary-text` for identity-colored text).

## 3. Shell and sizes

| Width | Shell |
|---|---|
| compact (under 600 px) | phone floating chrome: top row (lockup, profile or settings), bottom row (search, icon tab bar, create), status strip, scrolled behavior, scroll-edge fade |
| medium (600 to 1023 px) | the desktop shell with one content column: sidebar collapsed to its rail (Vale, Lockdown, Synapse) or the top bar (Warpcore); list and detail are pushed screens |
| expanded (1024 px and up) | the full desktop shell: sidebar or top tabs, list + detail |

- These breakpoints are a proposal (the sources name only 390 and 1440). Use Unicron's
  `useViewport` and frame parts; do not write media queries for the shell in app code.
- Phone tabs are the sections the app's Figma page draws. Other places are pushed screens.
- "Mobile" in this pass is the responsive web UI at phone width. Where an app has no phone target
  yet (Synapse's Tauri window, Vale), the layout is built and tested in a browser at 390 × 844 and
  the missing target is listed for Sean.
- Active state must be true: on a destination that is not a nav item, no item shows active.

## 4. Gestures

Row swipes use Unicron's `SwipeRow` with this app's actions (rules.md 7.1). Safety rules are not
optional: approvals never run on a swipe; a full swipe runs only a reversible action that the code
can really undo; a needs-you strip cannot be swiped away; every action has a non-gesture path. If
the outermost drawn action does not exist in the backend (Warpcore's Pause), the swipe ships
without a full-swipe action.

## 4a. One answer for the same job

[cross-app-decisions.md](cross-app-decisions.md) settles how all four apps handle messages (five
channels), needs-you, updates, sign-in and first run, settings, search and keys, switchers,
undrawn places on a phone, errors and empty states, confirmations, diffs, words, numbers and
widths. Follow it; it overrides a brief that says otherwise.

## 5. Emphasis

One primary button per screen (per layer when a sheet or dialog is open). Selected rows are
`primary-soft` with the 2 px edge. The live color only on live or agent activity. At most one
needs-you block or strip per screen, with one solid action. Critical and identity colors never
carry meaning alone: keep the icon, the word, the `+` and `−`.

## 6. How to work

- Read, in order: this file; [cross-app-decisions.md](cross-app-decisions.md); [unicron-contract.md](unicron-contract.md) sections 1 to 6;
  [rules.md](rules.md); your app's `app-<name>.md` in full; your app's `app-<name>-undrawn.md`
  (the briefs for everything Figma does not draw); the groundwork hand-off
  (`scratchpad/handoff/apps/<name>-groundwork.md`) for the exact install, check and screenshot
  commands; the repo's `AGENTS.md`; the project baton's Live handoff.
- Work in the repo on branch `claude/keen-ritchie-q2hgb2` (or the worktree you are given). Commit
  per slice with the repo's conventions. Never push; the orchestrator pushes.
- A slice is done when: the repo's checks are green (never by weakening or skipping a test), the
  tests that named changed controls are updated in the same slice, screenshots exist at
  390 × 844 and 1440 × 900 in graphite and stone for every screen the slice touched, and you have
  looked at each beside its Figma PNG and fixed what differs for no reason.
- **Screenshots for Sean** (he asked on 2026-11-13 to see the undrawn areas as they are built, and
  will give no feedback until all work is done). For every screen you build, save PNGs at twice
  the pixel density (`deviceScaleFactor: 2`) to
  `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/<app>/<drawn|undrawn>/`,
  named `<area>--<screen>__<phone|desktop>__<graphite|stone>.png` (phone 390 × 844, desktop
  1440 × 900). `undrawn` is for areas with a brief in `app-<name>-undrawn.md`. Save them as soon
  as the screen is right, not at the end of the slice; the orchestrator sends them on. A screen
  shown with realistic fixture data is fine; a broken or half-built screen is not sent.
- Self-check each built screen against rules.md section 12: reading text on the 4 px grid,
  spacing on the scale, one primary action, no hot spots, no glass, no decorative gradient.
- Keep accessible names stable where the design allows.
- Hand-off file per slice group at `scratchpad/handoff/apps/<name>-<slice>.md`: what was built,
  screen by screen; what was left out and why; Unicron gaps; questions for Sean; what is not verified.

## 7. Unicron while it is unreleased

Unicron 1.0 is not released until Sean merges its pull request and the release workflow tags it.
Until then each app **vendors the pre-release tarballs** the orchestrator names
(`unicron-tokens-1.0.0-pre.N.tgz`, `unicron-ui-1.0.0-pre.N.tgz`):

- Copy both files into the repo at `vendor/unicron/` (in the UI package's folder when the repo has
  several packages that install separately, otherwise at the root), and point the dependency lines
  and the tokens override at them with `file:` paths. CI can then install the app branch.
- Record it the way the repo records dependency changes, with a line that says: "Swap to the
  `@unicron/ui@1.0.0` and `@unicron/tokens@1.0.0` release URLs when Unicron 1.0 is released, and
  delete `vendor/unicron/`."
- Supply-chain checks (Lockdown) must still pass; if one refuses a `file:` dependency, say so in the
  hand-off and do not weaken the check.

## 8. For Sean: choices made here

1. Undrawn areas are redesigned from written briefs (`app-<name>-undrawn.md`), in code only. Figma
   has no frames for them. Each brief is a proposal for Sean to review beside the built screens.
2. Drawn features with no backend are left out or shown in their smallest honest form (1.4, 1.5).
3. The three width classes and what each shell does at medium width (section 3).
4. "Mobile" is the responsive web UI at phone width; no new native or packaged phone target.
5. Each app spec's own list of questions (its "Risks and open questions") still stands.
