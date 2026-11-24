"""Merge per-file license evidence into a per-family registry and Typeface license tags.

Usage: build_registry.py <license-inventory.csv> <gmail-evidence.csv> <out dir> <typeface backup to merge>
Writes: license-registry.csv (one row per family folder), license-by-file.csv, license-tags.typeface-backup
"""
import collections, csv, json, os, re, sys

inv_p, gmail_p, out_dir, tf_p = sys.argv[1:5]
sq = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())

# Evidence found on Drive outside 05-Fonts (scan of 2026-10-13). pattern matches folder/family/PS name (squashed).
DRIVE = [
    (r"ardelaedge", "Commercial - purchased (desktop)", "confirmed", "YWFT order zip T12338-OT in 04-Resources/Assets/Fonts/Purchased - Licensed/YWFT"),
    (r"rouben", "Commercial - purchased (desktop)", "confirmed", "YWFT order zip T14588-OT in Purchased - Licensed/YWFT"),
    (r"bbstrata", "Commercial - purchased (desktop)", "confirmed", "YWFT order zip T10253-OT in Purchased - Licensed/YWFT"),
    (r"manifold", "Commercial - purchased (desktop)", "confirmed", "YWFT order zips T5335-OT / T5826-OT in Purchased - Licensed/YWFT"),
    (r"^apex", "Commercial - purchased (desktop)", "confirmed", "YWFT order zip T16176-OT in Purchased - Licensed/YWFT"),
    (r"inndam", "Commercial - purchased (desktop)", "confirmed", "YWFT order zip T12113-OT in Purchased - Licensed/YWFT"),
    (r"quick16", "Commercial - purchased (desktop)", "confirmed", "YWFT order zip T0162-OT in Purchased - Licensed/YWFT"),
    (r"tungsten", "Commercial - purchased (desktop)", "confirmed", "MyFonts license 2266 (Monotype EULA) in Purchased - Licensed/MyFonts/Tungsten Font"),
    (r"metropolis", "OFL (SIL Open Font License)", "confirmed", "Metropolis-master in Purchased - Licensed (OFL project)"),
    (r"atkinsonhyperlegible", "Free - foundry license (Braille Institute)", "strong", "Braille Institute download in Purchased - Licensed"),
    (r"abnes", "Commercial - purchased (desktop)", "strong", "Gumroad 177 Studio folder in Purchased - Licensed"),
    (r"bangers", "OFL (SIL Open Font License)", "confirmed", "OFL.txt beside Bangers in 03-Personal/Silicon Valley LAN"),
    (r"avenir(lt)?std", "Commercial - purchased (desktop, 5 computers)", "strong", "Adobe 5-seat EULA in AvenirStd1.zip (09-To-Audit/WORK-LI/GDRIVE-Backup/Personal)"),
    (r"museo(?!moderno)|fontin|delicious|tallys|diavlo|anivers|calluna", "Commercial - purchased (desktop)", "strong", "exljbris Standard License in MyFonts Order M3284470.zip (WORK-LI/GDRIVE-Backup/Personal)"),
    (r"(^|\s)apercu", "Commercial - purchased (desktop + web)", "confirmed", "Colophon desktop and web EULA PDFs in 05-Fonts/Fonts/apercu-*"),
    (r"transducer", "Trial / demo", "confirmed", "JTD_License_Trial.txt in 05-Fonts/JTD_TransducerTRIAL-Full"),
    (r"amazonember", "Restricted - brand font (Amazon guidelines)", "confirmed", "Amazon Ember Licensing Guidelines.pdf in 05-Fonts"),
    (r"sourceserif|sourcesans", "OFL (SIL Open Font License)", "confirmed", "OFL/LICENSE.txt in Source Serif/Sans zips on Drive"),
]

gmail = list(csv.DictReader(open(gmail_p, encoding="utf-8")))
GM = []
for g in gmail:
    prod = re.sub(r"\(.*?\)|\bfree\b|font bundle.*|subscription.*|typeface", "", g["product"], flags=re.I)
    key = sq(prod)
    webonly = bool(re.search(r"web ?fonts?", g["product"], re.I)) or g["license_type"].lower().startswith("web")
    if webonly:
        key = sq(re.sub(r"web ?fonts?", "", prod, flags=re.I))
    if len(key) < 4 or "verify" in (g.get("notes") or "").lower() and g["vendor"].startswith("YouWorkForThem") and g["product"] in ("Data Strings", "Dataism III", "Dataism IV", "Splice"):
        continue
    lt = g["license_type"].lower()
    typ = ("Free - foundry license" if "free" in lt else "Personal use only" if "personal" in lt else
           "Commercial - purchased (web)" if lt.startswith("web") else "Commercial - purchased (desktop)")
    if key.startswith("bangers"):
        continue  # covered by OFL.txt found on Drive
    GM.append((key, webonly, typ, "confirmed",
               f"Gmail: {g['vendor']} {g['order_date']} order {g['order_number'] or 'n/a'}; {g['license_type']}; {g['seats_or_limits']}"
               + (f"; licensee {g['licensee']}" if g.get("licensee") else "")))

HERE = os.path.dirname(os.path.abspath(inv_p))
ACCOUNT, acc_src = {}, {}
acc_p = os.path.join(HERE, "account-evidence.csv")
if os.path.exists(acc_p):
    for a in csv.DictReader(open(acc_p, encoding="utf-8")):
        ACCOUNT[a["postscript_name"]] = (a["license_type"], "confirmed")
        acc_src[a["postscript_name"]] = a["source"]
