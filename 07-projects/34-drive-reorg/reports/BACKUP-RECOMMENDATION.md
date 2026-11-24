# Backup recommendation: 3-2-1 for Google Drive

*2026-10-17. Sized from today's Drive listing.*

## What's being protected

- **Drive today:** 657 GB.
- **After you empty `99-Review`:** about **560 GB**. The biggest areas are `04-Creative` (239 GB), `09-Audio` (147 GB), `03-Photos` (81 GB) and `10-Gaming` (47 GB).
- **Most important, but small:**
  - `01-Documents` (3.8 GB)
  - `02-Security` (under 1 MB)
  - `03-Photos` (81 GB)
  - Font licensing evidence in `05-Fonts/00-Licensing`
- **Google Docs, Sheets and Slides** exist only in Google's own format. A backup has to export them, as `.docx`, `.xlsx` and `.pptx`.
- **Also include:** `C:\Users\SNDS\Pictures\iCloud-Photos-Moved-2026-10`, the original iCloud photos.

## Recommendation

| Copy | Where | Tool | When |
|---|---|---|---|
| 1. Primary | Google Drive | (live) | — |
| 2. Local, on a different device | **Unraid** array | rclone, pulling from Drive | nightly |
| 3. Off-site, with another company | **Backblaze B2** | Kopia, running on Unraid | nightly, after copy 2 |

Copy 3 backs up the Unraid copy, not Drive directly. That gives three copies on two kinds of storage with two different companies, and one of them is off-site. If Google suspends the account, or a sync bug deletes files, copies 2 and 3 are untouched.

### Copy 2: Unraid nightly pull, with versions

- Use the **rclone** plugin or docker container on Unraid, with a read-only Drive remote (scope `drive.readonly`). That way the backup can never change Drive.
- Nightly job, as a User Scripts cron:
  `rclone sync gdrive: /mnt/user/backup/gdrive/current --backup-dir /mnt/user/backup/gdrive/versions/$(date +%F) --drive-export-formats docx,xlsx,pptx,svg --exclude "99-Review/**" --fast-list`
- `--backup-dir` means a file that's changed or deleted on Drive gets moved into a dated folder instead of being lost. Remove version folders older than 90 days.
- Put the share on the parity-protected array, not the cache pool.

### Copy 3: Kopia to Backblaze B2

- **Why Kopia:** it encrypts on your machine before upload, so Backblaze can't read the files. It also dedupes, compresses, keeps snapshot history, and has a web UI that runs well as an Unraid docker container. Restic is an equally good choice if you'd rather use a command line.
- **Snapshot** `/mnt/user/backup/gdrive/current` nightly. Keep 14 daily, 8 weekly and 12 monthly snapshots.
- **B2 bucket settings:** turn on **Object Lock** (30 days), so ransomware or a stolen key can't delete recent snapshots. Give Kopia an application key that can only reach this one bucket.
- **Cost:** about 560 GB at B2's per-TB rate comes to roughly $3–4 a month, before versions. Check current pricing.
- **Kopia repository password:** keep it in 1Password and on paper. Without it the backup can't be opened.

### Checks that keep it honest

- Turn on Unraid notifications for job failures, and send them to Home Assistant as well.
- **Monthly:** restore a random folder from B2 and from Unraid, then compare checksums (`rclone check`).
- **Quarterly:** do a full restore test of `02-Security` and `01-Documents`.

## Secondary, separate from the 3-2-1: physical cold copies

For a disaster where both the cloud and the house are lost, or you're locked out of your accounts:

1. **Two rotating external HDDs** of at least 1 TB each.
   - Copy the Unraid `current` folder onto one each month.
   - Keep the other off-site (family, or the office) and swap them monthly.
   - Encrypt both: VeraCrypt, or BitLocker To Go.
2. **M-DISC BD-R** for things you can't replace. M-DISC is rated for decades.
   - `02-Security` plus `01-Documents` fit on one 25 GB disc.
   - `03-Photos` plus the iCloud originals take about 2–3 100 GB BDXL discs. Re-burn the new year's photos each January.
   - Encrypt anything from `02-Security` before burning it.
   - Store one set off-site, and add a printed index.

## Setup order

1. Clean up `02-Security` first: rotate the exposed API key, and delete the plaintext recovery codes that 1Password already holds.
2. Empty `99-Review`, which brings Drive down to about 560 GB.
3. Set up copy 2 (Unraid rclone pull) and let the first sync finish. That takes about a day.
4. Set up copy 3 (Kopia to B2, with Object Lock).
5. Run the first restore test.
6. Buy the drives and M-DISCs and make the first cold copy.

---

# Option B: de-Googled (Google Drive replaced by open-source software)

*Added 2026-10-17. Document editing is out of scope here and will be discussed separately.*

## What "feature for feature" has to cover

| Drive feature | Must match |
|---|---|
| Desktop sync with **files on demand** (placeholders in Explorer/Finder) | yes |
| Selective sync, offline folders | yes |
| Mobile apps with **automatic photo/video upload** | yes |
| Web UI with fast previews (images, video, PDF, design files) | yes |
| Share links (view/edit/upload-only, password, expiry); sharing with people | yes |
| Version history and trash, with restore | yes |
| Search, including inside documents | yes |
| Shared drives (spaces that aren't tied to one person's account) | nice |
| Photos browsing (timeline, map, faces) | yes, can be a separate app |
| Works with rclone, so migration and backup stay scriptable | yes |

## The candidates, scored honestly

