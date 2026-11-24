# Zip evaluation and extraction plan (Google Drive)

_Draft 2026-10-17 · built from a full Drive listing taken 2026-10-16 · nothing has been run yet._

## Decisions already made (Sean, 2026-10-17)
1. **Extract personal zips and vendor zips both.**
2. **Vendor zips stay next to the content they unpacked into.** For example, `YWFT/Nebula.zip` sits beside the `YWFT/Nebula/` folder.
3. **No zip moves until its extraction is proven complete.** Every file in the zip must exist in Drive with a matching checksum. Then the zip is either kept (vendor) or staged to `99-Review` (personal). **Nothing is deleted.**

## Scope: 9,285 zips (121.9 GB) outside `99-Review`
| Group | Zips | Size | Already have a matching folder beside them | Plan |
|---|---:|---:|---:|---|
| Game ROMs (`10-Gaming`) | 8,260 | 11.0 GB | — | **Excluded.** The zip *is* the ROM format: emulators and LaunchBox read the zips directly, and unzipping would break your libraries. |
| Audio albums (mostly Bandcamp) | 508 | 69.3 GB | 147 | Extract into the album folder. Bandcamp zips count as *vendor*: keep each zip beside its album as the purchase original. |
| Vendor: stock packs, fonts, software, plugins | 139 | 31.7 GB | 6 | Extract next to the zip and keep the zip. |
| Creative work and personal projects | 352 | 5.2 GB | 49 | Extract, file the contents, and stage the zip once verified. |
| Personal docs, photos and images (incl. `littlepuckpls`) | 23 | 4.6 GB | 0 | Extract, sort by content into the right category, and stage the zip once verified. |
| Other | 3 | ~0 | 1 | Case by case. |
| **In scope** | **1,025** | **110.8 GB** | **203** | |

## Steps
1. **Read every zip's contents, without changing anything.**
   - Download in batches of about 20 GB to a scratch folder.
   - For each entry, record the name, size, CRC32 and MD5. MD5 matters because it's the checksum Google gives for Drive files.
   - Then discard the scratch copy.
   - Output: `zip-contents.csv`, one row per file inside each zip.
2. **Check each zip's coverage.** Look up every entry's MD5 + size anywhere in Drive, and give each zip a status:
   - **Fully extracted:** every file is somewhere in Drive. Record *where*: the sibling folder, scattered across folders, or `99-Review`.
   - **Partly extracted:** list the missing files.
   - **Not extracted:** none of its files exist in Drive yet.
3. **Check the categories are right.**
   - The file types and names inside each zip suggest a category (photos, documents, fonts, audio, design files).
   - Where the zip's location doesn't match its contents (the `littlepuckpls` case), propose a move.
   - For image-heavy zips I'll make contact sheets and look at them myself, as in the Star Trek review.
4. **Report and wait for your approval.** You get a summary plus one proposed action per zip:
   - **Personal, fully extracted:** zip → `99-Review/Superseded-Versions/<original path>` once verified.
   - **Personal, not or partly extracted:** extract the missing files into the category folder, verify, then stage the zip.
   - **Vendor:** extract any missing files into `<zip name>/` beside the zip, verify, and keep the zip.
   - **Ambiguous:** listed for you.
5. **Execute the approved actions.**
   - Each extracted file is uploaded and its MD5 confirmed against the zip entry.
   - Zips move only after that, and every move is logged in `drive-moves.csv`.
   - Name clashes get a number (` (2)`), never an overwrite.
6. **Verify.**
   - A fresh listing, followed by a check that **every entry of every processed zip** is now present in Drive as its own file, with a matching MD5.
   - The verification report lists each zip with its final status.

## Estimates
- **Steps 1–3:** about 111 GB downloaded and read once, roughly 2–4 hours. Read-only.
- **Step 5:** depends on how much is still unextracted. Most of the 822 zips with no matching folder will need it, about 70 GB of uploads at worst.

## Open question
- **ROM zips:** confirm they should stay excluded. They're also already well organized by system.
