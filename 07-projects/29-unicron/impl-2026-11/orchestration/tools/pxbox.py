import sys
from PIL import Image
import numpy as np
a, b, out = sys.argv[1], sys.argv[2], sys.argv[3]
ia = Image.open(a).convert("RGB"); ib = Image.open(b).convert("RGB")
d = np.abs(np.asarray(ia).astype(int) - np.asarray(ib).astype(int)).max(axis=2) > 1
ys, xs = np.nonzero(d)
if len(xs) == 0: print("no diff > 1"); sys.exit()
x0, x1, y0, y1 = max(xs.min()-20,0), min(xs.max()+20, ia.width), max(ys.min()-20,0), min(ys.max()+20, ia.height)
print("bbox", x0, y0, x1, y1, "pixels>1:", int(d.sum()))
w = x1-x0; h = y1-y0
c = Image.new("RGB", (w*2+10, h), "white")
c.paste(ia.crop((x0,y0,x1,y1)), (0,0)); c.paste(ib.crop((x0,y0,x1,y1)), (w+10,0))
c.save(out)
