"""Type 1 -> OpenType CFF with fontTools (for sources makeotf can't build cleanly), then autohint.
Usage: t1_to_otf_ft.py <pfb> <out.otf> <family> <style> <vendor> [features.fea]"""
import subprocess, sys
from fontTools.agl import toUnicode
from fontTools.feaLib.builder import addOpenTypeFeatures
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.t1Lib import T1Font
from fontTools.ttLib import TTFont

pfb, out, fam, sty, vendor = sys.argv[1:6]
fea = sys.argv[6] if len(sys.argv) > 6 else None
t = T1Font(pfb, encoding="latin-1"); t.parse()
ps, info, priv, cs = t["FontName"], t["FontInfo"], t["Private"], t["CharStrings"]
order = [".notdef"] + sorted(g for g in cs.keys() if g != ".notdef")
charstrings, metrics, cmap = {}, {}, {}
for g in order:
    c = cs[g]
    bp = BoundsPen(cs); c.draw(bp)
    w = round(c.width)
    pen = T2CharStringPen(w, None)
    rec = DecomposingRecordingPen(cs); c.draw(rec); rec.replay(pen)
    charstrings[g] = pen.getCharString()
    metrics[g] = (w, round(bp.bounds[0]) if bp.bounds else 0)
    u = toUnicode(g)
    if len(u) == 1 and g != ".notdef":
        cmap.setdefault(ord(u), g)
upm = round(1 / t["FontMatrix"][0])
RIBBI = sty in ("Regular", "Bold", "Italic", "Bold Italic")
bold, ital = "Bold" == sty.split()[0] if RIBBI else False, "Italic" in sty
names = {"familyName": fam if RIBBI else f"{fam} {sty}", "styleName": sty if RIBBI else "Regular",
         "uniqueFontIdentifier": f"1.000;{vendor.strip()};{ps}", "fullName": f"{fam} {sty}".replace(" Regular", ""),
         "psName": ps, "version": "Version 1.000", "copyright": info.get("Notice", "")}
if not RIBBI:
    names.update(typographicFamily=fam, typographicSubfamily=sty)
fb = FontBuilder(upm, isTTF=False)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
keep = {k: priv[k] for k in ("BlueValues", "OtherBlues", "FamilyBlues", "FamilyOtherBlues", "BlueShift", "BlueFuzz", "StdHW", "StdVW", "StemSnapH", "StemSnapV") if k in priv}
for k in ("StdHW", "StdVW"):
    if isinstance(keep.get(k), (list, tuple)):
        keep[k] = keep[k][0]
keep["BlueScale"] = priv["BlueScale"] if 0 < priv.get("BlueScale", 0) <= 0.1 else 0.039625
fb.setupCFF(ps, {"FullName": names["fullName"], "FamilyName": fam, "Weight": sty, "Notice": info.get("Notice", "")}, charstrings, keep)
fb.setupHorizontalMetrics(metrics)
bbox = t["FontBBox"]
asc, desc = max(bbox[3], 0), min(bbox[1], 0)
fb.setupHorizontalHeader(ascent=asc, descent=desc)
fb.setupNameTable(names)
W = {"Thin": 100, "Light": 300, "Book": 400, "Regular": 400, "Medium": 500, "Bold": 700, "ExtraBold": 800, "Black": 900}
fb.setupOS2(usWeightClass=W.get(sty.split()[0], 400), achVendID=vendor, sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
            usWinAscent=asc, usWinDescent=-desc, fsSelection=(0x20 if bold else 0) | (0x01 if ital else 0) | (0 if bold or ital else 0x40),
            fsType=0)
fb.setupPost(italicAngle=info.get("ItalicAngle", 0), underlinePosition=info.get("UnderlinePosition", -100), underlineThickness=info.get("UnderlineThickness", 50))
fb.font["head"].macStyle = (1 if bold else 0) | (2 if ital else 0)
if fea:
    addOpenTypeFeatures(fb.font, fea)
fb.save(out)
import os
r = subprocess.run(["otfautohint", out, "-o", out], capture_output=True, text=True) if not os.environ.get("NOHINT") else subprocess.CompletedProcess([], 0)
f = TTFont(out); gs = f.getGlyphSet()
bad = 0
for g in order:
    a = BoundsPen(cs); cs[g].draw(a); b = BoundsPen(gs); gs[g].draw(b)
    if a.bounds != (tuple(round(x) for x in b.bounds) if b.bounds else None) and a.bounds != b.bounds:
        bad += 1
print(f"{ps}: glyphs={len(order)} cmap={len(cmap)} autohint={'ok' if r.returncode == 0 else 'FAILED ' + r.stderr[-200:]} outline-mismatches={bad} kern={'yes' if 'GPOS' in f else 'no'}")
