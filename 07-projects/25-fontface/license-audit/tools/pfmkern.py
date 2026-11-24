"""Read pair kerning from a Windows PFM and write an AFDKO feature file (glyph names via the PFB's encoding)."""
import struct, sys
from fontTools.t1Lib import T1Font
pfm, pfb, out = sys.argv[1:4]
d = open(pfm, "rb").read()
charset = d[85]
pk = struct.unpack_from("<I", d, 131)[0]
font = T1Font(pfb, encoding="latin-1"); font.parse()
enc = font["Encoding"] if isinstance(font["Encoding"], list) else None
glyphs = set(font["CharStrings"].keys())
# PFM pair codes are Windows ANSI (cp1252) codes when charset is ANSI; map them to glyph names via Unicode
from fontTools.agl import UV2AGL
def name(code):
    try: u = ord(bytes([code]).decode("cp1252"))
    except UnicodeDecodeError: return None
    n = UV2AGL.get(u)
    return n if n in glyphs else None
pairs = []
if pk:
    n = struct.unpack_from("<H", d, pk)[0]
    for i in range(n):
        a, b, v = struct.unpack_from("<BBh", d, pk + 2 + i * 4)
        ga, gb = name(a), name(b)
        if ga and gb and v: pairs.append((ga, gb, v))
with open(out, "w") as fh:
    fh.write("languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nfeature kern {\n")
    for a, b, v in pairs: fh.write(f"  pos {a} {b} {v};\n")
    fh.write("} kern;\n")
print("charset", charset, "pairs in pfm:", struct.unpack_from("<H", d, pk)[0] if pk else 0, "written:", len(pairs))
