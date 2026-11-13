# Pixel checks from the test plan (Dimension 1 + accent coverage from Dimension 4), run on 1x renders.
# weight = colour distance from the screen's ground colour (0 = ground, 1 = black-on-white).
import json, sys, numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, sys.argv[1]); from manifest import frames
Image.MAX_IMAGE_PIXELS = None
SCR = sys.argv[2]
P = {  # ground, primary fill, primary text, primary display, secondary live (0-255)
 ("vale","graphite"): dict(bg=(22,26,28), org=(39,114,143), pt=(134,189,215), pd=(88,160,190), sec=(135,192,166)),
 ("vale","stone"): dict(bg=(236,241,244), org=(24,102,131), pt=(53,107,130), pd=(24,102,131), sec=(57,112,89)),
 ("warpcore","graphite"): dict(bg=(24,25,29), org=(81,70,238), pt=(161,174,255), pd=(136,142,255), sec=(30,197,228)),
 ("warpcore","stone"): dict(bg=(239,240,245), org=(72,55,224), pt=(78,77,205), pd=(72,55,224), sec=(0,116,145)),
 ("lockdown","graphite"): dict(bg=(23,26,24), org=(0,130,49), pt=(103,202,133), pd=(17,174,91), sec=(124,187,240)),
 ("lockdown","stone"): dict(bg=(237,241,238), org=(0,118,37), pt=(0,120,57), pd=(0,118,37), sec=(41,104,152)),
 ("synapse","graphite"): dict(bg=(28,24,26), org=(185,13,117), pt=(255,143,204), pd=(250,89,172), sec=(49,200,201)),
 ("synapse","stone"): dict(bg=(244,238,240), org=(171,0,106), pt=(165,44,109), pd=(171,0,106), sec=(0,119,120)),
}
def near(a, c, tol=18): return (np.abs(a - np.array(c)).max(axis=2) <= tol)
res = []
pages = {}
for f in frames():
    key = f["app"]
    if key not in pages: pages.clear(); pages[key] = np.asarray(Image.open(f"{SCR}/p-{key}.png").convert("RGB")).astype(np.int16)
    im = pages[key][f["y"]-400:f["y"]-400+f["h"], f["x"]-100:f["x"]-100+f["w"]]
    c = P[(f["app"], f["theme"])]
    w = np.sqrt(((im - np.array(c["bg"]))**2).sum(axis=2)) / 441.0
    # 1 local density: mean weight in a neighbourhood window (64 px phone, 96 px desktop)
    win = 64 if f["w"] < 500 else 96
    loc = ndimage.uniform_filter(w, size=win, mode="constant")
    hot = loc > 0.30
    lab, nhot = ndimage.label(hot)
    # 2 neighbour competition: strong blobs (local 24 px weight > .45, area > 400 px) within 96 px of another
    strong = ndimage.uniform_filter(w, 24) > 0.45
    sl, ns = ndimage.label(strong)
    objs = [s for s in ndimage.find_objects(sl) if (s[0].stop-s[0].start)*(s[1].stop-s[1].start) > 400]
    cent = [((s[0].start+s[0].stop)/2, (s[1].start+s[1].stop)/2) for s in objs]
    comp = sum(1 for i in range(len(cent)) for j in range(i+1, len(cent)) if np.hypot(cent[i][0]-cent[j][0], cent[i][1]-cent[j][1]) < 96)
    # 5 balance: weight centroid offset from the horizontal centre, as a share of width
    tot = w.sum(); ys, xs = np.indices(w.shape)
    cx = (w*xs).sum()/tot/f["w"] - 0.5; cy = (w*ys).sum()/tot/f["h"] - 0.5
    # 7 object volume: ink blobs after a 4 px close
    ink = ndimage.binary_closing(w > 0.15, structure=np.ones((5,5)))
    _, nobj = ndimage.label(ink)
    # accent coverage (Dimension 4)
    prim = (near(im, c["org"]) | near(im, c["pt"]) | near(im, c["pd"])).mean()
    sec = near(im, c["sec"]).mean()
    res.append({**f, "hot": int(nhot), "hotMax": round(float(loc.max()), 3), "hotArea": round(float(hot.mean()), 4), "compete": comp,
                "balX": round(float(cx), 3), "balY": round(float(cy), 3), "objects": int(nobj), "inkMean": round(float(w.mean()), 3),
                "primary": round(float(prim), 4), "live": round(float(sec), 4)})
json.dump(res, open(f"{SCR}/vqa/pixels.json", "w"), indent=0)
print(len(res))
