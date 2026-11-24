# Google Drive reorganization plan

_hello@snds.design · My Drive · inventory taken 2026-10-12 10:09 PDT · Phase 3 proposal. Nothing has moved yet._

## Decisions I need from you

1. **Top-level order (§3).** Confirm or reorder the 12 numbered folders.
2. **Your domain (§7.1).** Is `snds.design` only you? Nearly every folder is shared as "anyone at snds.design can view." If it's only you, that sharing doesn't matter.
3. **Numbering style (§4).** I recommend sequential numbers (`01, 02, 03`).
4. **Pacing (§8).** There are 25,619 moves. That's 512 batches of 50. I suggest checking in after the first 3 batches, then running straight through with a short report every 20 batches.
5. **Held items (§7).** `lattice` and `old-legion` changed today. The `UI Consistency Audit Pitch` decks may be employer work. 47 duplicates have extra sharing. Tell me move, hold, or skip for each.
6. **Not staged, your call (§5).** 231 zip files sit beside their extracted folders (69 GB). There are 879 version series and 101 same-name format pairs.

You can edit this file directly. I'll regenerate the move list from your edits.

---

## 1. Summary

| | |
|---|---|
| Files | **203,727** (157 are Google Docs/Sheets/Slides) |
| Folders | **23,062**, deepest path 19 levels |
| Total size | **574.7 GB** (535 GiB) |
| Not owned by you | 5 files: wedding sheets owned by lah23art@gmail.com. Skipped. |
| Shortcuts | 1 ("LANFest Event Budget Template"). Reported, not followed. |
| **Exact duplicates staged** | **94.7 GB**: 971 duplicate folder trees (37.4 GB) + 18,053 files (57.3 GB) |
| Junk + empty folders staged | 2,838 files + 1,018 folders (~70 MB) |
| **Reclaimable if you later empty `99-Review`** | **≈ 94.8 GB (16.5 % of the Drive)** |
| Further possible savings (not staged) | zips beside their extracted folders: 69 GB · older versions: up to 11.6 GB |

"Exact duplicate" means the same MD5 checksum and the same size, reported by Google. Nothing was downloaded. Where a whole folder tree is identical, the **folder** is staged as one move instead of thousands of file moves.

**Where the duplicates are:**
- About half are YWFT stock-art packs (`Creative/Resources`, plus copies in `From iCloud Drive`).
- LinkedIn-era work backups (`Creative/00 - To Audit/WORK-LI`) duplicate themselves and `Creative/Work`.
- `Audio/Music/Import` duplicates the album folders at the top of `Audio`.
- About 49 % of `From iCloud Drive` (by bytes) is already stored elsewhere.

## 2. Proposed top-level tree (before → after)

| After | Before | Why |
|---|---|---|
| `01-Documents` | `Documents` + `ScannerPro` + `Outlook` file | Legal, financial, medical and family records. Hardest to replace. Regrouped into 9 categories (§6). |
| `02-Security` | `Security` + `claude-haiku-api-key.txt` | Recovery codes and keys. Small but critical. Unlike most folders, not shared with the domain. |
| `03-Photos` | `Photos` | Personal photos by year. Can't be replaced. |
| `04-Creative` | `Creative` + `Typeface` + most of `From iCloud Drive` | Your design work, assets and fonts. 271 GB, the biggest folder. |
| `05-Projects` | `lattice`, `old-legion` | Code and game projects. **On hold:** both changed at 09:05 today (§7.4). |
| `06-Homelab` | `Server-Homelab` | Unraid, Plex and mail-export tools. |
| `07-Images` | `Images` | Wallpapers, memes, profile photos, inspiration. |
| `08-Videos` | `Videos` + `Torrents` | Personal clips, RiffTrax, and 4 `.torrent` files for shows. |
| `09-Audio` | `Audio` | Loose album folders move under `Music/` (24 moves). |
| `10-Gaming` | `Gaming` | ROMs, saves, mods. Contents unchanged. |
| `11-Tech` | `Apps` + `PC-Utilities` + `Hardware-Drivers` + `parts` | Installers, drivers, and hardware specs. Three of these hold under 20 files each. |
| `12-Adult` | `Adult` | Sorts last, out of the way. |
| `99-Review` | _new_ | `Duplicates/`, `Superseded-Versions/`, `Empty-or-Junk/`. Each mirrors the original path. |
| `From iCloud Drive` (unnumbered) | `From iCloud Drive` | Emptied except **26 items with no clear home** (Appendix A7). You decide those. |

**Loose root files:**
- `LinkedIn-Glyphs*.glyphs` → `04-Creative/02-Work/LinkedIn`
- `typeface-*.typeface-backup` → `04-Creative/05-Fonts/Typeface-App`
- `Illium - Eternity.ogg` → `09-Audio/Other`
- `rippling-saha-prep…pdf` → `01-Documents/04-Career`
- `fonts.dir`, `fonts.scale`, `fonts.list`, `encodings.dir` → `99-Review/Empty-or-Junk`. These are X11 font index files, and they can be regenerated.
- The two `UI Consistency Audit Pitch` decks and `rippling-case-study_centric-tables…pptx` are **held** (§7.3).

## 3. Importance order — please confirm

My draft order ranks folders by how hard each would be to replace:

1. Personal records and secrets. They can't be recreated.
2. Your photos.
3. Your own creative work.
4. Your own code.
5. Infrastructure notes.
6. Collected media, which mostly can be found again.
7. Installers, which can always be downloaded again.

`Adult` comes last so it sorts out of the way.

Two calls you might reverse:
- **Security before Documents?** Security is the more critical folder, but it's tiny and you rarely browse it.
- **Images next to Photos?** You might like them side by side.

## 4. Numbering

