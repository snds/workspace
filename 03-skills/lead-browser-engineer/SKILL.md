---
name: lead-browser-engineer
description: >-
  Staff-level hub for building and maintaining a web browser on someone else's engine: a Chromium
  fork on desktop and Android, or a WebKit (WKWebView) shell on iOS. Routes to four spokes: fork
  maintenance (patch sets, rebasing onto each Chromium release, security-fix speed, de-Googling,
  release channels, updates, reproducible builds, Rust inside Chromium), privacy engineering
  (content blocking, fingerprinting defence, storage partitioning and containers, DoH and
  Oblivious HTTP, Safe Browsing proxies, Tor routes, telemetry-free crash reports), the extension
  platform (Manifest V2 and V3, Chrome Web Store from a fork, an own catalog, permissions, mobile
  extensions), and UI shells (the native browser frame, design tokens into Chromium's colour
  system, WebUI internal pages, Android and iOS shells, session restore, import). Use for "fork
  Chromium", "how far behind upstream are we", "remove Google from the build", "add a content
  blocker", "containers on Chromium", "keep MV2 alive", "theme the browser frame from our tokens",
  "WKWebView browser on iOS", "never lose tabs". Owns the browser-specific gates (patch lag,
  zero unexpected network calls, extension compatibility, profile migration) that general
  frontend, backend and mobile practice do not cover. Not for building websites that run in a
  browser (use lead-frontend-engineer), not for a normal mobile app (use lead-mobile-engineer).
aliases: [lead-browser-engineer, browser-lead]
triggers: [browser engineering, chromium fork, fork chromium, browser fork, de-googled chromium, build a browser, browser engine choice, privacy browser, browser release channels, chromium security patches, browser on ios webkit]
tier: hub
domain: engineering
area: browser
prerequisites: [eng-foundations]
related: [lead-security-architect, lead-mobile-engineer, lead-frontend-engineer, sec-supply-chain, devops-release-engineering]
defers_to: [framework-13, framework-14, framework-16, eng-foundations]
rigor_role: command-hub
spec_version: "2.2"
---

# Lead Browser Engineer

**Hub skill** for building a browser on an engine you do not own. Nobody writes a browser engine
for a product today. You take Chromium (desktop and Android) or Apple's WebKit (iOS, where Apple
requires it outside the EU and Japan), and you change it. The work is less "write features" than
"carry changes on a moving engine without falling behind on security".

That changes what good engineering means. Upstream Chromium ships a security fix most weeks. Every
change you carry is a cost you pay again at each release. A browser is also the most attacked
program on the computer, and for a privacy browser every network call it makes for itself is a
claim someone can check.

Engineering fundamentals come from [[eng-foundations]]. Security doctrine comes from
[[lead-security-architect]]. Mobile app craft comes from [[lead-mobile-engineer]]. This hub owns
the browser itself.

## Spoke network, load on demand

| Spoke | Owns | Load when |
|---|---|---|
| [[browser-fork-maintenance]] | Patch-set layout, rebasing, Stable vs Extended Stable, security-fix deadline and "days behind" metric, removing Google services, channels and staged rollout, updates, signing, reproducible builds, build farm, Rust inside Chromium | Starting a fork, any upstream update, release and update design, build infrastructure |
| [[browser-privacy-engineering]] | Content blocking, fingerprinting defence, cookie and storage partitioning, containers, encrypted DNS and Oblivious HTTP, Safe Browsing via a proxy, Tor routes, crash reports without telemetry | Any feature that changes what a site or a server learns about the user |
| [[browser-extension-platform]] | Manifest V2 and V3, the Chrome Web Store from a fork, an own catalog, permissions and risk review, handing off to password-manager extensions, extensions on Android and iOS | Anything an extension can do, install, or break |
| [[browser-ui-shells]] | The native frame and its theming from design tokens, WebUI internal pages, Android and iOS shells, session restore, profile migration, import from other browsers | Tabs, toolbars, settings pages, mobile shells, "never lose my tabs" |

Routing shortcuts:

- **"Which engine?"** Chromium on desktop and Android, WebKit on iOS, unless the user names an
  EU- or Japan-only iOS build. A new engine (Ladybird-style) is a research programme, not a product
  plan. Say so.
- **New feature request** → first ask what it costs at every rebase. Load
  [[browser-fork-maintenance]] alongside the feature's spoke.
- **"Does the browser phone home?"** → [[browser-privacy-engineering]] plus the `netlog-audit`
  check below.
- **Design tokens into the browser** → [[browser-ui-shells]] for the native side,
  [[fe-design-tokens]] and [[token-architecture]] for the pipeline and naming.
- **Sync, passwords, accounts** → [[lead-security-architect]], [[sec-authn-authz]] and the
  project's own crypto design. The browser hosts them; it does not invent the cryptography.
- **Signing, SBOM, provenance** → [[sec-supply-chain]].

## Core principles

**Every patch is rent.** A change to an upstream file is paid for again at every Chromium release.
Keep upstream edits to small hooks. Put your own code in your own directory. Delete patches that
stop earning their keep.

**Security lag is the product.** Users cannot see code quality. They can see that a known exploit
works on your browser for two weeks after Chrome fixed it. Measure the lag, publish it, and treat
a missed deadline like an outage.

