# Synapse F7: the one review pattern — Harnesses › Review and Checks › Fixes

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice F7 of the Synapse rebuild (brief Y-09; drawn Desktop / 02 `43:1066`, Mobile / 02 `42:232`)._

## Summary

- **Done.** One commit, `40c7ece`, on `claude/keen-ritchie-q2hgb2` in `/home/user/synapse`. **Not pushed.**
- **ReviewLayout is in `app/src/shared/review/`** and is the frozen pattern for B2, A4, C5, C6, C2 and C4. Those uses pass their own verbs and calls as props.
- **Harnesses › Review** (drawn) and **Checks › Fixes** (Y-09) are built on it. The fix and proposal peeks use it too.
- **Another agent committed on this branch while I worked.** `64fe52c` ("Row with actions: ListRow's props by name") dropped `status` from `RowWithActions`. I added `status` back, passed by name with no spread. Something also staged `brand/name-ledger.json` in the shared index: it re-adds an entry for the deleted `HealthView.tsx`. That change is not mine. I kept it out of my commit and **left it staged as I found it**.

## The gate (tree at `40c7ece`)

| Check | Result |
|---|---|
| `npx tsc --noEmit`, `npm run build` | 0 |
| `npm test` | 0: 300 tests, 299 pass, 1 skipped (new: 12 review-model tests, 1 phone-screen assertion group) |
| `npm run a11y` | 0, run twice (before the `status` fix and again at `40c7ece`): 172 screen states and 4 interruptions × desktop and phone × 2 themes, 0 serious or critical, 0 `NOT CHECKED`, 0 touch targets under 44 px on built screens. About 40 min a run on this shared machine |
| `python3 scripts/name-ledger.py` | 0 ("OK"; one older WARN about the stale HealthView entry) |
| `check-schemas.py`, `template-check.py` | 0 |
| `sy-allowlist.py` | 0: 94 called, 101 allowed, 0 missing. No new service method |
| Look-alikes (`lookalikes.cjs`) | 3 (Field, ItemLine, StatusItem; all older), baseline 3. `ReviewLayout`, `FileDiffs`, `RejectConfirm` and `ProposalReview` are not flagged |
| `className` on a Unicron part, or a JSX spread onto one | None in the new files (checked by reading and grep) |
| cargo | Not run. No Rust changed |

Logs: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse-F7/`.

## Headless checks (built app, sample data)

Probe: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/tools/synapse-f7-probe.mjs`. The served build ran on port 33511 and was stopped.

- **Harness review, desktop and phone.** `syDev.calls()` held no `apply`, `dismiss` or `undo` after the page loaded. After pressing Approve it held exactly one `apply`. The toast read "Approved" with Undo. The state Badge read "Applied".
- **Reject on a fix.**
  - Pressing Reject opened the question, with focus on Cancel.
  - Cancel called nothing.
  - Reject, then the yes, called exactly one `dismiss`. The toast read "Rejected".

## What was built

### `shared/review` (the pattern)
- **`ReviewLayout`**, in this order:
  1. The head: an overline (`ReviewOverline`; ids keep their case) and the title.
  2. Notices.
  3. `FieldRow`s, with empty rows left out.
  4. `FileDiffs`.
  5. The action row.
  - **Where it stands:** a detail column (`as="column"`, using `DetailColumn`) or a peek (`as="peek"`).
  - **`decision` prop:** `approve` (primary), `reject` (secondary; asks first when it has `words`), `undo` (secondary) and `cancel` (text). Each verb sets its own label, short label and icon. The other uses pass "Change in n files", "Bring in n files", "Connect", "Apply" or "Trust this version".
  - **Busy and failures:** a working button keeps its label.
    - A refused primary whose message says the file changed since the draft shows a critical Banner at the top: "The file changed since this was drafted. Nothing was written.", with the service's words. The proposal stays.
    - Any other failure is one critical line under the buttons: "Nothing was written: …".
  - **Phone:** a neutral extended `FloatButton` REJECT (or UNDO, or the cancel) at the start, and a primary extended APPROVE at the end. They are registered after the column, so they replace `DetailColumn`'s own overflow-only bottom row.
- **`FileDiffs`**
  - One `DiffBlock` per file, with path, `+n −n` and the state Badge. Added lines use the neutral wash and removed lines `critical-soft`; DiffBlock's own `+` and `−` marks are always shown.
  - The first file is open and the rest are folded.
  - Past 5 files a file list ("Files nn") comes first, and a row opens its block and scrolls to it.
  - Long files show 80 lines, then "Show n more lines".
  - **Phone:** always the file list. A row pushes its diff as a screen (`AppFramePeek`): the file name as title, the folder as overline.
  - Loading, failed (critical Banner with Try again) and empty states are drawn.
