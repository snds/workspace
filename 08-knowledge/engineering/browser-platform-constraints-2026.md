---
tags: [engineering, browser, chromium, webkit, ios, extensions, licensing, drm]
created: 2026-10-31
updated: 2026-10-31
status: working
confidence: medium
sources: [github.com/snds/picard docs/research/2026-10-30/03-platform-constraints-and-security.md, github.com/snds/picard docs/engineering/00-engineering-plan.md, developers.google.com/safe-browsing/reference/Appropriate.Usage, github.com/castlabs/electron-releases/wiki/EVS]
related_skills: [lead-browser-engineer, browser-fork-maintenance, browser-extension-platform, browser-privacy-engineering, browser-ui-shells]
related_projects: [31-browser]
relations:
  exemplifies: ["[[13-domain-rigor-stack]]"]
  relates-to: ["[[chromium-hidden-vendor-calls]]", "[[privacy-browser-market-2026]]"]
---

# Browser platform constraints (as of October 2026)

## For future agent
- **TL;DR:** what platform owners allow a new browser to ship. These rules decide the plan more
  than any feature idea. Re-check every "dated" claim before relying on it.
- **As of:** 2026-10-31 · **Status:** dated (volatile)

## The constraints

| Area | Constraint | Kind | Fallback |
|---|---|---|---|
| iOS engine | Third-party browsers must use WebKit, except in the EU (iOS 17.4+, BrowserEngineKit) and Japan (iOS 26.2+). The alternative-engine route needs a separate regional app and heavy conformance work. No mainstream non-WebKit iOS browser has shipped. | dated | WKWebView with content-rule blocking and per-identifier data stores |
| iOS extensions | Third-party iOS browsers cannot run Safari Web Extensions. Orion's partial WebExtension support is the only precedent. | dated | Built-in features instead of extensions |
| Manifest V2 | Chrome removed MV2. The Chrome Web Store dropped MV2 extensions on 2026-08-31. Edge ends consumer MV2 by the end of 2026. Brave and Helium keep a few alive by self-hosting. | dated | Built-in blocking, plus MV2 carried in the fork from your own catalog |
| Android extensions | Kiwi shut down in January 2025. Edge's support is partial, and newer forks are immature. Play rules ban downloaded native code; JavaScript and WebAssembly are allowed. | dated | Open ground for a fork that supports them |
| Chromium cadence | Chrome moved to a 2-week release cycle in September 2026, with weekly security updates. Extended Stable (8 weeks plus back-ported fixes) is the cheaper base. Whether Android has an Extended Stable channel is unconfirmed. | dated | Extended Stable on desktop; Android may need the 2-week cycle |
| Safe Browsing | The free API is **non-commercial only**. Commercial use goes to Web Risk, which is paid per call and needs an application. Browser vendors (Firefox, Safari, Brave) have private terms. | dated | Open threat lists (URLhaus, PhishTank, OpenPhish) checked on the device |
| Widevine DRM | Google licenses the module per browser by agreement and publishes no fee. castLabs' EVS signing service is free with sign-up; custom builds need its paid partner programme. Linux has no verified media path, so services cap quality there. Phones get DRM from the OS. | dated | Ship without DRM; streaming sites that need it fail |
| Chrome Web Store in forks | Whether its terms allow installs from other browsers is unconfirmed. Forks proxy install and update checks so Google does not see the user. | dated (verify) | Own catalog, CRX file or folder |

## Why it matters
- Each row is a requirement with a fallback, not a footnote. Design the fallback first, then build
  on the assumption (Picard parked all licensing until before its public 1.0 and kept building).
- The one timeless lesson: a browser's feature list is bounded by platform-owner terms. Map those
  terms before promising features.