**I recommend sequential numbers (01, 02, 03).**
- With 12 folders, a gapped scheme like 10, 20, 30 just looks odd.
- Inserting a folder later costs a few folder renames.
- Renames keep IDs, share links and history, so they're cheap and safe on Drive.

Use gapped numbers only if you expect to keep adding top-level folders.

**Subfolder numbering:**
- I numbered only *category* folders with 5+ siblings: `04-Creative` (9) and `01-Documents` (9).
- **Tradeoff:** a flat "5+ siblings" rule would also number album folders in Audio, games in Gaming, and years in Photos. There, alphabetical or chronological order already works, and numbers would add noise. My rule is "5+ siblings **and** order carries meaning."

**`00-` folders.** All get new numbers, and none are created. They're listed here so you can keep any that are intentional marks:

| Existing | Proposed | Note |
|---|---|---|
| `Creative/00 - SNDS Design` | `04-Creative/01-SNDS-Design` | Your own brand. Looks intentional. |
| `Creative/00 - To Audit` | `04-Creative/09-To-Audit` | A to-do queue. The `00` may be deliberate. |
| `Documents/00-Resumes` | `01-Documents/04-Career/00-Resumes` | Moved, **name kept** for now. Rename to `Resumes`? |
| `Documents/00-Scanner Pro Upload` | `01-Documents/09-Scans/00-Scanner Pro Upload` | Moved, **name kept**. Scanner Pro may expect it. |
| `00-Misc` (from March) | — | No longer exists. |

## 5. Duplicates and near-duplicates

**Keeper rule (as you specified):**
- Keep the copy with the most canonical, best-structured path.
- Penalize import dumps, `00-`/`99-` folders, loose root files, and path segments like `copy`, `backup`, `old` or `(1)`.
- Break ties by newest modified date.
- 81 groups had every copy inside an import dump. Rather than pick a keeper inside the dump, the surviving copy moves into the canonical tree. YWFT and Fonts merge into `04-Creative`.

| Type | Groups | Staged | Notes |
|---|---:|---:|---|
| Identical folder trees | 624 | 971 folders, 37.4 GB | Only top-most groups. Matching subfolders aren't counted twice. Folders holding Google Docs are skipped, because Google gives them no checksum. |
| Identical files | 13,366 | 18,053 files, 57.3 GB | Copies inside an already-staged folder travel with it. |
| Same name, different format | 101 | 0 | 90 PNG+JPG pairs (name match only). No perceptual hash, because that needs downloads. 9 PDF exports. 2 Google-native + Office pairs. |
| `.zip` + extracted folder | 231 | 0 | **69 GB.** Mostly Bandcamp albums kept both zipped and unzipped. I can't prove a zip matches its folder without downloading it. Pick: keep zips, keep folders, or leave both. |
| Version series | 879 | 0 | **Dates can't be trusted here.** Bulk uploads reset modified dates, so `v1` often looks "newer" than `v6`. 324 also differ a lot in size. About 90 are false positives like `WALLPAPER (593).png`. I'd rather give you a review list than guess. |

The top groups are in **Appendix A1–A6**. The full lists are in `phase2/*.json` and `phase3/proposed-moves.csv`.

## 6. Structural changes

- **Top-level:** 17 renames or moves, plus 3 new folders (`05-Projects`, `11-Tech`, `99-Review`). A rename keeps the folder ID, its share links, and every file inside.
- **`04-Creative` subfolders:**
  - `01-SNDS-Design`, `02-Work`, `03-Personal`, `04-Resources`, `05-Fonts`, `06-Reference`, `07-Tutorials`, `08-Enterprise-Build`, `09-To-Audit`
  - `Zoom Backgrounds` → `04-Resources`
  - `Typeface` → `05-Fonts/Typeface-App`
- **`01-Documents` regrouped into 9 categories (45 folder moves):**
  - `01-Medical`
  - `02-Financial` (Financial, Taxes, Intuit, statements, insurance)
  - `03-Housing` (Bolero, Roscoe, Chicago Condo, mortgage, refis, rentals, Sword Dancer)
  - `04-Career` (resumes, Employment, LinkedIn, Proofpoint, Critical Mass, Zuora)
  - `05-Family`
  - `06-Vehicles-Legal` (Ford Focus, lemon law)
  - `07-Personal` (recipes, workouts, travel, licenses, Facebook export)
  - `08-Google-Docs` (`GDoc Files`)
  - `09-Scans`
  - `Learn C4D in a Day` → `04-Creative/07-Tutorials`
  - **Stay where they are:** `Sensitive` and `Martone`, which I can't classify without opening them, and **≈450 loose files** at the top of `Documents`. I'd sort the loose files in a separate pass using rules like the iCloud ones.
- **`09-Audio`:** 24 loose album folders → `Music/`. `Bandcamp`, `Other` and `Alien Voices` stay.
- **`From iCloud Drive` (2,626 moves):**
  - YWFT and Fonts merge file by file into the existing `04-Resources/YWFT` and `05-Fonts/From-iCloud`.
  - Cursors → `04-Resources/Cursors`.
  - Zoom → `04-Resources/Zoom Backgrounds/From-iCloud`.
  - Cina Associates → `02-Work`.
  - `forsale` → `03-Photos/Sales`.
  - About 200 loose files go by name rules: medical, housing, financial, vehicle, family, career and scans into `01-Documents`; images into `07-Images/From-iCloud`; design assets into `04-Resources/From-iCloud`.
- **Junk to `99-Review/Empty-or-Junk`:**
  - 1,018 top-most empty folders. "Empty" includes folders holding only junk, which travels with them.
  - 2,838 loose junk files: `desktop.ini`, `.DS_Store`, `._*` and zero-byte files.
  - Most of the 26,205 junk files sit inside staged folders, so they need no separate moves.
