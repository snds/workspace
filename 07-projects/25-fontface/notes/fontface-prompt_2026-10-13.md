# Prompt: build FontFace's vendor license and download sync

Use the prompt below in a Claude Code session opened in the FontFace project. Put `fontface-learnings.md` in the repo first (for example at `docs/fontface-learnings.md`) so the session can read it.

---

You're working in the FontFace repository. FontFace manages a user's font library. I want to add a feature that lets a user sign in to their font vendor accounts through a browser. FontFace then gathers their licenses and purchased font files, reconciles them with the fonts they already have, and organizes everything into a folder ready to sync.

**Read `docs/fontface-learnings.md` first.** It records what we learned doing this by hand for YouWorkForThem (YWFT) and Monotype (MyFonts and Linotype): page structures, download behavior, matching rules, pitfalls and EULA constraints. Treat it as the spec's background. Where it conflicts with this repo's existing conventions, follow the repo and tell me.

## Before writing code

1. Explore the repo and summarize its language, structure, existing font handling, storage, and how features and tests are organized.
2. Propose a design that fits the repo, covering:
   - the vendor adapter interface
   - session handling with Playwright
   - the quarantine, analyzer, reconciler and organizer pipeline
   - the registry data model
   - how fixes are stored as metadata rather than by editing font files

   Name the files you'd add or change. Wait for my OK before implementing.

## Scope of the first version

- **Session layer.** An embedded Playwright Chromium with a separate persistent profile for each vendor. The user signs in themselves. FontFace never asks for, stores or types passwords, and never tries to get past 2FA, CAPTCHAs or bot detection.
- **YWFT adapter, end to end:**
  - licenses from `/manage-licenses/ptype/1/…/page/N`
  - desktop and web tiers from the order receipts
  - downloads of the desktop (`T#####-OT.zip`) and webfont kits through Playwright download events (`saveAs`, no OS dialog), each saved under a unique name
- **Analyzer.** fontTools, or the repo's existing font library: PS name, family, version, format, variable axes, fsType, license fields, MD5.
- **Reconciler.** Match against the user's existing library using the rules in the learnings doc (§3):
  - PS name + format + MD5 + version
  - whole-word name matching
  - web licenses apply only to web files
  - statuses: `identical`, `different version`, `different file`, `missing`
- **Organizer.**
  - `<Family>/desktop/`, `<Family>/web/` and `_Licenses/<vendor>/<product>/`
  - vendor files must stay byte-identical
  - show the user a preview of the changes before applying them
- **Registry.** One record per family and per file: license type, tier, seats, order, licensee, evidence, confidence (`confirmed` / `strong` / `inferred` / `unknown`) and flags.
- **Safe to re-run.** Remember (vendor, productId, MD5) and skip anything already collected.

## Out of scope for now (design for it, don't build it)

- Monotype adapter: capture its JSON API first, with UI automation as the fallback. Note the per-order zip naming collision and the webfont-only licenses that have no download.
- Gmail and other receipt parsing.
- Sync that enforces seat and copy limits.

## Constraints

- **Never modify vendor font files.** Most EULAs forbid it; YWFT's §9 is one example. Any repairs live in FontFace metadata.
- **Treat downloads as untrusted:**
  - extract safely: block path traversal, skip `__MACOSX` and `._` files, keep only font and license-document types
  - never execute anything from a download
  - parse fonts in a way that can't run code
- **Write text files with `\n` line endings** and normalize paths. Hidden `\r` characters caused real bugs last time.
- **Log** every page fetched and every file saved. Rate-limit requests.
- **No secrets in logs or fixtures:** no cookies, tokens, payment details or license keys.
- **Tests:** unit tests for the analyzer and reconciler using small fixture fonts. Adapter tests against saved copies of the vendor pages, with personal data removed. Don't hit live vendor sites in CI.

## Done means

- A user can run the YWFT flow against their own account, see a preview, apply it, and get organized files plus a registry.
- Re-running the flow fetches nothing new.
- Tests pass.
- A short `docs/` page explains how to add a new vendor adapter, and lists the open legal and terms-of-service questions for each vendor.
