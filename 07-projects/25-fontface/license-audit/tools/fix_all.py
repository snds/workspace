"""Apply audit repairs to local copies. Usage: fix_all.py <audit.json> <local root> <out root> <skip-ids> <report.csv>

Repairs (each logged per file):
  strip-hinting      truncated hinting tables (prep/fpgm/cvt) -> remove all TrueType hinting
  add-os2            missing OS/2 table -> synthesize from hhea/head/hmtx/cmap
  add-win-cmap       no Windows cmap -> add (3,1) built from the Mac Roman (1,0) subtable
  weight-class       legacy usWeightClass 1-9 -> x100
  ps-name            invalid PostScript name -> sanitized
  style-link         style name / fsSelection / macStyle made consistent (target taken from PostScript name)
  checksums          stale table checksums -> recalculated (byte-level, no table rewritten)
"""
import collections, csv, json, os, re, struct, sys
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._c_m_a_p import cmap_format_4

audit, root, out_root, skipf, report = sys.argv[1:6]
a = json.load(open(audit, encoding="utf-8"))
skip = set(open(skipf).read().split())
R = {r["path"]: r for r in a["records"]}
I = a["issues"]
todo = collections.defaultdict(set)
for k, ops in {
    "truncated tables (corrupt)": "strip-hinting",
    "no OS/2 table (Windows may refuse to install)": "add-os2",
    "no Unicode cmap (symbol/legacy encoding)": "add-win-cmap",
    "legacy weight class <100": "weight-class",
    "invalid PostScript name (spaces/brackets or >63 chars)": "ps-name",
    "style flags contradict style name (Bold/Italic linking)": "style-link",
    "table checksum mismatch (edited without recalculation; usually harmless)": "checksums",
}.items():
    for x in I.get(k, []):
        todo[x["path"]].add(ops)
# ltr09 has an invalid PS name the first audit read as missing
for p, r in R.items():
    if r.get("n6") is None and p.endswith("ltr09.TTF"):
        todo[p].add("ps-name")

squash = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())


def style_part(ps, fam):
    if "-" in ps:
        return ps.split("-", 1)[1]
    if fam and squash(ps).startswith(squash(fam)):
        return ps[len(ps) - (len(squash(ps)) - len(squash(fam))):] if len(squash(ps)) > len(squash(fam)) else ""
    return ""


def names(n, nid):
    return [r for r in n.names if r.nameID == nid]


def set_name(n, nid, val):
    plats = {(r.platformID, r.platEncID, r.langID) for r in n.names if r.nameID == 1} or {(3, 1, 0x409)}
    n.removeNames(nameID=nid)
    for p in plats:
        n.setName(val, nid, *p)


def read_name(n, nid):
    for r in names(n, nid):
        try:
            return r.toUnicode()
        except Exception:
            pass
    return ""


# target RIBBI style per file, then refuse targets that would duplicate family+style in the same folder
targets = {}
for p, ops in todo.items():
    if "style-link" not in ops:
        continue
    r = R[p]
    fam, ps = r.get("n1") or "", r.get("n6") or ""
    sp = style_part(ps, r.get("n16") or fam)
    bold = bool(re.search(r"(?<!semi)(?<!extra)(?<!ultra)(?<!demi)bold", sp, re.I)) and "bold" not in fam.lower()
    ital = bool(re.search(r"ital|obl|slant|(?<![a-z])it(?![a-z])", sp, re.I)) and not re.search(r"ital|obl", fam, re.I)
    targets[p] = ("Bold Italic" if bold and ital else "Bold" if bold else "Italic" if ital else "Regular", bold, ital)
taken = collections.Counter()
for p, r in R.items():
    folder = os.path.dirname(p)
    st = targets[p][0] if p in targets else (r.get("n2") or "")
    taken[(folder, (r.get("n1") or "").lower(), st.lower(), os.path.splitext(p)[1].lower())] += 1