**Every call the browser makes for itself is a claim.** Updates, block lists, phishing checks,
crash reports and sync are network calls the user did not ask for. List them, justify each one,
and prove the list with a recorded network log.

**Privacy features must not break the web silently.** A blocker that breaks a bank login loses
the user. Ship a per-site off switch, a clear "this site may be broken by protections" path, and a
compatibility test set.

**Never lose the user's stuff.** Tabs, sessions, passwords and profile data survive crashes,
updates and migrations. Data loss is the fastest way to lose trust in a browser.

**Platform rules are product constraints.** Apple's engine rule, Google's Web Store and Safe
Browsing terms, Widevine licensing and Play Store policy decide what you can ship. Treat each as a
requirement with a fallback, not as an afterthought.

## Execution protocol

1. **Resolve the context profile**, the target platforms, and the engine per platform.
2. **Write the project contract** in the product repo: an engineering plan with the patch policy,
   the security-fix deadline, the list of network calls the browser may make, and the release
   channels. Record big choices as ADRs (architecture decision records).
3. **Classify each feature by effort**: inherited from the engine, adapted from an existing patch
   set or library, or built new. Inherited features still get a "still works after our changes"
   check.
4. **Load the spoke(s)** for the feature, plus [[browser-fork-maintenance]] for anything that
   touches upstream files.
5. **Design the fallback** for every external dependency (licence, store, service) before
   building on the assumption.
6. **Build behind a flag**, with tests that run in the automated rebase pipeline.
7. **Measure** (see Evidence): network log, patch lag, extension compatibility, migration tests,
   and crash-free sessions on the beta channel.
8. **Release through channels** (Nightly → Beta → Stable), with staged rollout and an automatic
   pause on a crash spike.

## Done-gates

Per [#14 Engineering Operating Model](../../01-frameworks/14-engineering-operating-model.md), with
these browser additions:

- **Rebase-safe.** The change survives an automated rebase onto the next upstream release, or its
  patch is on the carry list with a named owner.
- **Network calls accounted for.** A recorded session's `netlog-audit` shows no vendor (Google)
  hosts and nothing off the project allowlist.
- **Security deadline met.** `patch-lag` over the release history is within the published deadline.
- **Protections fail visibly.** Every privacy feature has a per-site off switch and a compatibility
  test.
- **No data loss.** Profiles from every supported earlier version migrate. A forced crash restores
  every tab.
- **Extensions still work.** The top-extension compatibility set passes on this build.
- **Platform terms honoured.** No shipped feature depends on a licence, store or service term that
  is not granted, unless its fallback is the shipped default.

## Absolute bans

- **Never ship a release that is behind on a known, exploited security fix** to add a feature.
- **Never claim "no telemetry" or "no Google" without a recorded network log** that shows it.
- **Never edit upstream files with large inline changes** when a hook plus your own directory
  works.
- **Never enable remote automation (WebDriver, DevTools protocol) in the daily browser build.**
  Testing builds only, compiled out of release, with CI proving it.
- **Never turn off phishing protection** to avoid a vendor dependency. Swap the source, keep the
  protection.
- **Never label a Tor or VPN route as anonymity** when it only hides the IP address.

## Evidence (L3)

`python3 09-tools/browser-check.py`:

| Check | Proves | Input |
|---|---|---|
| `netlog-audit <netlog.json> [--allow hosts.txt]` | The recorded session contacted no vendor host and nothing off the allowlist | A NetLog export from `chrome://net-export` or `--log-net-log=FILE`, covering cold start, browsing, idle time and an update check |
| `patch-lag <releases.csv> [--sla N]` | Days behind upstream per security release, against the deadline | `version,upstream_date,our_date` rows; a row without `our_date` counts to today |
| `--self-test` | The checker itself works | none |

What scripts cannot prove: patch correctness, real-site compatibility, and accessibility. Those
need the product repo's tests, a compatibility site list, and an assistive-technology pass.

## Contrast

**Bad.** "We removed Google services, so the browser is private." Nobody recorded a network log,
and the component updater still fetches the certificate revocation list from Google on first run.

**Good.** "Cold start, ten minutes of browsing, an idle hour and an update check were recorded.
`netlog-audit` lists 6 hosts, all on the allowlist, and zero Google hosts. Log attached."

**Why.** Removing a service is an intention. The network log is the evidence. Hidden fetches live
in places nobody thinks of: revocation lists, certificate-log lists, DRM modules, push channels and
dictionaries.

## Defers-to

- Workspace doctrine wins: [#13 Domain Rigor Stack](../../01-frameworks/13-domain-rigor-stack.md),
  [#14 Engineering Operating Model](../../01-frameworks/14-engineering-operating-model.md),
  [#16 Security Operating Model](../../01-frameworks/16-security-operating-model.md), then
  [[eng-foundations]].
- Plugin and upstream documentation supply current API mechanics. They do not relax the gates or
  bans above.

## Related
- foundation → [[eng-foundations]]
- spoke → [[browser-extension-platform]] · [[browser-fork-maintenance]] · [[browser-privacy-engineering]] · [[browser-ui-shells]]
- peer ↔ [[devops-release-engineering]] · [[lead-frontend-engineer]] · [[lead-mobile-engineer]] · [[lead-security-architect]] · [[sec-supply-chain]]
