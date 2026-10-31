---
name: browser-ui-shells
description: >
  The user interface around web pages in a Chromium or WebKit browser you build or fork: the
  browser "frame" (tab strip, toolbar, address bar, menus, permission prompts) as opposed to web
  content. Owns the native desktop frame in Chromium Views and its ColorProvider / color-mixer
  theming system, generating frame colors and sizes from DTCG design tokens with a C++ code
  generator, why a web-rendered frame (the Vivaldi approach) costs speed and stability, WebUI
  internal pages (chrome://-style pages built in a web stack like React, the Mojo bridge, CSP,
  Trusted Types and trusted-origin rules), the Android Chromium UI (Java and Android Views, not
  Compose; restyle with generated resources), the iOS shell on WKWebView (WKContentRuleList
  blocking, WKWebsiteDataStore(forIdentifier:) profiles, the default-browser entitlement,
  EU and Japan BrowserEngineKit alternative-engine rules), crash-safe session restore that never
  loses tabs (journal plus snapshots), profile migration tests, importing from Chrome, Edge,
  Firefox, Safari, Brave, Vivaldi and Arc, accessibility of the frame, and a "no forced
  redesign" release practice. Use for "theme the Chromium frame from our tokens", "should our
  browser UI be web-rendered", "build settings pages in React", "iOS browser on WKWebView",
  "users lost their tabs", "import from Arc". Not for: the token pipeline itself and token
  naming (fe-design-tokens, token-architecture), visual design decisions (lead-ui-designer),
  the extension system (browser-extension-platform), privacy engine internals
  (browser-privacy-engineering), or the rebase and release pipeline (browser-fork-maintenance).
aliases: [browser-ui-shells]
triggers: ["browser frame ui", "chromium views", "color mixer", "colorprovider", "webui page", "web-rendered browser ui", "android chromium ui", "wkwebview", "wkcontentrulelist", "browserenginekit", "default browser entitlement", "session restore", "browser import", "profile migration test"]
tier: spoke
domain: engineering
hub: lead-browser-engineer
prerequisites: [lead-browser-engineer]
related: [fe-design-tokens, token-architecture, mobile-ios-swiftui, mobile-android-kotlin, a11y-assistive-tech, a11y-motor-physical]
defers_to: [framework-14, framework-16, eng-foundations]
surfaces: ["*"]
governed_by: [a11y-visual]
spec_version: "2.2"
---

# Browser — UI Shells

The **frame** is everything the browser draws itself: tabs, toolbar, address bar, menus,
permission prompts and warnings. **Web content** is the page area, which any website controls.
The frame is trusted. The page is not. That line, sometimes called the "line of death", is the
first rule of this spoke: anything a user must be able to trust is drawn in the frame, where a
page cannot draw.

This spoke owns how each platform's frame is built, themed, kept stable and kept accessible.
The hub [[lead-browser-engineer]] owns triage and shared gates. The token pipeline and token
naming stay with [[fe-design-tokens]] and [[token-architecture]]. This spoke only adds the
browser-specific outputs.

## Core principles

- **Native frame, generated look.** Draw the frame with the platform's native toolkit. Feed it
  colors and sizes generated from the same DTCG tokens (the Design Token Community Group JSON
  format) as everything else. Never hand-copy hex values into C++, Kotlin or Swift.
- **Security UI lives in the frame.** Origin display, permission prompts, testing-mode banners
  and warnings are frame UI. A page must never be able to fake or cover them.
- **Never lose a tab.** Losing tabs, history or tab-group names after a crash or update is a
  top complaint across browsers. Treat session data like user documents.
- **Change by invitation.** A layout change ships as an option first. Users choose when to
  move. Forced redesigns are a top complaint too.
- **The frame is keyboard and screen-reader UI.** Every control in it must work without a mouse.

## Desktop frame: native or web-rendered

| | Native frame (Chromium Views) | Web-rendered frame (Vivaldi approach) |
|---|---|---|
| Built with | C++ Views toolkit in the browser process | HTML, CSS and JS in a privileged page |
| Speed | Fastest startup and input | Extra rendering work on every frame interaction |
| Stability | A hung page cannot freeze the frame | Frame shares failure modes with web content |
| Security | Small, typed attack surface | A script injection in the frame is a full browser compromise |
| Design-system reuse | Needs a token code generator | Reuses web components and CSS directly |
| Precedent | Chrome, Edge, Brave, Helium | Vivaldi (its forum shows many "slow since upgrade" and freeze threads; cause not proven, verify) |

**Default:** native frame. Use web tech for internal pages (WebUI), not for the frame.

## Theming Chromium Views from tokens

