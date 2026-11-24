"""Read-only health audit of a font tree. Usage: audit.py <listing psi file> <local root> <pfb root> <out.json>"""
import collections, hashlib, json, os, re, struct, sys
from multiprocessing import Pool
from fontTools.ttLib import TTFont, TTCollection
from fontTools.t1Lib import T1Font

PREFIX = "G:/My Drive/04-Creative/05-Fonts/"
FONT = (".otf", ".ttf", ".ttc", ".woff", ".woff2")
GARBLE = re.compile(r"[\ufffd\u00f8\x00-\x1f]|^\W*$")
ROOT = PFBROOT = None


def nm(n, i):
    for key in ((3, 1, 0x409), (3, 10, 0x409), (1, 0, 0)):
        r = n.getName(i, *key)
        if r:
            try:
                return r.toUnicode()
            except Exception:
                return None
    return None


def check(item):
    path, size, fid = item
    out = []
    flag = lambda kind, p, detail="": out.append((kind, p, detail))
    ext = os.path.splitext(path.lower())[1]
    rec = {"path": path, "id": fid, "size": size}
    local = os.path.join(ROOT, path)
    if size == 0:
        flag("zero-byte file", path)
        return rec, out
    if not os.path.exists(local):
        flag("not in local snapshot (skipped)", path)
        return rec, out
    data = open(local, "rb").read()
    rec["md5"] = hashlib.md5(data).hexdigest()
    try:
        f = TTCollection(local, lazy=True).fonts[0] if ext == ".ttc" else TTFont(local, lazy=True)
        for t in ("head", "name", "OS/2", "cmap", "maxp", "hhea", "post"):
            if t in f:
                f[t]
    except Exception as e:
        flag("unreadable/corrupt", path, f"{type(e).__name__}: {e}"[:160])
        return rec, out
    sfnt = data[:4]
    if ext == ".ttf" and sfnt == b"OTTO":
        flag("extension mismatch (.ttf holds CFF/OpenType data)", path)
    if ext == ".otf" and sfnt == b"\x00\x01\x00\x00":
        flag("extension mismatch (.otf holds TrueType data)", path)
    if ext in (".otf", ".ttf") and sfnt in (b"OTTO", b"\x00\x01\x00\x00", b"true"):
        try:
            nt = struct.unpack(">H", data[4:6])[0]
            bad = []
            for k in range(nt):
                tag, cs, off, ln = struct.unpack(">4sIII", data[12 + 16 * k: 28 + 16 * k])
                if off + ln > len(data):
                    bad.append(tag.decode("latin-1") + "(truncated)")
                    continue
                if tag == b"head":
                    continue
                blk = data[off:off + ln] + b"\0" * ((4 - ln % 4) % 4)
                if sum(struct.unpack(f">{len(blk) // 4}I", blk)) & 0xFFFFFFFF != cs:
                    bad.append(tag.decode("latin-1"))
            if any("truncated" in b for b in bad):
                flag("truncated tables (corrupt)", path, ",".join(bad))
            elif bad:
                flag("table checksum mismatch (edited without recalculation; usually harmless)", path, ",".join(bad))
        except Exception:
            pass
    if "name" not in f:
        flag("no name table", path)
        return rec, out
    n = f["name"]
    v = {i: nm(n, i) for i in (0, 1, 2, 3, 4, 6, 13, 14, 16, 17)}
    rec.update({f"n{i}": v[i] for i in v})
    rec["cff"] = "CFF " in f or "CFF2" in f
    rec["variable"] = "fvar" in f
    for i, label in ((1, "family"), (2, "style"), (4, "full name"), (6, "PostScript name")):
        if not (v[i] or "").strip():
            flag(f"missing {label} (nameID {i})", path)
        elif GARBLE.search(v[i]):
            flag(f"garbled {label} (nameID {i})", path, v[i])
    win1, mac1 = n.getName(1, 3, 1, 0x409), n.getName(1, 1, 0, 0)
    try:
        if win1 and mac1 and win1.toUnicode().strip() and mac1.toUnicode().strip() and win1.toUnicode().strip() != mac1.toUnicode().strip():
            flag("Mac/Windows family names differ", path, f"{mac1.toUnicode()!r} vs {win1.toUnicode()!r}")
    except Exception:
        pass
    ps = v[6] or ""
    if ps and (len(ps) > 63 or re.search(r"[\s\[\](){}<>/%]", ps)):
        flag("invalid PostScript name (spaces/brackets or >63 chars)", path, ps)
    if re.search(r"^(untitled|font|new font|unnamed|regular)$", (v[1] or "").strip(), re.I):
        flag("generic family name", path, v[1])
    os2 = f["OS/2"] if "OS/2" in f else None
    if os2 is None:
        flag("no OS/2 table (Windows may refuse to install)", path)
    else:
        rec.update(fsType=os2.fsType, weight=os2.usWeightClass, vendor=str(os2.achVendID).strip())
        if not 1 <= os2.usWeightClass <= 1000:
            flag("weight class out of range", path, str(os2.usWeightClass))
        elif os2.usWeightClass < 100:
            flag("legacy weight class <100", path, str(os2.usWeightClass))
        st = (v[2] or "").lower()
        if st in ("regular", "bold", "italic", "bold italic"):
            bold_s, ital_s = "bold" in st, "italic" in st
            bold_f, ital_f = bool(os2.fsSelection & 0x20), bool(os2.fsSelection & 0x01)
            if bold_s != bold_f or ital_s != ital_f:
                flag("style flags contradict style name (Bold/Italic linking)", path,
                     f"style={v[2]!r} bold-flag={bold_f} italic-flag={ital_f}")
        if os2.fsType & 0x000F == 2:
            flag("embedding: Restricted License (fsType 2), cannot embed in PDFs/docs", path)
    try:
        ok = "cmap" in f and f.getBestCmap()
    except Exception:
        ok = False
    if not ok:
        flag("no Unicode cmap (symbol/legacy encoding)", path)
    blob = " ".join(filter(None, [path, v[1], v[4], v[0], v[13]])).lower()
    if re.search(r"\b(trial|demo)\b", blob):
        flag("trial/demo font", path)
    if re.search(r"personal[ -]?use|non[- ]?commercial|for personal", blob):
        flag("personal/non-commercial-use font", path)
    if re.search(r"desktop use is (strictly )?prohibited|web ?font only|webfont", " ".join(filter(None, [v[0], v[4], v[13]])).lower()):
        flag("web-only font (license text forbids desktop use)", path)
    if ext in (".woff", ".woff2") and "/desktop/" in path:
        flag("webfont in a desktop folder", path)
    if "fvar" in f and "STAT" not in f:
        flag("variable font missing STAT table", path)
    return rec, out


