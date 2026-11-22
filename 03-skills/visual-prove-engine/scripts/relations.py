"""
relations.py — spatial relationships on a rendered screen, read from source pixels.

The census counts what a screen is made of. This module measures how the parts sit
relative to each other. It knows nothing about any design system: no bars, caps, pills
or headers. It sees three things only.

  elements    shapes, and runs of small marks that sit in a row (text reads as a run)
  containers  a shape with something inside it, filled or outlined
  neighbours  elements near each other

and it measures four relations.

  fit         content inside a container: how much of the container's local thickness
              it takes, and whether it sits centred. "Local" means the container's
              extent along the content, so an L-shaped or stepped container is read at
              the arm the content sits in, not at its bounding box.
  alignment   within a local context, how many edges line up with a neighbour's, and
              how many nearly do. A near miss is the defect: an edge a few pixels off
              a line it was plainly meant to share.
  beside      a run next to a shape in the same row: how the run's height compares with
              the shape's thickness where they meet, and whether top and bottom are flush.
  module      whether neighbours in a row or column share a size, and whether the gaps
              between them repeat.
  optical     where the ink's weight sits against the geometric centre. Reported beside
              the geometric reading, never instead of it.

Judgement is by consistency inside one screen and against a family's profile, never by
an absolute rule. A label that sits two pixels low everywhere is intent. One that sits
two pixels low once is a mistake. The numbers are built to tell those apart: a median
says where the family puts things, a spread says how faithfully.
"""
from __future__ import annotations

from typing import Optional

import numpy as np

from . import _core
from ._core import Img

try:  # the engine degrades honestly: no scipy, no relations layer
    from scipy import ndimage
except Exception:  # noqa: BLE001
    ndimage = None

EDGE_STEP = 24            # a channel jump this large is a different colour
GROUND_STEP = 20
MAX_PIXELS = 30_000_000   # larger images are read through a centred native window
MAX_ELEMENTS = 3000
NEAREST = 6               # near misses are judged against this many closest neighbours
MIN_FITS = 5              # fewer fits than this and the fit numbers are not reported
SURFACE_SHARE = 0.20      # a solid shape this large is a surface: look inside it
MAX_DEPTH = 2

ABS_TOL = {
    "aligned_edge_share": 0.08,
    "near_miss_share": 0.04,
    "sibling_size_match": 0.10,
    "sibling_gap_consistency": 0.10,
    "fit_ratio_median": 0.06,
    "fit_ratio_spread": 0.05,
    "fit_centred_share": 0.15,
    "fit_offset_median": 0.04,
    "fit_offset_spread": 0.03,
    "beside_ratio_median": 0.08,
    "beside_flush_share": 0.15,
}
METRICS = tuple(ABS_TOL)
SIGNED = ("fit_offset_median",)

FIX = {
    "aligned_edge_share": "Fewer edges share a line with a neighbour than in the family. Place elements on the lines their neighbours already use.",
    "near_miss_share": "Edges sit a few pixels off a neighbour's line. Find the pairs that almost align and make them align, or move them clearly apart.",
    "sibling_size_match": "Neighbours in a row or column differ in size more than in the family. Give siblings one height (or width).",
    "sibling_gap_consistency": "Gaps between neighbours vary more than in the family. Use one gap inside a group and one larger gap between groups.",
    "fit_ratio_median": "Content takes a different share of its container's thickness than in the family. Resize the content or the container to the family's proportion.",
    "fit_ratio_spread": "Content fits its containers inconsistently. The same kind of container should hold the same proportion of content.",
    "fit_centred_share": "A different share of content sits centred in its container than in the family. Check which placements are deliberate.",
    "fit_offset_median": "Content sits higher or lower in its containers than in the family. Match the family's placement, including any optical offset it uses.",
    "fit_offset_spread": "Content sits at varying heights inside like containers. One placement, repeated, is intent; a scatter is error.",
    "beside_ratio_median": "A run beside a shape is taller or shorter, against the shape's thickness, than in the family. Match the family's proportion.",
    "beside_flush_share": "Runs beside shapes line up with the shape's top and bottom more or less often than in the family.",
}


