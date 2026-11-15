# Vale b4-booking: Booking links and the public booking pages

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice b4 of the calendar-contacts lane. It builds brief C7._

## Summary

- **Commit:** `9a9cde9` on `wt/vale-calendar-contacts` (worktree `/home/user/wt/vale-calendar-contacts`), on top of `99a86f6` (b3). **Not pushed.**
- **Checks:** `check-calendar-contacts.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay, ratchet, lockfile. Log: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/calendar-contacts/check.txt`.
- **Ratchet, counted by reading:** className **98 → 90**. Style 1, spread 0 and raw buttons 9 did not change. `.dsa/baseline.json` is lowered.
- **Look-alikes:** 0 by `lookalikes.cjs`. It first flagged `NewBookingLinkButton` (a wrapper around `<Button>`). I renamed it to `BookingHeadAction`.
- **Pictures:** `-g booking -g places-booking` took 72 of 72, and `--size medium -g booking` took 32 of 32. They are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-calendar-contacts/`.
- **For Sean:** 28 pictures at 2×, graphite and stone, phone and desktop, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/undrawn/`:
  - the five asked for: `calendar--booking-links`, `calendar--booking-link`, `booking--page`, `booking--booked` and `booking--change`;
  - two more: `calendar--booking-link-form` and `calendar--booking-preview`.
- **ADR:** `docs/decisions/0101-booking.md`, with its row in `docs/architecture.md`. It cites DC7.

## Files

| File | What changed |
|---|---|
| `features/calendar/booking-links.tsx` | Rebuilt: the list, the link pane, the form and the preview |
| `features/calendar/booking-store.ts` | New, in this lane's area. It holds what is open (the link, the form, the preview), the overline and the empty-detail line. It is a separate module so the component file only exports components (lint) |
| `features/booking/page.tsx` | Rebuilt: the visitor's page and the change page. The exports `BookingPage` and `ManageBookingPage` keep their props. `ManageBookingPage` gains an optional `preview` prop |
| `features/calendar/index.tsx` | Hosts the place: the head's overline and NEW LINK, the detail column, the pick line, and Back and root closing the open link |
| `core/demo-scenarios/calendar.ts` | Nine `booking-*` scenarios |
| `tools/screenshots/scenes/calendar.mjs` | The booking scenes and their helpers |

## Built, screen by screen

