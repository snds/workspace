# Review sheets with density hot spots outlined (red) and strong-element clusters (orange).
import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
SCR = sys.argv[1]; OUT = sys.argv[2]; THEME = sys.argv[3]
sys.path.insert(0, f"{SCR}/vqa"); from manifest import frames
from pixels_colors import P
Image.MAX_IMAGE_PIXELS = None
font = ImageFont.load_default(size=22)
pages = {}
def crop(f):
    if f["app"] not in pages: pages.clear(); pages[f["app"]] = Image.open(f"{SCR}/p-{f['app']}.png").convert("RGB")
    return pages[f["app"]].crop((f["x"]-100, f["y"]-400, f["x"]-100+f["w"], f["y"]-400+f["h"]))
def mark(im, f):
    a = np.asarray(im).astype(np.int16); c = P[(f["app"], f["theme"])]
    w = np.sqrt(((a - np.array(c["bg"]))**2).sum(axis=2)) / 441.0
    win = 64 if f["w"] < 500 else 96
    lab, n = ndimage.label(ndimage.uniform_filter(w, size=win, mode="constant") > 0.30)
    d = ImageDraw.Draw(im)
    for s in ndimage.find_objects(lab):
        d.rectangle((s[1].start, s[0].start, s[1].stop, s[0].stop), outline=(255, 40, 40), width=3)
    return im
def sheet(items, cols, w, h, name, scale):
    gap, cap = 24, 34
    rows = (len(items) + cols - 1) // cols
    s = Image.new("RGB", (cols*w + (cols+1)*gap, rows*(h+cap) + (rows+1)*gap), (60, 60, 64))
    d = ImageDraw.Draw(s)
    for k, (f, im) in enumerate(items):
        x = gap + (k % cols)*(w+gap); y = gap + (k // cols)*(h+cap+gap)
        d.text((x, y), f"{f['group'][:4]} {f['name']}", fill=(235,235,235), font=font)
        s.paste(im, (x, y+cap))
    s = s.resize((int(s.width*scale), int(s.height*scale)), Image.LANCZOS); s.save(name)
fs = [f for f in frames() if f["theme"] == THEME]
for app in ["vale","warpcore","lockdown","synapse"]:
    ph = [(f, mark(crop(f), f)) for f in fs if f["app"] == app and f["w"] < 500]
    dk = [(f, mark(crop(f), f)) for f in fs if f["app"] == app and f["w"] > 500]
    for k in range(0, len(ph), 8): sheet(ph[k:k+8], 4, 390, 844, f"{OUT}/{app}-{THEME}-phone-{k//8+1}.png", .62)
    for k in range(0, len(dk), 4): sheet(dk[k:k+4], 2, 1440, 1024, f"{OUT}/{app}-{THEME}-desk-{k//4+1}.png", .5)
print("ok")
