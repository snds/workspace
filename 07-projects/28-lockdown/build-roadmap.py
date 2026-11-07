#!/usr/bin/env python3
"""
build-roadmap.py — Lockdown's status page, generated from the repo's own records.

Writes 07-projects/28-lockdown/roadmap.html from the snds/lockdown checkout:
  - docs/plan/feature-status.json  the v1 checklist (one line per feature, id = feature id)
  - docs/plan/decisions.md         every decision whose status says "flagged for Sean" or
                                   "audit item" (one line per decision, id = d<number>)
  - README.md                      the build-slice table (one line per slice, id = slice-<n>)
plus the asks and next steps kept in ASKS and NEXT below.

Every line item has a permanent id and a link to itself, as the status-page standard asks
(02-shared-references/artifact-standards.md, "Status pages"; checked by
09-tools/validate-status-anchors.py). Ids never change: rename an item's words, not its id.

Usage:
  python3 07-projects/28-lockdown/build-roadmap.py [--repo <lockdown checkout>]
The checkout defaults to $LOCKDOWN_REPO, then ~/Projects/lockdown.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "roadmap.html"
PAGE_URL = "https://claude.ai/artifact/662Gqj3VZUFpjSnvsfgEqp"
DASHBOARD = "https://claude.ai/artifact/9gVWpq3tPqx83JZDjBtk4a"
GH = "https://github.com/snds/lockdown"

# What only Sean can do. Each keeps its id for good; change its words and state, never delete it.
# state: "open" (his now), "later" (his, when a release is near), "decided" (Claude made the call and acts),
# "done". `call` is the decision made, with its D-row.
ASKS = [
    {
        "id": "ask-crown-jewel-backups",
        "state": "done",
        "title": "Decide whether crown jewels go into locked backups",
        "line": "Decided by you on 4 November: include them (D138). Building now as slice 47.",
        "more": [
            ("Your call", "“Include them.” Crown jewels go into Lockdown's own locked backups by default, sealed "
             "under the backup password, with a switch in Settings → Backups to leave them out. Plain exports still "
             # D121 is not flagged or an audit item, so it has no row on this page: link the repo's record.
             f"leave them out unless you opt an item in (<a href=\"{GH}/blob/main/docs/plan/decisions.md\">D121</a>). "
             "The record is "
             "<a href=\"#d138\">D138</a>."),
            ("What happens next", "Claude is building it: <a href=\"#next-crown-jewel-backups\">crown jewels in "
             "locked backups</a>. The switch's words come back to you with the PR."),
        ],
    },
    {
        "id": "ask-member-key-change",
        "state": "done",
        "title": "Decide what happens when a member's key really changes",
        "line": "Decided by you on 4 November: “key change: go”. A planned change is accepted automatically; after a lost-kit "
                "reset, the vault's owner lets them back in. Building now as slice 54.",
        "more": [
            ("Your call", "1. A planned change (the old key signs the new one) is accepted automatically and shows nothing. "
             "2. A reset after a lost recovery kit has nothing to vouch for the new key, so only the vault's owner sees "
             "“Bob reset their account. Let them back in?”"),
            ("What happens next", "Claude is building it: <a href=\"#next-member-key-change\">member key changes</a>. "
             "The owner's words come back to you with the PR."),
        ],
    },
    {
        "id": "ask-design-direction",
        "state": "open",
        "title": "Choose the direction for eight structural design changes",
        "line": "You're reviewing these in the live Mac app (your call, 4 November). Eight screens need restructuring "
                "(R8–R15). Each has a recommendation, and the walk-through below says where to look.",
        "more": [
            ("Get the app", "Download the <a href=\"https://github.com/snds/lockdown/actions/runs/41768889018/artifacts/13294623339\">"
             "Mac app test build</a> (4 November, with everything merged so far). At the first screen choose <b>Explore the demo</b> (or <b>Developer → Explore the "
             "demo</b> later). It opens a throwaway vault with every kind of item, shares and security findings, and "
             "never touches your real data. <b>Developer → Reset Lockdown…</b> clears it."),
            ("Open any login (R8, R9)", "R8: the detail is one long stack. Recommendation: split it into what you use "
             "(the credentials) and the item's settings (Protection, Filling on this site, Signed in elsewhere, Files). "
             "R9: the fill-fix form sits open in the detail. Recommendation: one row, “Filling on this site: Lockdown "
             "decides”, that opens the fix in a dialog."),
            ("Choose Edit on that item (R10)", "The editor is one very tall dialog. Recommendation: the essentials "
             "first, the rest under clear section titles, and the repeated “Left empty…” hint said once."),
            ("Look at the sidebar (R11)", "Every vault, folder and tag is open, so Security, Sharing, Devices and "
             "Settings fall below the window. Recommendation: vaults and tags collapse, so the main screens stay in view."),
            ("Open Sharing (R12)", "One page with eight sections, and red on routine buttons. Recommendation: tabs, "
             "with red only on the step that confirms something you can't undo."),
            ("Open Security (R13)", "The report and its settings are mixed, and each finding has four or five buttons. "
             "Recommendation: one main action per finding, with the settings moved to Settings."),
            ("Open Status and Devices (R14)", "They show file paths, hashes and device ids. Recommendation: plain "
             "words first, the developer details behind a “Details” disclosure."),
            ("Make the window narrow (R15)", "At phone width the sidebar and rows break. Recommendation: a phone "
             "layout for the shell, with the sidebar as its own screen."),
            ("Also: Settings → Backups (D563–D566)", "Not a design-review item: the new “Include crown jewels” switch, "
             "its on and off words, the one-time note under it, and the help on an item's “include in exports” option. "
             "You approved these for now; say here if any wording should change."),
            ("Also: a shared vault's held-back line (D572–D574, D577)", "In the demo, a shared vault with a change that "
             "couldn't be verified shows “Some recent changes from … couldn't be verified, so Lockdown left them out. You don't "
             "need to do anything.” The detail is on Status. Say if any wording should change."),
            ("Also: letting someone back in (D633–D635)", "Sharing shows a row only to a vault's owner when a member's key "
             "changed with nothing to vouch for it: “bob@example.com reset their account. Let them back in?” with “Let them "
             "back in” (asks for your password) and “Not now”. Say if any wording should change."),
            ("What you do", "Reply here with “go” to take every recommendation, or name the ones to change (for "
             "example “R12: keep one page”). Notes in your own words are fine; Claude turns them into the builds."),
        ],
    },
    {
        "id": "ask-review-flagged",
        "state": "done",
        "title": "Review the decisions marked for your yes",
        "line": "Done on 29 October at your request: {accepted} accepted, {changed} changed, {deferred} deferred, "
                "{needs} kept for you (D375).",
        "more": [
            ("What happened", "You asked Claude to make reasonable calls on everything waiting for you. Claude "
             "read all {flagged} flagged decisions. Most are accepted as built. The changes become builds in "
             "<a href=\"#next\">Claude can build next</a>. The record is <a href=\"#d375\">D375</a>."),
            ("What you do", "Nothing, unless you disagree with a call. In <a href=\"#decisions\">Decisions</a>, "
             "choose <b>Changed</b> or <b>Needs you</b> to see the few that moved, each with Claude's reason."),
        ],
    },
    {
        "id": "ask-family-pricing",
        "state": "decided",
        "title": "Decide family-plan pricing",
        "line": "Decided: no paid plan in v1 (D376). Families share a vault for free.",
        "more": [
            ("The call", "Lockdown v1 is self-hosted, so there is nothing to bill. The household vault and "
             "organizer count as the v1 <a href=\"#family-plan\">family plan</a>. Prices come with a hosted "
             "service, if you ever run one (<a href=\"#d376\">D376</a>)."),
            ("For reference", "The large password managers charge roughly $40 to $60 a year for a family of five "
             "or six."),
            ("What you do", "Nothing now."),
        ],
    },
    {
        "id": "ask-signing-certificates",
        "state": "later",
        "title": "Get signing certificates for macOS and Windows",
        "line": "Decided: buy them when a public release is near, not now (D377). They renew yearly.",
        "more": [
            ("What it is", "An Apple Developer ID (part of the Apple Developer Program, $99 a year) for signing "
             "and notarising the Mac app, and a Windows code-signing certificate or Microsoft's signing service."),
            ("Why it matters", "Unsigned apps show warnings on install, and the app and browser connector fall "
             "back to the path-and-hash check instead of the code-signature check "
             "(<a href=\"#ipc-peer-auth\">peer authentication</a>). For your own machines that is fine."),
            ("What you do", "When you decide to release: enrol, then add the certificates as repository secrets. "
             "The secret names are in <a href=\"" + GH + "/blob/main/docs/plan/24-release.md\">"
             "docs/plan/24-release.md</a>."),
        ],
    },
    {
        "id": "ask-store-accounts",
        "state": "later",
        "title": "Open the browser-store accounts",
        "line": "Decided: open them alongside the signing certificates, when release is near (D377).",
        "more": [
            ("What it is", "A Chrome Web Store developer account ($5, once), a Firefox Add-ons account and a "
             "Microsoft Edge Add-ons account (both free). The store packages are already built."),
            ("What you do", "At release time, open the accounts. Claude prepares the listings; you press submit. "
             "This is the last part of <a href=\"#extension-coverage\">extension coverage</a> apart from Safari."),
        ],
    },
    {
        "id": "ask-first-release",
        "state": "later",
        "title": "Tag the first release when you're ready",
        "line": "Decided: tag after signing, the store accounts and the outside review (D377).",
        "more": [
            ("What it is", "The release workflow runs only on a tag. It makes the packages, SBOMs, checksums and "
             "build provenance, and leaves a draft on GitHub that only you can see until you publish it "
             "(<a href=\"#signed-releases\">signed releases</a>)."),
            ("Before then", "If you want installers for your own machines sooner, a tag like "
             "<code>v0.1.0-rc.1</code> makes a draft nobody else sees."),
            ("What you do", "Push the tag when you're ready. Claude never pushes tags."),
        ],
    },
    {
        "id": "ask-outside-review",
        "state": "later",
        "title": "Commission an outside security review",
        "line": "Decided: once the {audit} audit items stop changing, before the public release (D377).",
        "more": [
            ("What it is", "An independent review of the cryptography and protocols, chiefly the post-quantum "
             "signatures, Lockdown's own age and TLS code, and the peer checks. Filter "
             "<a href=\"#decisions\">Decisions</a> by <b>Audit items</b> to see them; the formal model is the "
             "<a href=\"#malicious-server-resistance\">malicious-server resistance</a> row."),
            ("Who", "Firms that have reviewed password managers before, such as Cure53, Trail of Bits or NCC "
             "Group."),
            ("What it costs", "Money and a few weeks of a reviewer's time; quotes vary by firm."),
            ("What you do", "When release is near, pick a firm. Claude prepares the scope from the audit items."),
        ],
    },
    {
        "id": "ask-identity-crate",
        "state": "done",
        "title": "Allow work in the shared identity crate",
        "line": "Done on 4 November: you attached the repository and said to merge. <a href=\"https://github.com/snds/ecosystem-identity/pull/2\">ecosystem-identity #2</a> is merged (D378).",
        "more": [
            ("What changed", "A Windows check on which program is on the other end of a local connection, and the crate's own "
             "keys kept out of swap. Additive only, so Mailbird and Synapse take it by moving to the new version."),
            ("What's next", "Lockdown takes it: <a href=\"#next-identity-crate-adopt\">queued</a>."),
        ],
    },
    {
        "id": "ask-remove-bins",
        "state": "open",
        "title": "Remove an empty folder on the cloud machine",
        "line": "A builder made /bins by mistake. It is still there on 29 October.",
        "more": [
            ("What you do", "In the Lockdown coordinator session's chat box, type <code>! rmdir /bins</code> and send it. "
             "The leading <code>!</code> runs it as a shell command on the cloud machine. <code>/bins</code> is the full path "
             "(a folder at the top of the disk), and <code>rmdir</code> only removes a folder that is empty, which this one "
             "is, so it can't delete anything else. The safety check stopped the agent from removing it, so Claude won't do "
             "it for you."),
            ("If you'd rather not", "It's harmless: an empty folder that takes no space. It goes away when this cloud "
             "machine is replaced."),
        ],
    },
]
ASK_STATE = {"open": ("You", "part"), "later": ("You, later", "open"), "decided": ("Decided", "accent"),
             "done": ("Done", "done")}

# What Claude can build without Sean. state: "building", "queued" (Sean said go, or a call made it),
# "waiting" (on something outside).
NEXT = [
    {"id": "next-pq-status-line", "state": "done", "title": "A quantum-safety status line in Security",
     "line": "Built (slice 29, D365–D374): on Security in the app, the web vault and the CLI, it says whether every "
             "device signs the new way yet, or which one is holding it back (D346)."},
    {"id": "next-design-review", "state": "done", "title": "A design review of every screen",
     "line": "Done: 239 states captured on desktop, web vault and extension; brief v1.0; 20 findings ranked into "
             "builds (https://github.com/snds/lockdown/blob/main/docs/design/2026-10-29-review.md). Tap through the screens at https://claude.ai/artifact/RpyQgTKGmTEpwSbfAbVmcW."},
    {"id": "next-design-fixes-1", "state": "done", "title": "Design fixes 1: the defects",
     "line": "Done (slice 30, D380–D389): approve and deny keep their words at phone width, one Security box, the "
             "whole lookalike stop, copy that follows its decisions, the camera error on its tab, one primary on Status, "
             "the first-run link (review R1–R3, R5, R6, R19, R20)."},
    {"id": "next-a11y-structure", "state": "done", "title": "Accessibility structure",
     "line": "Done (slice 31, D390–D398): list roles, one heading per screen, named landmarks, the extension's "
             "frames on unicron's colours. axe critical 420 → 6, serious 41 → 0 (review R4, R7, R18)."},
    {"id": "next-session-renewal", "state": "done", "title": "Sessions that renew themselves",
     "line": "Done (slice 32, D400–D408): a signed-in device renews its own session with its device key; the "
             "password is asked only on a new device, after a remote sign-out, a revoke, or 30 days unused (D52)."},
    {"id": "next-passkey-upgrade-notice", "state": "done", "title": "A notice after a quiet passkey upgrade",
     "line": "Done (slice 33, D410–D411): when a site adds a passkey after a password sign-in, Lockdown says so "
             "on the item and in a toast (D210, D312)."},
    {"id": "next-strength-words", "state": "done", "title": "Strength words that match the default passphrase",
     "line": "Done (slice 33, D412): strong from 75 bits, so the default six-word passphrase reads strong (D230)."},
    {"id": "next-split-view-pause", "state": "done", "title": "Pause sharing when the server shows a split view",
     "line": "Done (slice 33, D413–D415): the vault keeps working; new shares, links, look-ups and emergency "
             "steps wait until the split clears (D328). Revoking a device now ends its sessions too (D416)."},
    {"id": "next-revoked-sign-in", "state": "done", "title": "A revoked device can't sign back in",
     "line": "Done (slice 34, D420–D422): a revoked device is refused at sign-in, at a second factor and at "
             "renewal, and comes back only as a new device."},
    {"id": "next-split-shared-sync", "state": "done", "title": "No new shared-vault members during a split",
     "line": "Done (slice 34, D423–D426): during a split a shared vault's new members wait unapplied, other "
             "vaults keep syncing, and what waited applies once it clears."},
    {"id": "next-shared-sync-gaps", "state": "done", "title": "Shared-vault sync gaps",
     "line": "Done (slice 35, D430–D435): fixed a bug where an owner's device couldn't open, or even unlock, once "
             "a member had written to its shared vault; items shared on their own wait during a split too."},
    {"id": "next-cli-shared-open", "state": "done", "title": "The command line opens shared vaults like the app",
     "line": "Done (slice 36, D440–D442): the CLI opens vaults through the app's own code, so a shared vault a member "
             "wrote to no longer breaks its unlock."},
    {"id": "next-mac-build", "state": "done", "title": "A Mac build that opens without Terminal",
     "line": "Every CI build seals the app with a free local signature, so it opens through System Settings → "
             "Privacy & Security → Open Anyway (D450, https://github.com/snds/lockdown/pull/29)."},
    {"id": "next-mac-fixes", "state": "done", "title": "Mac fixes: icons, print, save the kit",
     "line": "Done (slice 37, D451–D459, https://github.com/snds/lockdown/pull/31): icons draw by codepoint, Print opens the Mac's dialog, and Save as PDF saves the kit. Download: https://github.com/snds/lockdown/actions/runs/40929516284/artifacts/12923122490. Your first run on the Mac: icons don't draw (WebKit, not Chromium, which every check used so far), "
             "Print does nothing, and the recovery kit can't be saved as a file. Adds a WebKit check to CI."},
    {"id": "next-devtools", "state": "done", "title": "A developer reset and a demo for QA",
     "line": "Done (slice 38, D480–D489, https://github.com/snds/lockdown/pull/32). Download: https://github.com/snds/lockdown/actions/runs/40947776983/artifacts/12930119867. Developer → Reset Lockdown… erases everything Lockdown keeps on the device and starts first run again. "
             "Explore the demo opens a throwaway session with no account, full of test content of every kind and the "
             "edge cases QA needs, from a pack you can swap for your own or an import later. Both are separate "
             "removable code, kept out of tagged releases by CI."},
    {"id": "next-first-run", "state": "done", "title": "First run, rebuilt around a local account",
     "line": "Done (slice 39, D460–D479, https://github.com/snds/lockdown/pull/33). Download: https://github.com/snds/lockdown/actions/runs/40969342509/artifacts/12940148496. Plan approved 2026-10-29, every recommendation taken (https://claude.ai/artifact/UzTcAdtWgCFXqTSVjo7bv5); builds after the developer tools. Your notes: no server in the flow; a name and master password that unlock the vault; the app runs "
             "its own server out of sight; servers found automatically, with pick-or-type override; a roomy "
             "first run and a roomier default density; import offered on the way in."},
    {"id": "next-extension-stuck-cover", "state": "done", "title": "Extension buttons stuck disabled after a cover",
     "line": "Done (slice 41, D500–D503, https://github.com/snds/lockdown/pull/35). The stuck Save was two save "
             "prompts stacked in one place by a race; the covered one rightly stayed off. Now one prompt and one menu "
             "per page. D502 accepted: a see-through cover keeps the menu off; a follow-up will say why."},
    {"id": "next-cli-init-sealed", "state": "done", "title": "The command line always makes a sealed vault",
     "line": "Done (slice 42, D510–D515, https://github.com/snds/lockdown/pull/36). lockdown init asks at a terminal "
             "(name, then the master password twice) or takes --name and the password from stdin or "
             "LOCKDOWN_MASTER_PASSWORD; otherwise it refuses and writes nothing. It hands over the recovery kit, and "
             "account register moves a sealed vault to your server. Old passwordless installs still open."},
    {"id": "next-cli-join-sealed", "state": "done", "title": "Joining from the command line seals too",
     "line": "Done (slice 43, D520–D526, https://github.com/snds/lockdown/pull/37). lockdown account login and "
             "lockdown recover on a new computer join and seal in one step: no plain key file is ever written, and no "
             "password or a wrong one writes nothing. Mac app build (unchanged on screen): "
             "https://github.com/snds/lockdown/actions/runs/41336094521/artifacts/13096092042"},
    {"id": "next-desktop-join-sealed", "state": "done", "title": "The desktop's join seals in one step too",
     "line": "Done (slice 44, D530–D536, https://github.com/snds/lockdown/pull/39). Signing in, kit recovery, the "
             "security-key and email waits, and 'approve from another device' all seal the new computer in one step; "
             "a join that stopped partway goes back to sign-in. Mac app: "
             "https://github.com/snds/lockdown/actions/runs/41369577140/artifacts/13109177937"},
    {"id": "next-mac-cli-download", "state": "done", "title": "A Mac download for the command line",
     "line": "Done (slice 45, D540–D548, https://github.com/snds/lockdown/pull/38). Every release now carries one "
             "lockdown program for Apple silicon and Intel, signed like the app, with a README on installing it and the "
             "first run. Test build: https://github.com/snds/lockdown/actions/runs/41377744965/artifacts/13113035757"},
    {"id": "next-mac-paths", "state": "done", "title": "Fix: the Mac app can't write its data",
     "line": "Done (slice 40, D490–D499, https://github.com/snds/lockdown/pull/34). Download: https://github.com/snds/lockdown/actions/runs/40985056845/artifacts/12947895892. Your demo error: Lockdown kept its data in ~/Library/Group Containers, which macOS reserves for apps signed "
             "with an app group, so the test build is refused (and a new vault likely fails too). It moves to "
             "~/Library/Application Support/snds/ until a signed build exists."},
    {"id": "next-identity-crate-pr", "state": "done", "title": "Two fixes in the shared identity crate",
     "line": "Done (D378, https://github.com/snds/ecosystem-identity/pull/2, merged 4 November). A Windows check on which program "
             "is on the other end of a local connection, and the crate's own keys kept out of swap."},
    {"id": "next-received-vs-open", "state": "done", "title": "Fix: a vault you got one item from blocks the whole vault",
     "line": "Done (slice 49, D580–D589, https://github.com/snds/lockdown/pull/45), from your ask on 4 November. Emergency "
             "release, joining and unlocking all work for a vault someone once shared a single item from; the item shows once "
             "and comes back as received if you lose the vault."},
    {"id": "next-rekey-push", "state": "done", "title": "Fix: removing someone breaks other people's shared items",
     "line": "Done (slice 50, D590–D598, https://github.com/snds/lockdown/pull/46). Re-keyed items are uploaded before the new "
             "keys go out, one unreadable item no longer blocks a list, and copies broken earlier are repaired once per device."},
    {"id": "next-no-plain-joins", "state": "done", "title": "No path left that makes an unprotected computer",
     "line": "Done (slice 55, D640–D645, https://github.com/snds/lockdown/pull/51), from your go on D536. The old sign-in and "
             "recovery joins refuse on an empty computer and point to the sealed join; the old unsealed join is a test-only "
             "fixture that no desktop, server or command-line build can contain."},
    {"id": "next-auto-update", "state": "done", "title": "The app updates itself from every merge",
     "line": "Done (slice 59, D680–D689, https://github.com/snds/lockdown/pull/56), from your request on 7 November. CI "
             "publishes a signed main-build pre-release after each merge; the app checks at launch and every 6 hours, or on "
             "Check for updates, downloads quietly and offers Restart to update. Proven end to end on Mac and Windows. Your "
             "one-time step: make the self-signed Mac identity so the keychain token carries across updates (D684)."},
    {"id": "next-win-working-set", "state": "done", "title": "Windows locks the large key block too",
     "line": "Done (slice 58, D670–D677, https://github.com/snds/lockdown/pull/55), from your go on the Windows fix. Before "
             "each memory lock, Lockdown raises its own Windows working-set limits (up to 32 MiB of extra room, no admin "
             "rights) and gives the room back on release, so the post-quantum key's block is locked out of swap and Settings "
             "shows no refusal. Open: the identity repo's own direct locks could do the same (D676)."},
    {"id": "next-stack-wipe", "state": "done", "title": "No leftover key copies in temporary memory",
     "line": "Done (slice 57, D660–D669, https://github.com/snds/lockdown/pull/54), from your go on D617; also closes D606. "
             "Keys the libraries build by value, every signature, and the key each device signature rebuilds run on a private "
             "stack that is locked out of swap, guarded against overflow and wiped after each call. Signing is about 8% slower "
             "(116 → 125 µs). Windows now locks the large block too (slice 58). Open: the identity repo's own keystore "
             "needs the same change (D668)."},
    {"id": "next-fence-web-join", "state": "done", "title": "The web vault's plain join can't reach a desktop or server build",
     "line": "Done (slice 56, D650–D655, https://github.com/snds/lockdown/pull/52), from your go on D644. The web vault's "
             "device-link join works as before, but its code is compiled only for the web vault and for tests; a symbol "
             "check in CI proves no desktop build contains it, and a new end-to-end test drives the browser join."},
    {"id": "next-member-key-change", "state": "done", "title": "A member's key change no longer strands their changes",
     "line": "Done (slice 54, D630–D639, https://github.com/snds/lockdown/pull/50), from your “key change: go”. A planned key "
             "change (the old key signs the new one) is accepted silently; after a reset nothing vouches for, only the "
             "vault's owner sees “bob@example.com reset their account. Let them back in?” and everyone follows the yes. "
             "A key only the server shows is never taken."},
    {"id": "next-single-share-edits", "state": "done", "title": "Single shared items follow edits by people other than the owner",
     "line": "Done (slice 53, D620–D629, https://github.com/snds/lockdown/pull/49). The owner's device signs a follow version "
             "of another member's edit or a manager's re-key in the same sync, so the person with just that item gets it at "
             "their next sync, still trusting only the owner (D596 closed)."},
    {"id": "next-identity-crate-adopt", "state": "done", "title": "Lockdown takes the identity crate's fixes",
     "line": "Done (slice 51, D600–D609, https://github.com/snds/lockdown/pull/47). Lockdown runs the crate's new version, shares "
             "one page table with it, and locks its quantum-safe signing key out of swap."},
    {"id": "next-harden-rest", "state": "done", "title": "Lock the last keys out of swap; no server crash dumps",
     "line": "Done (slice 52, D610–D619, https://github.com/snds/lockdown/pull/48). Every long-lived key is now out of swap, and "
             "the self-host server turns crash dumps off at start (an operator can turn them on with --core-dumps on)."},
    {"id": "next-crown-jewel-backups", "state": "done", "title": "Crown jewels in locked backups",
     "line": "Done (slice 47, D560–D569, https://github.com/snds/lockdown/pull/42), from your D138 call. Scheduled and locked "
             "backups carry every crown jewel under the backup's own password, a switch in Settings → Backups leaves them out, "
             "and a restore brings them back as crown jewels. Words approved for now; you're checking them in the app. "
             "Mac app: https://github.com/snds/lockdown/actions/runs/41768889018/artifacts/13294623339"},
    {"id": "next-shared-vault-quiet", "state": "done", "title": "Shared vaults never stop on one bad change",
     "line": "Done (slice 48, D570–D579, https://github.com/snds/lockdown/pull/43). A change in a shared vault that fails its "
             "check is held back, everything else opens, and one calm line clears by itself. Items shared on their own get the "
             "same protection, invisibly (D554 closed). Your fix: a persona whose only vault is shared now unlocks, and a new "
             "device opens it after its first sync."},
    {"id": "next-shared-vault-pq", "state": "done", "title": "Post-quantum signatures on shared vaults",
     "line": "Done (slice 46, D550–D559, https://github.com/snds/lockdown/pull/41). Each person in a shared vault signs heads, "
             "membership changes and vault key grants with both keys once their own devices are ready; a member's key comes "
             "from their pinned contact, and once they sign that way every later change must. Items shared on their own are "
             "signed but not required to be (D554), closed by slice 48. D558's Security line was dropped "
             "(your call, 4 November)."},
    {"id": "next-extension-polish", "state": "done", "title": "Extension popup polish",
     "line": "Done (slice 36, D443–D446): one row anatomy with a trailing action, larger type, an Open Lockdown button where it can't act, and "
             "a cue while an in-page action arms (review R16, R17)."},
    {"id": "next-cxf-file-bytes", "state": "waiting", "title": "File contents through CXF, once CXP is final",
     "line": "Waits on the exchange protocol leaving draft; Lockdown backups already carry files."},
]
NEXT_STATE = {"building": "Building now", "queued": "Queued", "waiting": "Waiting", "done": "Done"}

# How a reviewed decision reads (docs/plan/flag-review.json). Order is the filter row's order.
VERDICT = {
    "needs-you": ("Needs you", "you"),
    "changed": ("Changed", "changed"),
    "deferred": ("Deferred", "deferred"),
    "delegated": ("Decided for you", "changed"),
    "accepted": ("Accepted", "accepted"),
}

STATUS = {
    "done": ("done", "Done"),
    "partial": ("part", "Partial"),
    "not-started": ("open", "Not started"),
    "n/a-yet": ("na", "Not code"),
}
SURF = {"core": "Core", "desktop": "Desktop", "cli": "CLI", "extension": "Extension", "web": "Web vault",
        "server": "Server"}


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def md(s: str) -> str:
    """Just enough Markdown for decision and slice text: code, bold, links."""
    parts = re.split(r"(`[^`]*`)", s)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append("<code>" + esc(p[1:-1]) + "</code>")
            continue
        t = esc(p)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)

        def link(m: re.Match) -> str:
            text, href = m.group(1), html.unescape(m.group(2))
            if not href.startswith("http"):
                href = f"{GH}/blob/main/{href.lstrip('./')}"
            return f'<a href="{esc(href)}">{text}</a>'

        t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)
        out.append(t)
    return "".join(out)


def linkify(s: str) -> str:
    """Plain text with its https links made tappable."""
    return re.sub(r"(https://[^\s]+?)(?=[.,;)]?(?:\s|$))", lambda m: f'<a href="{m.group(1)}">{m.group(1)}</a>', esc(s))


def pin(id_: str, label: str) -> str:
    return f'<a class="pin" href="#{id_}" aria-label="Copy a link to {esc(label)}">#</a>'


def flag_reason(status: str) -> str:
    """Why a decision was flagged, as its status gives it: "(…)" after the flag, or the clause before it."""
    paren = re.search(r"flagged for Sean\*{0,2}\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)", status, re.I)
    after = re.search(r"flagged for Sean\*{0,2}\s*:\s*(.+)$", status, re.I)
    if paren:
        why = paren.group(1)
    elif after:
        why = after.group(1)
    else:
        before = re.split(r":?\s*\*{0,2}flagged for Sean", status, flags=re.I)[0]
        why = before.split(";")[-1].strip(" :")
        if re.fullmatch(r"(proposed|accepted by default under d38|audit item)", why, re.I):
            why = ""
    why = why.strip()
    return why[:1].upper() + why[1:] if why else ""


def review(repo: Path) -> dict:
    """Claude's calls on the flagged decisions and the decision areas (docs/plan/flag-review.json)."""
    path = repo / "docs/plan/flag-review.json"
    return json.loads(path.read_text()) if path.exists() else {"calls": {}, "areas": []}