- **How Chromium colors work.** Every color is looked up by a color ID through a
  `ColorProvider`. The provider is built from layered **color mixers**. Inputs such as light or
  dark mode, high contrast and the user's accent color are part of the provider key (verify exact
  type names per milestone).
- **What to generate.** A code generator reads the DTCG source and emits:
  - one C++ color mixer that maps **semantic** tokens (not primitives) onto Chromium color IDs,
    for each mode;
  - layout constants (spacing, corner radius) for Chromium's layout provider, and type settings;
  - Android resources (`values/colors.xml`, `values-night/colors.xml`, `dimens.xml`);
  - iOS asset-catalog color sets and a Swift enum;
  - CSS variables for WebUI pages (the existing web output).
- **Where it lives.** In the design-system repo, as a build target, so mobile apps reuse it.
  The browser pins a token version. CI fails when generated files drift from that version.
- **Coverage report.** Chromium has hundreds of color IDs. Unmapped IDs fall back to upstream
  colors. Generate a list of which IDs you override, so a new upstream ID never ships unstyled.

Pipeline mechanics (Style Dictionary, transforms, versioning) → [[fe-design-tokens]]. Tier
structure and naming → [[token-architecture]].

## WebUI internal pages

WebUI pages are built-in pages such as settings, history or a new tab page. They are HTML and
JavaScript packed into the browser binary and served on the browser's own scheme.

- **Stack.** A React app can be built with a pinned Node and vendored packages inside the
  Chromium build, then packed as resources. Brave builds pages in React this way. Upstream
  Chromium uses Lit (verify).
- **Talking to the browser.** Each page gets a typed **Mojo** interface (Mojo is Chromium's
  checked message system between processes). Chromium generates TypeScript bindings. Wrap them
  in a small data layer for React.
- **Security rules.** WebUI pages are privileged, so:
  - keep the strict default Content Security Policy (CSP): no remote scripts, no inline
    script, no `eval`;
  - keep Trusted Types on (it blocks unsafe HTML injection); never use `dangerouslySetInnerHTML`;
  - show untrusted data (a user file, a page title) only as text, or in a separate
    `chrome-untrusted://`-style origin with no privileged interface;
  - validate every Mojo message in the browser process, because a renderer may be compromised.
- **Scope.** Rebuilding every upstream settings page is about a year of work. Rebuild the pages
  people use. Restyle the rest with CSS variables and link to them.

## Android and iOS shells

| Platform | Build it with | Notes (as of 2026-10) |
|---|---|---|
| Android Chromium fork | Java and Android Views with XML layouts, some Kotlin; not Jetpack Compose (verify per milestone) | Restyle with generated resources. Build new screens as Views. Add Compose only if Chromium's build supports it cleanly, because a second toolkit adds APK size and build cost. |
| iOS | SwiftUI or UIKit app around `WKWebView` | WebKit is required outside the EU and Japan. |
| iOS blocking | `WKContentRuleList` (compiled Safari-style JSON rules, about 150,000 per list, verify) plus `WKUserScript` for cosmetic rules | Weaker than desktop scriptlets. |
| iOS profiles and private tabs | `WKWebsiteDataStore(forIdentifier:)` (iOS 17+) per profile or container; `.nonPersistent()` for private | Needs iOS 17 or later. |
| iOS default browser | The `com.apple.developer.web-browser` entitlement, requested from Apple | App must open http and https links straight to the URL, with no redirect or injection. |
| iOS alternative engine | BrowserEngineKit, EU since iOS 17.4 and Japan since iOS 26.2 | Separate regional app, about 90% of web-platform-tests, memory-safety rules, fixes within about 30 days. No mainstream browser has shipped one (verify). Plan WebKit everywhere for v1. |

Platform depth → [[mobile-android-kotlin]] and [[mobile-ios-swiftui]].

## Session restore, migration and import

**Session restore.** Chromium keeps an append-only session log. Add an independent journal: a
SQLite database in write-ahead mode, written on every tab change, plus dated snapshots kept for
about 30 days. Store groups, group names, pinned state and container with each tab. Restore UI
lists snapshots by date and size ("Tuesday 14:02, 3 windows, 87 tabs").

**Profile migration tests.** Keep a real profile from every released build. Each new build
opens all of them. Check that bookmarks, passwords, history, open tabs, groups, extensions and
settings survive.

**Import.**

| Source | Data location | Hard part |
|---|---|---|
| Chrome, Edge, Brave, Vivaldi | Chromium profile: `Bookmarks` JSON, SQLite history, encrypted `Login Data` | Windows app-bound encryption (2024) blocks other apps from Chrome's cookies, maybe passwords (verify); macOS Keychain prompt |
| Arc | Chromium data plus its own sidebar and Spaces files | Map Spaces to tab groups or profiles. Arc sunsets 2026-12-22 |
| Firefox | `places.sqlite`, `logins.json` with `key4.db` | A primary password blocks password import |
| Safari (macOS) | Bookmarks plist and history database | Needs Full Disk Access; passwords come only from a user CSV export |

