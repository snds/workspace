"""Phase 3: turn the taxonomy rules + Phase 2 findings into an ordered, reviewable move list.

Read-only against Drive. Writes phase3/proposed-moves.csv and phase3/plan-stats.json.
Every move records the ORIGINAL path (provenance) plus the exec-time src/dst after earlier steps.

Usage:
    python -I tools/generate_plan.py phase1/drive-inventory.csv phase2 phase3
"""
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

ME = "hello@snds.design"
DOMAIN_ONLY = "domain:snds.design:reader"
REVIEW = "99-Review"
NO_STAGE = {"lattice", "old-legion"}  # project folders: move as units, never stage their contents
ALLOW_SHARED_STAGE = ("Creative/Reference/Star Trek/LCARS",)  # Sean OK'd staging despite a direct share (2026-10-12)

# ---- Step A: top-level structure (old -> new). Renames keep IDs, links and sharing. ----
TOP = [
    ("Documents", "01-Documents"),
    ("Security", "02-Security"),
    ("Photos", "03-Photos"),
    ("Creative", "04-Creative"),
    ("lattice", "05-Projects/lattice"),
    ("old-legion", "05-Projects/old-legion"),
    ("Server-Homelab", "06-Homelab"),
    ("Images", "07-Images"),
    ("Videos", "08-Videos"),
    ("Torrents", "08-Videos/Torrents"),
    ("Audio", "09-Audio"),
    ("Gaming", "10-Gaming"),
    ("Apps", "11-Tech/Apps"),
    ("PC-Utilities", "11-Tech/PC-Utilities"),
    ("Hardware-Drivers", "11-Tech/Hardware-Drivers"),
    ("parts", "11-Tech/PC-Parts"),
    ("Adult", "12-Adult"),
]
NEW_TOP = ["05-Projects", "11-Tech", REVIEW]

# ---- Step B: second-level structure, expressed in post-Step-A names ----
CREATIVE = [
    ("04-Creative/00 - SNDS Design", "04-Creative/01-SNDS-Design"),
    ("04-Creative/Work", "04-Creative/02-Work"),
    ("04-Creative/Personal", "04-Creative/03-Personal"),
    ("04-Creative/Resources", "04-Creative/04-Resources"),
    ("04-Creative/Fonts", "04-Creative/05-Fonts"),
    ("04-Creative/Reference", "04-Creative/06-Reference"),
    ("04-Creative/Tutorials", "04-Creative/07-Tutorials"),
    ("04-Creative/Enterprise Build", "04-Creative/08-Enterprise-Build"),
    ("04-Creative/00 - To Audit", "04-Creative/09-To-Audit"),
    ("04-Creative/Zoom Backgrounds", "04-Creative/04-Resources/Zoom Backgrounds"),
    ("Typeface", "04-Creative/05-Fonts/Typeface-App"),
]
DOC_GROUPS = {
    "01-Medical": ["Medical"],
    "02-Financial": ["Financial", "Taxes", "For Taxes 2015", "Intuit", "Hourly Statements", "Confirmations",
                     "Insurance Declarations"],
    "03-Housing": ["4608 Bolero", "4745_W_Roscoe_Lease", "Chicago Condo", "Mortgage Documents",
                   "For Belinda - refinance", "For HELOC - 2024", "For Refinance 2019", "Refi 2021", "Rentals",
                   "House Ideas", "Sword Dancer"],
    "04-Career": ["00-Resumes", "Employment", "LinkedIn", "Proofpoint", "Critical Mass",
                  "Zuora Termination Packet 2021", "selling_ds_template"],
    "05-Family": ["Mom", "for mom", "Wedding Items"],
    "06-Vehicles-Legal": ["Ford Focus - Sean Sands", "Files for Lemon Law"],
    "07-Personal": ["Recipes", "Workouts", "Travel", "Software Licenses", "facebook-SNDS117-002",
                    "Marvin Gaye 'What's Going On '_files"],
    "08-Google-Docs": ["GDoc Files"],
    "09-Scans": ["Scans", "00-Scanner Pro Upload"],
}
DOCS = [(f"01-Documents/{s}", f"01-Documents/{g}/{s}") for g, subs in DOC_GROUPS.items() for s in subs]
DOCS += [("ScannerPro", "01-Documents/09-Scans/ScannerPro"),
         ("01-Documents/Learn C4D in a Day", "04-Creative/07-Tutorials/Learn C4D in a Day")]
AUDIO_KEEP = {"Music", "Bandcamp", "Other", "Alien Voices"}