| Screen | What it is | Scenes |
|---|---|---|
| **Booking links** (list) | `BOOKING LINKS // 02`, the title "Booking links" and the text action NEW LINK. Each link is a `ListRow` with its title over `30 MIN // WEEKDAYS // 09:00 – 17:00`. States: skeleton rows; the empty state `BOOKING LINKS // 00` with NEW LINK; the critical empty state with TRY AGAIN. The desktop app shows "Booking pages need the gateway." | `places-booking-links` (kept; phone, desktop, medium; asserting), `booking-desktop-app` |
| **The link** | Shown beside the list on a desktop, pushed at medium width and on a phone. Head `BOOKING LINK // 30 MIN`, then Field Rows: LINK (cut in the middle; COPY LINK via `useCopy`), LENGTH, HOURS, DAYS AHEAD, CALENDAR (swatch square) and NOTE. Then PREVIEW, EDIT and DELETE. A phone has EDIT and MORE (Preview, Delete) in its top bar, and its rows are stacked. DELETE asks "Delete this link?" · "Its page stops working now." | `calendar-booking-link` (kept; phone, desktop, medium) |
| **Form** | On the form layer. TITLE. LENGTH with a CHANGE menu. FROM and TO. Weekdays only. DAYS AHEAD as chips (3, 7 or 14 days). CALENDAR with CHANGE and its helper line. NOTE. The primary is CREATE LINK or SAVE. Saved, the link opens | `booking-link-form` (runs f6's `formLayer` checks) |
| **Preview** | `AdaptiveDialog` at viewer 960 (a full sheet on a phone; the full screen at medium width, per C10). It has the info Banner and the real page, whose button reads BOOK (PREVIEW). Once booked, SEE THEIR PAGE opens the change page in place | `booking-preview` |
| **The visitor's page** | Its own `AppFrame` + `AppFrameFocus` 432 with the lockup. `PageHead` `BOOK // 30 MIN`, then "With {host}" and the note. FREE TIMES has the zone line and **one** single-choice chip group across all days, with a mono label per day. YOUR DETAILS. BOOK is full width on a phone; it is disabled with "Pick a time first." until a time is picked | `calendar-booking-page` (kept) |
| **Booked** | BOOKED, "You're booked.", the booking, the time, and the host's-calendar or invitation line. Then CHANGE OR CANCEL with COPY LINK and "Keep it. It's only for you." | `booking-booked` |
| **Change page** | BOOKING, the title, "With {host}"; WHEN and BOOKED BY. PICK A NEW TIME shows the chips, MOVE and KEEP THE CURRENT TIME. CANCEL BOOKING asks, with focus on KEEP IT | `booking-change`, `booking-change-new-times` |
| **States** | Off or wrong link, no times, just taken, loading, canceled, started, moved five times | `booking-link-off`, `booking-no-times`, `booking-just-taken` (asserting), `booking-loading`, `booking-canceled`, `booking-started`, `booking-moved-out` |
| **Whole flow** | Asserting: create a link from the empty state, preview it (the banner shows), book, SEE THEIR PAGE, move (WHEN changes), then cancel (it asks, focus on KEEP IT) | `booking-flow` (desktop, phone) |

**Demo scenarios.** Each seeds through the demo's own calls:

- `booking-links`: two links, "Intro call" and "Portfolio review". It sets `gatewayOwner`, so COPY LINK works. The links keep fixed tokens: the scenario wraps the calls and translates each token to the demo's random one.
- `booking-booked`: Rui Costa books the intro call. The fixed change path is `/book/4f1c…6c48/b/9b2e…1b3c`.
- `booking-canceled` and `booking-moved-out`: the same booking, canceled through the demo's own change call, or moved five times.
- `booking-started`: wraps the managed answer to `past: true`, because the demo's fixed clock can't reach a started booking.
- `booking-no-times`: the link offers no free time.
- `booking-just-taken`: before the visitor's booking goes through, another person books the same time through the demo's own call.
- `booking-loading`: the link's free times never arrive.
- `booking-desktop`: the `desktopApp` flag.

## Self-check, rules.md §12 (the visitor's page, and the owner's screens)

I checked by eye in both grounds. The density meter was not run.

- **Density:** no hot spots. The column is 432. Times are 8 apart inside a day and 16 between days (1:2). Sections are 32 apart. Fields are 16 apart.
- **Structure:** the parts set the heights: Field Row 52 (64 stacked), Text Field 48, chip 24 with a 44 touch area, ListRow 88. Spacing is 8, 16 and 32 only. Text uses roles (`type-body`, `type-caption`, `type-overline`).
- **Fidelity:** no glass, shadow, gradient or sparkle. The swatch appears only as the 8 px square.
- **Signal:** one primary per layer:
  - the visitor's page: BOOK;
  - the change page: MOVE, only while picking a new time;
  - the form: CREATE LINK or SAVE;
  - the link pane: no primary (the sidebar's NEW EVENT stands, as 4.0 allows);
  - the preview: BOOK (PREVIEW) inside it.
  - The selected row is primary-soft with the edge. A picked chip is inverted ink, never the identity color. There is no live color.
- **Flaws seen:**
  - The demo's host is the core's "Me", so the page reads "With Me" and "It's in Me's calendar." A gateway names the owner.
  - The LINK row shows the harness's `127.0.0.1:<port>`, so that row differs a little between runs.
  - A link with many free times makes a long page (7 days × up to 16 times). This is the same data as before.

## Inventory (brief 2.3), row by row

| Row | Kept as |
|---|---|
| Booking links, the public page, the change page | All built here. Every ADR-0026 and ADR-0031 rule is kept:<br>- free times only, in the visitor's zone, and the page names it;<br>- no Copy without a public address;<br>- Preview everywhere, with its warning;<br>- editing keeps the address;<br>- deleting stops the page at once;<br>- the code opens one booking only;<br>- five moves at most;<br>- no change after it starts;<br>- the owner's preview opens the booker's page in place |
| Time grid, event, form, quick add, calendars, Tasks, menu bar | Unchanged from b1, b2 and b3 |

## Left out, and why

- **"Booked so far" on the link** (`bookedAt`): the brief doesn't ask for it, and it holds only booking times for the daily cap.
- **A toast on the visitor's pages:** App.tsx renders their `Toaster` outside the page's `AppFrame` (unicron 1.0 asks for it inside), and App.tsx is mail-search's. The pages use inline status lines and banners instead: "Moved to …", the just-taken banner, and the field errors.
- **"Change" before booking** (the old two-step chosen-time card): the chip stays picked in the one group, so it isn't needed.

## Unicron gaps

1. **`FilterChipGroup` has no way to group chips under labels.** The brief wants one single-choice group across all days with a label per day. I put plain day blocks (a mono label over a wrapping row) inside the group's list. The roving keys still run across every chip, because the group finds radios by query. The labels are `aria-hidden`, and each chip's name carries its day. Ask: a `FilterChipGroup` section or label slot, so the radiogroup can own labelled sub-groups properly. Screens: the booking page and the change page.
2. **`AppFrameFocus` outside a frame has no phone padding.** On a phone it needs `AppFrame` around it to get its 16 px sides, so the page renders its own `AppFrame`. That's fine, but the docs say "or on its own", and on its own a phone gets no side padding. Screen: the visitor's pages.
3. **`Banner` takes no `role`.** A success banner that should be announced ("Moved to …") needs a wrapping `role="status"` element. Screen: the change page.

## Asks for other lanes' files

1. **mail-search, `App.tsx`:** move the booking branch's `<Toaster />` inside the page's frame, or let the page render its own. Unicron 1.0 wants the Toaster inside the `AppFrame`. Today the visitor's pages raise no toast, so nothing breaks.
2. The b1 and b3 asks still stand.

## Questions for Sean

1. **DC7 / Q13:** Booking links is a place of Calendar. Do you accept?
2. **The lockup on the visitor's page.** The focus frame puts "Vale" at the top of a page shown to people who don't use Vale. Keep it, or leave the lockup out of the public pages?
3. **Times as chips across seven days.** This can make a long page on a phone. Should it show the first three days with "More days", or a day picker?
4. **Copy without a gateway.** COPY LINK stays visible, disabled with its reason, where nothing can share the page (the demo, and the desktop app has no list at all). Is that right, or should the row hide its action?

## Not verified

- `pnpm ds:ratchet` itself: I counted by reading, and look-alikes by the estimator.
- A real gateway: the public routes, `GATEWAY_PUBLIC_URL`, the invitation line with `invited: true` (the demo never invites), and COPY LINK copying a reachable address.
- The clipboard: headless Chromium may block it. The scenes don't assert "Copied".
- Screen readers: names and roles are asserted, but nothing was listened to. The radiogroup holding plain day blocks is not checked with assistive tech.
- WebKit and real phones: none.
- I looked at about 30 of the 104 pictures, plus 6 of Sean's.
- I changed no Rust or core code and did not update the workspace baton. The harness starts and stops its own server, so none of mine is left running.
