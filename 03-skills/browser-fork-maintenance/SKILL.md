---
name: browser-fork-maintenance
description: >
  Keeping a Chromium-based browser fork alive, current and trustworthy. Owns patch-set
  organisation (small hooks in upstream files, your own code in a separate directory, a
  patch budget), the automated rebase onto each Chromium release, choosing Stable vs
  Extended Stable as the base, the security-fix deadline (SLA) and a public "days behind
  upstream" metric, de-Googling (ungoogled-chromium BSD-3 base vs Helium GPL-3.0 patches,
  and the hidden Google endpoints: component updater, CRLSet, Certificate Transparency
  log list, root store, Widevine download, GCM/FCM push, Safe Browsing compile-out,
  spellcheck dictionaries, translate), release channels and staged rollout with a
  crash-spike pause, the update system (Chromium updater speaking Omaha against static
  signed files), reproducible builds, code signing (Windows Authenticode, macOS
  notarization, Linux repos and Flatpak), SBOM and Sigstore provenance, build-farm sizing,
  and Rust inside Chromium (GN Rust targets, the cxx bridge, toolchain pinning, a Rust
  core in a separate sandboxed process). Use for any Chromium fork, de-Googled build or
  embedder release pipeline. Triggers: chromium fork, chromium rebase, security patch lag,
  days behind upstream, ungoogled chromium, extended stable, component updater, omaha
  update protocol, rust in chromium. Not for: content blocking, fingerprinting or other
  in-browser privacy features (use browser-privacy-engineering); extension APIs, stores
  and MV2 policy (use browser-extension-platform); tab strip, frame and WebUI pages (use
  browser-ui-shells); generic web-service CI/CD or release trains (use devops-ci-cd and
  devops-release-engineering); npm/cargo dependency hygiene in ordinary apps (use
  sec-supply-chain).
aliases: [browser-fork-maintenance]
triggers: [chromium fork, chromium rebase, chromium patch set, security patch lag, days behind upstream, ungoogled chromium, de-googled chromium, extended stable, chromium release channels, component updater, omaha update protocol, chromium updater, reproducible browser build, chromium build farm, rust in chromium]
tier: spoke
domain: engineering
hub: lead-browser-engineer
prerequisites: [lead-browser-engineer]
related: [sec-supply-chain, devops-release-engineering, devops-ci-cd, sec-threat-modeling]
defers_to: [framework-14, framework-16, eng-foundations]
surfaces: ["*"]
spec_version: "2.2"
---

# Browser — Fork Maintenance

A Chromium fork is not a codebase you finish. It is a moving target you chase. Chromium ships a
new major version every few weeks and security fixes every week. The real product of a fork team
is the pipeline that carries your changes onto each new release, fast enough that users are never
exposed to a bug Google already fixed. This spoke owns that pipeline: how patches are shaped, how
the rebase runs, how Google's hidden services are removed, and how builds are signed, proven and
shipped. The hub [[lead-browser-engineer]] owns routing; in-browser privacy features live in
[[browser-privacy-engineering]].

## Core principles

- **Patch lag is a security number.** Every day behind upstream is a day users run a known,
  public bug. Treat the gap as the fork's main health metric, and publish it.
- **Hooks, not edits.** A patch to a Chromium file may only add a hook (a call, an include, a
  build-file line). The logic lives in your own directory, for example `//myfork/…`. Rebases then
  conflict on a few lines, not a few hundred. This is Brave's `chromium_src` pattern.
- **Count the patch budget.** Track total lines changed in upstream files. Show it in CI. Any
  change that grows it needs a named reviewer.
- **The server is hostile.** Update and component servers can be hacked. Clients must check a
  signature *and* a version counter, so nobody can push an old, vulnerable build.
- **De-Googling is an inventory, not a flag.** Chromium calls Google from dozens of places. Some
  of those calls carry security data you must replace, not just delete.

## Decision 1 — which upstream channel to base on

