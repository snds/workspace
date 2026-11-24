# Drive reorg — final report (Phase 5)

_hello@snds.design · My Drive · completed 2026-10-13. Verification: `phase5/final/verify.txt`._

## Verdict: nothing lost, only moved
| Check | Result |
|---|---|
| File IDs from Phase 1 still present | **203,727 / 203,727 (0 missing)** |
| Logged moves at their new path with the same ID | **22,527 / 22,527** |
| Logged moves still at their old path | 0. Five were interrupted on 2026-10-12 at 15:57 and completed on 10-13. |
| Files now | 204,192 (+465) |
| Bytes now | 574.74 GB (+31.8 MB) |

**Why the counts aren't an exact match**
- Every difference is in `04-Creative/05-Fonts` and comes from the separate font-repair session.
- **465 new files:** 388 fonts, plus 77 in `00-Licensing`.
- **2,452 font files rewritten in place:** 2,262 `.otf`, 181 `.ttf` and 9 web fonts. Three of them sit in a `99-Review/Superseded` folder that the font session set up.
- The font session's log is `font-fix-log.csv`.
- **During my own final run of 5,364 moves, nothing changed:** the file count, the bytes and every checksum were identical before and after.

The verifier's `PASS: false` comes only from those font-session changes.

## What moved
- **Top level:** `01-Documents` · `02-Security` · `03-Photos` · `04-Creative` · `05-Projects` · `06-Homelab` · `07-Images` · `08-Videos` · `09-Audio` · `10-Gaming` · `11-Tech` · `12-Adult` · `99-Review`. No loose files remain at the root.
- **Numbered categories:** `04-Creative` has 9 numbered subfolders, and `01-Documents` is regrouped into 9 numbered categories.
- **Albums:** the loose album folders now live under `09-Audio/Music`.
- **`From iCloud Drive`:** fonts, YWFT packs, cursors, Zoom backgrounds, documents and images went to their homes.
- **LCARS:** now has one home, `04-Creative/06-Reference/Star Trek/LCARS`.
- **12th Fleet:** the second tree sits whole under `03-Personal/12th Fleet/From-Reference-Star-Trek`.

## What's in `99-Review`, and what you could reclaim
| | Files | Size |
|---|---:|---:|
| `Duplicates/`: exact copies, each mirroring its original path | ~27,750 | **≈ 90.4 GB** |
| `Empty-or-Junk/`: `desktop.ini`, `.DS_Store`, zero-byte files, empty folders | ~25,865 | 0.07 GB |
| `Superseded/` (font session) | 9 | ~0 |

Emptying `99-Review` would free about **90.5 GB (16% of the Drive)**. That's below the planned 94.8 GB because some copies were deliberately kept:
- InDesign `Links` and `Document fonts` folders.
- Flipbook exports.
- The numbered LCARS kits.
- The second 12th Fleet tree.

**Nothing has been deleted. Emptying `99-Review` is your call.**

## Left in place (your call)
- **`From iCloud Drive`:** 28 items with no clear home (listed in `drive-reorg-plan.md`, A7).
- **The now-empty `Outlook` folder.**
- **About 450 loose files at the top of `01-Documents`**, plus `Sensitive` and `Martone`, which can't be classified without opening them.
- **`04-Creative/05-Fonts/␡`:** an empty folder whose name is a control character.
- **Two empty `__MACOSX` folders** inside Centric-named HR folders.
- **Not staged; your call:** 879 version series, 231 zip-plus-extracted pairs (69 GB), and 101 same-name format pairs.
- **Sharing to fix yourself:** the public-link files listed in the plan (§7.1), including the PAH referral, your resume and the family finance sheets. Also rotate the key in `02-Security/claude-haiku-api-key.txt`.
- **`05-Fonts/00-Licensing`** uses your reserved `00` number. The font session named it.

## Follow-up 2026-10-16: `From iCloud Drive` sorted
- **All 123 leftover files now have homes.**
  - 6 folders moved whole to `04-Creative/06-Reference/{Photoshop, Patterns, Studio UI, Tokens, UXPin}` and `10-Gaming/Saved Pages/Prime Gaming`.
  - 21 loose files went to their categories.
  - 4 had a same-name file at the destination with different content, so they got ` (2)`.
  - The 1Password account-details PDF, which holds the Secret Key, went to `02-Security`. That folder is not domain-shared.
- **The emptied folder, holding only empty `Fonts/`, `Reference/` and `YWFT/` shells, is now in `99-Review/Empty-or-Junk/From iCloud Drive (emptied 2026-10-16)`.**
- All of these moves are logged as `G-icloud-leftovers` in `drive-moves.csv` and can be undone with `rollback.py`.
- **The top level is now exactly `01`–`12` plus `99-Review`.**

