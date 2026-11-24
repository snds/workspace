# Google Drive: recursive assessment and organizing plan (round 2)

_2026-10-17 · read-only assessment of every folder · source: `assess/drive.json` (fresh listing) and `assess/assessment.json` · nothing has been changed._

## Where things stand
- **212,845 files, 30,878 folders, 656.7 GB.**
- **The top level is clean:** `01`–`12` plus `99-Review`.
- **`99-Review` holds 61,787 files (99 GB)** awaiting your decision:

  | Subfolder | Size |
  |---|---:|
  | `Duplicates` | 90.5 GB |
  | `Superseded-Versions` | 7.2 GB |
  | `ROMs-Removed` | 1.3 GB |
  | `Empty-or-Junk` | 0.07 GB |

- **Exact duplicates outside `99-Review`: 4,098 extra copies (4.3 GB).** Of that, 3.8 GB is the second 12th Fleet tree, which was deliberately kept whole to protect its InDesign packages.

## Recommendations, highest value first

### 1. `03-Photos`: sort 2,654 loose photos into year folders (high value, low risk)
- **The problem:** 2,654 photos and videos sit loose at the top of `03-Photos`. They all carry the same 2023 file date, which is the bulk-upload date, not the date taken.
- **Plan:**
  - Read each one's **capture date from inside the file** (EXIF for photos, metadata for video), as with iCloud Photos.
  - Move each into `03-Photos/<year>`.
  - Anything with no date inside goes to `03-Photos/Undated`.
  - Name clashes get ` (2)`; nothing is overwritten.
- **Optional:** the busiest years (2016, and 2022–2026, each with 500 or more items) could get month subfolders, e.g. `2023/2023-05`. That's a tradeoff: easier browsing, but deeper paths. **Your call.**

### 2. `01-Documents`: sort the 407 loose files at the top (high value)
- **The problem:** 407 files sit at the top of `01-Documents`, mostly PDFs: statements, tax forms, leases, scans and receipts.
- **Plan:** sort them into the 9 existing categories, the way the iCloud files were filed:
  - Name rules first.
  - Then a quick text read of the first page for anything with a code-like name.
  - The 111 loose Google Docs in `08-Google-Docs/GDoc Files` get the same treatment by topic: wedding, travel, finances, Legion, and so on.
- **Left for you:** `Sensitive` and `Martone`, as before.
- **Facebook export (2.7 GB):** it lives inside `07-Personal`. I'd move it to `07-Personal/Exports/Facebook` and leave it otherwise untouched.

### 3. `10-Gaming`: one ROM library by system (medium value)
- **The problem:** ROMs live in 8 places, including `Roms.Nintendo.Gameboy.[SpaTorrent.com]`, `Nintendo`, `Sega Genesis & 32x`, `Emulation/{GB GBC, GBA, NES, SNES, Genesis, PS1}`, `Emulation/BIOS` and `Super Nintendo for PC`.
- **Plan:** consolidate to `10-Gaming/ROMs/<System>/`:
  - `Game Boy`, `Game Boy Color`, `Game Boy Advance`, `NES`, `SNES`, `Genesis-32X`, `PS1`, and `BIOS`.
  - This is the layout emulators, LaunchBox and FPGA cores (MiSTer, Analogue Pocket) expect.
- **Duplicates across sets:** where the same game exists in two sets, keep the `[!]` verified dump and stage the rest. That's checked by checksum, not by name.
- **The rest of `10-Gaming` stays as it is:** `Games` (PC installers), `DOS Games` (Boxer bundles), `Mods-Patches`, `Game Saves`, `Minecraft`.

### 4. `04-Creative/05-Fonts`: finish the family layout (medium value, needs the font registry)
- **The problem:** of 3,251 family folders, **1,043 don't use the `desktop`/`web` layout.**
  - **243 are named after one style instead of the family**, e.g. `PreciousSerif-MediumItalic` next to `PreciousSerif-Bold`.
  - **About 40 pairs differ only by spacing or punctuation**, e.g. `ShinnLight` and `Shinn Light`, `Mosh3` and `Mosh 3`, `BattenTY` and `BattenT-Y`.
