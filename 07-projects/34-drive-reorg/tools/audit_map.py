"""Plan (read-only) mapping 04-Creative/09-To-Audit/WORK-LI folders onto LinkedIn project groups.

Units: the project-level folders inside each backup (e.g. GDRIVE-Backup/Personal/01 - MarCom/<unit>,
UED Internal Apps/<unit>, 05_DaVinci/<unit>, !Work/<unit>, Downloads Backup/<unit>, Invision Backup/<unit>).
Evidence per unit:
  - keywords in folder and file names that match a project group
  - round-1 duplicate log: audit files that were byte-identical to a file in 02-Work/LinkedIn/<project>
  - same file name (different content) present in a LinkedIn project = likely another version
Writes assess/audit-map.csv and prints a summary.

Usage:
    python -I tools/audit_map.py assess/drive.json drive-moves.csv assess/audit-map.csv
"""
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

A = "04-Creative/09-To-Audit/WORK-LI/"
LI = "04-Creative/02-Work/LinkedIn/"
GROUPS = [  # (group folder, keyword regex)
    ("01-Design-System", r"davinci|da vinci|art ?deco|shift|glyph|icon ?font|style ?guide|components?|ux ?principles|spec"),
    ("02-Internal-Apps", r"internal apps|raptor|merlin|nuage|xlnt|inspector|plato|dataman|\bowl\b|spectrometer|glass|"
                         r"hirein|office hours|ued|pysm|tester|offline"),
    ("03-Marketing", r"marcom|market|campaign|inversion|sparkle|rotator|talent ?finder|talentjobs|jobs seo|seo|ads?\b|"
                     r"company pages?|career page|zombie|influencer|newsletter|email|banner|landing"),
    ("04-Premium", r"premium"),
    ("05-Newsdesk", r"newsdesk|pulitzer"),
    ("06-Prototypes", r"responsive hack|proto|invision|prototype|hack"),
    ("07-Brand-and-Swag", r"brand|logo|shirt|swag|palette|in-n-out|ump|iad"),
    ("08-Process-and-Resources", r"process|resources?|assets?|notes|templates?|textures|stock|photos?|fonts?"),
]
DUMP = r"!dump|dump|downloads backup|in progress|misc|untitled|new folder"


def unit_of(path):
    rel = path[len(A):].split("/")
    if rel[0] == "GDRIVE-Backup":
        if len(rel) > 2 and rel[1] == "Personal":
            return "/".join(rel[:4]) if len(rel) > 4 else "/".join(rel[:3])
        return "/".join(rel[:3]) if len(rel) > 3 else "/".join(rel[:2])
    return "/".join(rel[:2]) if len(rel) > 2 else rel[0]


def li_project(path):
    rel = path[len(LI):].split("/")
    return rel[0] if len(rel) > 1 else "(loose files)"


def main(listing, manifest, out):
    xs = json.load(open(listing, encoding="utf-8"))
    audit = [x for x in xs if not x["IsDir"] and x["Path"].startswith(A)]
    li = [x for x in xs if not x["IsDir"] and x["Path"].startswith(LI)]
    li_names = defaultdict(set)
    for x in li:
        li_names[x["Name"].casefold()].add(li_project(x["Path"]))
    units = defaultdict(list)
    for x in audit:
        units[unit_of(x["Path"])].append(x)
    # round-1 duplicate evidence: audit-original paths staged as duplicates of LinkedIn keepers, and vice versa
    dup = defaultdict(Counter)
    for r in csv.DictReader(open(manifest, encoding="utf-8")):
        o, why = r["orig_path"], r["reason"]
        m = re.search(r"exact duplicate(?: tree)? of (.+)$", why)
        if not m:
            continue
        keeper = m.group(1)
        pairs = [(o, keeper), (keeper, o)]
        for a, b in pairs:
            if a.startswith("Creative/00 - To Audit/WORK-LI/") and b.startswith("Creative/Work/LinkedIn/"):
                u = unit_of("04-Creative/09-To-Audit/WORK-LI/" + a[len("Creative/00 - To Audit/WORK-LI/"):])
                dup[u][li_project(LI + b[len("Creative/Work/LinkedIn/"):])] += 1
    rows = []
    for u, fs in units.items():
        text = (u + " " + " ".join(f["Name"] for f in fs[:400])).lower()
        kw = Counter()
        for g, rx in GROUPS:
            kw[g] = len(re.findall(rx, u.lower())) * 5 + min(len(re.findall(rx, text)), 20)
        names = Counter()
        for f in fs:
            for p in li_names.get(f["Name"].casefold(), ()):
                names[p] += 1
        best_g, score = kw.most_common(1)[0]
        li_hit = (dup[u].most_common(1) or names.most_common(1) or [("", 0)])[0]
        dumpish = bool(re.search(DUMP, u.lower()))
        if dumpish and score < 10:
            proposal, conf = "09-Unsorted (dump: needs file-level sort)", "low"
        elif score >= 10 or li_hit[1] >= 3:
            proposal, conf = best_g, "high" if (score >= 10 and li_hit[1]) or score >= 20 else "medium"
        elif score > 0:
            proposal, conf = best_g, "low"
        else:
            proposal, conf = "09-Unsorted", "none"
        rows.append({"unit": u, "files": len(fs), "GB": round(sum(max(f["Size"], 0) for f in fs) / 1e9, 2),
                     "proposed_group": proposal, "confidence": conf,
                     "keyword_scores": "; ".join(f"{g}:{s}" for g, s in kw.most_common(3) if s),
                     "linked_li_project": li_hit[0], "evidence_count": li_hit[1],
                     "evidence_type": "identical files" if dup[u] else ("same file names" if names else ""),
                     "sample_files": " | ".join(f["Name"] for f in fs[:4])})
    rows.sort(key=lambda r: (r["proposed_group"], -r["GB"]))
    w = csv.DictWriter(open(out, "w", newline="", encoding="utf-8"), fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
    print(f"units: {len(rows)} ({sum(r['files'] for r in rows)} files, {sum(r['GB'] for r in rows):.1f} GB)")
    agg = defaultdict(lambda: [0, 0, 0.0, Counter()])
    for r in rows:
        a = agg[r["proposed_group"]]
        a[0] += 1
        a[1] += r["files"]
        a[2] += r["GB"]
        a[3][r["confidence"]] += 1
    for g, (n, f, gb, c) in sorted(agg.items()):
        print(f"  {g:44s} {n:4d} units {f:5d} files {gb:6.2f} GB  {dict(c)}")
    print("units with LinkedIn-project evidence:", sum(1 for r in rows if r["evidence_count"]))


if __name__ == "__main__":
    main(*sys.argv[1:4])