# ---- loose files: root and From iCloud Drive ----
ROOT_FILES = {
    "claude-haiku-api-key.txt": "02-Security",
    "LinkedIn-Glyphs.glyphs": "04-Creative/02-Work/LinkedIn",
    "LinkedIn-Glyphs-Mobile.glyphs": "04-Creative/02-Work/LinkedIn",
    "typeface-tags-backup-export-24-02-28-152045.typeface-backup": "04-Creative/05-Fonts/Typeface-App",
    "typeface-tags-export-24-02-28-145151.typeface-backup": "04-Creative/05-Fonts/Typeface-App",
    "Illium - Eternity.ogg": "09-Audio/Other",
    "rippling-saha-prep_v2.3_2026-06-10.md.pdf": "01-Documents/04-Career",
    "Outlook/Rippling Interview Prep - Design Systems.pdf": "01-Documents/04-Career",
    # Sean cleared these decks to move (2026-10-12); still never opened
    "UI Consistency Audit Pitch.pptx": "01-Documents/04-Career",
    "ui-consistency-audit-pitch.pptx": "01-Documents/04-Career",
    "rippling-case-study_centric-tables_v2.1_2026-06-10.pptx": "01-Documents/04-Career",
}
ROOT_JUNK = {"fonts.dir", "fonts.scale", "fonts.list", "encodings.dir"}  # X11 font index files
ICLOUD_DIRS = {
    "YWFT": "04-Creative/04-Resources/YWFT",
    "Fonts": "04-Creative/05-Fonts/From-iCloud",
    "mac-cursors": "04-Creative/04-Resources/Cursors/mac-cursors",
    "windows cursors": "04-Creative/04-Resources/Cursors/windows cursors",
    "Zoom": "04-Creative/04-Resources/Zoom Backgrounds/From-iCloud",
    "For Cina Associates": "04-Creative/02-Work/Cina Associates",
    "forsale": "03-Photos/Sales/forsale",
    "mabry-medium-pro-desktop-web": "04-Creative/05-Fonts/From-iCloud/mabry-medium-pro-desktop-web",
}
ICLOUD_RULES = [  # first match wins; matched against the lower-cased file name
    (r"amelia|echo|ct-scan|pah-referral|fertility|genetic|dental|health|pediatric", "01-Documents/01-Medical"),
    (r"escrow|closing|homeowners|refinanc|mortgage|bolero|condo|property|loan.application|room plan|"
     r"home loan|pre-approval|roseville|sworddancer", "01-Documents/03-Housing"),
    (r"tax|w2|1099|statement|chase|loan|invoice|order #|bonus|direct-deposit|pledgebox|cancellation of insurance",
     "01-Documents/02-Financial"),
    (r"focus-|dmv|capitolford|saturn", "01-Documents/06-Vehicles-Legal"),
    (r"estate|renunciation|waiver|marriage|birth certificate|genealogy|family tree|cbp_form|id-fax",
     "01-Documents/05-Family"),
    (r"resume|nda|zuora|dialsource|application|rippling|paterra|edd-", "01-Documents/04-Career"),
    (r"^scan |^printfile", "01-Documents/09-Scans/From-iCloud"),
    (r"^e\d{4}(_\d+)?\.zip$|^t\d{5}-ot\.zip$", "04-Creative/04-Resources/Assets/YWFT/Stock Art"),
    (r"\.(otf|ttf)$", "04-Creative/05-Fonts/From-iCloud"),
    (r"\.(ai|svg|tif)$|ux-?pin|toolabs|modulator|components|uiflow|tokens|design|editor|dot-grid|artboard|frame",
     "04-Creative/04-Resources/From-iCloud"),
    (r"^screen ?shot|^screencapture|\.(heic|jpg|jpeg|png|gif)$", "07-Images/From-iCloud"),
]
PACKAGE_RE = re.compile(r"(^|/)(Links|Document fonts)(/|$)|/files/(assets|mobile)/|/HTML/|_files(/|$)"
                        r"|/LCARS/\d{3}_[^/]+/", re.I)  # numbered LCARS kits carry their own font + licence
NO_STAGE_PREFIX = ("Creative/Reference/Star Trek/12th Fleet",)  # moves whole into Personal/12th Fleet (step F)
LCARS_HOME = "Creative/Reference/Star Trek/LCARS"
LCARS_FOLD = ["Creative/Reference/LCARS", "Images/Wallpapers/Picard LCARS Wallpapers"]
LCARS_FONTS = {"Creative/Reference/LCARS/Tungsten Font": "04-Creative/05-Fonts/Tungsten",
               "Creative/Reference/LCARS/Eurostile Candy": "04-Creative/05-Fonts/Eurostile Candy"}