| Base | Major rebase | Security fixes | Fits | Cost |
|---|---|---|---|---|
| **Stable** | Every 2 weeks (Chrome 153 onward, Sept 2026) | Weekly, from Google | Large team; wants newest web features | Constant rebase work; needs a strong bot |
| **Extended Stable** | Every 8 weeks | Google back-ports the fixes it judges necessary (verify which) | Small team; security-first brand | Some medium fixes reach Stable first; you must show that gap |
| **Your own long-lived branch** | When you choose | You back-port everything | Almost never | Unbounded; this is how forks fall months behind |

Android caveat: Extended Stable appears to cover desktop only; Android may have no Extended
Stable branch (verify). If so, Android either rebases every two weeks or you back-port fixes
yourself. Budget an extra release engineer for that.

## Decision 2 — de-Googling base and licence

| Option | Licence | What you get | Consequence |
|---|---|---|---|
| **ungoogled-chromium** | BSD-3-Clause | ~36 "core" Google-removal patches, ~72 optional extras, domain substitution, binary pruning, GN flags | Use in open or closed products; keep the copyright notice |
| **Helium patches** | GPL-3.0 for Helium's own work (imported ungoogled code stays BSD-3) | A larger, polished set (UI, settings, service proxies) | Shipping them makes your whole browser GPL-3.0 with full source. That decides your licence for you |
| **Brave patches** | MPL-2.0 (file-level copyleft) | Farbling, MV2 carry, store install paths | Take from Brave directly, not via a GPL fork, to keep MPL terms |

Default: base on ungoogled-chromium core patches. Treat GPL forks as reference designs and write
your own patch, unless your licence decision is already GPL-3.0. Get counsel to confirm.

## The hidden Google endpoints

Removing Google means replacing each of these. "Drop" is only safe where no security data flows.

| Endpoint | What it does | Replace with |
|---|---|---|
| Component updater | Downloads data files and modules in the background | Your own Omaha-protocol server (static signed files) |
| CRLSet | Pushes certificate revocations | Build or mirror (CCADB, Mozilla CRLite data; check licence) |
| Certificate Transparency log list | Says which CT logs to trust | Mirror Google's published list or build from CT log data; keep it fresh or CT checks fail |
| Chrome Root Store | Root certificate updates | Mirror as your own component |
| Widevine CDM | DRM module download (desktop) | Licence from Google plus VMP signing via a partner such as castLabs; Android uses the OS's DRM |
| GCM / FCM push | Web push delivery | Your own push service, a content-free relay, or no web push |
| Safe Browsing | Phishing and malware lists | ungoogled sets `safe_browsing_mode=0`, which compiles it out *including warning pages*. Keep the code (mode not 0) and point it elsewhere; see [[browser-privacy-engineering]] |
| Spellcheck dictionaries | Hunspell files from Google | Self-host the dictionaries |
| Translate | Cloud translation | On-device models (for example Bergamot) or remove |
| Sync, Web Store update checks | Account sync; extension updates to `clients2.google.com` | Own sync; a proxy for update checks (see [[browser-extension-platform]]) |

## Procedure — the rebase bot

1. Watch Chromium's release feed for a new tag on your chosen channel.
2. Fetch the tag. Apply the de-Googling layer, then your ordered patch `series`, with 3-way merge.
3. If a patch fails, open a ticket for that patch's owner and stop only that branch.
4. Build every platform. Run tests, the zero-Google network audit and the reproducibility check.
5. Sign, upload to an internal channel, post the result.
6. A human promotes to Beta, then Stable. Nightly already tracks the *next* major, so patches
   are rebased weeks before promotion.

Every patch header carries an owner, a feature ID and a one-line "why". Branding (name, icons,
app IDs, URL scheme) is generated from one config file, never hand-patched.

## Security SLA and the days-behind metric

Publish a deadline per fix class, measured from **Google's public release**. Small forks get no
early warning of Chromium security bugs, so this is the honest clock.

| Fix class (Chromium rating) | Example deadline |
|---|---|
| Exploited in the wild (0-day) | 3 days |
| Critical or High | 7 days |
| Medium or Low | Next scheduled release, at most 21 days |

