# Font license audit (2026-10-13 to 10-17)

These are the outputs of the font license recovery and the YWFT/Monotype import. Both were done during the Drive reorg ([[07-projects/34-drive-reorg/README|34-drive-reorg]]). The live copies are on Drive in `04-Creative/05-Fonts/00-Licensing/`. The published page is the [Font License Ledger](https://claude.ai/artifact/BGt1Xj3MutNZ2cDTr4Uqnk).

- `ledger-2026-10-17-v2/`: the current registry (`license-registry.csv`, `license-by-file.csv`), the ledger page's data and an offline copy of the page. The Typeface tag backup with License tags (`license-tags.typeface-backup`) is only on Drive, in `00-Licensing`, because its font names trip the secret scanner.
- `reports/`: the audit findings, account-vs-library comparisons (Monotype, YWFT), purchase records found in Gmail, the repair and Type 1 conversion logs, path changes, and `font-fix-log.csv`, which records every change with its Drive file ID.
- `tools/`: the audit, fix, conversion and registry scripts (`build_registry.py`, `page_data.py` and `ledger-template.html` rebuild the ledger).

**Open items (2026-11-24):**
- **Merry Christmas Font Bundle:** the font list is still unknown.
- **Corporate Std Normal:** the download link is broken on Monotype's side.
- **YWFT house families:** 32 have no license in the YWFT account. They're flagged in the ledger.
- **Superseded files:** they're waiting for review in `99-Review/Superseded/05-Fonts/`.

See [[07-projects/25-fontface/notes/license-recovery-learnings_2026-10-13|license recovery learnings]] for what this means for Fontface.