house_p = os.path.join(HERE, "ywft-house-ps.txt")
YWFT_HOUSE = set(open(house_p, encoding="utf-8").read().split()) if os.path.exists(house_p) else set()

rows = list(csv.DictReader(open(inv_p, encoding="utf-8")))
by_file = []
for r in rows:
    top = r["path"].split("/")[0]
    hay = " ".join(sq(x) for x in (top, r["family"], r["postscript_name"]))
    lic, conf, srcs = r["license_type"], None, [r["evidence"]]
    conf = {"embedded license text": "strong", "license file in folder": "confirmed", "EULA file in folder": "confirmed",
            "license URL/description in font": "inferred", "copyright notice only": "inferred", "no license evidence": "unknown"}[r["evidence"]]
    for pat, typ, c, src in DRIVE:
        if re.search(pat, hay):
            lic, conf = typ, c
            srcs.append("Drive: " + src)
            break
    words = hay.split()
    is_web = "/web/" in r["path"].lower() or r["path"].lower().endswith((".woff", ".woff2"))
    for key, webonly, typ, c, src in sorted(GM, key=lambda g: g[1]):
        if webonly and not is_web:
            continue
        base = re.sub(r"(regular|reg|pro|plus|black|bold|otf|ttf)+$", "", key)
        if key and (key in words or (len(base) >= 5 and any(w.startswith(base) and len(w) - len(base) <= 4 for w in words))):
            if not lic.startswith(("Trial", "Restricted")):
                lic = typ
            conf = "confirmed"
            srcs.append(src)
    # exact PostScript-name match against fonts downloaded from the foundry accounts (strongest evidence)
    acc = ACCOUNT.get(r["postscript_name"])
    if acc:
        lic, conf = acc
        srcs.append(acc_src[r["postscript_name"]])
    flags = []
    if r["postscript_name"] in YWFT_HOUSE:
        flags.append("YWFT house font (not in YWFT account)")
    if r["embedding"] == "Restricted":
        flags.append("no embedding")
    if "/web/" in r["path"] or r["path"].lower().endswith((".woff", ".woff2")):
        flags.append("web file")
    if re.search(r"personal", lic, re.I):
        flags.append("personal use only")
    if re.search(r"^(Lin|LinkedIn|Proofpoint|Intuit|Zuora|AvenirNext forINTUIT)", top) or "forintuit" in sq(top):
        flags.append("possibly employer/client-licensed")
    by_file.append(dict(r, license_type=lic, confidence=conf, sources=" | ".join(s for s in srcs if s), flags=", ".join(flags)))

os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "license-by-file.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(by_file[0].keys()))
    w.writeheader(); w.writerows(by_file)

fam = collections.defaultdict(list)
for r in by_file:
    fam[r["path"].split("/")[0]].append(r)
RANK = {"confirmed": 0, "strong": 1, "inferred": 2, "unknown": 3}
reg = []
for top, rs in sorted(fam.items(), key=lambda kv: kv[0].lower()):
    types = collections.Counter(r["license_type"] for r in rs)
    best = min(rs, key=lambda r: RANK[r["confidence"]])
    srcs = sorted({s for r in rs for s in r["sources"].split(" | ") if s.startswith(("Drive:", "Gmail:"))})
    reg.append({"family_folder": top, "files": len(rs), "license_type": types.most_common(1)[0][0],
                "mixed_types": "; ".join(f"{k} ({v})" for k, v in types.most_common()[1:]),
                "confidence": best["confidence"], "foundry": next((r["foundry"] for r in rs if r["foundry"]), ""),
                "license_url": next((r["license_url"] for r in rs if r["license_url"]), ""),
                "evidence": " | ".join(srcs) or best["sources"],
                "flags": ", ".join(sorted({f for r in rs for f in r["flags"].split(", ") if f})),
                "license_docs_in_folder": rs[0]["license_docs_in_folder"]})
with open(os.path.join(out_dir, "license-registry.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(reg[0].keys()))
    w.writeheader(); w.writerows(reg)

# Typeface tags: "License/<type>" + "License/Confidence/<level>" + flags, merged into the user's latest backup
TAG = lambda t: "License/" + re.sub(r"\s*\(.*?\)", "", t).replace("/", "-").strip()
tags = collections.defaultdict(set)
for r in by_file:
    ps = r["postscript_name"]
    if not ps:
        continue
    tags[TAG(r["license_type"])].add(ps)
    tags["License/Confidence/" + r["confidence"].title()].add(ps)
    for f in filter(None, r["flags"].split(", ")):
        tags["License/Flag/" + f[0].upper() + f[1:]].add(ps)
tf = json.load(open(tf_p, encoding="utf-8"))
tf["tags"] = [t for t in tf["tags"] if not t["tag"]["name"].startswith("License")]
tf["tags"].append({"tag": {"name": "License"}, "fonts": []})
for name in sorted(tags):
    tf["tags"].append({"tag": {"name": name}, "fonts": sorted(tags[name])})
tf["locations"] = [l.replace("/My Drive/Creative/Fonts", "/My Drive/04-Creative/05-Fonts") for l in tf["locations"]]
json.dump(tf, open(os.path.join(out_dir, "license-tags.typeface-backup"), "w", encoding="utf-8"), ensure_ascii=False)

print("families:", len(reg), "files:", len(by_file))
print("by type:", collections.Counter(r["license_type"] for r in reg).most_common())
print("by confidence:", collections.Counter(r["confidence"] for r in reg).most_common())
print("tags:", {k: len(v) for k, v in sorted(tags.items())})