- **`RejectConfirm`:** `ConfirmDialog` with "Reject this fix?" (or "Reject this change?") and "It won't be offered again.". Focus is on Cancel and the yes reads Reject. It is a sheet on a phone.
- **`ProposalReview`:** wires a saved proposal to `apply`, `dismiss` and `undo`.
  - Toasts: "Approved" with Undo, "Rejected", "Undone".
  - `CLAUDE CODE` shows in the overline and row meta only when an `agent_fix_jobs` entry's proposal is this one.
  - **Fields for a fix:** WHAT IT DOES (`why`), WHAT TO WEIGH (review context, when needed), STATE, DRAFTED.
  - **Fields for a harness change:** WHY, WHAT TO WEIGH, and STATE once decided.
  - **Notices:**
    - A replaced proposal gets an info Banner naming its replacement (the newest later proposal touching the same files), with "Open it".
    - When the run that filed it is blocked, a compact warning Banner shows the gate's note, and Approve stays.
- **`model.ts` (pure, tested):**
  - The state's status word (REVIEW, APPLIED, UNDONE, REJECTED, REPLACED) and its action row.
  - The chip, and the list order.
  - `splitDiff` splits a unified diff by file into ADDED, MODIFIED, DELETED or RENAMED. It accepts bare `---`/`+++` pairs and `diff --git`, and a removed line starting with `-- ` stays a line.
  - `diffStats`, `statsWords` (`+n −n` with a true minus), `changedSinceDraft`, `replacementOf`, the overline and meta words.
  - `fixesOf` and `harnessChangesOf`, the same split the needs-you block makes.

### Harnesses › Review (drawn)
- **Address:** `/harnesses?tab=review&proposal=<id>`. `places/harnesses/index.ts` now sends `tab=review` to `review/ReviewView.tsx`. It is not a tab in the views row.
- **Desktop:**
  - The status line reads `WORKSPACE // HARNESSES // REVIEW`, and on the right `PROPOSED // {ago}` (`usePlaceFact`).
  - The list: `PROPOSED // nn`, "Review", rows with title, `{n} FILES // {ago}` and REVIEW. The first waiting row is chosen beside the detail.
  - A "Decided" section lists applied, rejected and other decided changes, so an applied change can still be undone. Fixes no longer lists harness changes (below).
