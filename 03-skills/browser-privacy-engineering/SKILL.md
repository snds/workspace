---
name: browser-privacy-engineering
description: >
  Building the privacy features inside a Chromium-based browser, and proving they work.
  Owns content blocking (network vs cosmetic vs scriptlet rules; adblock-rust under
  MPL-2.0; filter-list licences; running the matcher in the network service for speed),
  fingerprinting defence (randomise or "farble" vs standardise so everyone looks alike,
  the trade-offs, and measuring with public test suites), storage and cookie
  partitioning, bounce-tracking protection and query-parameter stripping, containers on
  Chromium as one StoragePartition per container, encrypted DNS (DoH) and Encrypted
  Client Hello (ECH), Oblivious HTTP (OHTTP) relays for the browser's own calls, the Safe
  Browsing privacy-proxy model and its licensing reality (free API non-commercial,
  commercial means paid Web Risk or a negotiated deal) with open threat-list fallback
  (URLhaus, PhishTank, OpenPhish), Tor and other private routes (Arti; why a Tor window
  in a normal browser hides the IP address but not the fingerprint; strict-mode
  requirements; honest labels), telemetry-free crash reporting (opt-in, readable before
  sending), and a browser connection log that proves no unwanted calls. Triggers:
  content blocking engine, adblock-rust, fingerprinting protection, storage partitioning,
  bounce tracking, query parameter stripping, oblivious http, safe browsing proxy, tor
  window, browser connection log. Not for: removing Google services from the build,
  update servers or the patch rebase (use browser-fork-maintenance); extension stores,
  MV2 and extension APIs (use browser-extension-platform); privacy UI layout and
  indicators (use browser-ui-shells); web-app or SaaS privacy posture (use
  be-security-posture); building a formal threat model (use sec-threat-modeling).
aliases: [browser-privacy-engineering]
triggers: [content blocking engine, adblock-rust, cosmetic filtering, filter list licence, fingerprinting protection, fingerprint farbling, storage partitioning, cookie partitioning, bounce tracking, query parameter stripping, browser containers, oblivious http, safe browsing proxy, tor window, browser connection log]
tier: spoke
domain: engineering
hub: lead-browser-engineer
prerequisites: [lead-browser-engineer]
related: [sec-threat-modeling, lead-security-architect, be-security-posture, devops-observability]
defers_to: [framework-14, framework-16, eng-foundations]
surfaces: ["*"]
spec_version: "2.2"
---

# Browser — Privacy Engineering

A privacy browser makes promises: no tracking, no fingerprinting, no calls home. Each promise is
an engineering system with a cost in speed, breakage and money. Each one also needs a test that
proves it, because users cannot see network traffic and will not take your word for it. This spoke
owns those systems on Chromium. The hub [[lead-browser-engineer]] owns routing. Removing Google
from the build itself belongs to [[browser-fork-maintenance]].

## Core principles

- **Every promise has a test.** "No unwanted calls" is a connection log plus a CI audit. "Blocks
  trackers" is a scored test page. A claim without a check is marketing.
- **Split who sees what.** A privacy service should see either *who you are* or *what you asked*,
  never both. That is the idea behind OHTTP relays and Safe Browsing proxies.
- **Protect by default, break little.** Defaults must be on. Breakage must have a per-site off
  switch and a visible reason.
- **Label honestly.** Say exactly what a feature hides and what it does not. Overclaiming is a
  privacy harm, because users act on the claim.
- **Licences are part of the design.** Engines, filter lists and threat feeds each carry terms.
  Check them before shipping, not after.

## Content blocking

Three rule kinds, three places in the browser:

| Rule kind | What it does | Where it runs on Chromium | Speed budget |
|---|---|---|---|
| **Network** | Blocks or redirects a request by URL, type and origin | Inside the network service, via a request hook (URL loader throttle); rules compiled and loaded read-only | Microseconds per request |
| **Cosmetic** | Hides page elements by CSS selector | Engine returns selectors per page; an internal content script injects them in an isolated world | Once per page load |
| **Scriptlet** | Small script that neutralises page code (for example, stubs an ad library) | Injected at document start where it can reach page functions | Once per frame |

- **adblock-rust** (Brave, MPL-2.0) runs uBlock Origin-style list syntax for all three. MPL-2.0
  is file-level copyleft: if you change its files, publish those files. Your other code is free.
- **Filter-list licences differ.** EasyList and EasyPrivacy are dual GPL-3.0 / CC BY-SA 3.0
  (verify); uBlock Origin's own lists are GPL-3.0 (verify); some lists carry custom terms. Ship
  lists as separate signed data components, record each licence, and get counsel to confirm
  bundling in your product.