def area_of(rev: dict) -> dict[int, tuple[str, str]]:
    out: dict[int, tuple[str, str]] = {}
    for a in rev.get("areas", []):
        for part in a["ids"].split(","):
            lo, _, hi = part.partition("-")
            for n in range(int(lo[1:]), int((hi or lo)[1:]) + 1):
                out[n] = (a["id"], a["name"])
    return out


def decisions(repo: Path, rev: dict) -> list[dict]:
    """Every decision flagged for Sean, marked an audit item, or decided on his behalf."""
    areas = area_of(rev)
    rows = []
    for line in (repo / "docs/plan/decisions.md").read_text().splitlines():
        m = re.match(r"^\| (D(\d+)) \|", line)
        if not m:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        status = cells[-1]
        low = status.lower()
        flagged, audit, delegated = "flagged" in low, "audit" in low, "delegated" in low
        if not (flagged or audit or delegated):
            continue
        text = next((c for c in cells[1:-1] if c.startswith("**")), cells[-2])
        head = re.match(r"\*\*(.+?)\*\*\s*(.*)", text)
        title, rest = (head.group(1), head.group(2)) if head else (text, "")
        call = rev.get("calls", {}).get(m.group(1), {})
        verdict = call.get("verdict", "accepted") if flagged else ("delegated" if delegated else "")
        area = areas.get(int(m.group(2)), ("other", "Other"))
        rows.append({"id": m.group(1).lower(), "num": m.group(1), "title": title, "rest": rest,
                     "status": status, "why": flag_reason(status) if flagged else "",
                     "flagged": flagged, "audit": audit, "verdict": verdict, "call": call.get("note", ""),
                     "area": area})
    return rows


