---
name: browser-extension-platform
description: >
  The extension platform of a Chromium or WebKit browser you build or fork — not writing a
  website. Owns Manifest V2 vs Manifest V3 (blocking webRequest vs declarativeNetRequest, rule
  caps, persistent background pages vs service workers), the 2026 MV2 status across Chrome,
  the Chrome Web Store, Edge, Brave and Helium, and the carry cost of keeping MV2 alive in a
  fork. Also: installing from the Chrome Web Store in a fork (terms, proxying install and update
  checks so Google does not see the user), running your own extension catalog (CRX3 signing,
  review, update manifests, takedown), the permission model (runtime host permissions, risk
  review UI, permission escalation on update), extensions per profile and per container and off
  in private windows, handing password saving and autofill to a manager extension, extensions
  on Android Chromium forks (Play rules: JS/WASM yes, downloaded native code no), iOS limits
  (WebKit only, no Safari extensions in third-party apps, Orion's partial precedent), and an
  extension compatibility suite in the rebase pipeline. Use for "should we keep MV2", "can our
  fork install from the Chrome Web Store", "design our extension catalog", "extension risk
  badge", "extensions on Android". Not for: the built-in ad and tracker blocker or Safe Browsing
  (browser-privacy-engineering), the rebase bot and patch series mechanics
  (browser-fork-maintenance), drawing the review sheet or toolbar (browser-ui-shells),
  general dependency and signing policy (sec-supply-chain), or test automation of web pages
  (web-automation).
aliases: [browser-extension-platform]
triggers: ["manifest v3", "manifest v2", "declarativenetrequest", "blocking webrequest", "chrome web store", "extension catalog", "crx signing", "extension update proxy", "runtime host permissions", "mv2 carry cost", "extension compatibility suite", "android browser extensions", "webextension api"]
tier: spoke
domain: engineering
hub: lead-browser-engineer
prerequisites: [lead-browser-engineer]
related: [sec-supply-chain, sec-threat-modeling, mobile-android-kotlin, mobile-ios-swiftui]
defers_to: [framework-14, framework-16, eng-foundations]
surfaces: ["*"]
spec_version: "2.2"
---

# Browser — Extension Platform

This spoke is for teams that ship a browser, not teams that write one extension. It covers
the platform that hosts other people's extensions. Extensions are the most powerful third-party
code a browser runs. They can read every page, change every request and outlive their original
author. So this platform is a security surface first and a feature second.

The hub [[lead-browser-engineer]] owns triage and the shared gates. The rebase pipeline that
runs the compatibility suite belongs to [[browser-fork-maintenance]]. The built-in blocker that
replaces extension-based blocking belongs to [[browser-privacy-engineering]].

## Core principles

- **Blocking belongs in the engine.** A built-in content blocker (a native rule engine that
  reads uBlock Origin-style filter lists) survives upstream changes. An MV2 extension you hope
  stays alive does not. Keep MV2 for user choice, not as the privacy plan.
- **Every call home leaks something.** A store install or an update check tells the store
  operator which extensions a user has and from which IP address. Route these calls through
  your own proxy, ideally over Oblivious HTTP (a relay sees the IP, not the request).
- **Treat every extension as untrusted, even popular ones.** Extensions get sold. A new owner
  can push an update that adds tracking. Permission growth on update must stop and ask.
- **MV2 is a bill you pay every release.** Upstream deletes MV2 code a bit more each version.
  Budget the cost, test it each rebase, and name an exit ramp before you need it.
- **Mobile rules come from the store, not the code.** Android and iOS limits are policy
  limits. Check the store rule before you design the feature.

## Manifest V2 vs Manifest V3

| Area | MV2 | MV3 |
|---|---|---|
| Background code | Persistent background page, always running | Service worker that the browser stops when idle; state must be saved |
| Network blocking | Blocking `webRequest`: code decides per request | `declarativeNetRequest` (DNR): the extension hands over rules; the browser decides |
| Rule caps (DNR) | None | About 30,000 guaranteed static rules per extension plus a shared global pool; about 30,000 dynamic "safe" rules; 5,000 session rules; about 1,000 regex rules (verify per milestone) |
| Remote code | Allowed | Banned; all logic ships in the package |
| Host access | Granted at install | Same, but users can withhold it at runtime |

**What the difference means.** An MV2 blocker can run any logic on any request. An MV3 blocker
can only use rules, so it is capped and less adaptive. Users who care about blocking notice.

## 2026 status (as of 2026-10)

| Who | MV2 state |
|---|---|
| Chrome | Support ended in Chrome 139. Chromium 150 removed the `ExtensionManifestV2Disabled` policy option; 151 is expected to drop the last MV2 policies (verify) |
| Chrome Web Store | Removed all remaining MV2 extensions on 2026-08-31, uBlock Origin included |
| Edge | Began disabling uBlock Origin in February 2026; consumer MV2 ends by end of 2026 (verify) |
| Brave | Patches Chromium to keep MV2 paths and self-hosts four MV2 extensions (uBlock Origin, AdGuard, uMatrix, NoScript); no end date announced (verify) |
| Helium | Keeps MV2 on with a small patch (about 60 lines at Chromium 156) and installs through its own self-hostable extension proxy (verify) |
| Firefox | Still supports MV2 and blocking `webRequest` |

**The carry cost.** While upstream code is only switched off, keeping MV2 is a small patch.
Once upstream deletes blocking `webRequest` and persistent background pages, you must restore
deleted code and keep it compiling. One fork plan estimated about a quarter of an engineer
today, rising to one full engineer after deletion (estimate, verify). Exit ramp: if the cost
stays above one engineer for two majors, narrow MV2 to a short, vetted, self-hosted list.

## Install sources

| Source | Who reviews | What leaks | Use it for |
|---|---|---|---|
| Chrome Web Store, direct | Google | Extension IDs and IP to Google on every update check | Never in a privacy browser |
| Chrome Web Store, proxied | Google | Your proxy sees IDs; Google sees your proxy | The default MV3 path |
| Your own catalog | You | Your proxy sees IDs (hide IP with OHTTP) | MV2 and vetted extensions |
| CRX file | Nobody | Nothing | Experts, behind a clear warning |
| Unpacked folder | Nobody | Nothing | Developer mode only |

**Chrome Web Store in a fork.** Chrome blocks off-store installs. Forks such as Brave, Vivaldi
and Edge install from the store anyway, because it serves CRX files to any Chromium browser.
No clause found forbids non-Chrome clients, but the terms are uncertain and Google can change
behaviour at will (verify; get a legal review). Patch the store's "Add to Chrome" path, and point
update checks (which normally go to `clients2.google.com`) at your proxy.

**Your own catalog.** The servers are cheap. The review team is the real cost. You need:
- **Signing:** CRX3 packages carry the publisher's signature plus your store's signature. The
  browser trusts your store key.
- **Review:** a permission diff against the last version, static checks, a malware scan and a
  human pass for anything that asks for broad access.
- **Updates:** update manifests (the Omaha protocol answer) served as signed static files.
- **Takedown:** a signed blocklist that can disable an extension on every install.

## Permissions and risk review

- **Runtime host permissions.** Users can set each extension to "on click", "on specific sites"
  or "on all sites". Default new broad-access extensions to "on click" where the extension
  still works.
- **Risk tier.** Compute a tier from what the extension asks for. High: all sites, `debugger`
  (it drives pages through the DevTools protocol, a remote-control path), `nativeMessaging`,
  `cookies`, `management`, `proxy`. Show it in the install sheet and the extension list.
- **Escalation on update.** Chromium disables an extension that gains permissions until the
  user re-approves. Keep this. Never auto-approve a permission increase.

## Profiles, containers and private windows

- Extensions are per profile upstream. Keep that.
- A container (a separate storage box inside one profile) is not something Chromium knows
  about. Extensions run once per profile, so you must filter which containers' tabs an
  extension can see and act on. This is new code, with no upstream to borrow.
- Extensions are off in private windows by default. When a user allows one, say plainly that
  it can see private tabs.

## Password manager hand-off

Users who already use 1Password or Bitwarden do not want two managers prompting. Give one
setting: "Password manager: built-in / an extension". Choosing an extension turns off the
built-in save prompts and autofill. Extensions can also flip this through the
`privacy.services.passwordSavingEnabled` API. Offer export and import both ways (CSV, or the
Credential Exchange Format). Test: install the top managers, flip the switch both ways, and
check that only one manager ever prompts.

## Android and iOS

| Platform | Reality (as of 2026-10) |
|---|---|
| Android Chromium forks | Upstream Chrome for Android has no extensions. Kiwi Browser ended in January 2025; its code went into Edge Canary. Edge Android ships a curated list in some regions (verify). Upstream is building desktop-style extensions for "Desktop Android" (verify). |
| Google Play rule | No downloading executable native code from outside Play. Code in a limited VM, such as JavaScript in a browser, is allowed. So JS and WASM extensions are fine; native messaging hosts and native plug-ins are not. |
| iOS | Every browser must use WebKit (outside the EU and Japan). Third-party apps cannot run Safari Web Extensions. Orion is the only precedent: it reimplements part of the WebExtension API in Swift with script injection (beta, partial). Default plan: built-in blocking through WebKit rule lists, no extension store. |

## Procedure

1. Write down the MV2 decision, its cost estimate and its exit ramp as an ADR (a short
   decision record).
2. Map every network call the extension system makes: store, update checks, blocklist,
   content verification. Route each through your proxy.
3. Choose install sources and the default for each (table above).
4. Define risk tiers and the install and update sheets with [[browser-ui-shells]].
5. Decide per-profile, per-container and private-window scope.
6. Wire the password hand-off switch.
7. Add the compatibility suite to the rebase pipeline with [[browser-fork-maintenance]].
8. Check mobile store rules before promising mobile extensions.

## Done-gates

- No extension-related request reaches a Google host directly (proven by network log).
- The compatibility suite passes on the release candidate: the top 100 store extensions by
  installs plus the MV2 list, each installed, its popup opened and its main action run.
- A permission increase on update disables the extension until the user approves.
- Private windows run no extension the user has not allowed there.
- With the hand-off switch on "extension", only the extension prompts.
- The MV2 ADR names a current cost figure and an exit ramp.

## Absolute bans

- Never let update checks go straight to `clients2.google.com` in a privacy-first build.
- Never auto-approve permission growth, even for a store-listed extension.
- Never download native code on Android outside the Play update path.
- Never call an extension "safe" because it is popular. Popularity is a reason to buy it.
- Never treat MV2 support as the privacy story. The built-in engine is.

## Bad / Good / Why

**Bad:** "We patched MV2 back in, uBlock Origin installs from our mirror, done." Update checks
still go to Google, and nobody tests MV2 after the next rebase.
**Good:** MV2 is kept with an ADR, a cost line and an exit ramp. uBlock Origin installs from
the signed catalog. Update checks go through the proxy over OHTTP. The rebase pipeline runs
uBlock Origin's smoke test and blocks promotion on failure.
**Why:** MV2 breaks quietly, one upstream deletion at a time. Leaks hide in background checks,
not in the install click. Only a test and a network log turn "it works" into evidence.

## Evidence

- `python3 09-tools/browser-check.py netlog-audit` (shipped by the hub): run over a session
  that installs, updates and removes extensions. It must show zero direct calls to Google
  extension hosts.
- `python3 09-tools/browser-check.py patch-lag`: the MV2 patch set must not hold the build
  behind the upstream security release.
- The compatibility suite report per release candidate (pass or fail per extension) is the
  artifact for the compatibility gate. Without it, "compatible" is a claim, not evidence.

## Sources and freshness

As of 2026-10. MV2 dates, DNR caps, Edge timing, Brave's MV2 list, Chrome Web Store terms,
Edge Android and upstream Desktop Android extensions are volatile; each carries "(verify)".
Sources: Chromium and Chrome developer docs, Chrome Web Store program policies, Google Play
Device and Network Abuse policy, Kagi's Orion help pages, Brave and Helium repositories, and
press coverage of the 2026-08-31 removal. Worked example: the Picard browser plan (2026-10-30)
keeps MV2 with a signed catalog and proxied store checks, and runs the suite above.

## Related
- hub → [[lead-browser-engineer]]
- peer ↔ [[browser-fork-maintenance]] · [[browser-privacy-engineering]] · [[browser-ui-shells]]
- peer ↔ [[sec-supply-chain]] · [[sec-threat-modeling]]
- peer ↔ [[mobile-android-kotlin]] · [[mobile-ios-swiftui]]