def t1check(p):
    try:
        t = T1Font(os.path.join(PFBROOT, p), encoding="latin-1")
        t.parse()
        return p, t["FontName"], None
    except Exception as e:
        return p, None, str(e)[:100]


def init(root, pfbroot):
    global ROOT, PFBROOT
    ROOT, PFBROOT = root, pfbroot


if __name__ == "__main__":
    listing, root, pfbroot, outp = sys.argv[1:5]
    files = []
    for line in open(listing, encoding="utf-8"):
        p, s, i = line.rstrip("\n").split("|")
        files.append((p, int(s), i))
    issues = collections.defaultdict(list)

    def flag(kind, path, detail=""):
        issues[kind].append({"path": path, "detail": detail})

    for path, size, fid in files:
        base = os.path.basename(path)
        if len(PREFIX + path) > 259:
            flag("path too long for Windows (>259 chars via G:)", path, f"{len(PREFIX + path)} chars")
        if base.startswith("._") or base in (".DS_Store", "Thumbs.db", "desktop.ini"):
            flag("junk/OS metadata file", path)
        if base != base.strip() or "  " in base:
            flag("filename has double/leading/trailing spaces", path)
    fonts = [x for x in files if os.path.splitext(x[0].lower())[1] in FONT]
    t1 = [p for p, s, i in files if p.lower().endswith(".pfb")]
    with Pool(10, initializer=init, initargs=(root, pfbroot), maxtasksperchild=200) as pool:
        res = pool.map(check, fonts, chunksize=20)
        t1res = pool.map(t1check, t1, chunksize=20)
    recs = []
    for rec, fl in res:
        recs.append(rec)
        for k, p, d in fl:
            flag(k, p, d)

    byps = collections.defaultdict(list)
    for r in recs:
        if r.get("n6"):
            byps[r["n6"]].append(r)
    for ps, rs in byps.items():
        md5s = {r.get("md5") for r in rs}
        if len(rs) > 1 and len(md5s) > 1:
            tops = sorted({r["path"].split("/")[0] for r in rs})
            flag("PostScript-name collision (different files claim the same font)", ps,
                 f"{len(rs)} files, {len(md5s)} versions, folders: {tops[:6]}")
        elif len(rs) > 1:
            flag("exact duplicate files (same bytes)", ps, " | ".join(r["path"] for r in rs[:4]))

    metrics = {os.path.splitext(p.lower())[0] for p, s, i in files if p.lower().endswith((".pfm", ".afm"))}
    ps_modern = {r.get("n6") for r in recs}
    for p, fn, err in t1res:
        if os.path.splitext(p.lower())[0] not in metrics:
            flag("Type 1 .pfb without .pfm/.afm (Windows cannot install it)", p)
        if err:
            flag("Type 1 unreadable", p, err)
        elif fn not in ps_modern:
            flag("Type 1 only, no OTF/TTF of this font (Adobe apps dropped Type 1 in 2023)", p, fn)

    json.dump({"files": len(files), "fonts": len(recs), "type1": len(t1), "issues": issues, "records": recs},
              open(outp, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(files)} files, {len(recs)} OTF/TTF/WOFF, {len(t1)} Type 1")
    for k, v in sorted(issues.items(), key=lambda kv: -len(kv[1])):
        print(f"{len(v):>6}  {k}")