- Deliver lists as signed components through your own update server, so a hacked CDN cannot
  inject rules. On iOS, convert to WebKit content-rule-list JSON instead.

## Fingerprinting defence

Fingerprinting means a site combines many small readings (canvas pixels, audio output, GPU
details, fonts, screen size) into an ID that survives clearing cookies.

| Approach | How | Strength | Weakness | Fits |
|---|---|---|---|---|
| **Randomise ("farble")** | Add tiny noise to canvas, audio and WebGL readouts, seeded per site per session | Same user looks different on each site and each session, so cross-site linking fails | The noise itself can be detected; must be deterministic per (site, session) or repeated reads expose it | Chromium forks with a small user base (Brave model) |
| **Standardise** | Make every user report the same values (fonts, window size via letterboxing, timezone) | Hides you in a crowd | Only works if the crowd is large and uniform; breaks sites; one odd setting makes you unique | Tor Browser and Mullvad Browser |
| **Reduce** | Lower entropy everywhere: reduced user-agent, capped hardware values, permission-gated APIs | Cheap and low breakage | Not enough alone | Every browser, combined with one of the above |

Measure, do not guess. Run public suites such as EFF Cover Your Tracks, AmIUnique, CreepJS and
BrowserLeaks before and after a change. For farbling, check the fingerprint hash *changes* across
sites and across sessions. For standardising, check it *matches* the reference crowd. Record
results per release.

## Storage, cookies, bounces and parameters

- **Storage partitioning:** third-party storage is keyed by the top-level site, so an embedded
  tracker gets a separate jar on each site. Chromium partitions most storage upstream; keep it on.
- **Cookies:** block third-party cookies by default (Chrome still allows them). Allow partitioned
  cookies (CHIPS, the `Partitioned` attribute) for embeds that need them.
- **Bounce tracking:** a tracker redirects you through its own domain to set first-party state.
  Use Chromium's bounce-tracking mitigation (clears state of sites you bounce through without
  interacting; verify defaults) plus "debouncing": skip known redirectors from a list.
- **Query-parameter stripping:** remove known tracking parameters (`fbclid`, `gclid`, `msclkid`
  and similar) on top-level navigations, from a shared, updatable list with an allowlist for
  breakage.

## Containers on Chromium

A container is a separate storage box inside one profile. In Chromium terms it is **one named,
persistent StoragePartition per container**, keyed by a container ID. Each partition has its own
cookies, cache, local storage, IndexedDB, service workers and network context. Because each
network context can carry its own proxy, a container can also have its own route. Hard parts:
site isolation must keep containers in separate renderer processes (verify the partition is in
the site-isolation key); permissions must move from per profile to per container; extensions,
passwords, downloads and push must respect the container; moving a tab between containers must
reload it. No Chromium browser shipped this as of 2026-10, so plan a spike first.

## Network privacy

- **DoH (DNS over HTTPS)** hides lookups from the local network. Chromium's Secure DNS supports
  custom servers. In strict mode, turn off the automatic fallback to plain DNS.
- **ECH (Encrypted Client Hello)** hides which site you connect to inside TLS. It needs the
  site's HTTPS DNS record, so it depends on DoH being on.
- **OHTTP for the browser's own calls:** the request is encrypted to *your* gateway but sent
  through a *third party's* relay. The relay sees the IP, not the request. You see the request,
  not the IP. It only works if a different operator runs the relay. Send update checks, list
  checks, phishing lookups, extension update checks and crash uploads this way. Large public
  files can come straight from the CDN. Confirm Chromium's OHTTP client handles general requests
  (verify).

## Safe Browsing without leaking browsing

- **Privacy-proxy model:** keep a local hash-prefix database. Only on a local match, send the
  short hash prefix (never the full URL) through your proxy or Google's OHTTP gateway with your
  relay. Google sees a prefix and your server, not the user's IP.
- **Licensing reality:** the free Safe Browsing API is for non-commercial use (verify). A
  commercial browser needs the paid Web Risk API or a negotiated agreement; large vendors
  negotiate. Confirm terms before launch.
- **Open-list fallback:** merge URLhaus, PhishTank and OpenPhish into a signed local hash list,
  updated every 30–60 minutes, checked on device. Coverage of fast phishing is weaker, and each
  feed has its own terms (verify). Keep the code path the same so only the default changes.
- Keep Chromium's interstitial warning pages; do not compile Safe Browsing out entirely.

## Tor and private routes