def _window(rgb: np.ndarray) -> np.ndarray:
    h, w = rgb.shape[:2]
    if h * w <= MAX_PIXELS:
        return rgb
    scale = (MAX_PIXELS / float(h * w)) ** 0.5
    nh, nw = int(h * scale), int(w * scale)
    y, x = (h - nh) // 2, (w - nw) // 2
    return rgb[y : y + nh, x : x + nw]


def _components(mask: np.ndarray):
    lab, n = ndimage.label(mask, structure=np.ones((3, 3), dtype=bool))
    if n == 0:
        return lab, [], np.zeros(1, dtype=np.int64)
    return lab, ndimage.find_objects(lab), np.bincount(lab.ravel(), minlength=n + 1)


def _cluster_runs(boxes: list) -> tuple:
    """
    Join small marks that sit in a row into runs. A box is (x0, y0, x1, y1), exclusive ends.
    Returns (runs, singles): a run is the union box of two or more marks.
    """
    if not boxes:
        return [], []
    order = sorted(range(len(boxes)), key=lambda i: (boxes[i][0], boxes[i][1]))
    runs: list = []   # [x0, y0, x1, y1, members]
    open_runs: list = []
    for i in order:
        x0, y0, x1, y1 = boxes[i]
        h = y1 - y0
        best = None
        keep = []
        for r in open_runs:
            rx0, ry0, rx1, ry1, _ = runs[r]
            rh = ry1 - ry0
            limit = 0.9 * max(h, rh)
            if x0 - rx1 > limit + 1:
                continue                       # this run has ended: nothing further right can join it
            keep.append(r)
            overlap = min(y1, ry1) - max(y0, ry0)
            if overlap >= 0.5 * min(h, rh) and best is None:
                best = r
        open_runs = keep
        if best is None:
            runs.append([x0, y0, x1, y1, 1])
            open_runs.append(len(runs) - 1)
        else:
            r = runs[best]
            r[0], r[1], r[2], r[3], r[4] = min(r[0], x0), min(r[1], y0), max(r[2], x1), max(r[3], y1), r[4] + 1
    joined = [tuple(r[:4]) for r in runs if r[4] >= 2]
    singles = [tuple(r[:4]) for r in runs if r[4] == 1]
    return joined, singles


