> **Superseded 2026-10-13: the reorg is complete and verified. See `FINAL-REPORT.md`.** Kept for history.

# Drive reorg — paused 2026-10-12 ~20:45 PDT

**State:** Phase 4 paused on Sean's call while another Claude session (`7a1c6312…`, started 19:23) works inside `04-Creative/05-Fonts`.
- About **17,190 moves are done** and logged in `drive-moves.csv`.
- **About 5,360 remain:** junk, empty folders, iCloud placement, and the LCARS and 12th Fleet steps.
- Nothing is running.

## Resume, once the font session is done
1. Run a fresh inventory:
   ```bash
   rclone lsjson -R --fast-list --hash --metadata --drive-metadata-permissions read --drive-skip-shortcuts gdrive: > phase5/drive-raw-pre-resume.json
   ```
   Don't use PowerShell redirection here; it re-encodes the bytes.
2. Re-plan against the *original* inventory:
   ```bash
   python -I tools/generate_plan.py phase1/drive-inventory.csv phase2 phase3
   ```
   The executor's live checks then skip anything the font session already moved.
3. Run the rest of the moves:
   ```bash
   PYTHONIOENCODING=utf-8 python -I tools/execute.py --all --report-every 20
   ```
   Set `RCLONE_EXE` to the winget rclone path first. Any "source missing" error on a font file means the font session moved it. Check it, then exclude it and continue.
4. Phase 5: run `tools/build_inventory.py` into `phase5/`, then `tools/verify.py phase1/drive-inventory.csv phase5/drive-inventory.csv`.

## Known facts to carry forward
- **`seq` numbers restart on every re-plan.** Match moves by `step|orig_path|dst`, never by seq.
  - Results rows written after 21:00 carry a `key` column.
  - Older result rows are paired with their manifest row by batch+seq+timestamp.
  - `verify.py` ignores the results log and checks the manifest against live Drive.
- **The font session staged at least one file into the `99-Review` mirror on its own.** That was `AmplitudeComp-Medium.ttf` at 20:19, and it isn't in this manifest. Expect `verify.py` to report a few `moved_again_elsewhere`, and possibly new IDs or `content_changed` entries if that session rewrites font files.
- **Left in place on purpose:**
  - `04-Creative/05-Fonts/␡`: an empty folder whose name is a DEL character, which can't be addressed by path.
  - Two empty `__MACOSX` folders inside Centric-named HR folders.
  - 26 iCloud leftovers.
- **Rollback:** `python -I tools/rollback.py --dry-run` first. It reverses manifest moves using live checks and never deletes anything.

---

## Close-out: Drive reorg session (ended 2026-11-24; work done 2026-10-17)

**Outcome:** Google Drive reorg finished; every move is logged in `drive-moves.csv` and can be undone with `tools/rollback.py`. Details are in `FINAL-REPORT.md`. Round 2 covered:
- Photos year folders, ROM library, `.app` grouping, tidy-ups.
- Font families consolidated; Full Font List, FontBase and YWFT folded into `04-Creative/05-Fonts`.
- Missing InDesign packaged fonts copied into the library.
- License registry v2: `00-Licensing/*-2026-10-17-v2*`; live ledger republished at https://claude.ai/artifact/BGt1Xj3MutNZ2cDTr4Uqnk.
- `09-To-Audit` folded into `02-Work/LinkedIn` (9 groups) and the rest of Drive. All 10,673 files checked afterwards: same IDs, none missing. See `assess/AUDIT-LINKEDIN-RESULT.md`.

**Open items:**
- `04-Creative/05-Fonts/00-Licensing/README.txt` still lists the old file names (`license-registry.csv` and others), which now sit in `99-Review/Superseded-Versions`. It was left alone because the session rules say no overwrites. Sean can edit it, or approve a new README.
- Sean is reviewing everything and the Unsorted folders: `LinkedIn/09-Unsorted` (246 files) and `04-Creative/09-Unsorted` (9 files). Sean empties `99-Review`.
- 3-2-1 backup: on hold until a discussion about automation that keeps every location synchronized and idempotent. Options A and B (de-Googled: Seafile + Immich, Kopia to B2 or Hetzner) are in `BACKUP-RECOMMENDATION.md`.
- Spike idea: run OpenCloud, Seafile and Immich on Unraid in Docker and build a one-screen custom web front end against OpenCloud's API, to decide whether to adopt, theme or build. The advice was to build the front end, not fork the sync engine.
- Still Sean's to do from earlier: fix public link shares, rotate the API key in `02-Security/04-Keys-and-Tokens/claude-haiku-api-key.txt`, and decide whether to keep the `00-Licensing` name, since `00` is reserved for Sean.

---

## Close-out: Font repair and license sessions (ended 2026-11-24; work done 2026-10-12 to 10-13)

Two sessions: the font repair and audit session, and its side session "Finish YWFT/Monotype font import + registry".

**Outcome**
- 05-Fonts was repaired:
  - blank family and full names, corrupt files, OS/2 tables, style flags and checksums fixed
  - 18 Type-1-only fonts converted to OpenType
- Missing YWFT and Monotype purchases were re-downloaded and added.
- License registry, Typeface tags, EULAs and invoices built.
- Every change is logged in `font-fix-log.csv` with its Drive file ID.
- Everything lives in `04-Creative/05-Fonts/00-Licensing/`, mirrored locally in `font-audit/` and `tools/font_fix/`.
- Live ledger: https://claude.ai/artifact/BGt1Xj3MutNZ2cDTr4Uqnk.
- The FontFace automation write-up and prompt are in `fontface/`.

**Open items**
- **Merry Christmas Font Bundle** (Design Bundles/fontbundles.net, 24 Dec 2015, Premium license, invoice filed in `00-Licensing/DesignBundles/`): the bundle's font list is unknown. The original download email may be in the `ssands@sndsportfolio.com` mailbox, which was not scanned.
- **Corporate Std Normal** (MyFonts): the download link is broken on Monotype's side, in two browsers. The library already has CorporateURW-Reg; Monotype support could restore the download.
- **32 YWFT house families** (Crossover, Unisect, Pakt, Ultramagnetic, and others; 190 files) have no license in the YWFT account. They're flagged in the ledger.
- **`99-Review/Superseded/05-Fonts/`** holds files waiting for Sean's review:
  - the 6 old Korataki copies from `FontBase/Full Font List`
  - the 3 YWFT web TTFs we had edited (`Ardela Edge X03/web`, `BB Strata Pro TX/web`, `Rouben/web`); the official .woff/.woff2 kits replace them
- **The import session's 3 decisions:**
  1. replace Korataki with the official v3.000 set
  2. move the 3 edited YWFT web TTFs aside
  3. file the Design Bundles invoice as proof of purchase

  All three were answered and carried out in that session. Nothing is pending except the Superseded review above.
- **Envato:** a dead end; no purchase records survive.