- **Arti** (the Tor Project's Rust client, MIT/Apache-2.0) makes its own relay connections, so it
  runs beside the network service and exposes a local SOCKS endpoint to a dedicated partition.
- **A Tor window in a normal browser hides your IP address, not your fingerprint.** Your browser
  still looks like your browser, not like the uniform Tor Browser crowd. Label it that way.
- **Strict-mode requirements:** separate storage partition with no disk writes; DNS through Tor;
  WebRTC off or proxied; no prefetch or speculative connections outside Tor; extensions off;
  per-site circuit isolation; fail closed if Arti is down (no silent direct fallback).

## Crash reports and the connection log

- **Crash reporting without telemetry:** keep Crashpad. Off by default. Before upload, show the
  report in readable form (stack, modules, version; no URLs or page content by default). Send over
  OHTTP, keep no linking IDs, delete after a fixed period (for example 90 days).
- **Browser connection log:** a network-service observer records every request the *browser*
  starts (not the web page): updates, components, lists, lookups, sync. Show it on an internal
  page with host, purpose and time. This is the user-facing proof of "no calls home".

## Bad / Good / Why

**Bad:** "Private window with Tor — browse anonymously."
**Good:** "Private window with Tor — sites can't see your IP address. Your browser can still be
recognised by how it looks. For stronger anonymity, use Tor Browser."
**Why:** The first label promises fingerprint protection the feature does not give. A user at
real risk would rely on it. Honest scope is the safety feature.

**Bad:** Phishing check sends each full URL to the vendor's server "over HTTPS".
**Good:** Local hash-prefix match first; on a hit, the 4-byte prefix goes through a third-party
OHTTP relay.
**Why:** HTTPS hides the URL from the network, not from the server. The good design means no
single party sees both the user and the page.

## Done-gates

- [ ] Connection-log audit on a fixed browse script shows only listed, justified hosts.
- [ ] Blocker scored on standard ad-block test pages against a reference uBlock Origin build.
- [ ] Fingerprint suites run; farbled values differ across sites and sessions (or match the crowd
      for standardising); results recorded for this release.
- [ ] Third-party cookies blocked and storage partitioned by default; breakage switch per site.
- [ ] Every engine, filter list and threat feed has its licence recorded and confirmed.
- [ ] Safe Browsing path never sends a full URL; terms confirmed for the chosen provider.
- [ ] OHTTP relay run by a different operator than the gateway.
- [ ] Tor mode fails closed and carries the honest label; crash upload is opt-in and readable.

## Absolute bans

- Never claim anonymity for a Tor window inside a normal browser.
- Never send full URLs, history or extension lists to any server for a safety check.
- Never run both the OHTTP relay and the gateway yourself and call it private.
- Never ship telemetry on by default, or a crash report the user cannot read first.
- Never ship a filter list or threat feed whose licence nobody checked.
- Never count "tested on one fingerprint site, looked fine" as evidence.

## Evidence

- `python3 09-tools/browser-check.py netlog-audit <netlog.json>` scans a Chromium NetLog export
  for contacted hosts and flags Google or unexpected domains. Capture with `--log-net-log=<file>`
  during the fixed browse script; any new host fails the build.
- Fingerprint suite results and blocker test-page scores, stored per release, are the
  measurement artefacts. Without them, a privacy review is critique, not audit.
- The threat model behind these features belongs in [[sec-threat-modeling]].

## Worked example

Picard (a privacy-first browser plan, 2026-10) runs adblock-rust in the network service, farbles
canvas, audio and WebGL per site per session, maps containers to StoragePartitions, sends its own
calls over OHTTP with a contracted relay, defaults to open phishing lists with Google Safe
Browsing via proxy only if terms allow, and ships a `connections` page plus a CI netlog audit.

## Sources and freshness

Facts are as of 2026-10. Volatile items:
- Safe Browsing free-API terms, Web Risk pricing, and Google's OHTTP gateway ("still under
  development" in its docs) (verify).
- Filter-list and threat-feed licences: EasyList, uBlock lists, PhishTank, OpenPhish, URLhaus
  (verify each before bundling).
- Chromium bounce-tracking defaults, OHTTP client scope, and partition in the site-isolation key
  (verify per milestone).
- Arti stability ("2.0 stable" from one secondary source) (verify).
- Commercial OHTTP relay availability and terms (verify).

## Related
- hub → [[lead-browser-engineer]]
- peer ↔ [[browser-extension-platform]] · [[browser-ui-shells]] · [[browser-fork-maintenance]]
- peer ↔ [[sec-threat-modeling]] · [[lead-security-architect]] · [[be-security-posture]] · [[devops-observability]]
