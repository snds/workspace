"""First-pass license classification from evidence inside each font + license docs beside it.
Usage: license_inventory.py <audit.json> <listing psi> <out.csv>"""
import collections, csv, json, os, re, sys

audit, listing, outp = sys.argv[1:4]
a = json.load(open(audit, encoding="utf-8"))
docs = collections.defaultdict(list)
for line in open(listing, encoding="utf-8"):
    p = line.split("|")[0]
    if re.search(r"(licen[cs]e|eula|ofl|readme|terms)[^/]*$", p, re.I) and not p.lower().endswith((".otf", ".ttf", ".woff", ".woff2")):
        docs[p.split("/")[0]].append(p)

RULES = [  # (license type, regex over copyright + license desc + license URL)
    ("OFL (SIL Open Font License)", r"open font license|scripts\.sil\.org/ofl|openfontlicense|\bofl\b"),
    ("Apache 2.0", r"apache license|apache\.org/licenses"),
    ("Ubuntu Font License", r"ubuntu font licen"),
    ("GPL / LGPL", r"\bgnu (lesser )?general public|\bgpl\b"),
    ("Creative Commons", r"creative ?commons|creativecommons\.org"),
    ("Public domain", r"public domain"),
    ("Web only (desktop use prohibited)", r"desktop use is (strictly )?prohibited"),
    ("Trial / demo", r"\btrial\b|\bdemo\b|evaluation"),
    ("Personal / non-commercial use", r"personal[ -]?use|non[- ]?commercial|for personal"),
    ("Freeware (author terms)", r"freeware|free for (all|commercial)|100% free"),
]
FOUNDRY = [
    ("Monotype / Linotype / ITC", r"monotype|linotype|\bitc\b|international typeface corp"),
    ("Adobe", r"adobe systems|adobe\b"),
    ("Hoefler&Co / H&FJ", r"hoefler|typography\.com"),
    ("Commercial Type", r"commercial type"),
    ("Font Bureau", r"font bureau"),
    ("ParaType", r"paratype"),
    ("URW", r"\burw\b"),
    ("Bitstream", r"bitstream"),
    ("YouWorkForThem", r"ywft|youworkforthem"),
    ("Colophon", r"colophon"),
    ("Berkeley Graphics", r"berkeley graphics"),
    ("Apple", r"apple inc|apple computer"),
    ("Microsoft", r"microsoft"),
    ("Google", r"google"),
    ("IBM", r"\bibm\b"),
    ("Amazon", r"amazon"),
]
rows, counts = [], collections.Counter()
for r in a["records"]:
    ev = " ".join(filter(None, [r.get("n0"), r.get("n13"), r.get("n14"), r["path"]])).lower()
    top = r["path"].split("/")[0]
    side = " ".join(docs.get(top, [])).lower()
    lic = next((name for name, rx in RULES if re.search(rx, ev)), None)
    basis = "embedded license text" if lic else ""
    if not lic and re.search(r"ofl|open font license", side):
        lic, basis = "OFL (SIL Open Font License)", "license file in folder"
    if not lic and re.search(r"eula|end user license", side):
        lic, basis = "Commercial EULA (document on file)", "EULA file in folder"
    foundry = next((name for name, rx in FOUNDRY if re.search(rx, ev)), "")
    if not lic:
        if r.get("n14") or r.get("n13"):
            lic, basis = "Commercial (foundry EULA referenced in font)", "license URL/description in font"
        elif foundry:
            lic, basis = "Commercial (copyright holder known, terms not on file)", "copyright notice only"
        else:
            lic, basis = "Unknown", "no license evidence"
    counts[lic] += 1
    fs = r.get("fsType")
    emb = {0: "Installable", 2: "Restricted", 4: "Preview & Print", 8: "Editable"}.get((fs or 0) & 0xF, "Mixed") if fs is not None else ""
    rows.append([r["path"], r["id"], r.get("n1") or "", r.get("n6") or "", lic, basis, foundry,
                 emb, (r.get("n14") or "").strip(), (r.get("n0") or "").strip()[:200], " | ".join(docs.get(top, []))])
with open(outp, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["path", "file_id", "family", "postscript_name", "license_type", "evidence", "foundry",
                "embedding", "license_url", "copyright", "license_docs_in_folder"])
    w.writerows(rows)
for k, v in counts.most_common():
    print(f"{v:>6}  {k}")
urls = collections.Counter(re.sub(r"^https?://(www\.)?", "", x[8]).split("/")[0].lower() for x in rows if x[8])
print("license URL domains:", urls.most_common(15))
print("embedding:", collections.Counter(x[7] for x in rows).most_common())
