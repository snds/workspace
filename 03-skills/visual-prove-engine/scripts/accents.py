"""
accents.py — does every patch of accent colour belong to something?

An accent is a colour that covers little of a screen and is spent on purpose. On a
finished screen it lands on elements of a kind: a row of cells, a few marks, a line. So
the patches of one accent colour come in a few sizes that repeat.

This check looks for the patch that does not: a blank block of accent colour, far larger
than the accent's usual patch, sitting in a busy place. Blank means nothing is drawn
inside it: no label, no detail showing through. Busy means the area around it is full of
fine structure. Together they describe colour laid over a drawing to "raise the accent",
covering what was there and marking nothing.

The first version of this rule asked only for a patch much larger than the rest with no
peer of its size. It missed the case it was written for, because the block was not large
against the whole screen, only against what surrounded it. And it fired on 8 of 26
reference screens, on drawings that are one large detailed shape. Size alone is not the
signal. Blank-in-a-busy-place is.

It is a pointer, not a verdict. The finding says where to look and what to ask: what is
this colour attached to?

No design system is named here. An accent is found by measurement: any hue family that
covers a small share of the screen.
"""
from __future__ import annotations

from typing import Optional

import numpy as np

from . import _core
from ._core import Img

try:
    from scipy import ndimage
except Exception:  # noqa: BLE001
    ndimage = None

NORM_WIDTH = 1280
CHROMA_MIN = 25.0        # saturated enough to read as a deliberate colour
HUE_BINS = 24
MINORITY_MAX = 0.12      # a hue family above this share is a lead colour, not an accent
FAMILY_MIN = 0.001
MIN_PATCH = 12           # pixels at NORM_WIDTH; smaller is antialiasing
MIN_PATCHES = 4          # fewer patches than this and there is no "usual size" to compare with
ORPHAN_VS_MEDIAN = 10.0  # this many times the accent's usual patch
ORPHAN_MIN_SHARE = 0.0008
BLANK_MAX = 0.003        # share of edge pixels inside the patch: nothing at all drawn in it, not even a small label
BUSY_MIN = 0.30          # share of edge pixels in the ring around it: fine structure nearby
BUSY_SIDE_MIN = 0.15     # and on every side: the block sits in the structure, not beside it
SOLID_MIN = 0.80         # the patch fills its own bounding box: a block, not a line or a ring

FIX = ("A blank block of accent colour sits over fine structure and is far larger than this accent's "
       "usual patch. Ask what it is attached to. If it marks nothing, remove it. If it marks something, "
       "put the accent on the parts themselves, at the size their kind uses elsewhere.")