**How to compute "days behind upstream":** for each Chromium security release and each platform,
record Google's ship timestamp and your Stable ship timestamp. Days behind = the calendar-day gap.
A release you have not shipped yet counts as "today minus Google's date" and keeps growing. The
page shows every release, the 90-day median and the worst case. If you base on Extended Stable,
show two numbers: "behind Extended Stable" (your promise) and "Stable fixes not yet in our build"
(transparency). The page is generated from the pipeline's logs. Nobody types the numbers.

## Release channels and staged rollout

- **Nightly** (daily, next major) → **Beta** (weekly, ~4 weeks ahead) → **Stable** (each major
  plus weekly security releases) → **Extended** (only with enterprise demand; it means
  back-porting yourself).
- **Staged rollout without tracking:** each install picks a random number 0–99 once and keeps it.
  The signed update file says "rollout: 10%". Installs under 10 update. The server never learns
  who is in which group.
- **Crash-spike pause:** compare the new version's crash or unclean-exit rate with the previous
  one. If it is clearly worse, set the rollout back to 0% in the next signed file. With opt-in
  crash reports only, use an opt-in content-free "session ended cleanly" count over OHTTP, or a
  slower manual rollout. Security releases can skip staging when the fix is exploited.

## Updates, signing and proof

| Platform | Signing | Updates |
|---|---|---|
| Windows | Authenticode (EV certificate, key in hardware); Widevine VMP signing | Chromium's updater (`//chrome/updater`, Omaha 4 protocol) |
| macOS | Developer ID, hardened runtime, notarization, stapled ticket; VMP signing | Chromium's updater, or Sparkle 2 as fallback |
| Linux | GPG-signed apt and dnf repos; Flathub; AppImage | The package manager; no in-app updater |
| Android | Play App Signing; own key for direct APKs | Play Store (Play forbids downloading native code from elsewhere) |

- Serve update answers as **signed static files** on a CDN. No stateful Omaha server is needed
  (verify the updater can be rebranded and pointed at static files).
- **Reproducible builds:** pinned Clang, Rust, Node, Xcode and Windows SDK; fixed timestamps;
  sorted file lists; no network during the build; every dependency vendored and hash-checked.
  Sign *after* the reproducible step and publish unsigned and signed hashes. Linux is closest;
  on macOS and Windows compare unsigned outputs.
- **Supply chain:** a CycloneDX SBOM (software bill of materials: every component inside) per
  build, Sigstore-signed artefacts and provenance, a SLSA level 3 target, `cargo-vet` and
  `cargo-deny` for Rust. Depth lives in [[sec-supply-chain]].

## Build farm sizing

A full optimised Chromium build takes hours on a 32–64-core machine (verify per milestone). Use
remote execution plus caching: Siso, Chromium's build runner, speaks the open Remote Execution
API, so self-hosted backends such as BuildBuddy may work (verify). Linux workers build Linux,
Windows (cross-compiled) and Android; macOS needs Macs. Rough start for six desktop targets:
600–1,000 remote cores, four 64-core Linux hosts, four Apple Silicon hosts, 20–40 TB of cache.
Trial for a week before buying.

## Rust inside Chromium

- Build your crates **with Chromium's GN build** (`rust_static_library` and related templates),
  not Cargo. Vendor third-party crates under `//third_party/rust` with Chromium's `gnrt` tool.
- Use Chromium's **pinned Rust toolchain**. Linking a separately built Cargo library brings a
  second standard library and allocator into one binary, which causes subtle bugs and bloat.