- **Phone:** a pushed screen (back, no tab bar; `shell/phone/tabs.ts` `phoneScreen`, with a test). Stacked FieldRows, then the file list, then REJECT and APPROVE.
- **Gestures:** right swipe opens; nothing decides on a swipe. The row menu holds Open and Copy link.
- **`ProposalLink`** (HarnessesView, a run's "Proposals filed") opens a harness change here. Any other proposal still opens in Fixes.

### Checks › Fixes (Y-09)
- **Files:** `places/checks/fixes/FixesView.tsx` replaces `Fixes.tsx`.
- **Head:** the status line's right reads `nn WAITING`. The head reads `FIXES // nn WAITING`, "Fixes", with the views row.
- **Chips:** WAITING, APPLIED, CLOSED, each with a count. The chip follows the open fix, so after Approve the fix moves to Applied and the chip goes with it.
- **Rows:** title, `{n} FILES // {ago}` (`// CLAUDE CODE` when an agent filed it), and the status word. The first waiting row is chosen beside the detail.
- **States:** loading, failed and empty come through `ListRead`. Nothing waiting shows `FIXES // 00`, "No fixes to review.". An empty Applied or Closed chip gets its own words.
- **Harness changes** are left out. An old `?tab=fixes&fix=<harness id>` link is sent on to Harnesses › Review. The views row's "Fixes n" count in `ChecksView` now leaves harness changes out as well, so the count matches the list.
- `Inspector.tsx`'s `ProposalDetails` is removed. `Diff.tsx` stays, because ImpactReview, SetupSection and ProjectsView still use it.

### Sample cases (`mock/cases.ts`) and screen entries
- **Cases:**
  - `review:changed`: Approve is refused with the writer's "changed since the proposal was made" message.
  - `review:long`: the harness change has 7 files, the first 130 lines long.
  - `fixes:applied`
  - `fixes:none`
- **Sample behaviour:** Approve, Reject and Undo now change the sample's proposals for the page's life; `syDev.sample()` resets them. Harness changes get a diff of their own JSON file; the plain sample gave every proposal the SPEC.md diff.
- **Kept entry names, now showing the new screens:** "Health: waiting fixes", "Health: a waiting fix's sheet".
- **New entries:**
  - Harnesses: a harness change to review
  - Harnesses: the review list
  - Harnesses: a file's diff (phone)
  - Harnesses: a long diff
  - Harnesses: changed since the draft (sample case)
  - Fixes: reject asks first
  - Fixes: applied
  - Fixes: nothing waiting

## Pictures for Sean (2×, graphite and stone each)

Folder: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/synapse/`

| File | Compared with |
|---|---|
| `drawn/harness-review--detail__{desktop,phone}__…` | `desktop-02-harness-change-review.png`, `-stone.png`, `mobile-02-harness-change-review.png` |
| `undrawn/harness-review--file-diff__phone__…` | — (desktop shows it inline) |
| `undrawn/harness-review--changed-since-draft__{desktop,phone}__…` | — |
| `undrawn/fixes--list__…`, `fixes--detail__…`, `fixes--reject-confirm__…`, `fixes--applied__…`, `fixes--nothing-waiting__…` (phone and desktop) | — |

- **Command:** the task's `--only Review` and `--only Fixes` don't work with `--sean`, which matches an area's name whole. The areas are `harness-review` and `fixes`:

  ```sh
  npm run shots -- --sean --only harness-review --out …/shots/built/synapse
  npm run shots -- --sean --only fixes --out …/shots/built/synapse
  ```

- **The diff, by eye, in both grounds:** the `+` and `−` marks show on every changed line. Added lines are the neutral grey wash in both graphite and stone, never magenta. Removed lines are critical-soft (decisions 11).

### Differences from the frames, on purpose
- **Rows left out for want of data:** Adds, Runs on and Harness. Only Why and the change are real. The id is not in the button ("Approve"), and the drawn "H-09" short ids don't exist.
- **The row's source:** "Claude Code // 3 files" becomes `01 FILE // {date}`. The source is shown only when an agent fix run filed the change.
- **Desktop:** the needs-you block stands at the top of the detail (Y-04), and the held-run warning sits above the facts. Together they push the action row below the 900 px fold in the drawn picture. The drawn frame has neither.
- **Phone:** the buttons show their words (decisions 10). The yellow strip sits above the bottom row.
- **Request changes is left out** (gap 8).

## Self-check (rules 12), by eye
- One primary per layer: Approve, or the dialog's Reject.
- One yellow shape per screen.
- No glass, blur or gradient. Live colour is not used.
- Spacing is the 4 px scale from Unicron parts (gap 8 between sections, as CheckDetail uses).
- The density meter was not run.

## Left out, and why
- **Request changes:** no call sends it back to an agent (app spec, gap 8; Y-09).
- **Adds, Runs on, Harness rows and the source of a harness change:** no data.
- **The proposal id in the status-line crumb** (`HARNESSES // {id} // REVIEW`): crumbs are set in overline capitals, and ids must stay as written. The id is in the head's overline instead. Changing that is the shell's (`nav.ts`) job.
- **The chip in the address:** `checks/route.ts` isn't this slice's, so the chip is kept in component state. It follows the open fix.
- **Approve's toast** says "Approved", not "Approved {thing}" (decisions 12 asks to name the thing). Proposal ids are long; see question 3.

## Unicron gaps
1. **`AppFramePeek` on a phone shows both back and close**, and a long title runs under the close button. Screen: `harness-review--file-diff` (phone).
2. **`DetailColumn` / `DetailActions` can't take a custom phone bottom row.** The app has to register its own after the column. That is an app gap in `shared/list-detail`, and a Unicron ask for a `start`/`end` action slot on the detail. Screens: `harness-review--detail`, `fixes--detail` (phone).
3. **`DiffBlock` repeats the path** when it stands in a pushed screen whose title is already the file. A `header={false}` option, keeping Wrap and Copy, would help. Screen: `harness-review--file-diff`.
4. Earlier slices' gaps still stand.

## Questions for Sean
1. **Harness changes only under Harnesses › Review**, and fixes only under Checks › Fixes: OK? (Before this, Fixes listed both.)
2. **The "Decided" section under Review:** it is not drawn. Keep it, so an applied harness change can be undone there?
3. **Toast words:** "Approved", or name the thing ("Approved Fix 1 issue in 1 file")?
4. **On a phone, REJECT at the start of the bottom row** (decisions 10 shows the word; the frame draws an icon-only ✕).

## Notes for the orchestrator
- **Phone strip duplication:** on the phone Fixes list, the yellow strip still counts the fix that is in the list ("02 // Fix 1 issue in 1 file"). The desktop block leaves it out (`own.fixes`). The strip's own-place rule is the shell's (Strip.tsx), not this slice's.

## Not verified
- A real phone, WebKit, the Tauri window.
- The DSA ratchet: it can't run here. By reading, there is no className or JSX spread on a Unicron part.
- `apply`, `dismiss` and `undo` against the real service: sample only. The changed-since message was matched to `sy-write`'s text by reading.
- Reduced motion. The scroll to a file in the list is `smooth` and is not checked under reduced motion.

## Servers
- My probe server on port 33511 and the a11y runs' preview servers (port 4425) are stopped.
- Other `vite preview` servers (ports 4346, 4558, 4871, 5391) were not started by me. I left them running.
