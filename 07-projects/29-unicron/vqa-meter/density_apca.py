# Density hot spots with APCA-calibrated visual weight, excluding a screen's own headings and hero numbers.
# weight = |Lc(pixel against the screen ground)| / 106, APCA 0.0.98G. Hot spot: 64 px (phone) / 96 px (desktop) window mean > 0.30.
import json, sys, numpy as np
from PIL import Image
from scipy import ndimage
SCR = sys.argv[1]; sys.path.insert(0, f"{SCR}/vqa")
from manifest import frames
from pixels_colors import P
Image.MAX_IMAGE_PIXELS = None
HEAD = json.load(open(f"{SCR}/vqa/headings.json"))
# needs-you blocks that meet the three guardrails count as intended emphasis (test plan, 2026-11-12)
NY = json.load(open(f"{SCR}/vqa/needsyou.json"))
# a screen's single primary action (top layer above any scrim) is intended emphasis too (test plan, 2026-11-12)
PRI = json.load(open(f"{SCR}/vqa/primary.json"))
def Y(rgb):
    c = (rgb / 255.0) ** 2.4
    y = c[..., 0] * 0.2126729 + c[..., 1] * 0.7151522 + c[..., 2] * 0.0721750
    return np.where(y < 0.022, y + np.maximum(0.022 - y, 0) ** 1.414, y)
def local_bg(im, win):
    k = 4; small = im[::k, ::k]
    med = np.stack([ndimage.median_filter(small[..., c], size=max(3, (2*win)//k)) for c in range(3)], -1)
    return np.repeat(np.repeat(med, k, 0), k, 1)[:im.shape[0], :im.shape[1]]
def lc(txt, bg):
    Yt, Yb = Y(txt), Y(np.asarray(bg, dtype=float))
    norm = (Yb ** 0.56 - Yt ** 0.57) * 1.14   # dark on light
    rev = (Yb ** 0.65 - Yt ** 0.62) * 1.14    # light on dark
    s = np.where(Yb > Yt, norm, rev)
    out = np.where(s > 0.1, s - 0.027, np.where(s < -0.1, s + 0.027, 0.0))
    return np.abs(out) * 100
pages, res = {}, []
for f in frames():
    if f["app"] not in pages: pages.clear(); pages[f["app"]] = np.asarray(Image.open(f"{SCR}/p-{f['app']}.png").convert("RGB"))
    im = pages[f["app"]][f["y"]-400:f["y"]-400+f["h"], f["x"]-100:f["x"]-100+f["w"]].astype(np.float32)
    win = 64 if f["w"] < 500 else 96
    w = np.clip(lc(im, local_bg(im, win)) / 106.0, 0, 1)
    loc = ndimage.uniform_filter(w, size=win, mode="constant")
    lab, n = ndimage.label(loc > 0.30)
    key = f"{f['app'].capitalize()} / {f['group']} / {f['name']}"
    mask = np.zeros(w.shape, bool)
    for x, y, bw, bh in HEAD.get(key, []):
        m = win // 2; mask[max(0, y-m):y+bh+m, max(0, x-m):x+bw+m] = True
    nymask = np.zeros(w.shape, bool)
    for x, y, bw, bh in NY.get(key, []) + PRI.get(key, []):
        m = win // 2; nymask[max(0, y-m):y+bh+m, max(0, x-m):x+bw+m] = True
    real, withny = [], 0
    for i, s in enumerate(ndimage.find_objects(lab), 1):
        region = lab[s] == i
        if (mask[s][region]).mean() < 0.5 and region.sum() >= win * win:
            withny += 1
            if (nymask[s][region]).mean() >= 0.5: continue
            real.append([s[1].start, s[0].start, s[1].stop - s[1].start, s[0].stop - s[0].start, round(float(loc[s][region].max()), 3)])
    res.append({**{k: f[k] for k in ("app","theme","group","name")}, "hotAll": int(n), "hotWithNeedsYou": withny, "hot": len(real), "spots": real})
json.dump(res, open(f"{SCR}/vqa/density.json", "w"))
for t in ("graphite", "stone"):
    s = [r for r in res if r["theme"] == t]
    print(t, "any:", sum(r["hotAll"] > 0 for r in s), " excl. headings:", sum(r["hotWithNeedsYou"] > 0 for r in s), " excl. headings + needs-you:", sum(r["hot"] > 0 for r in s))
for r in res:
    if r["hot"]: print(" ", r["app"], r["theme"], r["group"], r["name"], r["spots"])