def slices(repo: Path) -> list[dict]:
    out = []
    for line in (repo / "README.md").read_text().splitlines():
        m = re.match(r"^\| \*\*(\d+) · (.+?)\*\* ✅ \| (.+) \|$", line)
        if m:
            out.append({"id": f"slice-{m.group(1)}", "n": m.group(1), "name": m.group(2), "text": m.group(3)})
    return out


def build(repo: Path) -> str:
    fs = json.loads((repo / "docs/plan/feature-status.json").read_text())
    feats = fs["features"]
    counts = Counter(f["status"] for f in feats)
    total = len(feats)
    rev = review(repo)
    decs = decisions(repo, rev)
    sl = slices(repo)
    n_flag = sum(d["flagged"] for d in decs)
    n_audit = sum(d["audit"] for d in decs)
    verdicts = Counter(d["verdict"] for d in decs if d["verdict"])
    open_asks = [a for a in ASKS if a["state"] == "open"]
    fmt = {"flagged": n_flag, "audit": n_audit, "accepted": verdicts["accepted"], "changed": verdicts["changed"],
           "deferred": verdicts["deferred"], "needs": verdicts["needs-you"]}
    n_dec = sum(1 for l in (repo / "docs/plan/decisions.md").read_text().splitlines() if re.match(r"^\| D\d+ ", l))
    head = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%h %cs"], capture_output=True,
                          text=True).stdout.split()
    sha, day = (head + ["", ""])[:2]

    def stat(n: int, label: str, small: str = "") -> str:
        sm = f" <small>{small}</small>" if small else ""
        return f'<div class="stat"><b>{n}{sm}</b><span>{label}</span></div>'

    bar = "".join(
        f'<i style="width:{100 * counts[k] / total:.2f}%;background:var(--{v[0]})" title="{v[1]}: {counts[k]}"></i>'
        for k, v in STATUS.items())

    o = []
    o.append(f'<div class="wrap" data-status-page="{PAGE_URL}">')
    o.append("<header>")
    o.append("<h1>Lockdown Roadmap</h1>")
    o.append(f'<p class="answer"><strong>{counts["done"]} of {total} v1 features are done</strong> for desktop '
             f'and web, across {len(sl)} build slices and {n_dec} decisions. No release yet. The {n_flag} decisions '
             f'that waited on your yes are <a href="#ask-review-flagged">reviewed</a>; '
             f'<a href="#asks">{len(open_asks)} things need you now</a>, starting with '
             f'<a href="#{open_asks[0]["id"]}">{esc(open_asks[0]["title"].lower())}</a>.</p>')
    o.append('<div class="stats">' + stat(counts["done"], "Done", f"/ {total}") + stat(counts["partial"], "Partial")
             + stat(counts["not-started"], "Not started") + stat(counts["n/a-yet"], "Not code (audits, a licence call)")
             + "</div>")
    o.append(f'<div class="bar" role="img" aria-label="{counts["done"]} done, {counts["partial"]} partial, '
             f'{counts["not-started"]} not started, {counts["n/a-yet"]} not code">{bar}</div>')
    o.append('<div class="legend">' + "".join(
        f'<span><i class="dot" style="background:var(--{v[0]})"></i>{v[1]} {counts[k]}</span>'
        for k, v in STATUS.items()) + "</div>")
    o.append(f'<p class="lede">Native mobile apps and OS-level integration (system autofill, passkey '
             f'providers) are deferred by decision D122, so most not-started lines are those. The charts live on '
             f'the <a href="{DASHBOARD}">v1 status dashboard</a>.</p>')
    o.append("</header>")

    # Asks
    o.append('<section id="asks"><h2>Waiting on you</h2><p class="lede">“You” is yours now; '
             '“You, later” waits until a public release is near; “Decided” is a call Claude made at your request, '
             'with its decision row.</p><ul class="asks">')
    for a in ASKS:
        line = a["line"].format(**fmt)
        more = "".join(f"<p><b>{esc(k)}.</b> {v.format(**fmt)}</p>" for k, v in a["more"])
        kind, cls = ASK_STATE[a["state"]]
        o.append(f'<li id="{a["id"]}" class="{cls}"><span class="kind">{kind}</span>'
                 f'<b>{esc(a["title"])} {pin(a["id"], a["title"])}</b>'
                 f'<span>{esc(line)}</span><details class="more"><summary>What this means</summary>'
                 f'<div class="more-body">{more}</div></details></li>')
    o.append("</ul></section>")

    # Next
    o.append('<section id="next"><h2>Claude can build next</h2><p class="lede">One Rust build runs at a '
             'time, so queued items start in this order. None needs anything from you.</p><ul class="asks claude">')
    for n in NEXT:
        o.append(f'<li id="{n["id"]}" class="{n["state"]}"><span class="kind">{NEXT_STATE[n["state"]]}</span>'
                 f'<b>{esc(n["title"])} {pin(n["id"], n["title"])}</b><span>{linkify(n["line"])}</span></li>')
    o.append("</ul></section>")

    # Features
    o.append('<section id="features"><h2>The v1 checklist</h2><p class="lede">Every feature committed to v1, '
             'with where it works today and what is left. A line is done only when it is complete for desktop and '
             'web; deferred mobile and OS-level parts are named in its note.</p>')
    cats: dict[str, list] = {}
    for f in feats:
        cats.setdefault(f["category"], []).append(f)
    for cat, items in cats.items():
        c = Counter(f["status"] for f in items)
        o.append(f'<div class="card"><h3>{esc(cat)} <span class="count">{c["done"]} of {len(items)} done</span></h3>'
                 '<ul class="steps">')
        for f in items:
            cls, label = STATUS[f["status"]]
            where = ", ".join(SURF.get(s, s) for s in f["surfaces"]) or "Nowhere yet"
            tags = f'<span class="chip">{esc(where)}</span>'
            if f.get("deferred"):
                tags += f' <span class="chip quiet">Deferred: {"mobile" if f["deferred"] == "mobile" else "OS-level"}</span>'
            o.append(f'<li id="{f["id"]}"><span class="mark {cls}" aria-hidden="true"></span>'
                     f'<span><b>{esc(f["name"])}</b> {pin(f["id"], f["name"])}'
                     f'<span class="note">{esc(f["left"])}</span><span class="tags">{tags}</span></span>'
                     f'<span class="who {cls}">{label}</span></li>')
        o.append("</ul></div>")
    o.append("</section>")

    # Decisions, with two filter rows: what happened to each (verdict, audit) and what part of Lockdown it's in.
    areas = Counter(d["area"] for d in decs)
    kinds = [(k, VERDICT[k][0], verdicts[k]) for k in VERDICT if verdicts[k]] + [("audit", "Audit items", n_audit)]
    btn = lambda group, key, label, n: (f'<button type="button" class="filter" data-group="{group}" '
                                        f'data-key="{key}" aria-pressed="{"true" if key == "all" else "false"}">'
                                        f'{esc(label)} <span class="n">{n}</span></button>')
    o.append(f'<section id="decisions"><h2>Decisions</h2><p class="lede">The {n_flag} flagged for you were '
             f'reviewed on 29 October at your request (<a href="#d375">D375</a>). Each shows what it got: '
             f'<span class="tag you">Needs you</span> <span class="tag changed">Changed</span> '
             f'<span class="tag deferred">Deferred</span> <span class="tag accepted">Accepted</span>. '
             f'The {n_audit} marked <span class="tag audit">Audit item</span> are security choices for an outside '
             f'reviewer. The full log is <a href="{GH}/blob/main/docs/plan/decisions.md">decisions.md</a>.</p>')
    o.append('<div class="filters" role="group" aria-label="Show decisions that were"><span class="flabel">Show</span>'
             + btn("kind", "all", "All", len(decs)) + "".join(btn("kind", k, l, n) for k, l, n in kinds) + "</div>")
    o.append('<div class="filters" role="group" aria-label="Show decisions about"><span class="flabel">Area</span>'
             + btn("area", "all", "All areas", len(decs))
             + "".join(btn("area", aid, name, areas[(aid, name)])
                       for aid, name in sorted(areas, key=lambda x: -areas[x])) + "</div>")
    o.append(f'<p class="showing" aria-live="polite">Showing all {len(decs)}.</p>'
             '<div class="card"><ul class="steps decisions">')
    for d in decs:
        tags = ""
        if d["verdict"]:
            label, cls = VERDICT[d["verdict"]]
            tags += f'<span class="tag {cls}">{label}</span>'
        if d["audit"]:
            tags += '<span class="tag audit">Audit item</span>'
        tags += f'<span class="chip quiet">{esc(d["area"][1])}</span>'
        call = f'<p><b>Claude\'s call.</b> {md(d["call"])}</p>' if d["call"] else ""
        why = f'<p><b>Why it was flagged.</b> {md(d["why"])}</p>' if d["why"] else ""
        rest = f"<p>{md(d['rest'])}</p>" if d["rest"] else ""
        o.append(f'<li id="{d["id"]}" data-kind="{d["verdict"]}" data-audit="{"1" if d["audit"] else "0"}" '
                 f'data-area="{d["area"][0]}"><span class="num">{d["num"]}</span>'
                 f'<span><b>{md(d["title"])}</b> {pin(d["id"], d["num"])}<span class="tags">{tags}</span>'
                 f'<details class="more"{" open" if d["verdict"] in ("needs-you", "changed") else ""}>'
                 f'<summary>What this means</summary><div class="more-body">{call}{why}{rest}'
                 f'<p class="note">Status: {md(d["status"])}</p></div></details></span></li>')
    o.append('</ul><p class="empty" hidden>Nothing matches both filters.</p></div></section>')

    # Slices
    o.append('<section id="slices"><h2>Built so far</h2><div class="card"><ul class="steps">')
    for s in sl:
        o.append(f'<li id="{s["id"]}"><span class="num">{s["n"]}</span><span><b>{esc(s["name"])}</b> '
                 f'{pin(s["id"], "slice " + s["n"])}<span class="note">{md(s["text"])}</span></span>'
                 f'<span class="who done">Done</span></li>')
    o.append("</ul></div></section>")

    o.append(f'<footer><span>Built from snds/lockdown at <code>{esc(sha)}</code> ({esc(day)}): '
             'docs/plan/feature-status.json, docs/plan/decisions.md and the README\'s slice table, by '
             '07-projects/28-lockdown/build-roadmap.py in the workspace.</span>'
             '<span>Every line has its own link: tap its # to copy it. The link opens this page at that line, on a '
             'Mac, the Windows PC or a phone.</span></footer>')
    o.append("</div>")
    o.append('<div class="toast" role="status" aria-live="polite" hidden></div>')
    return HEAD + "\n".join(o) + SCRIPT


