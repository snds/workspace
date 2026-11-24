"""Convert Type 1 fonts to OpenType CFF with AFDKO makeotf. Usage: convert_t1.py <pfb root> <out root> <report.csv>
Kerning from a sibling .pfm becomes a GPOS kern feature; menu names come from the table below."""
import csv, os, subprocess, sys
from fontTools.ttLib import TTFont
from fontTools.t1Lib import T1Font

pfbroot, out_root, report = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
# path: (family, style, bold, italic)
PLAN = {
    "Cuty/Cuty-Normal.pfb": ("Cuty", "Regular", 0, 0),
    "CochinArchaic/CochinArchaic.pfb": ("Cochin Archaic", "Regular", 0, 0),
    "Klavika/KlavikaBold-Italic.pfb": ("Klavika", "Bold Italic", 1, 1),
    "FontBase/Full Font List/MetaSerifSc-Book.pfb": ("Meta Serif SC", "Book", 0, 0),
    "FontBase/Full Font List/MetaSerifSc-Bold.pfb": ("Meta Serif SC", "Bold", 1, 0),
    "FontBase/Full Font List/MetaSerif-Book.pfb": ("Meta Serif", "Book", 0, 0),
    "FontBase/Full Font List/MetaSerif-Bold.pfb": ("Meta Serif", "Bold", 1, 0),
    "FontBase/Full Font List/MetaCondMedium-Roman.pfb": ("Meta Cond", "Medium", 0, 0),
    "FontBase/Full Font List/MetaCondMediumLF-Roman.pfb": ("Meta Cond LF", "Medium", 0, 0),
    "FontBase/Full Font List/MetaCondBook-Roman.pfb": ("Meta Cond", "Book", 0, 0),
    "FontBase/Full Font List/MetaCondExtraBold-Roman.pfb": ("Meta Cond", "ExtraBold", 0, 0),
    "FontBase/Full Font List/MetaCondBoldLF-Roman.pfb": ("Meta Cond LF", "Bold", 1, 0),
    "FontBase/Full Font List/MetaCondExtraBoldLF-Roman.pfb": ("Meta Cond LF", "ExtraBold", 0, 0),
    "FontBase/Full Font List/MetaCondBookLF-Roman.pfb": ("Meta Cond LF", "Book", 0, 0),
    "FontBase/Full Font List/MetaCondBold-Roman.pfb": ("Meta Cond", "Bold", 1, 0),
    "FontBase/Full Font List/MetaCondBlackLF-Roman.pfb": ("Meta Cond LF", "Black", 0, 0),
    "FontBase/Full Font List/MetaCondBlack-Roman.pfb": ("Meta Cond", "Black", 0, 0),
    "Magdelena/Magdelena.pfb": ("Magdelena", "Regular", 0, 0),
}
rows = []
for rel, (fam, sty, bold, ital) in PLAN.items():
    src = os.path.join(pfbroot, rel)
    t = T1Font(src, encoding="latin-1"); t.parse()
    ps = t["FontName"]
    work = os.path.join(out_root, "_work", ps); os.makedirs(work, exist_ok=True)
    out = os.path.join(out_root, os.path.dirname(rel), ps + ".otf"); os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(os.path.join(work, "FontMenuNameDB"), "w") as fh:
        fh.write(f"[{ps}]\n\tf={fam}\n\ts={sty}\n")
        if sty not in ("Regular", "Bold", "Italic", "Bold Italic"):
            fh.write(f"\tl={fam} {sty}\n")
    base = os.path.splitext(src)[0]
    pfm = next((base + e for e in (".pfm", ".PFM") if os.path.exists(base + e)), None)
    fea = os.path.join(work, "features.fea")
    kern = "none"
    if pfm:
        r = subprocess.run([PY, "-I", os.path.join(HERE, "pfmkern.py"), pfm, src, fea], capture_output=True, text=True)
        kern = r.stdout.strip()
    else:
        open(fea, "w").write("languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n")
    cmd = ["makeotf", "-f", src, "-ff", fea, "-mf", os.path.join(work, "FontMenuNameDB"), "-o", out, "-r", "-nshw"]
    if bold: cmd.append("-b")
    if ital: cmd.append("-i")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if not os.path.exists(out):
        rows.append([rel, "", "error", (r.stdout + r.stderr)[-300:]]); continue
    f = TTFont(out)
    n = f["name"]
    if not n.getDebugName(0):
        notice = t["FontInfo"].get("Notice", "") if "FontInfo" in t.font else ""
        if notice:
            n.setName(notice, 0, 3, 1, 0x409); n.setName(notice, 0, 1, 0, 0)
            f.save(out)
    f = TTFont(out); n = f["name"]
    rows.append([rel, os.path.relpath(out, out_root).replace("\\", "/"), "converted",
                 f"family={n.getDebugName(1)!r} style={n.getDebugName(2)!r} typo={n.getDebugName(16)!r}/{n.getDebugName(17)!r} "
                 f"full={n.getDebugName(4)!r} glyphs={f['maxp'].numGlyphs} kern={kern}"])
with open(report, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["source_pfb", "new_otf", "result", "detail"]); w.writerows(rows)
for r in rows: print(r[2], r[1] or r[0], r[3][:170])
