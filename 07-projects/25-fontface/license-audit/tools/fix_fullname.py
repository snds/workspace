"""Fill missing full name (nameID 4) and, if also missing, PostScript name (nameID 6).

Usage: fix_fullname.py <audit.json> <local root> <out root> <skip-ids file> <report.csv>
Only the name table is rewritten; every other table is copied byte-for-byte (verified after save).
"""
import csv, json, os, re, sys
from fontTools.ttLib import TTFont

audit, root, out_root, skipf, report = sys.argv[1:6]
a = json.load(open(audit, encoding="utf-8"))
skip = set(open(skipf).read().split())
need = {i["path"] for k in ("missing full name (nameID 4)", "missing PostScript name (nameID 6)") for i in a["issues"].get(k, [])}
recs = {r["path"]: r for r in a["records"]}
BAD = re.compile(r"[�\x00-\x1f]")


def clean(s):
    return (s or "").strip()


REGULARISH = {"regular", "roman", "plain", "normal", "book"}


def words(s):
    """'BoldItalicSCExpert' -> ['Bold', 'Italic', 'SC', 'Expert']"""
    return re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+", s)


def pick_full(ps, fam, cff_full, composed):
    """Choose a full name that keeps every style word present in the PostScript name."""
    left, _, style = ps.partition("-")
    style_words = [w for w in words(style) if w.lower() not in REGULARISH]
    squash = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    base = fam if fam and squash(fam) == squash(left) else left
    derived = base if not style_words else f"{base} {' '.join(style_words)}"
    if cff_full and " " in cff_full and not BAD.search(cff_full) and squash(cff_full) != squash(ps):
        if all(w.lower() in cff_full.lower() for w in style_words):
            return cff_full, "cff"
    if style or not composed:
        return derived, "postscript"
    # no hyphen: 'CommerceLean' with family 'Commerce' -> 'Commerce Lean'
    if fam and squash(ps).startswith(squash(fam)) and len(squash(ps)) > len(squash(fam)):
        n, i = len(squash(fam)), 0
        while n and i < len(ps):
            n -= ps[i].isalnum()
            i += 1
        rest = [w for w in words(ps[i:]) if w.lower() not in REGULARISH]
        if rest:
            return f"{fam} {' '.join(rest)}", "postscript"
    if cff_full and not BAD.search(cff_full):
        return cff_full, "cff"
    # converted Type 1 fonts often carry a placeholder style ("Medium", "Normal"); keep it only if the PS name agrees
    tail = composed[len(fam):].strip() if composed.startswith(fam) else ""
    if tail and not all(w.lower() in ps.lower() for w in tail.split()):
        return fam, "family (placeholder style dropped)"
    return composed, "composed"


rows = []
for path in sorted(need):
    r = recs.get(path)
    if not r or r["id"] in skip or path.lower().endswith(".ttc"):
        rows.append([path, r and r["id"], "skipped", "", ""])
        continue
    src = os.path.join(root, path)
    probe = TTFont(src)
    cff_full = cff_ps = ""
    if "CFF " in probe:
        cff = probe["CFF "].cff
        cff_ps = clean(cff.fontNames[0])
        cff_full = clean(getattr(cff.topDictIndex[0], "FullName", ""))
    n0 = probe["name"]
    fam = clean(r.get("n16")) or clean(r.get("n1"))
    sty = clean(r.get("n17")) or clean(r.get("n2"))
    composed = fam if sty.lower() in ("", "regular") else f"{fam} {sty}"
    full = clean(r.get("n4"))
    ps = clean(r.get("n6"))
    new = {}
    if not ps:
        ps = cff_ps or (re.sub(r"[^A-Za-z0-9]", "", fam) + ("" if sty.lower() in ("", "regular") else "-" + re.sub(r"[^A-Za-z0-9]", "", sty)))
        new[6] = ps[:63]
    if not full:
        full, source = pick_full(ps, fam, cff_full, composed)
        new[4] = full
        r["source"] = source
    if not new or not full.strip():
        rows.append([path, r["id"], "no-change", "", ""])
        continue
    f = TTFont(src, lazy=True, recalcTimestamp=False)
    name = f["name"]
    plats = {(x.platformID, x.platEncID, x.langID) for x in name.names if x.nameID == 1} or {(3, 1, 0x409)}
    for nid, val in new.items():
        name.removeNames(nameID=nid)
        for p in plats:
            if p[0] == 1:
                name.setName(val, nid, 1, 0, 0)
            elif p[0] == 3:
                name.setName(val, nid, 3, p[1], p[2])
    out = os.path.join(out_root, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    f.save(out)
    a_, b_ = TTFont(src), TTFont(out)
    changed = [t for t in a_.keys() if t not in ("name", "head", "GlyphOrder") and a_.getTableData(t) != b_.getTableData(t)]
    if changed:
        os.remove(out)
        rows.append([path, r["id"], "aborted: other tables changed " + ",".join(changed), "", ""])
        continue
    rows.append([path, r["id"], "fixed", new.get(4, ""), new.get(6, ""), r.get("source", "")])

with open(report, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["path", "file_id", "result", "new_full_name", "new_postscript_name", "full_name_source"])
    w.writerows(rows)
from collections import Counter
print(Counter(x[2].split(":")[0] for x in rows))
