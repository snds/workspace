# DSA session artifacts (backup)

Copies of what two Work MBP Claude Code sessions produced, saved here so they outlive the sessions and their published pages. Backed up 2026-12-01. The HTML files are the page source as published; open one in a browser to view it.

## "CDS DSA to SNDS DSA migration" (2026-10-29 to 2026-11-19)

| Page | Published | Copy here | Last updated |
|---|---|---|---|
| DSA Tracker | https://claude.ai/artifact/QtqcKo9AzfdtYtpcwAFZQt | [dsa-tracker.html](dsa-tracker.html) + data in [dsa-tracker-data/](dsa-tracker-data/) (one JSON file per item, snapshot of the live database on 2026-12-01) | 2026-11-09 page, data live |
| DSA Placement Review | https://claude.ai/artifact/D22T4y1jN6q7YRDE8CFp38 | [dsa-placement-review.html](dsa-placement-review.html) | 2026-11-09 |
| dsa 0.4.0 Review (nine reviews compared) | https://claude.ai/artifact/2YvA9PDjTJhFWsiy1F9dF8 | [dsa-0.4.0-review.html](dsa-0.4.0-review.html) | 2026-11-18 |
| Conversation-forward Inbox (proposal) | https://claude.ai/artifact/FXS6c1Rf4LatXCiTQXa4Vh | [dsa-conversation-forward-inbox.html](dsa-conversation-forward-inbox.html) | 2026-11-18 |

The tracker page reads its items from the artifact's database, so the HTML alone shows an empty state. The JSON files are what it would show.

Not recovered: the nine reviewers' own reports (`side-session-notes/dsa-review-run2/`). They are not in `~/Projects` on the Work MBP any more; the 0.4.0 Review page is their synthesis.

## "Agentic design system checklist" (2026-11-02)

No published pages. Its work is the `dsa checklist` command, merged as [snds/dsa#31](https://github.com/snds/dsa/pull/31) (`src/checklist/`, `src/report/checklist.ts`, `docs/checklist.md` in snds/dsa). The one extra file it shared, a sample `checklist-shadcn-ui-ui.md`, lived in a temporary scratchpad and is gone; `dsa checklist --markdown` regenerates it.
