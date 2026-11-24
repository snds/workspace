"""Fill blank/garbage name records. Only the name table changes; outlines, metrics, flavor (woff/woff2) are kept."""
import json, os, sys
from fontTools.ttLib import TTFont
src_root, out_root, plan = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding="utf-8"))
for item in plan:
    f = TTFont(os.path.join(src_root, item["src"]), recalcTimestamp=False)
    name = f["name"]
    has_mac = any(r.platformID == 1 for r in name.names)
    for nid, val in item["names"].items():
        nid = int(nid)
        name.removeNames(nameID=nid)
        name.setName(val, nid, 3, 1, 0x409)
        if has_mac: name.setName(val, nid, 1, 0, 0)
    # drop records that are empty or only the replacement char, so apps don't read them as the name
    name.names = [r for r in name.names if r.toUnicode().strip().strip("\ufffd\u00f8")]
    out = os.path.join(out_root, item["dst"]); os.makedirs(os.path.dirname(out), exist_ok=True)
    f.save(out)
    g = TTFont(out)["name"]
    print(f"{item['dst']:<58} family={g.getBestFamilyName()!r} sub={g.getBestSubFamilyName()!r} full={g.getBestFullName()!r} ps={g.getDebugName(6)!r}")
