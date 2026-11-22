# Hand-off: fixes from the clean-copy verification (Unicron 1.0)

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Checkout `/home/user/unicron`, branch
`claude/keen-ritchie-q2hgb2`, 3 commits on top of `b7e6c64`: `5f618e2` (components, tests,
playground), `8b91af3` and `ce4c4dc` (docs). Working tree clean. 11 files, +271 / −54._

**I pushed nothing, but two of the three commits are on origin.** The remote ref's log shows a push
from this checkout at 10:23:05 UTC, 30 seconds after I made `5f618e2` and `8b91af3`. It was not
mine: another session did it, as in the earlier passes. `ce4c4dc` (one docs paragraph) is local
only; the branch is 1 ahead of origin.

## 1. State

All from the committed tip `ce4c4dc`.

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test && pnpm -r pack --dry-run` | **exit 0.** Lint: the same 2 old warnings (`run-trace.tsx:97`, `agent-prompt.tsx:379`). Contrast: 2916 gated measures pass in 8 modes, 330 named exceptions, 440 reported only (all unchanged). Unit tests: 104 files, **1477 tests** (was 1475), plus 39 node tests. No tarball written. |
| Browser suite (`cd apps/playground && PW_PORT=4955 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium npx playwright test`) | **557 / 557** (was 554; 3 new). Chromium only. Run on the tree before `ce4c4dc`, which changes one docs file; the built page has the same md5 before and after. |
| `pnpm ds:ratchet` | not runnable here |
| Screenshots | 12 fresh in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2-fixed/` (section 4) |

