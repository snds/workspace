"""Plan copying iCloud Drive files into the Google Drive taxonomy. Read-only; writes a CSV plan.

Copies, never moves: iCloud originals stay put. Rules:
  - skip: app containers, empty files, OS junk, files already in Google Drive (same MD5 + size)
  - one copy per content inside iCloud (internal duplicates collapse)
  - YWFT packs: copy the .zip only (Google Drive keeps stock packs zipped); extracted folder stays in iCloud
  - destination by first matching name rule; no match -> not copied, listed for Sean
  - if the destination name exists in Google Drive with other content -> add " (iCloud)" suffix, flag it

Usage:
    python -I tools/icloud_plan.py icloud/icloud-drive-inventory.csv phase5/final/drive-inventory.csv icloud
"""
import csv
import os
import re
import sys
from collections import defaultdict

APP_DIRS = ("3L68KQB4HG~", "3N3RG282KZ~", "com~apple~", "iCloud~com~")
JUNK = {"desktop.ini", ".localized", ".ds_store", "thumbs.db", ".documents"}
YWFT = re.compile(r"^E\d{5}(_\d+)?$")  # stock-pack ids; ASUS manuals look like E19233_ROG_... and don't match
R = [  # (regex on lower-cased file name, Google Drive destination folder)
    (r"femdom|scene2\.mov|^video\.zip$|yamatogawa|plum lingerie|\[newmen\]", "12-Adult/From-iCloud"),
    (r"testresults|std-panel|goldpanel|ph-eval|fertility", "01-Documents/01-Medical"),
    (r"heather-", "01-Documents/06-Vehicles-Legal/Heather"),
    (r"focus-|capitolford|pgrinsurance|proof_of_insurance|saturn-sale", "01-Documents/06-Vehicles-Legal"),
    (r"escrow|closing|appraisal|refinance|loan application|home loan|pre-approval|palo verde|condo tax"
     r"|humanscale|fedex-steelcase|bror-|bludot", "01-Documents/03-Housing"),
    (r"1099|chase-statement|billing summary|raymond-james|cancellation of insurance|direct-deposit"
     r"|ipg-check|claude-ai_receipt|carta\.com|zing_report|packing-slip", "01-Documents/02-Financial"),
    (r"resume|mbo|background-check|shift-nda|zuora|dialsource|edd-resea|lisasands-application"
     r"|verification-08162017|kiteworks|meridian|neria", "01-Documents/04-Career"),
    (r"estate-waiver|renunciation|family tree|genealogy|sean-id-fax", "01-Documents/05-Family"),
    (r"pf chang|recipe", "01-Documents/07-Personal/Recipes"),
    (r"muir ?woods|pumpkinfarm|tahoetastings|aloft-hotel|^barcode_", "01-Documents/07-Personal/Travel"),
    (r"^scan |^note 20", "01-Documents/09-Scans/From-iCloud"),
    (r"_um_v\d|_em_v\d|manual|product_sheet", "11-Tech/Hardware-Drivers/Manuals"),
    (r"bobiverse|complete-guide-to-building-skill", "01-Documents/07-Personal/Books"),
    (r"drwho\.mp3", "09-Audio/Other"),
    (r"star-trek", "04-Creative/06-Reference/Star Trek"),
    (r"^littlepuckpls_", "07-Images/From-iCloud/littlepuckpls"),
    (r"\.mp4$", "08-Videos/From-iCloud"),
]
POSSIBLE_EMPLOYER = re.compile(r"mbo|meridian|kiteworks|neria|tslots", re.I)


def main(inv, gd_inv, out):
    rows = list(csv.DictReader(open(inv, encoding="utf-8")))
    gd_paths = {r["path"].lower() for r in csv.DictReader(open(gd_inv, encoding="utf-8"))}
    dirs = {os.path.dirname(r["path"]) for r in rows}
    seen, plan, left = set(), [], []
    zips = [r for r in rows if r["ext"] == ".zip"]
    # prefer the Migration copy of a duplicated file (it is the newer, deliberate copy from the phone)
    rows.sort(key=lambda r: (not r["path"].startswith("Migration to icloud/"), r["path"]))
    for r in rows:
        p, n, size = r["path"], r["name"], int(r["size"])
        stem = os.path.splitext(n)[0]
        if p.startswith(APP_DIRS) or n.lower() in JUNK or size == 0 or "/." in "/" + p:
            continue
        parts = p.split("/")
        if len(parts) > 2 and any(r2["path"] == "/".join(parts[:2]) + ".zip" for r2 in zips):
            continue  # file inside a folder that sits beside its own .zip; the zip is what gets copied
        if int(r["in_gdrive"]):
            continue
        key = (r["md5"], size) if r["md5"] else ("pending", p)
        if key in seen:
            continue
        seen.add(key)
        if YWFT.match(stem) and r["ext"] == ".zip":
            dest = "04-Creative/04-Resources/Assets/YWFT/Stock Art"
        else:
            dest = next((d for rx, d in R if re.search(rx, n.lower())), None)
            if dest is None and len(parts) > 2 and not YWFT.match(parts[1]):
                dest = None  # folders like BluDot handled by name rule above; others left
        if dest is None:
            left.append(p)
            continue
        dst = f"{dest}/{n}"
        flag = []
        if dst.lower() in gd_paths:
            s, e = os.path.splitext(dst)
            dst = f"{s} (iCloud){e}"
            flag.append("same name in Google Drive, different content")
        if r["local"] == "n":
            flag.append("still downloading; hash pending")
        if POSSIBLE_EMPLOYER.search(n):
            flag.append("possible employer material (name only, not opened)")
        if parts[0] == "Migration to icloud" and len(parts) > 2:
            dst = f"{dest}/{'/'.join(parts[1:])}"  # keep sub-folder structure (e.g. BluDot downloads)
        plan.append({"src": p, "dst": dst, "size": size, "md5": r["md5"], "flag": "; ".join(flag)})
    with open(os.path.join(out, "icloud-copy-plan.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["src", "dst", "size", "md5", "flag"])
        w.writeheader()
        w.writerows(plan)
    with open(os.path.join(out, "icloud-not-copied.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(left) + "\n")
    print(f"copy {len(plan)} files {sum(x['size'] for x in plan) / 1e9:.2f} GB | not matched {len(left)}")
    by = defaultdict(lambda: [0, 0])
    for x in plan:
        d = x["dst"].rsplit("/", 1)[0] if x["dst"].count("/") < 5 else "/".join(x["dst"].split("/")[:4])
        by[d][0] += 1
        by[d][1] += x["size"]
    for d, (c, b) in sorted(by.items(), key=lambda t: -t[1][1]):
        print(f"  {b / 1e6:9.1f} MB {c:4d}  {d}")
    print("flags:", sum(1 for x in plan if x["flag"]))
    for x in plan:
        if x["flag"]:
            print("   ", x["src"][-60:], "->", x["dst"][-50:], "|", x["flag"])
    print("not matched:", left)


if __name__ == "__main__":
    main(*sys.argv[1:4])
