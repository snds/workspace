# Lockdown found-2-harness: states, steps, e2e selectors and tests filed by owner; `pnpm shots:built`; lane mode

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice found-2 of the Lockdown rebuild. No product change and no screen built, so no pictures went to `shots/built/lockdown/`._

## Summary

- **Commits** on `claude/keen-ritchie-q2hgb2` in `/home/user/lockdown`, not pushed:
  - `33df0bb` Redesign harness: states, steps, e2e selectors and tests filed by owner; pnpm shots:built (doc 63)
  - `ff428be` Doc 63: the picture comparison and the lane-mode probe, as run
  - Between them sits `33c89ed` (rusqlite 0.40 → 0.41), which another session put on the branch while I worked. See "Warnings" below.
- **Checks:** `checks.sh found-2`: 26 of 26 steps `exit=0`. Desktop 299 tests (was 290), web 60 unit and 13 end to end, extension 80, engine check in Chromium and Firefox, cargo fmt.
- **Pictures:** `pnpm shots`, strict: 1,070 of 1,070, 0 failures. No existing picture changed except `extension-popup-code`, on purpose.
- **Lane mode:** proven in a second worktree. No cargo build, the shared target the same size to the byte, the web e2e on port 8899.
- **Ratchet, counted by reading:** `className` 4 (desktop) and 0 (popup). Look-alikes 0 and 0.
- **The record in the repo:** `docs/plan/63-redesign-harness.md`. `design/capture/README.md` has the commands. No decision used (D710 to D719 are free).

## What was built

There are no screens. By area:

| Area | What |
|---|---|
| Shots | `pnpm shots` unchanged (1440×900, 390×844). `--sizes` takes any window: `768x1024` is medium, `844x390` a phone on its side. New `--scale` (1 to 4). |
| `built` | Optional `built: { area, screen, kind: "drawn" \| "undrawn" }` on a state. |
| `pnpm shots:built --out <dir> [--only <prefix>]` | Every state with `built`, at scale 2, light as stone, dark as graphite, to `<dir>/<drawn\|undrawn>/<area>--<screen>__<phone\|desktop>__<graphite\|stone>.png`. Extension states at natural size, named `__desktop__`. It writes only its own pictures, deletes nothing, reads no earlier manifest, and writes `manifest--<run>.json`. It needs `--out`. Two states that name one place stop the run. |
| States by owner | `desktop.tsx`, `desktop-more.tsx` and `web.tsx` are gone. `states/shell.tsx` (foundation, 12 states), `vault.tsx` (102), `screens.tsx` (64), `edges.tsx` (51); `devtools.tsx`, `server.tsx`, `extension.tsx` keep their files. `states/defs.tsx` (foundation) mounts the apps. Every id is unchanged. |
| Step helpers | `states/steps/{shell,vault,screens,edges}.ts`. `go(placeId)` returns steps and presses the sidebar today. `open`, `openItem(title)`, `itemAction("Share")`, `reveal(label)`, `newItem(entry)`, `answerGate(password)`. |
| Fixture | `fixture/shape.ts` (foundation): the design's shape, opted into by a state. `fixture/lane-{vault,screens,edges}.ts` for each lane's own set-up. The seed is unchanged. |
| New states | `desktop-vault-long` (300 rows), `desktop-item-login-methods`, `desktop-item-login-passkey`, `desktop-item-note-network`, `desktop-codes-expiring`. 288 states now. |
| Clock | Every state is captured with the clock pinned except the in-page frames (`live_clock: true`). `extension-popup-code` now draws the same code in every run. |
| Web e2e | The six specs hold no selector. `apps/web/e2e/steps/`: `nav.ts`, `gate.ts` (foundation); `items.ts`, `search.ts`, `health.ts` (vault); `unlock.ts`, `settings.ts` (screens); `editor.ts`, `sharing.ts`, `codes.ts`, `devices.ts` (edges). |
| Split tests | Eight files became 31, one per component. Doc 63 §4 has the table. |
| `checks.sh` | Reads `LOCKDOWN_REPO` (default `/home/user/lockdown`) and keeps the caller's `LOCKDOWN_E2E_PORT` (default 8811). `LANE=1`: no cargo, wasm or native build. A new step, `desktop-classname`, runs the counter. |
| `count-classname.mjs` | `node $S/tools/lockdown/count-classname.mjs <checkout> [--list]`. Reads each scan config, prints `desktop 4` and `popup 0`, exits 1 over the baseline. |

## How I know the split changed nothing

- Before and after, I wrote out every state's steps, set-up, answers and mount from an unminified build and compared them: **283 states, 0 differences.**
- Pictures against found-1's set: 1,050 compared. 891 identical, 144 within 50 pixels. 15 differed more:
  - 13 were machine load (load 15). Taken again, all were identical or within 50 pixels. The re-taken files are in the after set.
  - 2 are `extension-popup-code`, which now has a pinned clock. Two runs gave the same file.
- Test bodies were copied byte for byte by a script (`$S/ld-f2/split-tests.cjs`).

## Tests changed

None is weaker. Two places where one test became several (doc 63 §4):