- **Plan:**
  - Read each font's family name from its file.
  - Merge style-named and look-alike folders into one `<Family>/desktop|web`.
  - Put loose files into `desktop` or `web`.
- **Caveat:** the font session's license registry (`00-Licensing`, and `font-audit/license-by-file.csv`) records file paths. I'd update those paths in the same step, so licenses stay attached.

### 5. Structural cleanup (low risk)
- **1,182 empty folders:** stage them to `99-Review/Empty-or-Junk`. Most are in `03-Personal` (448), `05-Fonts` (309) and `09-To-Audit` (155).
- **63 wrapper folders,** where a folder holds only a same-named folder (e.g. `SNDS-grid/SNDS-grid`): flatten them.
  - Package bundles are excluded: 29 `.app`, `.key`, `.boxer` and `.bundle` folders, plus InDesign `Links`.
- **9 macOS `.app` bundles in `11-Tech/Apps`** are stored as plain folders, so they can't run from Drive. I'd zip each one, keeping the original until the zip is verified, or set them aside. **Your call.**

### 6. `04-Creative/09-To-Audit` (27.5 GB): needs your review, not automation
- **What it is:** the old LinkedIn-era backup (`WORK-LI/GDRIVE-Backup`, `Downloads Backup`, `!Work`). Its exact duplicates were already staged in round 1.
- **What's left is unique work:** campaigns, design systems and specs.
- **Proposal:** fold it into `04-Creative/02-Work/LinkedIn/Archive/` with its internal structure kept, then drop the `09-To-Audit` slot. **But you numbered this as your to-audit queue, so it's your call.**

### 7. Project-internal backup and `OLD` folders: leave them
- Examples: `Critical Mass/Backup` (4.2 GB), `Moen Redesign/Archive` (3.9 GB), and the `12th Mag/OLD` and `From Dropbox` folders.
- These are versions inside client projects. Their byte-identical copies were already staged.
- I'd leave them unless you want version series reviewed, project by project.

### 8. Smaller tidy-ups
- **`08-Videos`:** gather the four RiffTrax folders into `08-Videos/RiffTrax/`.
- **`12-Adult`:** gather the six *Secret Plot* folders into one series folder.
- **`06-Homelab`:** rename `hello@snds.design` (a mail export, 607 files) and `For gmail` to say what they are.
- **`07-Images/Wallpapers`:** 335 loose wallpapers plus folders. Optionally sort by resolution (4K / ultrawide / mobile).
- **`05-Projects/old-legion`:** `node_modules` can be regenerated, so stage it to save clutter (0.07 GB of duplicates).
- **`02-Security`:** 30 loose files. Optional subfolders: `Recovery-Codes`, `Keys`, `Password-Exports`.

### 9. `99-Review`: decide and empty (largest space win, 99 GB)
Everything in it is a verified duplicate, a superseded version, junk, or ROMs you chose to remove. A suggested review order:
1. **`Empty-or-Junk`:** safe to empty.
2. **`ROMs-Removed`:** your choice, already made.
3. **`Duplicates`:** each one has a checksum-identical keeper.
4. **`Superseded-Versions`:** Type 1 fonts and fully-extracted zips. Spot-check them first.

Emptying `99-Review` is a delete, so you do it yourself.

## Open sharing items from round 1 (still pending)
- **Public "anyone with link" shares:** the PAH referral, your resume, the family-finance sheets, and the editable sheets.
- **Rotate the API key** in `02-Security/claude-haiku-api-key.txt`.

## Questions for you
1. **Photos:** year folders only, or month subfolders for the busy years?
2. **ROMs:** use the `10-Gaming/ROMs/<System>` layout? And keep only the `[!]` dump when the same game appears twice?
3. **`09-To-Audit`:** fold it into `02-Work/LinkedIn/Archive`, or keep it as your audit queue?
4. **`.app` bundles:** zip them, or set them aside?
5. **Which items to run.** My suggested order is 1 → 2 → 5 → 3 → 4 → 8, with 6 and 9 left to you.
