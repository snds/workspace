import sys, os
from PIL import Image, ImageChops
import numpy as np
a, b = sys.argv[1], sys.argv[2]
rows = []
for f in sorted(os.listdir(a)):
    if not f.endswith(".png"): continue
    pb = os.path.join(b, f)
    if not os.path.exists(pb): rows.append((f, "missing in b", -1)); continue
    ia = np.asarray(Image.open(os.path.join(a, f)).convert("RGB")).astype(int)
    ib = np.asarray(Image.open(pb).convert("RGB")).astype(int)
    if ia.shape != ib.shape: rows.append((f, f"size {ia.shape} vs {ib.shape}", -1)); continue
    d = np.abs(ia - ib).max(axis=2)
    n = int((d > 0).sum())
    rows.append((f, f"{n} px differ, max channel delta {int(d.max())}", n))
for f in sorted(os.listdir(b)):
    if f.endswith(".png") and not os.path.exists(os.path.join(a, f)): rows.append((f, "missing in a", -1))
diff = [r for r in rows if r[2] != 0]
print(f"{len(rows)} compared, {len(rows)-len(diff)} identical, {len(diff)} differ")
for r in sorted(diff, key=lambda r: -r[2]): print(f"  {r[0]}: {r[1]}")