- **bridges:** one test rendered eight components and asserted "no text". It is now eight tests, one per component, each with that assertion. 10 became 17.
- **item-share:** the two share flows mount `ItemShare` directly, every assertion kept. The four tests about the detail moved unchanged to `vault/detail-share-entry.test.tsx`, plus one new test that Share opens from the detail. `item-share.test.tsx` gained one test that `ItemShare` offers nothing for a shared item or a crown jewel. 6 became 8.

## Left out, and why

- **No state has `built`.** No screen is finished. I proved `shots:built` with a temporary one: four 2× files (2880×1800 and 780×1688), right names, a file and a manifest already in the folder untouched. Then removed it.
- **No state for a pairing and a passkey request at once.** The fixture has both (`PAIRING_REQUEST`, `PASSKEY_REQUEST`); the two existing approval states use them. The shell slice decides how two requests queue.
- **A step helper only where a state crosses owners.** A lane's own clicks inside its own states stay inline.
- **Older docs still name the old test files** (docs 16, 22, 23, 31, 45). They are records; doc 63 §4 is the map.
- **The baton** (`07-projects/28-lockdown/SESSION-STATE.md`) is not updated.

## Departures from the slice text

1. **`go()` returns `Step[]`,** so states write `...go("codes")`. The shell slice can then make one place take several steps.
2. **`only` (keep some items) is in `states/defs.tsx`,** foundation-owned. Two lanes use it, so it could not live in one lane's fixture file. `lane-vault.ts` is empty for now.
3. **The link pages' e2e helpers are in `unlock.ts`** (screens), not `sharing.ts`: the screens lane owns those pages.
4. **`export/export-dialog-age.test.tsx`** holds the bridges test that renders the export dialog.
5. **`checks.sh` gained a step** (`desktop-classname`), so the summary has 26 lines, not 25.
6. **Lane mode refuses to run if the lane's Rust differs from the main checkout's.** It stands on the main build's binaries.
7. **`web 50`** in the slice text is 60 since found-1.

## Warnings for the next slice

1. **`33c89ed` (rusqlite 0.41) landed on the branch while I worked.** It changes `Cargo.lock`. `$S/ld-copy/target` was built before it. So:
   - My `found-2` checks ran on the tree before it. I did not re-run them after it.
   - The next non-lane `checks.sh` run will rebuild SQLite and what depends on it. The disk had 5.3 GB free at the end. Watch it.
   - Until that rebuild, lane mode runs binaries from before the bump. Run `checks.sh <label> web extension` once in the main checkout first.
2. **I amended that commit by mistake** (`git commit --amend` just after it arrived), then put it back exactly: `git reset --soft 33c89ed`. `33c89ed` is untouched, and my doc edit is its own commit, `ff428be`. Check `git log` before amending on this branch: other sessions commit to it.
3. **Machine load was 10 to 19 throughout.** `pnpm shots` took 37 minutes. Re-take a surprising picture with `--only` into another folder before believing it.
4. **A worktree `/home/user/wt/lockdown-sqlite` (branch `wt/sqlite`) is not mine.** I left it.

## Unicron gaps

None new. The five new states add 8 `label-content-name-mismatch` findings (found-1's gap 3, `CodeDisplay`'s copy button). axe total: 140 → 148.

## Questions for Sean

None from this slice.

## Not verified

- `pnpm ds:ratchet` (CI runs it). Counted by reading.
- WebKit, the Tauri shell, the Rust workspace's clippy and tests. I changed no Rust and no product source.
- `--sizes 768x1024` and `844x390` over the whole set. The flag takes any size and the class rule is by width; I did not take all 288 states at those sizes.
- `shots:built` with three runs at the same moment. Each run writes its own files and its own manifest by design; I ran one.
- The checks after `33c89ed`.

## Commands

```sh
export S=/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad
# main checkout
$S/lockdown-gw/checks.sh <label> > $S/lockdown-gw/logs/<label>.out 2>&1; cat $S/lockdown-gw/logs/<label>/summary.txt
# a lane's worktree: its own free port, no Rust build
LANE=1 LOCKDOWN_REPO=/home/user/wt/<lane> LOCKDOWN_E2E_PORT=<free port> $S/lockdown-gw/checks.sh <label> desktop web capture extension
# pictures
cd <checkout>/design/capture && pnpm shots --out <dir>
pnpm shots:built --out $S/shots/built/lockdown [--only <state id prefix>]
node $S/tools/lockdown/count-classname.mjs <checkout> --list
```

- Install a worktree as the groundwork hand-off says (`pnpm install --frozen-lockfile` in `apps/web` and `design/capture`; `upnpm.sh <checkout> desktop install` and `… extension install`). It took 6 seconds.
- `ss` is not on this machine. To test a port: `python3 -I -c "import socket; socket.socket().bind(('127.0.0.1', 8899))"`.
- The before set for the next comparison is `$S/shots/after/lockdown/` (this slice's, 1,070 pictures). Found-1's is kept at `$S/ld-f2/shots-found-1/`.
- Logs: `$S/lockdown-gw/logs/found-2/`, `$S/lockdown-gw/logs/probe/`, `$S/ld-f2/shots-full.log`, `$S/ld-f2/pxcmp.txt`.
- Servers: none of mine left running. The probe worktree and its branch are removed.