Upstream Chromium imports Firefox, Safari and HTML bookmarks. Chrome-family import needs new
code (Brave's importer is MPL-2.0). Fallback: guide the user to export a CSV.

## Accessibility of the frame

- Every custom view sets role, name and state through Views' accessibility data. This reaches
  UI Automation on Windows, NSAccessibility on macOS and AT-SPI on Linux.
- Keyboard: F6 cycles between frame areas; every tab-strip action works from the keyboard;
  vertical tabs announce position and count. → [[a11y-motor-physical]]
- Support forced colors and high contrast through the color-provider contrast input. Respect
  reduced motion.
- Test with NVDA, JAWS, Narrator, VoiceOver, Orca, TalkBack and iOS VoiceOver. → [[a11y-assistive-tech]]
- WebUI pages pass an automated axe check and a manual screen-reader pass.

## Procedure

1. Draw the frame/content line. List every security-relevant surface and confirm it is frame UI.
2. Choose native frame per platform (table above). Record exceptions as an ADR.
3. Build the token generator outputs and the color-ID coverage report.
4. Build WebUI pages with the security rules above.
5. Add the session journal, the kill-and-restore test and the migration library.
6. Build importers per source, with the CSV fallback.
7. Run the accessibility pass on the frame and on WebUI.
8. Ship layout changes behind a setting for at least one release.

## Done-gates

- No hand-written color or size value in frame code; generated files match the pinned tokens.
- Color-ID coverage report reviewed; no new upstream ID ships unstyled.
- Every WebUI page keeps strict CSP and Trusted Types; none loads remote code.
- The kill-and-restore test passes thousands of random kills a night; every tab returns.
- Every released build's profile opens in the candidate with no data loss.
- Import matrix passes for each supported source, or shows the CSV fallback.
- Screen-reader and keyboard pass recorded for the frame and WebUI.
- Any layout change shipped as opt-in for one release before becoming the default.

## Absolute bans

- Never draw security UI (origin, permission prompts, warnings) inside the page area.
- Never hand-edit generated token output in C++, Kotlin or Swift.
- Never inject raw HTML in a WebUI page, and never relax its CSP to make a library work.
- Never ship an update that changes the session or profile format without a migration test.
- Never force a redesign with no way back in the same release.

## Bad / Good / Why

**Bad:** a designer exports hex values, an engineer pastes them into a C++ mixer, and dark mode
is "done". Three upstream releases later, new color IDs show default blue in the toolbar.
**Good:** the generator writes the mixer from semantic tokens for each mode, CI checks drift,
and the coverage report flags each new upstream ID for a mapping decision.
**Why:** upstream adds color IDs every few releases. Only a generated mapping plus a coverage
check keeps the frame consistent without someone noticing by eye.

## Evidence

No single script covers this spoke. Evidence is a checklist with artifacts:
- generated-token drift check in CI, and `python3 09-tools/token-audit.py` for WebUI CSS;
- the color-ID coverage report per release;
- the kill-and-restore log and the migration-library result per release candidate;
- the import matrix result;
- axe results and a dated screen-reader pass record;
- `python3 09-tools/browser-check.py netlog-audit` (shipped by the hub) over a session that opens
  every internal page, to prove WebUI loads nothing remote.

## Sources and freshness

As of 2026-10. Chromium color and layout type names, the Android Kotlin share, iOS rule-list
limits, Apple entitlement terms, BrowserEngineKit criteria, Chrome app-bound encryption scope
and the Arc sunset date are volatile; each carries "(verify)" where uncertain. Sources: Chromium
source and docs (`ui/color`, WebUI and Mojo docs), Apple developer docs (WebKit, default
browser, alternative browser engines), browser issue trackers and forums (Zen, Cromite, Vivaldi,
Brave, Orion). Worked example: the Picard browser plan (2026-10-30) uses a native Views frame,
React WebUI pages and a generator from its DTCG tokens.

## Related
- hub → [[lead-browser-engineer]]
- governed-by → [[a11y-visual]]
- peer ↔ [[browser-fork-maintenance]] · [[browser-privacy-engineering]] · [[browser-extension-platform]]
- peer ↔ [[fe-design-tokens]] · [[token-architecture]]
- peer ↔ [[mobile-ios-swiftui]] · [[mobile-android-kotlin]]
- peer ↔ [[a11y-assistive-tech]] · [[a11y-motor-physical]]