- **Not changed, on purpose:**
  - **Deep nesting.** 15,648 folders sit deeper than 4 levels. Almost all are *inside* asset packs, work archives (Proofpoint, LinkedIn, Booth) or software trees. Flattening those would break their internal structure. The taxonomy itself stays within 3 levels.
  - **7,144 single-child folders** and 7 `X/X` wrapper folders. Same reason.
  - **`Images` vs `Creative/Reference`.** They overlap: Images/Inspiration and Creative/Reference both hold LCARS wallpapers. I've flagged it rather than merged it.
  - **Naming inside collections.** Album and game names like `Sonic Mayhem - …` and `RiffTrax - …` keep their original names.

## 7. Risk list

### 7.1 Sharing

- **Domain sharing.** 13 of the original top-level folders are shared as `anyone at snds.design: reader`, and everything inside inherits it. `Security`, `Server-Homelab`, `PC-Utilities` and `Hardware-Drivers` are not.
- **Effect of the plan.** Renames and top-level moves don't change who can see anything. Items staged into the new `99-Review` *lose* the inherited domain-read access. That narrows access; it never widens it.
- **Direct shares stay put.** A share set on a file or folder stays with it wherever it moves. **I won't change any sharing.**

**Exposure worth fixing yourself.** None of this is caused by the move.

| Item | Who can see it |
|---|---|
| `Documents/Sensitive/ssands-PAH-referral-2025.pdf` | **anyone with the link** |
| `Documents/00-Resumes/2023/Sean Sands - Resume - 2023.pdf/.docx` | anyone with the link |
| `GDoc Files`: `Estate Financial Document`, `Owed to Family for IVF`, `To-do's for Mom's Condo & Cabin`, `Game List`, Christmas lists, wedding guest lists | anyone with the link. A few can **edit**: `Chris Furniture List`, `Sands' Christmas Party Invite List`, `LEGION Game Design Doc`, `LEGION Units & Buildings`, `Wedding Priority Sheet` |
| `Creative/Work/Figma Library Slots Audit Template (with Examples).xlsx` | anyone with the link **can edit** |
| `Photos/Battlestation`, `Photos/Sales/*`, `Videos/IMG_0399.MOV`, `Adult/Yamatogawa…pdf`, `Documents/Klingon-Raktajino.pdf` | anyone with the link |
| `claude-haiku-api-key.txt`, `Security/1Password Emergency Kit…-my-documents.pdf`, `Security/proton_recovery_phrase-documents.txt` | domain (shared directly). Still visible to the domain after moving into `02-Security`. **Consider rotating the API key.** |
| `Creative/Reference/Star Trek/LCARS` | littlepuckpls@gmail.com. **44 duplicates inside it are held**: staging them would remove that person's access. Move, or leave? |
| `Documents/GDoc Files/Care Guide for Amelia's Remodulin Pump`, `House Ideas`, `UK To-Do list`, and others | Lah23art@gmail.com / Chris.K.Sands@gmail.com can edit. Their folder moves as a whole, so they keep access. |

### 7.2 Not owned by you
- 5 wedding sheets in `Documents/GDoc Files/Wedding` (owner lah23art@gmail.com). I won't move them individually. They ride along when `GDoc Files` moves, and the owner keeps ownership.

### 7.3 Employer-looking names — listed by name only, nothing opened
- **Possible Centric work material (held):**
  - `rippling-case-study_centric-tables_v2.1_2026-06-10.pptx` (root)
  - `UI Consistency Audit Pitch.pptx` and `ui-consistency-audit-pitch.pptx` (root, Google Slides). No employer name, but the subject fits.