## Follow-up 2026-10-17: no iCloud-named folders
- **All `From-iCloud` subfolders are flattened into their parent folders.** That was 151 logged moves (`H-flatten-icloud`), with no name clashes.
- **Exceptions:**
  - `04-Creative/05-Fonts/From-iCloud` was renamed **`05-Fonts/Unsorted`**. It holds 2,427 loose fonts, kept apart from the `<Family>/desktop` layout.
  - `littlepuckpls` moved to **`12-Adult/littlepuckpls`**.
- **The emptied shells were staged** to `99-Review/Empty-or-Junk/…/From-iCloud`.
- **Sean's own edits, found during this pass:**
  - He flattened `12-Adult/From-iCloud` himself and unzipped `plum lingerie`.
  - `Video.zip` and `plum lingerie.zip` are in Google Drive's Trash. They're restorable from drive.google.com → Trash.

## Follow-up 2026-10-17: fonts sorted, ROMs pruned
- **`05-Fonts/Unsorted`: all 2,434 files moved with 0 errors** (step `I-fonts-sort`).
  - **224 sorted** into `<Family>/desktop|web`: 37 into existing families, 187 into 104 new family folders.
  - **2,202 Type 1 files staged** to `99-Review/Superseded-Versions`. Each one's PostScript name already exists in the library as OpenType or TrueType, per `font-audit/license-by-file.csv`.
  - 8 non-font files were placed by hand.
  - The emptied `Unsorted` folder was staged.
  - Plan: `fonts-sort-plan.csv`.
- **ROMs**, classified by GoodTools and No-Intro name tags (`tools/roms_classify.py`, `roms-classified.csv`):
  - **5,733 moved to `99-Review/ROMs-Removed/`, 0 errors** (steps `J-roms-stage`, `J2-roms-stage`):

    | Folder | ROMs |
    |---|---:|
    | `Non-US` | 2,369 |
    | `Modded` (hack, trainer, fan translation, fixed, pirate) | 1,124 |
    | `Homebrew` (PD) | 1,433 |
    | `Bad-Dumps` | 807 |

  - **Kept:** ROMs tagged US or World, plus the curated untagged sets (`Nintendo`, `Sega Genesis & 32x`, `Emulation/*`).
  - All ROMs stay zipped.
  - **Undo:** `tools/rollback.py`.

## Records
| File | What it is |
|---|---|
| `drive-moves.csv` | The undo manifest: file ID, old path, new path, timestamp, batch |
| `drive-moves-results.csv` | Outcomes, keyed by move from 2026-10-12 21:00 onward |
| `tools/rollback.py` | Reverses every logged move. Run `--dry-run` first. It never deletes anything. |
| `phase1/` · `phase5/final/` | Inventories before and after |
| `phase2/visual/visual-review.md` | The Star Trek / LCARS visual review |
| Workspace `06-context/memory/decision-gdrive-numbered-taxonomy.md` | The decision record |

## Round 2, items 4 and 8 (2026-10-17)

**Font families (`04-Creative/05-Fonts`)** — 3,460 file moves, 0 errors (`tools/fonts_family_plan.py`, step `T-fonts-families`).
- 584 folders merged into 153 families as `<Family>/desktop|web` (style-named folders such as `AauxPro-Black`, cryptic Type 1 folders such as `OSN45__C`, `orphan-*` metrics folders, look-alikes such as `Shinn Light`/`ShinnLight`).
- Single-folder families kept their folder name; flat files were sorted into `desktop/` or `web/`.
- Different versions of the same font file are in `<sub>/other-versions/<old folder>/` with their names unchanged (200 files). 6 byte-identical copies went to `99-Review/Duplicates`.
- 503 mixed-family collection folders (for example `Full Font List`) were left as they were.
- 456 emptied folders were staged to `99-Review/Empty-or-Junk/04-Creative/05-Fonts/`.
- Old → new path map: `00-Licensing/path-changes-2026-10-17.csv` (new file, registry untouched), with a local copy at `font-audit/path-changes-2026-10-17.csv`.

**Tidy-ups** (`assess/tidy-plan.csv`, step `T-tidy`)
- `08-Videos/RiffTrax/` now holds the 4 RiffTrax folders.
- `12-Adult/Secret Plot/` now holds the 5 series folders.
- `06-Homelab/Mail Exports/` holds `snds.design mail export 2024-09-10` (with its `logs`) and `Gmail mbox import`.
- `old-legion/LegionGame/node_modules` was staged to `99-Review/Empty-or-Junk` (regenerable with `npm install`).
- `02-Security` has 4 new subfolders: `01-Recovery-Codes`, `02-Emergency-Kits`, `03-Password-Manager-Exports`, `04-Keys-and-Tokens`. Left loose because the name doesn't say what they are: `Pro.key`, `1d16835c-…pdf`, `federal loan discharge pw.txt`.
- Not done: sorting wallpapers by resolution (optional).