rows = []
for p in sorted(todo):
    r = R.get(p)
    if not r or r["id"] in skip:
        rows.append([p, r and r["id"], "skipped (queued in reorg)", ""])
        continue
    ops = todo[p]
    src = os.path.join(root, p)
    out = os.path.join(out_root, p)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    done = []
    if ops == {"checksums"}:
        data = bytearray(open(src, "rb").read())
        nt = struct.unpack(">H", data[4:6])[0]
        head_off = None
        for k in range(nt):
            rec = 12 + 16 * k
            tag, cs, off, ln = struct.unpack(">4sIII", data[rec:rec + 16])
            blk = bytes(data[off:off + ln])
            if tag == b"head":
                head_off = off
                blk = blk[:8] + b"\0\0\0\0" + blk[12:]
            blk += b"\0" * ((4 - len(blk) % 4) % 4)
            struct.pack_into(">I", data, rec + 4, sum(struct.unpack(f">{len(blk) // 4}I", blk)) & 0xFFFFFFFF)
        struct.pack_into(">I", data, head_off + 8, 0)
        d = bytes(data) + b"\0" * ((4 - len(data) % 4) % 4)
        total = sum(struct.unpack(f">{len(d) // 4}I", d)) & 0xFFFFFFFF
        struct.pack_into(">I", data, head_off + 8, (0xB1B0AFBA - total) & 0xFFFFFFFF)
        open(out, "wb").write(data)
        rows.append([p, r["id"], "fixed", "checksums"])
        continue
    try:
        f = TTFont(src, lazy=True, recalcTimestamp=False)
        if "strip-hinting" in ops:
            for t in ("prep", "fpgm", "cvt ", "hdmx", "LTSH", "VDMX"):
                if t in f.reader.tables:
                    del f[t]
            glyf = f["glyf"]
            for g in glyf.glyphs.values() if hasattr(glyf, "glyphs") else []:
                pass
            for name in f.getGlyphOrder():
                g = glyf[name]
                if hasattr(g, "program"):
                    from fontTools.ttLib.tables import ttProgram
                    g.program = ttProgram.Program()
                    g.program.fromBytecode(b"")
            if "gasp" in f:
                f["gasp"].gaspRange = {0xFFFF: 0x000F}
            m = f["maxp"]
            for attr in ("maxFunctionDefs", "maxInstructionDefs", "maxStorage", "maxTwilightPoints", "maxSizeOfInstructions"):
                if hasattr(m, attr):
                    setattr(m, attr, 0)
            done.append("strip-hinting")
        if "add-win-cmap" in ops or "add-os2" in ops:
            cm = f["cmap"]
            if not any(t.platformID == 3 for t in cm.tables):
                mac = next((t for t in cm.tables if t.platformID == 1 and t.platEncID == 0), None)
                if mac:
                    m = {}
                    for code, gname in mac.cmap.items():
                        try:
                            m[ord(bytes([code]).decode("mac_roman"))] = gname
                        except Exception:
                            pass
                    st = cmap_format_4(4)
                    st.platformID, st.platEncID, st.language, st.cmap = 3, 1, 0, m
                    cm.tables.append(st)
                    done.append("add-win-cmap")
        if "add-os2" in ops and "OS/2" not in f:
            head, hhea, hmtx = f["head"], f["hhea"], f["hmtx"]
            os2 = newTable("OS/2")
            os2.version = 4
            widths = [w for w, _ in hmtx.metrics.values() if w > 0]
            os2.xAvgCharWidth = int(sum(widths) / len(widths)) if widths else 0
            os2.usWeightClass = 700 if head.macStyle & 1 else 400
            os2.usWidthClass = 5
            os2.fsType = 0
            upm = head.unitsPerEm
            os2.ySubscriptXSize = os2.ySuperscriptXSize = int(upm * 0.65)
            os2.ySubscriptYSize = os2.ySuperscriptYSize = int(upm * 0.6)
            os2.ySubscriptXOffset = os2.ySuperscriptXOffset = 0
            os2.ySubscriptYOffset = int(upm * 0.075)
            os2.ySuperscriptYOffset = int(upm * 0.35)
            os2.yStrikeoutSize = int(upm * 0.05)
            os2.yStrikeoutPosition = int(upm * 0.26)
            os2.sFamilyClass = 0
            from fontTools.ttLib.tables.O_S_2f_2 import Panose
            os2.panose = Panose()
            os2.ulUnicodeRange1 = os2.ulUnicodeRange2 = os2.ulUnicodeRange3 = os2.ulUnicodeRange4 = 0
            os2.achVendID = "NONE"
            bold, ital = bool(head.macStyle & 1), bool(head.macStyle & 2)
            os2.fsSelection = (0x20 if bold else 0) | (0x01 if ital else 0) | (0 if bold or ital else 0x40)
            cmap = f.getBestCmap() or {}
            os2.usFirstCharIndex = min(cmap) if cmap else 0x20
            os2.usLastCharIndex = min(max(cmap), 0xFFFF) if cmap else 0x7E
            os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = hhea.ascent, hhea.descent, hhea.lineGap
            os2.usWinAscent = max(head.yMax, hhea.ascent, 0)
            os2.usWinDescent = max(-head.yMin, -hhea.descent, 0)
            os2.ulCodePageRange1, os2.ulCodePageRange2 = 1, 0
            gs = f.getGlyphSet()
            from fontTools.pens.boundsPen import BoundsPen

            def top(ch):
                gn = cmap.get(ord(ch))
                if not gn:
                    return 0
                bp = BoundsPen(gs)
                gs[gn].draw(bp)
                return int(bp.bounds[3]) if bp.bounds else 0
            os2.sxHeight, os2.sCapHeight = top("x"), top("H")
            os2.usDefaultChar, os2.usBreakChar, os2.usMaxContext = 0, 32, 0
            f["OS/2"] = os2
            os2.recalcUnicodeRanges(f)
            done.append("add-os2")
        if "weight-class" in ops and "OS/2" in f and f["OS/2"].usWeightClass < 100:
            f["OS/2"].usWeightClass *= 100
            done.append("weight-class")
        if "ps-name" in ops:
            n = f["name"]
            ps = read_name(n, 6)
            new = re.sub(r"\(.*$", "", ps)
            new = re.sub(r"[:/]", "-", new)
            new = re.sub(r"[\s\[\](){}<>%]", "", new)
            new = re.sub(r"[^\x21-\x7e]", "", new).strip("-")[:63]
            if new and new != ps:
                set_name(n, 6, new)
                done.append(f"ps-name {ps!r}->{new!r}")
        if "style-link" in ops:
            st, bold, ital = targets[p]
            key = (os.path.dirname(p), (r.get("n1") or "").lower(), st.lower(), os.path.splitext(p)[1].lower())
            if taken[key] > 1:
                done.append(f"style-link skipped: another file in folder is already {r.get('n1')!r} {st}")
            else:
                n, os2, head = f["name"], f["OS/2"], f["head"]
                if read_name(n, 2) != st:
                    set_name(n, 2, st)
                os2.fsSelection = (os2.fsSelection & ~0x61) | (0x20 if bold else 0) | (0x01 if ital else 0) | (0 if bold or ital else 0x40)
                head.macStyle = (head.macStyle & ~0x3) | (1 if bold else 0) | (2 if ital else 0)
                done.append(f"style-link -> {st}")
        if "checksums" in ops:
            done.append("checksums")
        f.save(out)
        TTFont(out).ensureDecompiled() if "strip-hinting" in ops or "add-os2" in ops else None
        rows.append([p, r["id"], "fixed", "; ".join(done)])
    except Exception as e:
        if os.path.exists(out):
            os.remove(out)
        rows.append([p, r["id"], f"error: {type(e).__name__}: {e}"[:200], "; ".join(done)])

with open(report, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["path", "file_id", "result", "changes"])
    w.writerows(rows)
print(collections.Counter(x[2].split(":")[0] for x in rows))
print(collections.Counter(c.split(" ")[0] for x in rows for c in x[3].split("; ") if c))