- **Personal HR records that mention Centric** (paystubs, W-2s, `Centric Employment Application-Sean Sands.pdf`, `Centric Compass LT STOCK.pdf`, `pay_statements-centric-2024`, Lisa's W-2s and paystubs). There are 25 of them across:
  - `Documents/Employment`
  - `Documents/4608 Bolero/ForBelinda-0831`
  - `Documents/For Belinda - refinance`
  - `Documents/Financial/…Refinance…`

  They aren't moved on their own. They travel with their parent folder into `01-Documents/…`. Say if you want them handled differently.
- **False positives I excluded:** "Eccentric" font folders, and Proofpoint's 2018 "User-Centric / People-Centric" design files.

### 7.4 On hold — modified today at 09:05
- `lattice` (git repo + `node_modules`) and `old-legion` (`LegionGame` repo copy + `node_modules`, plus `pss-site-download`).
- Something wrote to both 25 minutes before this session started. It might be a sync tool or a running agent, and a move could break it.
- Nothing inside them is staged. Tell me when it's safe to move them into `05-Projects`.
- Separately: should code repos live in Drive at all? Their `node_modules` is 431+ folders of regenerable files.

### 7.5 Apps that write into Drive folders
- `ScannerPro`, `Documents/00-Scanner Pro Upload`, `Typeface`, `Apps/Equalizer APO Backup`.
- Drive tracks folders by ID, so apps that upload by ID keep working after a move. Apps that use a *path* don't.
- Moving them is low risk, but test a scan or a Typeface sync afterward.

### 7.6 Ambiguous or unclassified
- 324 ambiguous version series.
- 26 iCloud leftovers (A7).
- `Documents/Sensitive`, `Documents/Martone`.
- ≈450 loose `Documents` files.
- 90 PNG/JPG name pairs, unverified.

## 8. How execution would work (Phase 4, after your OK)

- **Order:**
  1. Create folders.
  2. Rename and move the top-level and category folders.
  3. Stage duplicates.
  4. Stage empty folders and junk.
  5. Place loose and iCloud files.
- **Destination paths:** each one in the CSV is computed *after* the earlier steps. Provenance stays obvious: `99-Review` mirrors the **original** path, e.g. `99-Review/Duplicates/Creative/Resources/Textures/Eclipse - 01/E6782_01`.
- **Moves:**
  - True server-side moves through rclone (`operations/movefile` and directory moves via `rclone rcd`), so IDs, links and version history survive.
  - Before batch 1, I'll prove on a single test file that its ID is unchanged after a move.
- **Never overwrite:**
  - Each move checks live that the destination doesn't exist, and skips it if it does.
  - I also checked all 25,619 destinations against the current tree after renames: there are no clashes.
- **Undo:**
  - Each batch is written to `drive-moves.csv` (file ID, old path, new path, timestamp, batch #) **before** it runs.
  - `rollback.py` replays the manifest in reverse, using the same never-overwrite check.
- **Batches:**
  - Batches of 50, with a short report after each.
  - Unless you'd rather check every batch, I'll stop after batches 1–3 (the structure moves and the first duplicates), then run straight through and report every 20 batches. Any error stops the run.
- **Speed:** roughly 1–3 hours in total.

| Step | Moves |
|---|---:|
| Create folders | 16 |
| Top-level renames/moves | 17 |
| Category moves | 74 |
| Duplicate folders | 971 |
| Duplicate files | 18,053 |
| Empty folders | 1,018 |
| Junk files | 2,838 |
| Loose root files | 6 |
| iCloud placement | 2,626 |
| **Total** | **25,619** |

**Phase 5:**
- Re-run the inventory.
- File count (203,727) and total bytes (574,706,883,612) must match exactly.
- Every manifest row must be at its new path, with the same ID.
- Then write the decision record to the workspace.

## 9. Files

- `phase1/drive-inventory.csv` — every item: ID, path, name, extension, MIME type, size, MD5, created, modified, owner, shared, who it's shared with, parent ID, depth
- `phase1/drive-folders.csv` — folder stats: child count, files and bytes below it, depth, sharing
- `phase1/drive-raw.json`, `phase1/shortcuts.json` — raw rclone output
- `phase2/*.json` — every finding group
- `phase3/proposed-moves.csv` — the full ordered move list. **This is what Phase 4 will run.**
- `tools/` — `build_inventory.py`, `analyze.py`, `generate_plan.py`. All read-only, and they rebuild everything above.

---

## Appendix
### A1. Top 30 duplicate folder trees (by reclaimable size)

| Reclaim | Files | Keeper | Staged copy (→ 99-Review/Duplicates/…) |
|---:|---:|---|---|
| 1.90 GB | 1 | `Creative/Resources/E6782_01` | `Creative/Resources/Textures/Eclipse - 01/E6782_01` |
| 1.88 GB | 4 | `Audio/hybridscores_hybrid-heart-shaped-box-patreon-pack_2022-02-15_1352/Hybrid - Heart Shaped Box (Patreon Pack)` | `Audio/Music/Import/Hybrid - Heart Shaped Box (Patreon Pack)` |
| 1.74 GB | 30 | `Creative/Resources/Illustrations/Digital Vision/DV355 Infinity. Supermodel` | `Creative/Resources/Illustrations/Digital Vision #3/DV355 Infinity. Supermodel` |
| 1.66 GB | 1 | `Creative/Resources/E6747_02` | `Creative/Resources/Renders/3D/Database - 02/E6747_02` |
| 1.36 GB | 47 | `Creative/Work/LinkedIn/Newsdesk (Pulitzer)` | `Creative/00 - To Audit/WORK-LI/Invision Backup/Newsdesk (Pulitzer)` |
| 0.98 GB | 111 | `Audio/MechWarrior 2 Definitive Soundtrack` | `Audio/Music/Import/MechWarrior 2 Definitive Soundtrack` |
| 0.98 GB | 20 | `Audio/Timothy Seals - A New Dawn (Bred for War Edition) - MW2 Soundtrack Remaster` | `Audio/Music/Import/Timothy Seals - A New Dawn (Bred for War Edition) - MW2 Soundtrack Remaster` |
| 0.93 GB | 60 | `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/LinkedIn Company Page Rotators Icons - Sparkle` | `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/00-Desktop Backup/LinkedIn Company Page Rotators Icons - Sparkle` |
| 0.91 GB | 6 | `Creative/Work/LANFest/LFG Event/forStage-Animation` | `Creative/Work/LANFest/forStage-Animation` |
| 0.76 GB | 50 | `Creative/Resources/E7687/Nebula` | `Creative/Resources/E7687/E7687/Nebula` |
| 0.74 GB | 7 | `Creative/Resources/E7642_03` | `Creative/Resources/Misc/PS Effect Collection 01 - Solar Storm - 03/E7642_03` |
| 0.72 GB | 28 | `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/Inversion 2.0` | `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/00-Desktop Backup/Inversion 2.0` |
| 0.67 GB | 182 | `Creative/Work/Chicago Booth School of Business/VOH/_assets/3D Chart/StillCamera` | `Creative/Work/Chicago Booth School of Business/EW Virtual Open House/VOH-filesfromdylan/_assets/3D Chart/StillCamera` |
| 0.65 GB | 14 | `Creative/Work/LinkedIn/LI-DaVinci-Reference - Pre-refresh/PSD` | `Creative/00 - SNDS Design/Interviews/Case-Study-Presentation/LI-DaVinci-Reference-v2/PSD`<br>`Creative/00 - SNDS Design/Interviews/Case-Study-Presentation/LI-DaVinci-Reference/PSD`<br>`Creative/00 - To Audit/WORK-LI/!Work/Resources/LI-DaVinci-Reference/PSD`<br>…+1 |
| 0.64 GB | 7 | `Creative/Resources/E7642_01` | `Creative/Resources/Misc/PS Effect Collection 01 - Solar Storm - 01/E7642_01` |
| 0.62 GB | 7 | `Creative/Resources/E7642_02` | `Creative/Resources/Misc/PS Effect Collection 01 - Solar Storm - 02/E7642_02` |
| 0.60 GB | 20 | `Creative/Resources/Abstract Polygons 3` | `Creative/Resources/E5404 - Abstract Polygons 3` |
| 0.59 GB | 12 | `Creative/Resources/E6747_01` | `Creative/Resources/Renders/3D/Database - 01/E6747_01` |
| 0.59 GB | 200 | `Creative/Resources/E6223` | `Creative/Resources/E6223 - GEO_100VECTORS` |
| 0.57 GB | 21 | `Audio/Sonic Mayhem - Fragments of the Machine -Data Archive Vol.2` | `Audio/Music/Import/Sonic Mayhem - Fragments of the Machine -Data Archive Vol.2` |
| 0.53 GB | 9 | `Audio/Timothy Seals - A New Dawn (Cover Edition) - MW2 Soundtrack Remaster` | `Audio/Music/Import/Timothy Seals - A New Dawn (Cover Edition) - MW2 Soundtrack Remaster` |
| 0.48 GB | 41 | `Creative/Resources/GEO_DATA4` | `Creative/Resources/E4819 - GEO_DATA4 Vector Pack` |
| 0.48 GB | 8 | `Creative/00 - To Audit/WORK-LI/!Work/Resources/Shift Art Deco 1.5/Mood Boards` | `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/05_DaVinci/Archive/Art Deco 1.5.1/Mood Boards`<br>`Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/05_DaVinci/Archive/Art Deco 1.6/Mood Boards`<br>`Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/05_DaVinci/Archive/Art Deco 1.7/Mood Boards`<br>…+2 |
| 0.47 GB | 15 | `Creative/Resources/Renders/3D/Catalyst 3` | `Creative/Resources/E5951 - Catalyst 3` |
| 0.45 GB | 12 | `Creative/Resources/E7939_01/ai` | `Creative/Resources/WIRES Vol-4-1/E7939_01/ai` |
| 0.45 GB | 12 | `Creative/Resources/E7939_01/pdf` | `Creative/Resources/WIRES Vol-4-1/E7939_01/pdf` |
| 0.43 GB | 7 | `Creative/Resources/E7642_04` | `Creative/Resources/Misc/PS Effect Collection 01 - Solar Storm - 04/E7642_04` |
| 0.41 GB | 7 | `Creative/Personal/12th Fleet/Working Assets/April/Cover Render 2013 Folder/TIffs` | `Creative/Personal/12th Fleet/12th Mag/From Dropbox/Working Assets/April/Cover Render 2013 Folder/Links`<br>`Creative/Personal/12th Fleet/12th Mag/From Dropbox/Working Assets/April/Cover Render 2013 Folder/TIffs`<br>`Creative/Personal/12th Fleet/Working Assets/April/Cover Render 2013 Folder/Links` |
| 0.40 GB | 4 | `Audio/hybridscores_hybrid-patreon-welcome-pack_2021-08-04_1852/Hybrid Patreon Welcome Pack` | `Audio/Music/Import/Hybrid Patreon Welcome Pack` |
| 0.38 GB | 86 | `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/Marketing PPTs` | `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/00-Desktop Backup/Marketing PPTs` |

### A2. Top 30 duplicate files (by reclaimable size)

| Reclaim | Keeper | Staged copies |
|---:|---|---|
| 2.96 GB | `Creative/Resources/Assets/YWFT/Stock Art/E6747_02 - Database.zip` | `From iCloud Drive/E6747_02.zip`<br>`From iCloud Drive/YWFT/3D/Database - 02.zip` |
| 1.49 GB | `Creative/Resources/YWFT/Textures/Deep Layers 1.zip` | `Creative/Resources/Assets/YWFT/Stock Art/E6981 - Vol.1 Deep Layers.zip`<br>`From iCloud Drive/YWFT/Textures/Deep Layers 1.zip` |
| 1.48 GB | `Creative/Resources/YWFT/Vector/Nebula.zip` | `From iCloud Drive/YWFT/Vector/Nebula.zip`<br>`Creative/Resources/Assets/YWFT/Stock Art/E7687 - Nebula.zip` |
| 1.19 GB | `Creative/Resources/Assets/YWFT/Stock Art/E6747_01 - Database.zip` | `From iCloud Drive/E6747_01.zip`<br>`From iCloud Drive/YWFT/3D/Database - 01.zip` |
| 1.05 GB | `Creative/Resources/Assets/YWFT/Stock Art/E6782_01 - Eclipse.zip` | `From iCloud Drive/YWFT/Textures/Eclipse - 01.zip` |
| 0.92 GB | `Creative/Resources/YWFT/Vector/Futuristic UI Kit.zip` | `From iCloud Drive/YWFT/Vector/Futuristic UI Kit.zip`<br>`Creative/Resources/Assets/YWFT/Stock Art/E5161 - Futuristic UI Kit.zip` |
| 0.89 GB | `Creative/Resources/Assets/YWFT/Stock Art/E7923 - Vol.3 Wires.zip` | `From iCloud Drive/YWFT/Vector/WIRES Vol-3.zip` |
| 0.72 GB | `Creative/Work/Chicago Booth School of Business/1626562_Alumni Celebration_2010/00_assets_reference/alum-celeb-opt3-invite.psd` | `Creative/Work/Chicago Booth School of Business/1626562_Alumni Celebration_2010/03_Layouts_Galleys/00_Concepts/alum-celeb-opt3-invite.psd`<br>`Creative/Work/Chicago Booth School of Business/1626562_Alumni Celebration_2010/04_Images/Backgrounds/alum-celeb-opt3-invite.psd` |
| 0.70 GB | `Creative/Resources/Assets/YWFT/Stock Art/E7939_02 - Vol.4 Wires.zip` | `From iCloud Drive/YWFT/Vector/WIRES Vol-4-2.zip` |
| 0.69 GB | `Creative/Resources/Assets/YWFT/Stock Art/E7414 - Datagrid.zip` | `From iCloud Drive/E7414.zip`<br>`From iCloud Drive/YWFT/3D/Datagrid.zip` |
| 0.63 GB | `Creative/Resources/Assets/YWFT/Stock Art/E7275_03 - Sentinel.zip` | `From iCloud Drive/E7275_03.zip`<br>`From iCloud Drive/YWFT/Textures/Sentinel - 03.zip` |
| 0.61 GB | `Creative/Resources/Assets/YWFT/Stock Art/E7275_01 - Sentinel.zip` | `From iCloud Drive/E7275_01.zip`<br>`From iCloud Drive/YWFT/Textures/Sentinel - 01.zip` |
| 0.60 GB | `Creative/Resources/Assets/YWFT/Stock Art/E5404 - Abstract Polygons 3.zip` | `From iCloud Drive/YWFT/Vector/Abstract Polygons 3.zip` |
| 0.60 GB | `From iCloud Drive/YWFT/3D/Paradigm Abstract Shapes - 01.zip` | `From iCloud Drive/E4639_01.zip` |
| 0.59 GB | `From iCloud Drive/YWFT/3D/Quantum - 02.zip` | `From iCloud Drive/E3892_02.zip` |
| 0.59 GB | `From iCloud Drive/YWFT/3D/Quantum - 01.zip` | `From iCloud Drive/E3892_01.zip` |
| 0.58 GB | `Creative/Resources/Assets/YWFT/Stock Art/E6782_02 - Eclipse.zip` | `From iCloud Drive/YWFT/Textures/Eclipse - 02.zip` |
| 0.57 GB | `Creative/Resources/Assets/YWFT/Stock Art/E7642_03 - PS Effect Collection 01 - Solar Storm.zip` | `From iCloud Drive/YWFT/PS Effects/PS Effect Collection 01 - Solar Storm - 03.zip` |
| 0.57 GB | `Creative/Resources/Assets/YWFT/Stock Art/E7939_01 - Vol.4 Wires.zip` | `From iCloud Drive/YWFT/Vector/WIRES Vol-4-1.zip` |
| 0.54 GB | `Creative/Resources/Assets/YWFT/Stock Art/E6788 - Procedural.zip` | `From iCloud Drive/E6788.zip`<br>`From iCloud Drive/YWFT/3D/Procedural.zip` |
| 0.54 GB | `Creative/Resources/Assets/YWFT/Stock Art/E7275_02 - Sentinel.zip` | `From iCloud Drive/E7275_02.zip`<br>`From iCloud Drive/YWFT/Textures/Sentinel - 02.zip` |
| 0.53 GB | `From iCloud Drive/YWFT/Textures/Flow Systems - 01.zip` | `From iCloud Drive/E4360_01.zip` |
| 0.52 GB | `From iCloud Drive/YWFT/Textures/Flow Systems - 02.zip` | `From iCloud Drive/E4360_02.zip` |
| 0.52 GB | `From iCloud Drive/YWFT/Textures/Flow Systems - 03.zip` | `From iCloud Drive/E4360_03.zip` |
| 0.52 GB | `From iCloud Drive/YWFT/3D/Quantum - 03.zip` | `From iCloud Drive/E3892_03.zip` |
| 0.51 GB | `From iCloud Drive/YWFT/3D/Quantum - 04.zip` | `From iCloud Drive/E3892_04.zip` |
| 0.49 GB | `Creative/Resources/Assets/YWFT/Stock Art/E6983 - Vol.2 Deep Layers.zip` | `From iCloud Drive/YWFT/Textures/Deep Layers 2.zip` |
| 0.49 GB | `Creative/Resources/Assets/YWFT/Stock Art/E7642_02 - PS Effect Collection 01 - Solar Storm.zip` | `From iCloud Drive/YWFT/PS Effects/PS Effect Collection 01 - Solar Storm - 02.zip` |
| 0.47 GB | `From iCloud Drive/YWFT/3D/Paradigm Abstract Shapes - 02.zip` | `From iCloud Drive/E4639_02.zip` |
| 0.47 GB | `Creative/Resources/Assets/YWFT/Stock Art/E5951 - Catalyst 3.zip` | `From iCloud Drive/YWFT/3D/Catalyst 3.zip` |

### A3. Where staged duplicates come from (top 15 second-level folders)

| Source folder | Items staged |
|---|---:|
| `From iCloud Drive/Fonts` | 5,957 |
| `Creative/Work` | 3,067 |
| `Creative/Resources` | 2,199 |
| `Creative/Fonts` | 1,788 |
| `Creative/Personal` | 1,675 |
| `Creative/00 - To Audit` | 1,646 |
| `Creative/Reference` | 1,078 |
| `Creative/00 - SNDS Design` | 563 |
| `Gaming/STTNG - Stage 9` | 298 |
| `Documents/facebook-SNDS117-002` | 174 |
| `Gaming/Mods-Patches` | 93 |
| `Audio/Threshold` | 72 |
| `From iCloud Drive/YWFT` | 58 |
| `Gaming/DOS Games` | 55 |
| `Images/Wallpapers` | 36 |

### A4. Version series — largest 15 (NOT staged; dates are unreliable, see §5)

| Folder | Files (name · size · modified) | Ambiguous |
|---|---|:-:|
| `Images/Wallpapers` | WALLPAPER (593).png · 7 MB · 2023-02-16<br>WALLPAPER (581).png · 8 MB · 2023-02-16<br>WALLPAPER (577).png · 3 MB · 2023-02-16<br>WALLPAPER (576).png · 7 MB · 2023-02-16 … | ⚠ |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/TalentFinder-Jobs/Assets/Landing` | LI-talentjobs-landing-v1.psd · 92 MB · 2023-07-05<br>LI-talentjobs-landing-v6.psd · 69 MB · 2023-07-05<br>LI-talentjobs-landing-v2.psd · 0.13 GB · 2023-07-05<br>LI-talentjobs-landing-v5.psd · 0.18 GB · 2023-07-05 … | ⚠ |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/00-Desktop Backup/TalentFinder-Jobs` | LI-talentjobs-landing-v2.psd · 0.13 GB · 2023-07-05<br>LI-talentjobs-landing-v6.psd · 69 MB · 2023-07-05<br>LI-talentjobs-landing-v5.psd · 0.18 GB · 2023-07-05<br>LI-talentjobs-landing-v4.psd · 0.16 GB · 2023-07-05 … | ⚠ |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/Inversion 2.0/iPad Smart Covers` | InAFlashLaser-Smartcover-v3-final.psd · 10 MB · 2023-07-05<br>InAFlashLaser-Smartcover.psd · 0.24 GB · 2023-07-05<br>InAFlashLaser-Smartcover-v2.psd · 0.34 GB · 2023-07-05 | ⚠ |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/03 - Company Pages/Career Page` | katy-layout-company-careers-v2.psd · 0.16 GB · 2023-07-04<br>katy-layout-company-careers-v3.psd · 84 MB · 2023-07-04<br>katy-layout-company-careers-v5.psd · 90 MB · 2023-07-04<br>katy-layout-company-careers.psd · 0.15 GB · 2023-07-04 … |  |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/03 - Company Pages/Career Page/OLD` | katy-layout-company-careers-v2.psd · 0.16 GB · 2023-07-04<br>katy-layout-company-careers-v5.psd · 90 MB · 2023-07-04<br>katy-layout-company-careers.psd · 0.15 GB · 2023-07-04<br>katy-layout-company-careers-v4.psd · 86 MB · 2023-07-04 … |  |
| `Creative/Work/Chicago Booth School of Business/EW Virtual Open House` | Main_Full-hd-v3.m4v · 0.19 GB · 2023-07-08<br>Main_Full-hd-v2.m4v · 0.19 GB · 2023-07-08<br>Main_Full-hd.m4v · 0.18 GB · 2023-07-08 |  |
| `Creative/00 - SNDS Design` | snds-wordpress.psd · 0.29 GB · 2023-05-24<br>snds-wordpress-v2.psd · 0.28 GB · 2023-05-24 |  |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/UED Internal Apps/_Office Hours/Glass - Internal Apps/Layered` | XKNT.glass.v4.2.follow.psd · 66 MB · 2023-07-03<br>XKNT.glass.v4.follow.psd · 66 MB · 2023-07-03<br>XKNT.glass.v7.follow.psd · 95 MB · 2023-07-03<br>XKNT.glass.v6.follow.psd · 95 MB · 2023-07-03 | ⚠ |
| `Creative/Work/Chicago Booth School of Business/1626562_Alumni Celebration_2010/03_Layouts_Galleys/00_Concepts` | alum-celeb-2010.psd · 0.46 GB · 2023-07-08<br>alum-celeb-2010 copy.psd · 0.25 GB · 2023-07-08 |  |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/UED Internal Apps/_Office Hours/Glass - Internal Apps/Layered` | XKNT.glass.v1.6.psd · 52 MB · 2023-07-03<br>XKNT.glass.v1.8.psd · 62 MB · 2023-07-03<br>XKNT.glass.v3.psd · 67 MB · 2023-07-03<br>XKNT.glass.v2.psd · 62 MB · 2023-07-03 … | ⚠ |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/00-Desktop Backup/Inversion 2.0/iPad Smart Covers` | InAFlashLaser-Smartcover-v2.psd · 0.34 GB · 2023-07-05<br>InAFlashLaser-Smartcover.psd · 0.24 GB · 2023-07-05<br>InAFlashLaser-Smartcover-v3-final.psd · 10 MB · 2023-07-05 | ⚠ |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/LinkedIn Business Microsite/OLD` | LI-landing-SMB-v3.psd · 35 MB · 2023-07-05<br>LI-landing-SMB-v5.psd · 75 MB · 2023-07-05<br>LI-landing-SMB-v2.psd · 75 MB · 2023-07-05<br>LI-landing-SMB-v4.psd · 95 MB · 2023-07-05 | ⚠ |
| `Audio/Other/Trakt Backups/2025` | 2025-12-31T08-00-48Z-snds117.zip · 1 MB · 2025-12-31<br>2025-12-30T08-00-50Z-snds117.zip · 1 MB · 2025-12-30<br>2025-12-29T08-00-58Z-snds117.zip · 1 MB · 2025-12-29<br>2025-12-28T08-01-14Z-snds117.zip · 1 MB · 2025-12-28 … | ⚠ |
| `Creative/00 - To Audit/WORK-LI/GDRIVE-Backup/Personal/01 - MarCom/LinkedIn Business Microsite/SMB Landing` | LI-landing-SMB-v4.psd · 95 MB · 2023-07-05<br>LI-landing-SMB-v3.psd · 35 MB · 2023-07-05<br>LI-landing-SMB-v2.psd · 75 MB · 2023-07-05<br>LI-landing-SMB-v5.psd · 75 MB · 2023-07-05 | ⚠ |

### A5. `.zip` beside its own extracted folder — largest 15 (NOT staged)

| Zip | Size |
|---|---:|
| `Audio/Bandcamp/Various - and darkness came.zip` | 2.88 GB |
| `Audio/Bandcamp/V-A - Mixed by Focal - POLARITY (24bit).zip` | 2.85 GB |
| `Audio/Bandcamp/BT - Laptop Symphony.zip` | 2.50 GB |
| `Audio/Bandcamp/BT - These Re-Imagined Machines.zip` | 2.14 GB |
| `Audio/Bandcamp/BT - The Lost Art of Longing -Deluxe.zip` | 1.68 GB |
| `Audio/Bandcamp/Bassic - Voco.zip` | 1.43 GB |
| `Audio/Bandcamp/Bassic - Biochrome.zip` | 1.41 GB |
| `Audio/Bandcamp/AES DANA - Interstice - Live Set (24bit).zip` | 1.26 GB |
| `Audio/Bandcamp/Hammock - Departure Songs.zip` | 1.17 GB |
| `Audio/Bandcamp/BT - Emotional Technology (Platinum Edition).zip` | 1.12 GB |
| `Audio/Bandcamp/Hybrid - Wider Angle.zip` | 1.09 GB |
| `Audio/Bandcamp/Energy 52 - Café Del Mar- The Best Of The Remixes.zip` | 1.06 GB |
| `Audio/Bandcamp/Ben Prunty - Cipher.zip` | 1.00 GB |
| `Audio/Bandcamp/Bassic - The Complete Chronicles- Vol. 4.zip` | 0.98 GB |
| `Audio/Bandcamp/BT - The Lost Art of Longing.zip` | 0.92 GB |

### A6. Same name, different format — examples (NOT staged)

- `From iCloud Drive` — pdf export beside source: Sean Sands - Resume - 2023.pdf, Sean Sands - Resume - 2023.docx
- `Documents/00-Resumes` — pdf export beside source: Sean Sands - Resume - 2023.pdf, Sean Sands - Resume - 2023.docx
- `Documents/00-Resumes` — pdf export beside source: lisasands-resume-2018.pdf, lisasands-resume-2018.doc
- `Documents/Employment` — pdf export beside source: explanation-of-unemployment-seansands-2018.pdf, explanation-of-unemployment-seansands-2018.docx
- `Documents/00-Resumes/2024` — pdf export beside source: Resume - Sean Sands Lead Designer Design Systems.pdf, Resume - Sean Sands Lead Designer Design Systems.docx
- `Documents/00-Resumes/2023` — google-native + office/pdf copy: Sean Sands - Resume - 2023.pdf, Sean Sands - Resume - 2023.docx, Sean Sands - Resume - 2023.docx
- `Creative/00 - SNDS Design/Resumes & Cover Letters` — pdf export beside source: SNDS Resume.pdf, SNDS Resume.doc
- `Creative/Work/Freelance Clients/Huge-Google` — google-native + office/pdf copy: AFF - Introduction To Design Tokens (Part 2).pptx, AFF - Introduction To Design Tokens (Part 2).svg
- `Creative/Reference/Design/External 2/2006-2007/!Unsorted` — pdf export beside source: nsh_biodisco.pdf, NSH_biodisco.doc
- `Creative/Personal/School/SKYFRM - School Portfolio/files` — pdf export beside source: resume.doc, resume.pdf
- `Creative/Personal/School/Final School Portfolio/source/resume` — pdf export beside source: resume.txt, resume.pdf, resume.doc
- `Photos` — png + jpg same name (name match only; no perceptual hash): IMG_0237.PNG, IMG_0237.jpg, IMG_0237.MOV
- `Photos` — png + jpg same name (name match only; no perceptual hash): IMG_0105.PNG, IMG_0105.JPG
- `Photos` — png + jpg same name (name match only; no perceptual hash): 2016-07-03 21.18.18-14.png, 2016-07-03 21.18.18-14.jpg
- `Photos` — png + jpg same name (name match only; no perceptual hash): 2016-07-03 21.18.18-13.jpg, 2016-07-03 21.18.18-13.png
- `Photos` — png + jpg same name (name match only; no perceptual hash): 2016-07-03 21.18.18-10.png, 2016-07-03 21.18.18-10.jpg

### A7. `From iCloud Drive` items with no rule (stay in place)

- `From iCloud Drive/Reference`
- `From iCloud Drive/Legion - GDD.md`
- `From iCloud Drive/Videoshop_2024-10-21_13-47-14-323.MOV`
- `From iCloud Drive/Hybrid - Wide Angle (Moscow Session).wav`
- `From iCloud Drive/barcode_794456720_1714489222.pdf`
- `From iCloud Drive/1d16835c-8841-42f3-a237-615227e69fac.pdf`
- `From iCloud Drive/PDF.pdf`
- `From iCloud Drive/254 items.zip`
- `From iCloud Drive/Verification-08162017-signed-ssands.pdf`
- `From iCloud Drive/Aloft-hotel-mar10-mar14-2019.pdf`
- `From iCloud Drive/Fedex-steelcase-release-signature-12232021.pdf`
- `From iCloud Drive/Humanscale new base.pdf`
- `From iCloud Drive/Red Wine Braised Beef  So Much Food.pdf`
- `From iCloud Drive/Titan-A-EPS.zip`
- `From iCloud Drive/barcode_343472418_1674154037.pdf`
- `From iCloud Drive/Sub-Zero.bundle-2.6.5.3268.zip`
- `From iCloud Drive/saastr-event-display.zip`
- `From iCloud Drive/UXPIN`
- `From iCloud Drive/Switch 24 PoE (250W) – Ubiquiti Inc.pdf`
- `From iCloud Drive/Photoshop`
- `From iCloud Drive/Test`
- `From iCloud Drive/Studio UI`
- `From iCloud Drive/Tokens`
- `From iCloud Drive/Archive.zip`
- `From iCloud Drive/mabry-medium-pro-desktop-web.zip`
- `From iCloud Drive/Aloft-hotel-mar10-mar14-2019 2.pdf`