EMPLOYER_RE = re.compile(r"(?<!ec)(?<!people )(?<!people-)(?<!user-)(?<!user )centric|cpes", re.I)


def load_json(d, n):
    with open(os.path.join(d, n + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def remap(path, renames):
    """Apply ordered (old, new) prefix renames to a path."""
    for old, new in renames:
        if path == old or path.startswith(old + "/"):
            path = new + path[len(old):]
    return path


def main(inv, p2, out):
    os.makedirs(out, exist_ok=True)
    with open(inv, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    by_path = {r["path"]: r for r in rows}
    kids = defaultdict(list)
    for r in rows:
        kids[os.path.dirname(r["path"])].append(r)

    def subtree(p):
        stack, outl = [p], []
        while stack:
            q = stack.pop()
            for k in kids.get(q, []):
                outl.append(k)
                if k["is_dir"] == "y":
                    stack.append(k["path"])
        return outl

    def protected(p):
        """Why a path (or anything under it) must not move on its own, else None."""
        r = by_path.get(p)
        if r is None:
            return None
        items = [r] + (subtree(p) if r["is_dir"] == "y" else [])
        if any(EMPLOYER_RE.search(i["path"]) for i in items):
            return "employer-name"
        if any(i["owner"] not in ("", ME) for i in items):
            return "not-owned"
        if any(i["share_with"] not in ("", DOMAIN_ONLY) for i in items) and not p.startswith(ALLOW_SHARED_STAGE):
            return "shared-beyond-domain"
        return None

    moves = []
    taken = set()  # original paths already covered by an earlier move (self or ancestor)

    def covered(p):
        if re.search("[␀-␿]", p):
            return True  # names with control characters (shown by rclone as ␀-block glyphs) can't be addressed by path; left in place
        if PACKAGE_RE.search(p) or p.startswith(NO_STAGE_PREFIX):
            return True  # packaged layouts keep their copies; 12th Fleet copy moves as one unit
        if p.split("/")[0] in NO_STAGE:
            return True  # on hold: nothing inside is staged or moved individually
        q = p
        while q:
            if q in taken:
                return True
            q = os.path.dirname(q)
        return False

    renames = []  # (old_exec_path, new_exec_path) applied so far

    def add(step, orig, dst, reason, structural=False):
        r = by_path.get(orig, {"id": "", "size": "0", "is_dir": "y", "share_with": ""})
        src = remap(orig, renames)
        flag = protected(orig) if orig in by_path else None
        if structural and flag:
            # folder carried as a unit: direct shares stay on their items; nothing inside is opened
            flag = {"shared-beyond-domain": "contains shared items (direct shares unchanged)",
                    "employer-name": "contains employer-named items (carried, not opened)",
                    "not-owned": "contains items owned by others (carried with folder)"}[flag]
        moves.append({"step": step, "id": r["id"], "kind": "folder" if r["is_dir"] == "y" else "file",
                      "orig_path": orig, "src": src, "dst": dst, "bytes": max(int(r["size"]), 0),
                      "reason": reason, "flag": flag or ""})
        if structural:
            renames.append((src, dst))  # contents ride along; they can still be staged individually later
        else:
            taken.add(orig)

    # Step A/B: structure
    for p in NEW_TOP:
        moves.append({"step": "A-mkdir", "id": "", "kind": "mkdir", "orig_path": "", "src": "", "dst": p,
                      "bytes": 0, "reason": "new top-level folder", "flag": ""})
    for old, new in TOP:
        add("A-top", old, new, "top-level taxonomy", structural=True)
    for d in ["04-Creative/04-Resources/Cursors", "04-Creative/04-Resources/From-iCloud",
              "01-Documents/09-Scans/From-iCloud", "07-Images/From-iCloud"] + \
             [f"01-Documents/{g}" for g in DOC_GROUPS]:
        moves.append({"step": "B-mkdir", "id": "", "kind": "mkdir", "orig_path": "", "src": "", "dst": d,
                      "bytes": 0, "reason": "new category folder", "flag": ""})
    def unmap(path):
        """Exec-time path -> original path, undoing the renames applied so far."""
        for src, dst in reversed(renames):
            if path == dst or path.startswith(dst + "/"):
                path = src + path[len(dst):]
        return path

    # Run artifact (2026-10-12): the two "04-Creative/04-Resources/..." mkdirs above ran before the Resources
    # rename and created an empty stray "04-Resources". Move it aside (only if it holds no files) so the rename can land.
    moves.append({"step": "B-fixup", "id": "", "kind": "folder-if-empty", "orig_path": "",
                  "src": "04-Creative/04-Resources", "dst": f"{REVIEW}/Empty-or-Junk/run-artifacts/04-Creative-04-Resources",
                  "bytes": 0, "reason": "stray empty folder from mis-ordered mkdir (moved only if empty)", "flag": ""})
    for old_exec, new in CREATIVE + DOCS:
        orig = unmap(old_exec)
        if orig in by_path:
            add("B-sub", orig, new, "second-level taxonomy", structural=True)
    for k in kids["Audio"]:
        if k["is_dir"] == "y" and k["name"] not in AUDIO_KEEP:
            add("B-sub", k["path"], remap(k["path"], renames).replace("09-Audio/", "09-Audio/Music/", 1),
                "loose album folder -> Music", structural=True)

    # Step C: duplicates -> 99-Review/Duplicates/<original path>
    held = []
    # Already-executed moves (by original path), so a re-plan never re-stages around them.
    done_orig = set()
    man_p, res_p = os.path.join(out, "..", "drive-moves.csv"), os.path.join(out, "..", "drive-moves-results.csv")
    if os.path.exists(man_p) and os.path.exists(res_p):
        with open(res_p, encoding="utf-8") as fh:
            ok = {r["seq"] for r in csv.DictReader(fh) if r["status"] == "done"}
        with open(man_p, encoding="utf-8") as fh:
            done_rows = [r for r in csv.DictReader(fh) if r["seq"] in ok and r["orig_path"]]
        done_orig = {r["orig_path"] for r in done_rows}
        # anything already staged into 99-Review carries its whole subtree; renames don't (contents still placed)
        taken.update(r["orig_path"] for r in done_rows if r["new_path"].startswith(REVIEW + "/"))

    def stage_tree(path, step, root, reason):
        """Stage a folder; if part of it was already moved out, stage the rest piece by piece."""
        if not any(d.startswith(path + "/") for d in done_orig):
            add(step, path, f"{REVIEW}/{root}/{path}", reason)
            return
        taken.add(path)  # descendants are handled here, never on their own
        for c in kids.get(path, []):
            cp = c["path"]
            if cp in done_orig:
                continue
            if c["is_dir"] == "y" and any(d.startswith(cp + "/") for d in done_orig):
                stage_tree(cp, step, root, reason)
            else:
                add(step, cp, f"{REVIEW}/{root}/{cp}", reason + " (split around an earlier move)")

    # shallowest first: a parent staged before its children carries them, so children never stage alone
    staged_folders = [(s, g["keeper"]) for g in load_json(p2, "folder-dup-groups") for s in g["staged"]]
    staged_folders.sort(key=lambda t: t[0].count("/"))
    for s, keeper in staged_folders:
        if covered(s) or s in done_orig:
            continue
        why = protected(s)
        if why:
            held.append((s, why, "folder duplicate of " + keeper))
            continue
        stage_tree(s, "C-dup-folder", "Duplicates", "exact duplicate tree of " + keeper)
    for g in load_json(p2, "file-dup-groups"):
        for s, _ in g["staged"]:
            if covered(s):
                continue
            why = protected(s)
            if why:
                held.append((s, why, "file duplicate of " + g["keeper"]))
                continue
            add("C-dup-file", s, f"{REVIEW}/Duplicates/{s}", "exact duplicate of " + g["keeper"])

    # Step D: empty folders (whole folder moves; any junk inside travels with it) then loose junk
    empty = set(load_json(p2, "empty-dirs"))
    for p in sorted(empty):
        if os.path.dirname(p) in empty or covered(p) or p.split("/")[0] in NO_STAGE                 or p.startswith(LCARS_HOME + "/"):  # LCARS home is about to receive files (step F)
            continue
        if protected(p):
            held.append((p, protected(p), "empty folder"))
            continue
        add("D-empty", p, f"{REVIEW}/Empty-or-Junk/{p}", "folder holds no real files")
    for path, _id, _size, why in load_json(p2, "junk"):
        if covered(path) or path.split("/")[0] in NO_STAGE:
            continue
        add("D-junk", path, f"{REVIEW}/Empty-or-Junk/{path}", why)
    for n in sorted(ROOT_JUNK):
        if n in by_path and not covered(n):
            add("D-junk", n, f"{REVIEW}/Empty-or-Junk/{n}", "X11 font index file (regenerable)")

    # Step E: loose root files and From iCloud Drive
    for orig, dest in ROOT_FILES.items():
        if orig in by_path and not covered(orig):
            add("E-place", orig, f"{dest}/{os.path.basename(orig)}", "loose file -> home")
    leftovers = []
    for k in kids["From iCloud Drive"]:
        p = k["path"]
        if covered(p):
            continue
        if protected(p):
            held.append((p, protected(p), "iCloud import item"))
            continue
        if k["is_dir"] == "y" and k["name"] in ICLOUD_DIRS:
            dest = ICLOUD_DIRS[k["name"]]
            if k["name"] in ("YWFT", "Fonts"):
                # merge: move each surviving child into the existing canonical tree
                for c in subtree(p):
                    if c["is_dir"] == "n" and not covered(c["path"]) and not protected(c["path"]):
                        add("E-icloud", c["path"], dest + c["path"][len(p):], "import dump -> canonical tree")
                continue
            add("E-icloud", p, dest, "import dump -> canonical home")
            continue
        if k["is_dir"] == "n":
            nm = k["name"].lower()
            dest = next((d for rx, d in ICLOUD_RULES if re.search(rx, nm)), None)
            if dest:
                add("E-icloud", p, f"{dest}/{k['name']}", "import dump -> category (name rule)")
                continue
        leftovers.append(p)

    # Step F: consolidate LCARS into one home and fold the second 12th Fleet tree into Personal
    home_md5 = {r["md5"] for r in rows if r["path"].startswith(LCARS_HOME + "/") and r["md5"]}
    for src_dir, dst_dir in LCARS_FONTS.items():
        if src_dir in by_path and not covered(src_dir):
            add("F-lcars", src_dir, dst_dir, "font family -> Fonts", structural=True)
    for fold in LCARS_FOLD:
        for c in subtree(fold):
            p = c["path"]
            if c["is_dir"] == "y" or covered(p) or any(p.startswith(f + "/") for f in LCARS_FONTS):
                continue
            if c["md5"] and c["md5"] in home_md5:
                add("F-lcars", p, f"{REVIEW}/Duplicates/{p}", "exact duplicate of a file in " + LCARS_HOME)
            else:
                add("F-lcars", p, remap(LCARS_HOME, renames) + p[len(fold):], "LCARS consolidation -> one home")
    for fold in LCARS_FOLD:
        moves.append({"step": "F-lcars", "id": by_path[fold]["id"], "kind": "folder-if-empty", "orig_path": fold,
                      "src": remap(fold, renames), "dst": f"{REVIEW}/Empty-or-Junk/{fold}", "bytes": 0,
                      "reason": "emptied by LCARS consolidation (moved only if no files remain)", "flag": ""})
    d12 = NO_STAGE_PREFIX[0]
    add("F-12th", d12, "04-Creative/03-Personal/12th Fleet/From-Reference-Star-Trek",
        "second 12th Fleet tree -> beside the primary (packages kept intact)", structural=True)

    existing = {remap(r["path"], renames).lower() for r in rows}
    used = set()
    renamed_for_collision = 0
    for m in moves:
        if m["kind"] in ("mkdir", "folder-if-empty") or m["step"] in ("A-top", "B-sub", "F-12th")                 or (m["step"] == "F-lcars" and m["kind"] == "folder" and m["orig_path"] in LCARS_FONTS):
            continue
        d = m["dst"]
        if d.lower() in existing or d.lower() in used:
            stem, ext = os.path.splitext(d) if m["kind"] == "file" else (d, "")
            n = 1
            while True:
                cand = f"{stem} (from {m['orig_path'].split('/')[0]}{'' if n == 1 else ' ' + str(n)}){ext}"
                if cand.lower() not in existing and cand.lower() not in used:
                    break
                n += 1
            m["dst"] = cand
            m["flag"] = (m["flag"] + "; " if m["flag"] else "") + "renamed: name already taken at destination"
            renamed_for_collision += 1
        used.add(m["dst"].lower())

    with open(os.path.join(out, "proposed-moves.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(moves[0].keys()))
        w.writeheader()
        w.writerows(moves)
    stats = {
        "moves_by_step": Counter(m["step"] for m in moves),
        "bytes_by_step": {s: sum(m["bytes"] for m in moves if m["step"] == s) for s in {m["step"] for m in moves}},
        "flagged": Counter(m["flag"] for m in moves if m["flag"]),
        "held": held,
        "icloud_leftovers": leftovers,
        "dst_collisions": [d for d, c in Counter(m["dst"] for m in moves).items() if c > 1],
        "renamed_for_collision": renamed_for_collision,
    }
    with open(os.path.join(out, "plan-stats.json"), "w", encoding="utf-8") as fh:
        json.dump(stats, fh, indent=1)
    print(json.dumps({k: stats[k] for k in ("moves_by_step", "bytes_by_step", "flagged")}, indent=1))
    print("renamed_for_collision", renamed_for_collision, "held", len(held), "icloud leftovers", len(leftovers), "dst collisions", len(stats["dst_collisions"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