| | Nextcloud Hub | Seafile 13 | OpenCloud (fork of ownCloud Infinite Scale) |
|---|---|---|---|
| Files on demand | Yes on Windows. On macOS it uses Apple's File Provider and is less mature | Yes (**SeaDrive** client) | Desktop app since May 2025; files on demand not confirmed, so check before relying on it |
| Sync speed and reliability | OK; slows with very large trees | **Best**: syncs only the changed blocks of each file, and handles very large libraries | Good architecture, young clients |
| Mobile auto-upload | Yes | Yes | Yes (iOS May 2025, Android Aug 2025) |
| Search inside files | Plugin (Elasticsearch) | Yes; some search features depend on edition | Yes (Tika) |
| Shared drives | Group folders | Libraries | **Spaces**: the closest match to Shared Drives |
| Photos | Memories app (good) | Basic, plus map view | Basic |
| How files sit on disk | Plain files | Stored as chunked blocks, not readable as normal files | Its own structured format |
| Design quality | Inconsistent between apps, often sluggish | Functional, dated but improving (custom properties, tags, views in 13) | **Cleanest, most modern web UI** of the three |
| Maturity | Very mature | Very mature | Young (2025 fork), moving fast |
| Licence and governance | AGPL, German company | AGPL community edition; the Pro edition is free for a few users (check the current limit) | Apache-2.0, German company |

**No single app matches Drive and also meets a designer's standards.** That's the honest finding, and it matches your experience. The gap that's left is mostly design polish and the photos experience. The sync technology itself is solved.

## Recommendation: split the job, as Google does

1. **Files: Seafile, now.** It has the most reliable sync, true files on demand (SeaDrive), and handles 550 GB+ with tens of thousands of files easily. It can stand in for Drive today. **Reconsider OpenCloud in 6–12 months.** It has the best design, and its Spaces map best to how you organize. If its desktop client gets proper files on demand, it becomes the long-term pick.
2. **Photos: Immich.** This one isn't close. It's the best-designed self-hosted photo app: timeline, map, face and object search, shared albums, and dependable background upload on iOS and Android. It should hold `03-Photos` and the iCloud originals.
3. **Access from outside the house:** a Tailscale tailnet for your own devices. Add Cloudflare Tunnel or a small VPS reverse proxy only for public share links.

Avoid ownCloud Infinite Scale itself: the same technology as OpenCloud, but now owned by Kiteworks (a US company). That works against the de-Googling goal.

## The 3-2-1 under Option B

| Copy | Where | Tool | When |
|---|---|---|---|
| 1. Primary | **Seafile + Immich on Unraid** (served remotely through Tailscale) | — | live |
| 2. Local, on a different device | A second box or a dedicated USB/ZFS backup drive (**not** the same Unraid array) | Kopia | nightly |
| 3. Off-site | **Backblaze B2** or **Hetzner Storage Box** (EU; no hyperscaler) | Kopia, encrypted, Object Lock or snapshot retention | nightly |

How Option B differs from Option A:

- **Keep one copy as plain files.** Seafile stores data as blocks, so a backup of its data folder can only be restored by Seafile. Each night, also export a plain-file copy, using rclone's Seafile backend or `seaf-fuse`, and point Kopia at that export. This also guards against lock-in if you change platforms later.
- **Back up the databases.** Dump Seafile's and Immich's databases (MariaDB and Postgres) before each snapshot. A file copy of a running database isn't safe to restore from.
- **Plan for home outages.** If home internet or power goes down, the primary is unreachable. If that matters, run copy 1 on a Hetzner dedicated server or VPS instead, and Unraid becomes copy 2. It costs more but is always on.
- **Migration path:** `rclone copy gdrive: seafile:` (Google Docs exported as `.docx`/`.xlsx`). Run both side by side for a month. Then cut over by switching the phone and desktop clients, and keep Drive read-only until copy 3 has passed a restore test.

## On building your own

If you do, **don't build the sync engine.** That's where these projects die: conflict resolution, files on demand through Windows' Cloud Files API and Apple's File Provider, and background upload on mobile are years of edge cases. Build the **experience layer** on top of a proven backend instead:

- **OpenCloud** exposes a modern API (LibreGraph, WebDAV), and its web UI is Vue with an extension system, so a fully custom front end is realistic.
- **Seafile** has a clean REST API and the strongest engine; a custom web and desktop shell over it gives you its reliability with your own design.
- **Immich** already shows what good design looks like here. A files app built to that standard is the gap in the market.

A sensible first step is a hands-on scorecard: install Seafile, OpenCloud and Immich side by side on Unraid in Docker, run them through the table above with your real folders, and see where the design gaps actually are. That tells you whether to adopt, theme, or build.

**Sources:**
- [wz-it: Nextcloud, Seafile, OpenCloud, ownCloud comparison](https://wz-it.com/en/blog/nextcloud-seafile-opencloud-owncloud-comparison/)
- [MassiveGrid comparison](https://massivegrid.com/blog/nextcloud-vs-owncloud-vs-seafile-enterprise-comparison/)
- [Linuxiac: Seafile 13.0](https://linuxiac.com/seafile-13-0-file-sync-server-launches-with-ai-search-advanced-metadata/)
- [OpenCloud desktop and iOS launch](https://opencloud.eu/en/news/opencloud-now-available-desktop-app-and-ios-app)
- [OpenCloud Android app](https://opencloud.eu/en/press/opencloud-now-also-available-android-app)
- [ownCloud desktop app](https://owncloud.com/desktop-app/)
- [ZimaSpace roundup](https://shop.zimaspace.com/blogs/tech-ai-hub/top-10-open-source-personal-cloud-solutions-in-2026)
- [SSD Nodes comparison](https://www.ssdnodes.com/blog/nextcloud-vs-seafile-dropbox-alternative/)