Ports: 4951 to 4955 were free (a connect was refused). I started my own static servers on 4951 to
4954 (copies of the build, with and without the policy header, to reproduce and to compare) and
`vite preview` on 4955 (working directory `/home/user/unicron/apps/playground`; the page it served
had the md5 of this checkout's `dist/index.html` before each test and shots run). I stopped all of
them; the five ports are free. I killed nothing I did not start.

Commit trailer: the task text asked for "Claude Opus 5.5". The session's attribution rule gives
`Claude Fable 5.2`, the model that did the work and what every earlier pass used. I used that.

## 2. Each finding, in one line

| # | Finding | What I did |
|---|---|---|
| 1 | **Strict policy: ScrollArea and Select add a style tag** | **Real, and worse than reported for one case.** Reproduced on the baseline build under the same policy: the `scroll-area` view and the `select` view (it mounts with a list open) each get one refused `.base-ui-disable-scrollbar` tag (hash `kLmv…`), one console error. Fixed in `scroll-area.tsx` and `select.tsx`: both sit in Base UI's `CSPProvider disableStyleElements`. Now 0 tags, 0 refusals of theirs. |
| 2 | **Docs: the override under `"pnpm"` in package.json** | **Real.** Reproduced with the two tarballs: pnpm 12.18.0 warns that the field is not read, then `ERR_PNPM_FETCH_404`. `docs/05-consuming.md` now puts the override in `pnpm-workspace.yaml` for every pnpm repo, says the package.json field is read by pnpm 10 and older only, and says npm needs none. |

### What finding 1 did not say

- **"Nothing breaks visually" was not true for a Select with `alignItemWithTrigger`.** There the
  inner list is what scrolls, and Base UI's tag was the only thing hiding its bar. The
  `no-scrollbar` class sat on the popup, which does not scroll in that mode. Under the policy the
  list showed a 15px bar (345 of 360 wide, measured with the browser's classic bars left on).
  The suggested fix alone (the provider) would have shown that bar in every app, policy or not.
  So `no-scrollbar` moved to the inner list. Now 0px, with or without the policy.
- **The playground itself is refused a tag on every view**, three per page load (hash `skqu…`).
  It is next-themes' `disableTransitionOnChange` in `main.tsx`, not a part of the system. I left
  it; the new checks name that one tag and let nothing else through. `docs/05-consuming.md` now
  tells an app with a strict policy to leave that prop out.

### One more fix, found while checking (not in the findings)

`SelectContent alignItemWithTrigger` cut the list short of the trigger when the chosen option was
far down a long list: the popup kept the `--available-height` cap (the room on one side of the
trigger), so the chosen row sat hidden behind the lower arrow. Measured at 1280 × 900 with 22:00
chosen of 24 hours: row at 589 to 629, trigger at 628 to 676. One class
(`data-[side=none]:max-h-none`) lifts the cap while Base UI is sizing the list. Now the row is at
632 to 672 in all 8 cases I measured (900 and 720 tall; 22:00, 12:00, 01:00, 23:00), and the list
stays on screen.

### Tests

| Where | What |
|---|---|
| `scroll-area.test.tsx`, `select.test.tsx` | no `<style>` tag in the document; the inner list carries `no-scrollbar`. Both fail without the change (run against the old files) |
| `parts.spec.ts`, 3 new | the Toaster, a ScrollArea and a Select under `default-src 'self'; style-src 'self' 'report-sample'; …`: nothing of theirs refused, no tag left, the policy proven on by a probe tag. ScrollArea: its viewport scrolls and has no bar. Select: the list that is open at mount is clean; then the long list opens clean, scrolls inside with no bar, shows an arrow, and its chosen row meets the trigger. The ScrollArea and Select checks fail on the old build (run against it); the Toaster one passed there already |
| `shell.spec.ts`, 115 existing tests extended | every view mounts **and leaves no `<style>` tag in the page**. No extra page loads. Fails on the old build for `scroll-area` and `select` |

### pnpm versions, as measured (same `package.json`, same two tarballs)

| pnpm | Override in package.json | Override in pnpm-workspace.yaml (single package, nothing else in the file) |
|---|---|---|
| 9.15.9, 10.0.0 | installs | fails: "packages field missing or empty" |
| 10.5.0 | not run | fails: 404 (the file is read, the override is not) |
| 10.6.0, 10.7.0, 10.9.0, 10.12.1 | not run | installs |
| 10.28.0 (what the apps pin) | installs | installs |
| 11.28.12 | fails (the verifier's log) | installs |
| 12.18.0 | **fails**: warning, then 404 | installs |

npm 10.9.9 installs both tarballs with no override and one copy of the tokens. So the doc also
says **pnpm 10.6 or later**, which the finding did not ask for. Vale, Lockdown and Warpcore
already keep the override in `pnpm-workspace.yaml`.

## 3. What a reviewer should distrust

- **The provider's setting reaches everything inside a `ScrollArea` and a `Select` list.** A Base
  UI part an app places there adds no tag either, so a raw Base UI scroll area inside ours must
  hide its own bar. And a nonce from an app's own `CSPProvider` is not passed on inside the two.
  Base UI uses the nonce only for a server-rendered Tabs indicator or Slider thumb. No app here
  imports Base UI directly (I searched the four checkouts). Keeping the nonce would need Base
  UI's internal context (`@base-ui/react/internals/csp-context`); I did not import an internal.
  The docs say both.
- **On a touch screen, and when Base UI falls back from the trigger, a list with
  `alignItemWithTrigger` now keeps its scrollbar.** The popup scrolls there, as every other Select
  list does; before, the class on the popup hid its bar and no arrow showed. This is Base UI's own
  behaviour, but it is a change. The `data-align-trigger` attribute on the popup is gone (nothing
  read it).
- **The cap fix is outside the two findings.** It is one class in a file I was already changing,
  and a browser check holds it. Revert `data-[side=none]:max-h-none` if you want it reviewed alone.
- **`shell.spec.ts`'s new line rests on the built playground having no `<style>` tag of its own**
  (its CSS is a linked file). True for `vite build`; not for `vite dev`, which the suite never uses.
- **CI has not run on this.** The new checks pin no glyph widths (a computed `scrollbar-width`,
  booleans, and two box middles).
- **Chromium only.** WebKit hides a bar with `::-webkit-scrollbar`, which `no-scrollbar` also sets;
  I could not run it.
- The two docs commits are my words. The version table above is what I ran; I did not run pnpm
  10.5.x patch releases or 11.0.

## 4. Screenshots

In `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2-fixed/`,
all from the final build:

- `select__…` and `scroll-area__…` in `warpcore-graphite` and `vale-stone`, at 1440 × 900 and
  390 × 844 (8, by `shots.mjs`). The four `scroll-area` pictures are pixel-identical to the ones in
  `u2-merged`. `select` gains the new specimen at its foot.
- `states__select-aligned-open-under-policy__…` in the same two modes, at 1280 × 900 (a pointer)
  and 390 × 844 (touch), 4 pictures: the long list open under the policy, with the browser's
  classic scrollbars left on, so a bar would show.

I looked at all 12. The "before" picture with the 15px bar is
`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vf/before__select-aligned-open-under-policy__warpcore-graphite.png`.
Scripts and logs (scratch): `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vf/`
(`scripts/`, `logs/`, `install/` for the pnpm runs).

## 5. What remains open

1. **A Select's scroll arrow covers the list's rule.** The arrow is a solid 24px strip across the
   full width at the list's edge, so the 1px rule is missing at that end and for 24px down both
   sides (seen in the state pictures; it was there before this pass). Only lists that scroll
   inside show it, which today means `alignItemWithTrigger`. For the primitives owner.
2. **The playground's own theme switch is refused under a strict policy** (next-themes'
   `disableTransitionOnChange`). Dropping the prop would let the checks expect no refusal at all,
   but the existing Toaster check uses that refusal to prove the policy is on, so both would
   change together. For the styles owner.
3. **No changeset line.** Nothing here breaks an app; the 1.0 changeset is the integrator's.
4. **The nonce** (section 3) if an app ever server-renders with a nonce policy.
5. Still open from earlier passes, untouched: everything in `u2-docs.md` section 5 and
   `u2-fixes-should.md` section 4.