def _families(hue: np.ndarray, mask: np.ndarray, total: int) -> list:
    if not mask.any():
        return []
    width = 360.0 / HUE_BINS
    counts = np.bincount((hue[mask] // width).astype(np.int64) % HUE_BINS, minlength=HUE_BINS).astype(np.float64)
    occupied = counts / float(total) >= FAMILY_MIN / 3.0
    if not occupied.any():
        return []
    if occupied.all():
        runs = [list(range(HUE_BINS))]
    else:
        start = next(i for i in range(HUE_BINS) if occupied[i] and not occupied[i - 1])
        runs, run = [], []
        for step in range(HUE_BINS):
            i = (start + step) % HUE_BINS
            if occupied[i]:
                run.append(i)
            elif run:
                runs.append(run)
                run = []
        if run:
            runs.append(run)
    out = []
    for run in runs:
        share = float(counts[run].sum()) / float(total)
        if share >= FAMILY_MIN:
            out.append((run, share))
    return out


def measure(img: Img) -> dict:
    if ndimage is None:
        return {"available": False, "reason": "scipy is not installed", "accents": [], "orphans": []}
    rgb = img.rgb
    if img.width != NORM_WIDTH:
        rgb = _core.resize_rgb(rgb, NORM_WIDTH, max(1, int(round(img.height * NORM_WIDTH / float(img.width)))))
    scale = img.width / float(NORM_WIDTH)
    h, w = rgb.shape[:2]
    total = h * w
    lab = _core.srgb_to_lab(rgb)
    chroma = np.hypot(lab[..., 1], lab[..., 2])
    hue = np.rad2deg(np.arctan2(lab[..., 2], lab[..., 1])) % 360.0
    strong = chroma >= CHROMA_MIN
    width = 360.0 / HUE_BINS
    bins = (hue // width).astype(np.int64) % HUE_BINS
    luma = _core.luma(rgb)
    edges = np.zeros((h, w), dtype=bool)
    edges[:, 1:] |= np.abs(np.diff(luma, axis=1)) > 18.0
    edges[1:, :] |= np.abs(np.diff(luma, axis=0)) > 18.0
    accents, orphans = [], []
    for run, share in _families(hue, strong, total):
        if share > MINORITY_MAX:
            continue
        mask = strong & np.isin(bins, run)
        lab_img, n = ndimage.label(mask, structure=np.ones((3, 3), dtype=bool))
        if n == 0:
            continue
        areas = np.bincount(lab_img.ravel(), minlength=n + 1)[1:]
        keep = np.flatnonzero(areas >= MIN_PATCH)
        if keep.size == 0:
            continue
        sizes = np.sort(areas[keep])[::-1]
        centre = float(np.rad2deg(np.arctan2(np.sin(np.deg2rad((np.asarray(run) + 0.5) * width)).mean(),
                                             np.cos(np.deg2rad((np.asarray(run) + 0.5) * width)).mean())) % 360.0)
        entry = {"hue": round(centre, 1), "share": round(share, 4), "patches": int(keep.size),
                 "median_patch_px": int(np.median(sizes) * scale * scale),
                 "largest_patch_px": int(sizes[0] * scale * scale)}
        if keep.size >= MIN_PATCHES:
            median = float(np.median(sizes))
            entry["largest_vs_median"] = round(float(sizes[0]) / median, 1)
            slices = ndimage.find_objects(lab_img)
            for k in keep:
                area = float(areas[k])
                if area < ORPHAN_VS_MEDIAN * median or area / float(total) < ORPHAN_MIN_SHARE:
                    continue
                sl = slices[k]
                bh, bw = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
                if area / float(bh * bw) < SOLID_MIN:
                    continue
                pad = int(max(6, round(0.35 * (area ** 0.5))))
                y0, y1 = max(0, sl[0].start - pad), min(h, sl[0].stop + pad)
                x0, x1 = max(0, sl[1].start - pad), min(w, sl[1].stop + pad)
                patch = lab_img[y0:y1, x0:x1] == (k + 1)
                # holes count as inside: a label knocked out of the block is something drawn in it
                inside = ndimage.binary_erosion(ndimage.binary_fill_holes(patch), iterations=3)
                ring = ndimage.binary_dilation(patch, iterations=pad) & ~ndimage.binary_dilation(patch, iterations=3)
                e = edges[y0:y1, x0:x1]
                blank = float(e[inside].mean()) if inside.any() else 1.0
                busy = float(e[ring].mean()) if ring.any() else 0.0
                py0, py1 = sl[0].start - y0, sl[0].stop - y0
                px0, px1 = sl[1].start - x0, sl[1].stop - x0
                sides = [ring[:py0, :], ring[py1:, :], ring[:, :px0], ring[:, px1:]]
                side_e = [e[:py0, :], e[py1:, :], e[:, :px0], e[:, px1:]]
                every_side = min((float(se[sr].mean()) if sr.any() else 0.0) for sr, se in zip(sides, side_e))
                if blank <= BLANK_MAX and busy >= BUSY_MIN and every_side >= BUSY_SIDE_MIN:
                    orphans.append({"rule": "accents/blank-block", "hue": entry["hue"],
                                    "bbox_px": [int(sl[1].start * scale), int(sl[0].start * scale),
                                                int(sl[1].stop * scale), int(sl[0].stop * scale)],
                                    "area_px": int(area * scale * scale),
                                    "times_the_usual_patch": round(area / median, 1),
                                    "drawn_inside": round(blank, 3), "structure_around": round(busy, 3),
                                    "structure_on_quietest_side": round(every_side, 3),
                                    "fix": FIX})
        accents.append(entry)
    accents.sort(key=lambda a: -a["share"])
    return {"available": True, "format": "accents/1", "image": str(img.path) if img.path else None,
            "accents": accents, "orphans": orphans, "verdict": "clear" if not orphans else "look"}


# ── self-test ────────────────────────────────────────────────

def _scene(block: Optional[tuple] = None, labelled: bool = False, big_cell: bool = False) -> np.ndarray:
    """Cells with small attention marks beside a busy field of fine rules; optionally a block over the field."""
    rgb = np.full((720, 1280, 3), 12, dtype=np.uint8)
    slate, red, rule = (82, 89, 110), (255, 103, 83), (42, 113, 147)
    for r in range(8):
        for c in range(2):
            rgb[60 + r * 70 : 110 + r * 70, 60 + c * 230 : 260 + c * 230] = slate
    for r, c in [(0, 1), (2, 0), (3, 1), (5, 0), (6, 1), (7, 0)]:
        rgb[60 + r * 70 : 110 + r * 70, 60 + c * 230 : 110 + c * 230] = red
    for y in range(80, 640, 6):                      # the busy field: rules every 6 px
        rgb[y : y + 2, 560:1220] = rule
    for x in range(560, 1220, 20):
        rgb[80:640, x : x + 2] = rule
    if big_cell:                                     # a large attention cell among flat cells: not busy around it
        rgb[620:690, 60:490] = red
    if block:
        x, y, bw, bh = block
        rgb[y : y + bh, x : x + bw] = red
        if labelled:                                 # something is drawn inside it
            for k in range(8):
                rgb[y + bh // 2 - 12 : y + bh // 2 + 12, x + 30 + k * 22 : x + 42 + k * 22] = (255, 255, 255)
    return rgb


def self_test() -> dict:
    rows = []

    def row(case, expect, got, detail=""):
        rows.append({"case": case, "expect": expect, "observed": got, "ok": expect == got, "detail": detail})

    if ndimage is None:
        row("available", "yes", "no", "scipy is not installed")
    else:
        clean = measure(_core.from_array(_scene()))
        row("clean/marks_only", "clear", clean["verdict"])
        row("clean/large_cell_among_flat_cells", "clear", measure(_core.from_array(_scene(big_cell=True)))["verdict"])
        row("clean/large_block_with_a_label", "clear",
            measure(_core.from_array(_scene(block=(760, 260, 240, 160), labelled=True)))["verdict"])
        planted = measure(_core.from_array(_scene(block=(760, 260, 240, 160))))
        row("planted/blank_block_over_fine_structure", "look", planted["verdict"],
            str([(o["times_the_usual_patch"], o["drawn_inside"], o["structure_around"]) for o in planted["orphans"]]))
        again = measure(_core.from_array(_scene(block=(760, 260, 240, 160))))
        row("determinism/twice", "equal", "equal" if again == planted else "differs")
        big = np.repeat(np.repeat(_scene(block=(760, 260, 240, 160)), 2, axis=0), 2, axis=1)
        row("scale/2x_still_caught", "look", measure(_core.from_array(big))["verdict"])
    ok = sum(1 for r in rows if r["ok"])
    return {"format": "accents-self-test/1", "verdict": "calibrated" if ok == len(rows) else "miscalibrated",
            "cases": f"{ok}/{len(rows)}", "rows": rows}