HEAD = """<title>Lockdown Roadmap</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap">
<style>
/* Layout: one reading column. The answer and the numbers, what waits on Sean, what Claude can build next,
   the v1 checklist by category, the decisions that need a yes or an audit, then the slices built.
   Same family as the Synapse and Mailbird roadmaps, with Lockdown's green-teal accent. */
:root {
  --bg: oklch(0.985 0.003 175);
  --surface: oklch(1 0 0);
  --fg: oklch(0.2 0.012 190);
  --muted: oklch(0.49 0.014 190);
  --line: oklch(0.91 0.007 180);
  --accent: oklch(0.5 0.1 175);
  --done: oklch(0.53 0.13 155);
  --part: oklch(0.62 0.14 70);
  --open: oklch(0.6 0.012 190);
  --na: oklch(0.7 0.02 280);
  --audit: oklch(0.52 0.12 290);
  --chip: oklch(0.955 0.007 180);
  --font-body: "IBM Plex Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, "SF Mono", Menlo, monospace;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: oklch(0.17 0.009 190); --surface: oklch(0.21 0.01 190); --fg: oklch(0.95 0.004 180); --muted: oklch(0.71 0.012 180);
    --line: oklch(0.31 0.011 190); --accent: oklch(0.76 0.1 175);
    --done: oklch(0.75 0.13 155); --part: oklch(0.8 0.13 75); --open: oklch(0.6 0.01 190); --na: oklch(0.68 0.04 280);
    --audit: oklch(0.76 0.1 290); --chip: oklch(0.26 0.011 190);
    color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --bg: oklch(0.17 0.009 190); --surface: oklch(0.21 0.01 190); --fg: oklch(0.95 0.004 180); --muted: oklch(0.71 0.012 180);
  --line: oklch(0.31 0.011 190); --accent: oklch(0.76 0.1 175);
  --done: oklch(0.75 0.13 155); --part: oklch(0.8 0.13 75); --open: oklch(0.6 0.01 190); --na: oklch(0.68 0.04 280);
  --audit: oklch(0.76 0.1 290); --chip: oklch(0.26 0.011 190);
  color-scheme: dark;
}
* { box-sizing: border-box; }
body { background: var(--bg); color: var(--fg); font: 15px/1.55 var(--font-body); }
.wrap { max-width: 54rem; margin: 0 auto; padding-block: 40px 64px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); display: flex; flex-direction: column; gap: 40px; }
h1, h2, h3 { text-wrap: balance; margin: 0; }
h1 { font-size: 2rem; font-weight: 700; letter-spacing: -0.02em; }
h2 { font-size: 1.25rem; font-weight: 600; }
h3 { font-size: 0.8rem; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); display: flex; justify-content: space-between; gap: 12px; }
h3 .count { letter-spacing: 0; text-transform: none; font-weight: 500; font-family: var(--font-mono); }
p { margin: 0; }
code, .mono { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }
code { font-size: 0.85em; background: var(--chip); padding: 1px 5px; border-radius: 4px; overflow-wrap: anywhere; }
.lede { color: var(--muted); max-width: 64ch; }
header { display: flex; flex-direction: column; gap: 12px; }
.answer { font-size: 1.125rem; max-width: 64ch; }
.answer strong { font-weight: 600; }
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(9.5rem, 1fr)); gap: 1px; background: var(--line); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; }
.stat { background: var(--surface); padding: 14px 16px; display: flex; flex-direction: column; gap: 2px; }
.stat b { font: 600 1.6rem/1.1 var(--font-mono); font-variant-numeric: tabular-nums; }
.stat b small { font-size: 1rem; color: var(--muted); font-weight: 500; }
.stat span { color: var(--muted); font-size: 0.85rem; }
.bar { display: flex; height: 8px; border-radius: 4px; overflow: hidden; background: var(--chip); }
.bar i { display: block; }
.legend { display: flex; flex-wrap: wrap; gap: 16px; font-size: 0.85rem; color: var(--muted); }
.legend span { display: inline-flex; align-items: center; gap: 6px; }
.dot { width: 10px; height: 10px; border-radius: 50%; flex: none; display: inline-block; }
section { display: flex; flex-direction: column; gap: 14px; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 4px 14px; }
.card h3 { padding: 10px 0 2px; }
ul.steps { list-style: none; margin: 0; padding: 0; }
ul.steps li { display: grid; grid-template-columns: 18px minmax(0, 1fr) auto; gap: 10px; align-items: baseline; padding: 8px 0; border-bottom: 1px solid var(--line); font-size: 0.92rem; }
ul.steps li:last-child { border-bottom: 0; }
ul.steps li > span { min-width: 0; }
ul.steps.decisions li, #slices ul.steps li { grid-template-columns: 3.2rem minmax(0, 1fr) auto; }
ul.steps.decisions li { grid-template-columns: 3.2rem minmax(0, 1fr); }
.num { font: 600 0.78rem var(--font-mono); color: var(--muted); }
.mark { width: 14px; height: 14px; border-radius: 4px; display: inline-grid; place-items: center; transform: translateY(2px); }
.mark.done { background: var(--done); }
.mark.part { background: linear-gradient(90deg, var(--part) 50%, transparent 50%); border: 1.5px solid var(--part); }
.mark.open { border: 1.5px solid var(--open); }
.mark.na { border: 1.5px dashed var(--na); }
.who { font: 400 0.75rem var(--font-mono); color: var(--muted); white-space: nowrap; }
.who.done { color: var(--done); }
.who.part { color: var(--part); }
.note { display: block; color: var(--muted); font-size: 0.85rem; }
.tags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
.chip { font: 500 0.72rem var(--font-mono); padding: 1px 8px; border-radius: 999px; background: var(--chip); color: var(--fg); }
.chip.quiet { color: var(--muted); }
.tag { font: 500 0.72rem var(--font-mono); padding: 1px 8px; border-radius: 999px; white-space: nowrap; border: 1px solid currentColor; }
.tag.you { color: var(--part); }
.tag.audit { color: var(--audit); }
ul.asks { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 24rem), 1fr)); gap: 10px; align-items: start; }
ul.asks li { display: flex; flex-direction: column; gap: 3px; padding: 12px 14px; border-left: 3px solid var(--part); background: var(--surface); border-radius: 0 8px 8px 0; min-width: 0; }
ul.asks li b { font-weight: 600; }
ul.asks li > span { color: var(--muted); font-size: 0.9rem; }
ul.asks li .kind { font: 500 0.72rem var(--font-mono); letter-spacing: 0.04em; text-transform: uppercase; color: var(--part); }
ul.asks.claude li { border-left-color: var(--accent); }
ul.asks.claude li .kind { color: var(--accent); }
.tag.changed { color: var(--accent); }
.tag.deferred { color: var(--na); }
.tag.accepted { color: var(--done); }
ul.asks li.done { border-left-color: var(--done); }
ul.asks li.done .kind { color: var(--done); }
ul.asks li.accent { border-left-color: var(--accent); }
ul.asks li.accent .kind { color: var(--accent); }
ul.asks li.open { border-left-color: var(--open); }
ul.asks li.open .kind { color: var(--muted); }
ul.asks.claude li.waiting { border-left-color: var(--open); }
ul.asks.claude li.waiting .kind, ul.asks.claude li.queued .kind { color: var(--muted); }
ul.asks.claude li.done { border-left-color: var(--done); }
ul.asks.claude li.done .kind { color: var(--done); }
/* Filters: two rows of toggle buttons over the decision list. Big enough to tap on a phone. */
.filters { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.flabel { font: 500 0.72rem var(--font-mono); letter-spacing: 0.04em; text-transform: uppercase; color: var(--muted); min-width: 3rem; }
button.filter { font: 500 0.8rem var(--font-body); min-height: 36px; padding: 4px 12px; border-radius: 999px; border: 1px solid var(--line); background: var(--surface); color: var(--fg); cursor: pointer; }
button.filter .n { font-family: var(--font-mono); color: var(--muted); font-size: 0.75rem; }
button.filter[aria-pressed="true"] { background: var(--accent); border-color: var(--accent); color: var(--bg); }
button.filter[aria-pressed="true"] .n { color: inherit; opacity: 0.85; }
.showing { color: var(--muted); font-size: 0.85rem; }
.empty { color: var(--muted); padding: 12px 0; }
[hidden] { display: none !important; }
footer { color: var(--muted); font-size: 0.85rem; border-top: 1px solid var(--line); padding-top: 16px; display: flex; flex-direction: column; gap: 4px; }

/* Every line item has a permanent id. Its # copies a link to it; arriving on #id scrolls to the item,
   highlights it and opens its details. */
[id] { scroll-margin-block: 24px; }
a { color: var(--accent); }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 4px; }
.pin { font: 500 0.8rem var(--font-mono); color: var(--muted); text-decoration: none; padding: 0 3px; opacity: 0.75; }
.pin:hover, .pin:focus-visible { color: var(--accent); opacity: 1; }
.is-target { outline: 2px solid var(--accent); outline-offset: 2px; background: color-mix(in oklch, var(--accent) 9%, var(--surface)); border-radius: 8px; }
ul.steps li.is-target { outline-offset: -1px; padding-inline: 6px; }
@media (prefers-reduced-motion: no-preference) { .is-target { transition: background-color 0.4s; } }
details.more { margin-top: 4px; }
details.more summary { cursor: pointer; color: var(--accent); font-size: 0.85rem; width: fit-content; }
.more-body { display: flex; flex-direction: column; gap: 8px; padding-top: 8px; font-size: 0.9rem; max-width: 64ch; color: var(--fg); }
.more-body b { font-weight: 600; }
.toast { position: fixed; left: 50%; transform: translateX(-50%); bottom: calc(16px + env(safe-area-inset-bottom, 0px)); max-width: calc(100% - 32px); background: var(--fg); color: var(--bg); padding: 8px 14px; border-radius: 8px; font-size: 0.85rem; overflow-wrap: anywhere; user-select: text; z-index: 10; }
@media (max-width: 30rem) {
  ul.steps li { grid-template-columns: 18px minmax(0, 1fr); }
  ul.steps li .who { grid-column: 2; }
  ul.steps.decisions li, #slices ul.steps li { grid-template-columns: 2.6rem minmax(0, 1fr); }
}
</style>
"""

