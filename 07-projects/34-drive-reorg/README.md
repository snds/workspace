---
title: Drive Reorg
type: project
status: paused
triggers: []
frameworks: [engineering-operating-model, qa-operating-model]
related_projects: [25-fontface]
---

# Drive Reorg (34-drive-reorg)

Dedup and reorganize Sean's Google Drive into the numbered taxonomy ([[decision-gdrive-numbered-taxonomy]]), using rclone and Python planners and executors.

- **Status:** Paused. The reorg finished and was verified on 2026-10-13 (see `reports/FINAL-REPORT.md`). The open follow-ups are listed in the baton.
- **Baton:** [[07-projects/34-drive-reorg/SESSION-STATE|SESSION-STATE]]
- **Reports:**
  - `reports/FINAL-REPORT.md`: the outcome.
  - `reports/drive-reorg-plan.md` and `.html`: the plan.
  - `reports/DRIVE-ORG-PLAN-2.md`: the second pass.
  - `reports/AUDIT-LINKEDIN-*`: the LinkedIn folder audit.
  - `reports/zip-plan.md`: the zip handling.
  - `reports/BACKUP-RECOMMENDATION.md`: the 3-2-1 backup recommendation and the de-Googled option (Seafile or OpenCloud, plus Immich).
- **Tools:** `tools/`, the planners, executors, verifiers and rollback scripts. They expect the data folders listed below next to them.
- **Notes:** `notes/resume-and-closeout.md`, the running resume log and the 2026-11-24 close-out.
- **Font licensing** from the same effort lives in [[07-projects/25-fontface/README|25-fontface]] under `license-audit/`.

## What stayed out of git

The working data is still in `<Projects>/files-reorg` on the Enterprise PC, about 6.5 GB:
- the inventories and move logs (`drive-moves*.csv`, `phase1`–`phase5`);
- the `assess/` CSV and JSON files;
- `trek-cache`, `icloud`, `zips`;
- the Python `.venv`.

It's machine-local scratch, and none of it is needed to read the outcome. Delete it once nothing points at it.
