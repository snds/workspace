# Plan: fold `09-To-Audit/WORK-LI` into `02-Work/LinkedIn` by project

_Draft for course correction, 2026-10-17 · nothing has moved · the full mapping is in `assess/audit-map.csv`, one row per unit._

## Proposed shape
Both trees share one set of numbered LinkedIn project groups. Each audit unit and each existing LinkedIn folder slots into a group, **keeping its own folder name**, so provenance stays readable.

```
04-Creative/02-Work/LinkedIn/
  01-Design-System/        DaVinci, Art Deco 1.x–2.3, LI-DaVinci-Reference, Shift brand, glyphs and icon fonts
  02-Internal-Apps/        Raptor, Merlin, Nuage, Lynx, XLNT, Inspector, Plato, DataMan, Owl, Spectrometer, GLASS, PYSM, Office Hours
  03-Marketing/            MarCom (TalentFinder, Company Page rotators, Inversion, Ad Week, Business Microsite, Marketing PPTs),
                           Ads, Company Pages and Career Page, Zombie Pages, Influencer Branding
  04-Premium/              Premium branding, onboarding, research, experiments
  05-Newsdesk/             Newsdesk (Pulitzer)
  06-Prototypes/           LI Responsive Hack, LI-Proto, InvisionApp and InVision backups, Tester, Offline
  07-Brand-and-Swag/       logos, palettes, shirts (RAPTOR, UMP, IAD), in-n-out
  08-Process-and-Resources/ process docs, LI Notes, shared assets (photos, "people - isolated"), templates
  09-Unsorted/             the dumps below, until they're sorted file by file
```

## What the evidence says
| Group | Units | Files | Size | Confidence of the units (high / medium / low) |
|---|---:|---:|---:|---|
| 01-Design-System | 12 | 1,974 | 5.3 GB | 8 / 2 / 2 |
| 02-Internal-Apps | 29 | 1,287 | 5.8 GB | 9 / 13 / 7 |
| 03-Marketing | 59 | 1,600 | 8.8 GB | 13 / 24 / 22 |
| 04-Premium | 10 | 502 | 1.5 GB | 1 / 3 / 6 |
| 05-Newsdesk | 1 | 1 | 0.1 GB | 0 / 0 / 1 |
| 06-Prototypes | 5 | 35 | 0.03 GB | 1 / 1 / 3 |
| 07-Brand-and-Swag | 6 | 459 | 3.5 GB | 2 / 1 / 3 |
| 08-Process-and-Resources | 34 | 883 | 1.6 GB | 4 / 19 / 11 |
| 09-Unsorted (dumps) | 27 | 2,591 | 0.5 GB | file-by-file |
| 09-Unsorted (no signal) | 14 | 231 | 0.2 GB | — |

**How confidence is scored:**
- **High:** the folder name itself names the project, and file names or identical files agree.
- **Medium:** keywords only.
- **Low:** weak keyword hits.

**Strongest evidence: 38 units are tied to an existing LinkedIn project by identical files or shared file names.**
- `GDRIVE-Backup/05_DaVinci/Archive` (2.0 GB): **194 files identical** to `LinkedIn/Art Deco 2.3`, so it goes to Design-System beside Art Deco.
- `!Work/Resources` (1.4 GB): 10 identical to `LinkedIn/Tester`. Its keywords say design-system resources, so **check this one**.
- `UED Internal Apps/Inspector`: 6 identical to `LI-DaVinci-Reference`. It's an internal app that used DaVinci assets, so it goes to Internal-Apps.
- `Personal/04 - DaVinci/DaVinci Reference Files`: identical files in `LI-DaVinci-Reference - Pre-refresh`, so it goes to Design-System.
- `Invision Backup/Internal Apps - Lynx`: shares file names with `Internal Apps - Merlin`, so it goes to Internal-Apps.

**Largest units by keyword, high confidence:**
- `UED Internal Apps/XLNT` (3.4 GB) and `_Office Hours` (0.8 GB) → Internal-Apps.
- `05_DaVinci/DaVinci Development` (1.3 GB) → Design-System.
- `MarCom/TalentFinder-Jobs` (0.95 GB), `Company Page Rotators – Sparkle` (0.93 GB), `Business Microsite`, and `Ads/Ads Structure 2.0` → Marketing.
- `00 - Assets/Photos` (0.7 GB) and `people - isolated` → Process-and-Resources.

## Where I'd like your correction
1. **Do the group names and numbering work for you?** In particular, should Premium sit under Marketing, or stay a group of its own?
2. **Same project in both trees** (for example, Art Deco 2.2 exists in each). Merge them into one folder, or keep the audit copy as a subfolder such as `Art Deco 2.2/From GDRIVE-Backup`? Byte-identical files were already de-duplicated in round 1, so a merge would combine different files. Name clashes get ` (2)`.
3. **Low-confidence calls to check:**
   - `Personal/00 - !dump` (1.8 GB) is matched to Brand-and-Swag on one shared logo. It's really a dump, so I'd treat it as Unsorted.
   - `!Work` loose files (1.4 GB, 55 files).
   - `Downloads Backup` (0.7 GB) is matched to Marketing.
   - `!Work/!current` is matched to Newsdesk on a single file.
4. **Dumps** (`00 - !dump`, `Downloads Backup`, `00 - In Progress`): 27 units and 2,591 files. Should I sort them **file by file** using names, dates and file types, the way the iCloud loose files were done, or park them in `09-Unsorted` for you?
5. **After moving:** the emptied `09-To-Audit` slot goes to `99-Review/Empty-or-Junk`. Should `04-Creative` then be renumbered so there's no gap at 09?