SCRIPT = """
<script>
(() => {
  const page = document.querySelector("[data-status-page]")?.dataset.statusPage || "";
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const toast = document.querySelector(".toast");
  let timer;
  const say = (text, ms) => {
    toast.textContent = text; toast.hidden = false;
    clearTimeout(timer); timer = setTimeout(() => { toast.hidden = true; }, ms);
  };
  // Decision filters. Arriving on a decision the filters hide shows everything again first.
  const pick = { kind: "all", area: "all" };
  const rows = [...document.querySelectorAll("ul.decisions > li")];
  const showing = document.querySelector(".showing");
  const empty = document.querySelector("#decisions .empty");
  const apply = () => {
    let n = 0;
    for (const li of rows) {
      const k = pick.kind === "all" || (pick.kind === "audit" ? li.dataset.audit === "1" : li.dataset.kind === pick.kind);
      const a = pick.area === "all" || li.dataset.area === pick.area;
      li.hidden = !(k && a);
      if (k && a) n++;
    }
    document.querySelectorAll("button.filter").forEach(b =>
      b.setAttribute("aria-pressed", String(pick[b.dataset.group] === b.dataset.key)));
    if (showing) showing.textContent = n === rows.length ? `Showing all ${n}.` : `Showing ${n} of ${rows.length}.`;
    if (empty) empty.hidden = n > 0;
  };
  document.addEventListener("click", e => {
    const b = e.target.closest("button.filter");
    if (!b) return;
    pick[b.dataset.group] = b.dataset.key;
    apply();
  });
  const show = (id, smooth) => {
    const el = id && document.getElementById(id);
    if (!el) return;
    if (el.closest("[hidden]")) { pick.kind = "all"; pick.area = "all"; apply(); }
    document.querySelectorAll(".is-target").forEach(e => e.classList.remove("is-target"));
    el.classList.add("is-target");
    el.querySelectorAll("details").forEach(d => { d.open = true; });
    el.scrollIntoView({ block: "center", behavior: smooth && !reduce ? "smooth" : "auto" });
    if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "-1");
    el.focus({ preventScroll: true });
  };
  const fromHash = smooth => show(decodeURIComponent(location.hash.slice(1)), smooth);
  addEventListener("hashchange", () => fromHash(true));
  fromHash(false);
  // Web fonts can move things after the first scroll; settle on the item again.
  document.fonts?.ready.then(() => fromHash(false));
  document.addEventListener("click", async e => {
    const a = e.target.closest("a.pin");
    if (!a) return;
    e.preventDefault();
    const id = a.getAttribute("href").slice(1);
    show(id, true);
    try { history.replaceState(null, "", "#" + id); } catch (_) {}
    const link = page + "#" + id;
    try { await navigator.clipboard.writeText(link); say("Link copied: " + link, 2500); }
    catch (_) { say("Copy this link: " + link, 8000); }
  });
})();
</script>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.environ.get("LOCKDOWN_REPO", str(Path.home() / "Projects/lockdown")))
    args = ap.parse_args()
    OUT.write_text(build(Path(args.repo)))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