def _local_extent(filled: np.ndarray, box: tuple) -> Optional[tuple]:
    """Top and bottom of the container along the content's own columns."""
    x0, y0, x1, y1 = box
    cy = (y0 + y1) // 2
    cols = np.unique(np.linspace(x0, x1 - 1, num=min(16, max(1, x1 - x0))).astype(int))
    tops, bots = [], []
    for c in cols:
        col = filled[:, c]
        if not col[cy]:
            continue
        above = np.flatnonzero(~col[: cy + 1])
        below = np.flatnonzero(~col[cy:])
        tops.append(int(above[-1]) + 1 if above.size else 0)
        bots.append(cy + int(below[0]) - 1 if below.size else len(col) - 1)
    if len(tops) < max(1, len(cols) // 2):
        return None
    return float(np.median(tops)), float(np.median(bots))


def _fit(filled: np.ndarray, ink: np.ndarray, box: tuple) -> Optional[dict]:
    ext = _local_extent(filled, box)
    if ext is None:
        return None
    top, bot = ext
    thick = bot - top + 1.0
    x0, y0, x1, y1 = box
    height = float(y1 - y0)
    if thick < 8 or height / thick < 0.2 or height / thick > 1.05:
        return None                            # not a tight containment: content in a large panel
    above, below = y0 - top, bot - (y1 - 1)
    rows = np.flatnonzero(ink[y0:y1, x0:x1].any(axis=1))
    weights = ink[y0:y1, x0:x1].sum(axis=1).astype(np.float64)
    centroid = y0 + (float((np.arange(y1 - y0) * weights).sum() / weights.sum()) if weights.sum() else (y1 - y0 - 1) / 2.0)
    centre = (top + bot) / 2.0
    return {
        "thickness": thick,
        "ratio": height / thick,
        "offset": ((above - below) / 2.0) / thick,          # geometric: + means the content sits low
        "optical_offset": (centroid - centre) / thick,       # where the ink's weight sits
        "centred": abs(above - below) <= max(2.0, 0.08 * thick),
        "rows": int(rows.size),
    }


def _beside(lab: np.ndarray, shape_ids: set, run: tuple, out: list) -> None:
    """A run and the shape it meets along its own row: read the shape where they meet."""
    x0, y0, x1, y1 = run
    height = y1 - y0
    cy = (y0 + y1) // 2
    reach = int(2 * height)
    for cols in (range(x0 - 1, max(-1, x0 - 1 - reach), -1), range(x1, min(lab.shape[1], x1 + reach))):
        for c in cols:
            owner = int(lab[cy, c])
            if not owner:
                continue
            if owner in shape_ids:
                col = lab[:, c] == owner
                above = np.flatnonzero(~col[: cy + 1])
                below = np.flatnonzero(~col[cy:])
                top = int(above[-1]) + 1 if above.size else 0
                bot = cy + int(below[0]) - 1 if below.size else len(col) - 1
                thick = bot - top + 1.0
                if thick >= 4 and 0.2 <= height / thick <= 3.0:
                    lim = max(2.0, 0.08 * thick)
                    out.append({"ratio": height / thick,
                                "flush": abs(y0 - top) <= lim and abs((y1 - 1) - bot) <= lim})
            break                              # the first thing met on this side, shape or not


def _level(rgb: np.ndarray, region: np.ndarray, ground: np.ndarray, full_h: int, depth: int,
           ox: int, oy: int, elements: list, fits: list, beside: list) -> None:
    """Find elements and fits in one surface, then look inside any shape large enough to be a surface."""
    fg = region & (np.abs(rgb.astype(np.int16) - ground.astype(np.int16)).max(axis=-1) > GROUND_STEP)
    lab, slices, area = _components(fg)
    if not slices:
        return
    glyph_max = max(6.0, 0.05 * full_h)
    region_area = float(region.sum())
    marks, shapes = [], []
    for i, s in enumerate(slices, start=1):
        a = int(area[i])
        if a < 6:
            continue
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        box = (s[1].start, s[0].start, s[1].stop, s[0].stop)
        # A mark is small and letter-like. A small solid block wider than it is tall is a shape:
        # letters that wide (m, w) are never solid rectangles.
        solid_block = a >= 0.95 * h * w and w > 1.3 * h
        if 4 <= h <= glyph_max and w <= 2.2 * h and not solid_block:
            marks.append(box)
        else:
            shapes.append((i, s, box, a))

    runs, singles = _cluster_runs(marks)
    interiors = np.zeros(rgb.shape[:2], dtype=np.int32)     # which outlined container an empty interior belongs to
    outlined: dict = {}

    for i, s, box, a in sorted(shapes, key=lambda t: -t[3]):
        h, w = box[3] - box[1], box[2] - box[0]
        if min(h, w) < 8 or a < 64:
            elements.append((box[0] + ox, box[1] + oy, box[2] + ox, box[3] + oy, a))
            continue
        m = lab[s] == i
        filled = ndimage.binary_fill_holes(m)
        filled_area = float(filled.sum())
        solid = a / filled_area
        sub = rgb[s]
        sample = sub[m]
        fill = np.median(sample[:: max(1, len(sample) // 5000)], axis=0)
        if solid >= 0.6 and a >= SURFACE_SHARE * region_area and depth < MAX_DEPTH:
            # A surface: its contents are elements in their own right.
            inner_region = ndimage.binary_erosion(filled, iterations=2)
            _level(sub, inner_region, fill, full_h, depth + 1, ox + box[0], oy + box[1], elements, fits, beside)
            continue
        elements.append((box[0] + ox, box[1] + oy, box[2] + ox, box[3] + oy, a))
        if solid >= 0.6:
            # A filled container: whatever differs from its fill, inside it, is its content.
            core = ndimage.binary_erosion(filled, iterations=2)
            ink = core & (np.abs(sub.astype(np.int16) - fill.astype(np.int16)).max(axis=-1) > EDGE_STEP)
            if not ink.any():
                continue
            _, islices, iarea = _components(ink)
            inner = [(t[1].start, t[0].start, t[1].stop, t[0].stop) for k, t in enumerate(islices, start=1) if iarea[k] >= 4]
            iruns, isingles = _cluster_runs(inner)
            for run in iruns + [b for b in isingles if (b[2] - b[0]) * (b[3] - b[1]) >= 16]:
                f = _fit(filled, ink, run)
                if f:
                    fits.append(f)
        elif filled_area <= SURFACE_SHARE * region_area:
            # An outlined container: remember its interior, and fit the runs found inside it below.
            hollow = filled & ~m
            interiors[s][hollow] = i
            outlined[i] = (s, filled)

    shape_ids = {t[0] for t in shapes}
    for run in runs:
        _beside(lab, shape_ids, run, beside)
        elements.append((run[0] + ox, run[1] + oy, run[2] + ox, run[3] + oy, (run[2] - run[0]) * (run[3] - run[1])))
        cy, cx = (run[1] + run[3]) // 2, (run[0] + run[2]) // 2
        owner = int(interiors[cy, cx])
        if owner:
            s, filled = outlined[owner]
            local = (run[0] - s[1].start, run[1] - s[0].start, run[2] - s[1].start, run[3] - s[0].start)
            if local[0] >= 0 and local[1] >= 0 and local[2] <= filled.shape[1] and local[3] <= filled.shape[0]:
                f = _fit(filled, fg[s], local)
                if f:
                    fits.append(f)
    for b in singles:
        if (b[2] - b[0]) * (b[3] - b[1]) >= 16:
            elements.append((b[0] + ox, b[1] + oy, b[2] + ox, b[3] + oy, (b[2] - b[0]) * (b[3] - b[1])))


def _share_near_modes(values: np.ndarray, tol: int) -> tuple:
    """(commonest value, share of values within tol of the two commonest)."""
    if values.size < 8:
        return 0, None
    v = np.round(values).astype(np.int64)
    v = v[(v >= 0) & (v <= 4000)]
    if v.size < 8:
        return 0, None
    hist = np.bincount(v)
    order = np.argsort(-hist, kind="stable")
    top = [int(order[0])]
    for cand in order[1:]:
        if abs(int(cand) - top[0]) > tol:
            top.append(int(cand))
            break
    near = np.zeros(v.shape, dtype=bool)
    for t in top:
        near |= np.abs(v - t) <= tol
    return top[0], float(near.mean())


def measure(img: Img, background: Optional[tuple] = None) -> dict:
    if ndimage is None:
        return {"available": False, "reason": "scipy is not installed", "metrics": {m: None for m in METRICS}}
    rgb = _window(img.rgb)
    h, w = rgb.shape[:2]
    ground = np.asarray(background if background is not None else _core.estimate_background(rgb), dtype=np.float64)
    elements: list = []
    fits: list = []
    beside: list = []
    unit = min(w, h)                           # a tall full-page capture is no denser than a short one
    _level(rgb, np.ones((h, w), dtype=bool), ground, unit, 0, 0, 0, elements, fits, beside)

    tol = max(1, int(round(w / 1900.0)))
    near_band = 4 * tol + 2
    radius = 0.15 * unit
    out = {m: None for m in METRICS}
    info = {"elements": len(elements), "fits": len(fits), "beside": len(beside), "tol_px": tol, "near_band_px": near_band,
            "measured_window": [w, h], "sibling_gap_px": 0}

    if len(elements) >= 8:
        els = sorted(elements, key=lambda e: -e[4])[:MAX_ELEMENTS]
        b = np.asarray([e[:4] for e in els], dtype=np.float32)
        x0, y0, x1, y1 = b[:, 0], b[:, 1], b[:, 2], b[:, 3]
        dx = np.maximum(0, np.maximum(x0[:, None] - x1[None, :], x0[None, :] - x1[:, None]))
        dy = np.maximum(0, np.maximum(y0[:, None] - y1[None, :], y0[None, :] - y1[:, None]))
        dist = np.hypot(dx, dy)
        np.fill_diagonal(dist, np.inf)
        local = dist <= radius
        has_neighbour = local.any(axis=1)
        # Near misses are judged against the closest few neighbours only. On a dense screen
        # some element within reach is always a few pixels off by chance; the ones next to
        # you are the ones you were meant to line up with.
        k = min(NEAREST, dist.shape[1] - 1)
        closest = np.zeros_like(local)
        idx = np.argpartition(dist, k - 1, axis=1)[:, :k]
        np.put_along_axis(closest, idx, True, axis=1)
        closest &= local
        aligned = near = total = 0
        for edge in (x0, x1, y0, y1):
            raw = np.abs(edge[:, None] - edge[None, :])
            d = np.where(local, raw, np.inf)[has_neighbour]
            total += d.shape[0]
            aligned += int((d <= tol).any(axis=1).sum())
            d = np.where(closest, raw, np.inf)[has_neighbour]
            # A near miss counts even when the edge also aligns with some third element:
            # two neighbours three pixels apart are still three pixels apart.
            near += int(((d > tol) & (d <= near_band)).any(axis=1).sum())
        if total:
            out["aligned_edge_share"] = round(aligned / total, 4)
            out["near_miss_share"] = round(near / total, 4)

        # Siblings: the nearest neighbour to the right in the same row, and below in the same column.
        heights, widths = y1 - y0, x1 - x0
        size_hits, size_n, gaps = 0, 0, []
        for (a0, a1, c0, c1, span, cross) in ((x0, x1, y0, y1, heights, heights), (y0, y1, x0, x1, widths, widths)):
            overlap = np.minimum(c1[:, None], c1[None, :]) - np.maximum(c0[:, None], c0[None, :])
            same_line = overlap >= 0.8 * np.minimum(span[:, None], span[None, :])
            gap = a0[None, :] - a1[:, None]                 # from i's far edge to j's near edge
            ok = same_line & (gap >= 0) & (gap <= radius)
            np.fill_diagonal(ok, False)
            g = np.where(ok, gap, np.inf)
            j = g.argmin(axis=1)
            has = np.isfinite(g[np.arange(len(j)), j])
            idx = np.flatnonzero(has)
            size_n += idx.size
            size_hits += int((np.abs(cross[idx] - cross[j[idx]]) <= tol).sum())
            gaps.append(g[idx, j[idx]])
        if size_n >= 8:
            out["sibling_size_match"] = round(size_hits / size_n, 4)
            mode, share = _share_near_modes(np.concatenate(gaps), tol)
            info["sibling_gap_px"] = mode
            out["sibling_gap_consistency"] = None if share is None else round(share, 4)

    if len(fits) >= MIN_FITS:
        ratio = np.asarray([f["ratio"] for f in fits])
        offset = np.asarray([f["offset"] for f in fits])
        optical = np.asarray([f["optical_offset"] for f in fits])
        med = float(np.median(ratio))
        out["fit_ratio_median"] = round(med, 4)
        # Spread is half the 10th-to-90th percentile range: one stray instance in a hundred does
        # not move it, one in ten does. A median deviation would hide anything short of half.
        spread = lambda v: float(np.percentile(v, 90) - np.percentile(v, 10)) / 2.0  # noqa: E731
        out["fit_ratio_spread"] = round(spread(ratio) / med, 4) if med else None
        out["fit_centred_share"] = round(float(np.mean([f["centred"] for f in fits])), 4)
        out["fit_offset_median"] = round(float(np.median(offset)), 4)
        out["fit_offset_spread"] = round(spread(offset), 4)
        info["fit_optical_offset_median"] = round(float(np.median(optical)), 4)
        info["fit_thickness_px_median"] = round(float(np.median([f["thickness"] for f in fits])), 1)
        edges = np.linspace(0.2, 1.0, 9)
        info["fit_ratio_histogram"] = {f"{edges[i]:.1f}-{edges[i + 1]:.1f}": int(((ratio >= edges[i]) & (ratio < edges[i + 1] + (1 if i == 7 else 0))).sum())
                                       for i in range(8)}
    if len(beside) >= MIN_FITS:
        br = np.asarray([b["ratio"] for b in beside])
        out["beside_ratio_median"] = round(float(np.median(br)), 4)
        out["beside_flush_share"] = round(float(np.mean([b["flush"] for b in beside])), 4)
    return {"available": True, **info, "metrics": out}


# ── A neutral scene for the self-test: cards, buttons, a table. No system's look. ──

def scene(label_dy=0, low_every=0, small_every=0, nudge_every=0, gap_jitter=False, tall_every=0,
          beside_scale=1.0) -> np.ndarray:
    h, w = 800, 1280
    rgb = np.full((h, w, 3), 238, dtype=np.uint8)
    slate, ink, pale = (52, 64, 84), (20, 24, 32), (250, 250, 252)

    def rect(x, y, bw, bh, colour):
        rgb[y : y + bh, x : x + bw] = colour

    def label(x, y, bh, count, colour, scale=1.0):
        gh = int(round(18 * scale))
        gw = max(4, int(round(10 * scale)))
        top = y + (bh - gh) // 2
        for k in range(count):
            rect(x + k * (gw + 4), top, gw, gh, colour)

    n = 0
    for row in range(4):                                   # filled buttons with a label in each
        for col in range(5):
            n += 1
            x = 60 + col * (200 + 16) + ((-9, 0, 5, 11)[n % 4] if gap_jitter else 0)
            y = 60 + row * (48 + 16) + ((0, 5, -4, 3)[n % 4] if gap_jitter else 0)
            if nudge_every and n % nudge_every == 0:
                x += 3
            bh = 48 + (9 if tall_every and n % tall_every == 0 else 0)
            rect(x, y, 200, bh, slate)
            dy = label_dy + (6 if low_every and n % low_every == 0 else 0)
            sc = 0.6 if small_every and n % small_every == 0 else 1.0
            label(x + 24, y + dy, bh, 6, pale, sc)
    for col in range(5):                                   # outlined boxes with a label in each
        x, y = 60 + col * 216, 340
        rect(x, y, 200, 48, ink)
        rect(x + 2, y + 2, 196, 44, (238, 238, 238))
        label(x + 24, y + label_dy, 48, 5, ink)
    for k in range(6):                                     # shape, run, shape: a run as tall as what it sits beside
        x = 60 + k * 200
        rect(x, 308, 60, 24, slate)
        gh = int(round(24 * beside_scale))
        for g in range(4):
            rect(x + 68 + g * 16, 308 + (24 - gh) // 2, 12, gh, ink)
        rect(x + 68 + 4 * 16 + 4, 308, 40, 24, slate)
    for row in range(10):                                  # a table of runs on the page ground
        y = 430 + row * 30
        jig = (-9, 0, 5, 11)[row % 4] if gap_jitter else 0
        label(60, y, 18, 9, ink)
        label(360 + jig, y, 18, 6, ink)
        label(660 - jig, y, 18, 12, ink)
        rect(60, y + 24 + ((0, 3, -2, 5)[row % 4] if gap_jitter else 0), 900, 1, (200, 204, 210))
    return rgb


def self_test_rows() -> list:
    """Cases for the census self-test: (case, expected, observed, detail)."""
    rows = []
    if ndimage is None:
        return [("relations/available", "yes", "no", "scipy is not installed")]
    base = measure(_core.from_array(scene()))["metrics"]
    again = measure(_core.from_array(scene()))["metrics"]
    rows.append(("relations/determinism", "equal", "equal" if base == again else "differs", ""))

    def moved(metric, rgb, direction, least):
        got = measure(_core.from_array(rgb))["metrics"][metric]
        delta = None if got is None or base[metric] is None else got - base[metric]
        ok = delta is not None and (delta >= least if direction > 0 else delta <= -least)
        rows.append((f"relations/planted/{metric}", "caught", "caught" if ok else "missed",
                     f"{base[metric]} -> {got}"))

    moved("near_miss_share", scene(nudge_every=2), +1, 0.04)                 # every other button 3 px off
    moved("fit_ratio_spread", scene(small_every=2), +1, 0.05)                # every other label smaller
    moved("fit_offset_spread", scene(low_every=2), +1, 0.03)                 # every other label sits low
    moved("fit_centred_share", scene(low_every=2), -1, 0.20)
    moved("sibling_gap_consistency", scene(gap_jitter=True), -1, 0.10)       # gaps wander
    moved("sibling_size_match", scene(tall_every=3), -1, 0.08)               # a third of the buttons taller
    moved("beside_flush_share", scene(beside_scale=0.7), -1, 0.30)           # runs shorter than the shapes beside them
    # A placement used everywhere is intent: the spread stays quiet while the median moves.
    low = measure(_core.from_array(scene(label_dy=4)))["metrics"]
    quiet = low["fit_offset_spread"] is not None and abs(low["fit_offset_spread"] - base["fit_offset_spread"]) <= 0.01
    shifted = low["fit_offset_median"] is not None and low["fit_offset_median"] - base["fit_offset_median"] >= 0.05
    rows.append(("relations/intent/consistent_offset", "median moves, spread quiet",
                 "median moves, spread quiet" if (quiet and shifted) else "confused",
                 f"median {base['fit_offset_median']} -> {low['fit_offset_median']}, spread {base['fit_offset_spread']} -> {low['fit_offset_spread']}"))
    return rows