## Unified font library (2026-10-17, step `T-fonts-unify`)

- **Sources:** `05-Fonts/FontBase/Full Font List`, `05-Fonts/Full Font List` and `04-Resources/YWFT/Fonts`. All three were folded into the `05-Fonts` family tree: 1,367 moves, 0 errors.
- **985 fonts** filed into family folders, 176 of them new.
- **371 files** went to `99-Review/Superseded-Versions`. Each has the same PostScript name as a library copy the Oct 13 font session repaired.
- **11 YWFT webfont kits** moved whole to `<Family>/web/<kit>`, each with its vendor `.zip` beside it. `04-Resources/YWFT` now holds only `3D/` and `Vector/`.
- **Archives:** Museo and PF Din `.rar` files are kept beside their families; their contents are already in the library. `Lakrits.rar` is a Windows theme and went to `11-Tech/Apps/Windows Themes/`. Its one font that wasn't in Drive, `ITC Avant Garde Gothic LT Medium Caps.ttf`, was extracted into `AvantGarde LT/desktop/`.
- **Manager files:** Typeface backups and the FontBase collections file are in `05-Fonts/Font Manager Backups/`.
- **Left in place:** about 1,250 fonts that are part of projects (InDesign packages, websites, game engines, client folders), so those projects keep working.
- **Registry:** remapped by file ID and saved under new names in `00-Licensing`: `license-by-file-2026-10-17.csv` (with a `status` column), `license-registry-2026-10-17.csv` (2,718 family folders) and `Font License Ledger 2026-10-17.html`. The original files weren't changed. Type 1 `.pfb`/`.pfm` files and the YWFT webfont kits aren't in the registry, as before.

## InDesign packaged fonts check (2026-10-17)

- **Checked:** 74 InDesign packages (`Document fonts` folders), plus the Moen styleguide `Fonts` folder. That's 622 files (`tools/fonts_indd_check.py`; full verdicts in `assess/indd-fonts-report.csv`).
- **Already in the library:** 349 fonts. 210 match a library file exactly and 139 share a PostScript name with one.
- **Missing:** 29 fonts (30 files), plus 3 macOS `.dfont` files holding 17 faces. All 33 files were **copied** (not moved, so the packages stay complete) into family folders and checksum-verified. Log: `assess/indd-fonts-copy-results.csv`.
- **Unrecoverable:** 32 Mac suitcase/LWFN files are 0 bytes on Drive, because the font data lived in a resource fork that Drive doesn't keep. Families affected: Trade Gothic, Filosofia, Monotype Sorts. The library already has Trade Gothic LT Std and Trade Gothic Next.
- **Not fonts:** 77 `.lst`/`.fam` package files.

## Registry additions (2026-10-17, v2)

- **What changed:** 535 rows added for library fonts that had none, using `tools/font_registry_add.py`, which runs the font session's `license_inventory.py` and `build_registry.py`. The registry now has 12,463 rows across 2,737 family folders.
  - 468 rows: the YWFT webfont kits. These stay "Web only (desktop use prohibited)", as their embedded license text says, rather than the purchased-desktop label the order rule would give.
  - 33 rows: the fonts copied from InDesign packages. The `.dfont` files get one row per face.
  - 18 rows: older fonts that were never registered (Museo, Orbitron, Josefin Slab, Mabry Pro and others).
- **New flag:** "bundled with an OS/Office", on 29 rows (Arial, Verdana, Calibri, Times New Roman, Jokerman, Matisse ITC, and Apple's Times, Helvetica Neue and Copperplate).
- **New files in `00-Licensing`:**
  - `license-by-file-2026-10-17-v2.csv`
  - `license-registry-2026-10-17-v2.csv`
  - `Font License Ledger 2026-10-17-v2.html` (the ledger page now has a "Web only" group)
  - `license-tags-2026-10-17.typeface-backup` (Typeface License tags rebuilt from every row)
- **Superseded:** a first ledger build without the Web-only color was moved to `99-Review/Superseded-Versions`.

## 09-To-Audit fold-in (2026-10-17)

See `assess/AUDIT-LINKEDIN-RESULT.md`. Tool: `tools/audit_execute_plan.py` (steps `A-li`, `A-unit-folders`, `A-unit-files`, `A-loose`, `A-empty`, plus `A-fix-merge` and `A-fix-empty`). All 10,673 files were checked afterwards: same IDs, none missing. `04-Creative/09-Unsorted` replaces `09-To-Audit`.