- Cross the C++ ↔ Rust line with the **cxx** crate through one narrow bridge crate. Only handles
  and plain data cross it (verify the state of Crubit, Google's newer bridge).
- Run a secret-holding Rust core in a **separate sandboxed utility process** over Mojo
  (Chromium's IPC). A browser-process bug cannot read it, and its crash does not kill the browser.
  Latency-critical code, such as a network blocker, is the exception.
- If the core needs async Rust (Tokio), run that runtime only inside the core process. Network
  calls go through Chromium's network service, so DoH, proxies and the connection log still apply.

## Bad / Good / Why

**Bad:** A 400-line patch to `chrome/browser/ui/tabs/tab_strip_model.cc` that adds container
logic inline.
**Good:** A 6-line patch that calls `myfork::OnTabInserted(…)`; the 400 lines live in
`//myfork/browser/containers/`.
**Why:** Upstream rewrites that file often. The inline patch conflicts every rebase and someone
must re-understand it under deadline. The hook conflicts rarely, and when it does the fix is
moving one call.

**Bad:** "We're on Chromium 156, so we're current."
**Good:** "Median 2 days behind over 90 days; worst 6 days; 3 Stable-only fixes not yet in our
Extended-based build."
**Why:** A version number hides the gap that matters. A dated, generated metric can be checked.

## Done-gates

- [ ] Patch series applies cleanly on the target tag; every patch has an owner, feature ID and
      "why" header; patch budget unchanged or signed off.
- [ ] Days-behind page regenerated from pipeline logs; every open security release within SLA.
- [ ] Zero-Google network audit passes on a fixed browse script (no unexpected hosts).
- [ ] Two independent builds match (at least unsigned Linux output); hashes published.
- [ ] SBOM and Sigstore provenance attached to every release artefact.
- [ ] Update client rejects a correctly signed but *older* manifest (downgrade test).
- [ ] Staged rollout and crash-spike pause exercised on Beta.
- [ ] Release builds proven free of test-only powers (automation, certificate bypass).

## Absolute bans

- Never hand-type the days-behind numbers, or show only the flattering one.
- Never copy GPL-3.0 patch text into a browser that is not GPL-3.0.
- Never ship with any Google endpoint still live unless it is listed, justified and visible.
- Never drop CRLSet, CT log list or root-store updates without a replacement.
- Never link a Cargo-built Rust library beside Chromium's own Rust standard library.
- Never let an update server alone decide the version: signature plus version counter, always.
- Never call a rebase "done" because it compiles; done is tested, audited and signed.

## Evidence

- `python3 09-tools/browser-check.py patch-lag` computes days behind upstream from release dates
  and fails when a security release exceeds its SLA.
- `python3 09-tools/browser-check.py netlog-audit <netlog.json>` scans a Chromium NetLog export
  (`--log-net-log=<file>` or the net-export page) for contacted hosts and flags Google or other
  unexpected domains. Run it on the fixed browse script for every release candidate.
- Byte comparison of two independent builds, plus the published SBOM and provenance, prove the
  reproducibility and supply-chain gates. Without these artefacts, the gate is critique, not audit.

## Worked example

Picard (a privacy-first browser plan, 2026-10) bases Stable on Extended Stable, takes
ungoogled-chromium core patches, keeps Safe Browsing compiled in, serves static signed update
files with client-side rollout buckets, and runs its Rust core in a sandboxed service process.

## Sources and freshness

Facts are as of 2026-10. Volatile items, each (verify) before relying on it:
- Chrome's two-week Stable cycle from Chrome 153 (8 Sept 2026) and 8-week Extended Stable
  (developer.chrome.com blog, 2026-03-03); reports of two security releases a week (verify).
- No Extended Stable on Android, and which fixes Google back-ports to Extended Stable (verify).
- ungoogled-chromium and Helium patch counts and licences (repos read 2026-10-30; recount).
- Siso with non-Google remote execution, build times, Crubit status, and rebranding
  `//chrome/updater` against static files (verify).
- Widevine licence terms, fees and lead time are not public (verify; budget months).

## Related
- hub → [[lead-browser-engineer]]
- peer ↔ [[browser-extension-platform]] · [[browser-ui-shells]] · [[browser-privacy-engineering]]
- peer ↔ [[sec-supply-chain]] · [[devops-release-engineering]] · [[devops-ci-cd]] · [[sec-threat-modeling]]
