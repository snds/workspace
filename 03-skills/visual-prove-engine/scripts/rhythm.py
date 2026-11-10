"""
rhythm.py — do paired elements break at the same places, and is one mark drawn at one size?

Two faults that a weight measure cannot see, because neither changes how much ink there is.

  pair-breaks   Two stacks of blocks that read as a pair (side by side over the same
                span) each carry breaks, and the breaks do not line up.
                Elements grouped by likeness should share a rhythm. Breaks that nearly line
                up are the worst case and are counted apart.
  mark-sizes    A small mark (a dot, a square, a tick) appears in one colour and one shape
                at two sizes that are close but not equal. That is what scaling a part does
                to the marks it carries: the same decoration, drawn at an unrelated size.

A stack is a run of solid blocks that share two edges: the same left and right for a
column, the same top and bottom for a row. A break is a small gap between two of them. A
large gap is not a break; something may be drawn across it.

Both findings point; they do not decide. A size ladder chosen on purpose and a pair whose
two halves are meant to differ are both fair, and the finding should then be read and left.

No design system is named. Ground is the commonest colour. Blocks and marks are found as
connected regions of flat colour.
"""
from __future__ import annotations

import numpy as np

from . import _core
from ._core import Img

try:
    from scipy import ndimage
except Exception:  # noqa: BLE001
    ndimage = None

NORM_WIDTH = 1280
COLOURS = 14             # the commonest flat colours are searched for blocks and marks
BLOCK_SOLID = 0.88       # a block fills its bounding box
BLOCK_MIN = 10           # shortest side of a block, pixels at NORM_WIDTH
EDGE_TOL = 2.0           # two blocks share an edge within this
BREAK_MAX = 0.03         # a gap wider than this share of the image is not a break
ALIGN_TOL = 1.5          # two breaks line up within this
NEAR_MISS = 8.0          # and nearly line up within this
OVERLAP_MIN = 0.7        # share of the longer stack that the pair must span together
ADJACENT_MAX = 0.6       # side by side: the gap is under this share of the wider stack
ALIGNED_MIN = 0.5        # under this share of breaks lining up, the pair is a finding

MARK_MAX = 0.016         # longest side of a mark, as a share of the image width
MARK_MIN_PX = 5          # at native size; smaller is antialiasing
MARK_SOLID = 0.70
FIELD_MIN = 0.92         # share of the ring round a mark that is one flat colour
SIZE_TOL = 0.10          # two marks are one size within this
RATIO_MIN, RATIO_MAX = 1.2, 2.4   # a second size this far from the first: close, but not equal

FIX = {
    "rhythm/pair-breaks": ("Two stacks that read as a pair break at different places. Give them one rhythm: put "
                           "the breaks at the same positions, or leave one of them whole so the difference is plain."),
    "rhythm/mark-sizes": ("One mark appears at two sizes that are close but not equal. If a part was scaled to "
                          "fit, redraw it at the new size and keep its marks at their one size."),
}


def _keys(rgb: np.ndarray) -> np.ndarray:
    q = (rgb // 12).astype(np.int64)
    return q[..., 0] * 1024 + q[..., 1] * 32 + q[..., 2]


def _flat_regions(rgb: np.ndarray, colours: int):
    """Connected regions of each common flat colour: yields (colour_key, labels, slices, areas)."""
    keys = _keys(rgb)
    counts = np.bincount(keys.ravel())
    for key in np.argsort(counts)[::-1][:colours]:
        if counts[key] < 12:
            break
        lab, n = ndimage.label(keys == key)
        if n == 0:
            continue
        yield int(key), lab, ndimage.find_objects(lab), np.bincount(lab.ravel(), minlength=n + 1)[1:]


def _blocks(rgb: np.ndarray) -> list:
    out = []
    h, w = rgb.shape[:2]
    for key, lab, slices, areas in _flat_regions(rgb, COLOURS):
        for i, sl in enumerate(slices):
            bh, bw = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if min(bh, bw) < BLOCK_MIN or bh * bw > 0.5 * h * w:
                continue
            if areas[i] / float(bh * bw) < BLOCK_SOLID:
                continue
            out.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    return out


def _stacks(blocks: list, limit: float) -> list:
    """Columns: blocks that share left and right edges. Returns [{x0,x1,y0,y1,breaks:[y], pieces:n}]."""
    stacks = []
    used = set()
    order = sorted(range(len(blocks)), key=lambda i: (blocks[i][0], blocks[i][2], blocks[i][1]))
    for i in order:
        if i in used:
            continue
        x0, _, x1, _ = blocks[i]
        members = [j for j in order if j not in used and abs(blocks[j][0] - x0) <= EDGE_TOL and abs(blocks[j][2] - x1) <= EDGE_TOL]
        if len(members) < 1:
            continue
        members.sort(key=lambda j: blocks[j][1])
        run = [members[0]]
        for j in members[1:]:
            run.append(j)
        used.update(run)
        ys = [(blocks[j][1], blocks[j][3]) for j in run]
        breaks = []
        for (a0, a1), (b0, b1) in zip(ys, ys[1:]):
            gap = b0 - a1
            if 0 < gap <= limit:
                breaks.append((a1 + b0) / 2.0)
        if x1 - x0 >= BLOCK_MIN and (ys[-1][1] - ys[0][0]) >= 4 * (x1 - x0) * 0.25:
            stacks.append({"x0": x0, "x1": x1, "y0": ys[0][0], "y1": ys[-1][1], "breaks": breaks, "pieces": len(run)})
    return stacks


def _pair_findings(rgb: np.ndarray, scale: float, flipped: bool) -> list:
    h, w = rgb.shape[:2]
    stacks = [s for s in _stacks(_blocks(rgb), BREAK_MAX * max(h, w)) if (s["y1"] - s["y0"]) >= 0.15 * h]
    out = []
    for i in range(len(stacks)):
        for j in range(i + 1, len(stacks)):
            a, b = stacks[i], stacks[j]
            lo, hi = max(a["y0"], b["y0"]), min(a["y1"], b["y1"])
            longer = max(a["y1"] - a["y0"], b["y1"] - b["y0"])
            if hi - lo < OVERLAP_MIN * longer:
                continue
            wa, wb = a["x1"] - a["x0"], b["x1"] - b["x0"]
            gap = max(a["x0"], b["x0"]) - min(a["x1"], b["x1"])
            if not (0 <= gap <= ADJACENT_MAX * max(wa, wb)):   # a pair is two stacks side by side
                continue
            ba = [y for y in a["breaks"] if lo <= y <= hi]
            bb = [y for y in b["breaks"] if lo <= y <= hi]
            if not ba or not bb:
                continue
            few, many = (ba, bb) if len(ba) <= len(bb) else (bb, ba)
            dist = [min(abs(y - z) for z in many) for y in few]
            aligned = sum(1 for d in dist if d <= ALIGN_TOL)
            near = sum(1 for d in dist if ALIGN_TOL < d <= NEAR_MISS)
            share = aligned / float(len(few))
            if share >= ALIGNED_MIN and len(ba) == len(bb):
                continue
            if share >= ALIGNED_MIN and near == 0 and abs(len(ba) - len(bb)) <= 1:
                continue

            def box(s):
                r = [s["x0"], s["y0"], s["x1"], s["y1"]]
                if flipped:
                    r = [r[1], r[0], r[3], r[2]]
                return [int(v * scale) for v in r]

            out.append({"rule": "rhythm/pair-breaks", "where": [box(a), box(b)], "direction": "rows" if flipped else "columns",
                        "breaks": [len(ba), len(bb)], "lined_up": aligned, "nearly": near,
                        "lined_up_share": round(share, 2), "fix": FIX["rhythm/pair-breaks"]})
    return out


def _marks(rgb: np.ndarray) -> list:
    h, w = rgb.shape[:2]
    limit = max(MARK_MIN_PX + 1, MARK_MAX * w)
    keys = _keys(rgb)
    raw = []
    for key, lab, slices, areas in _flat_regions(rgb, COLOURS):
        for i, sl in enumerate(slices):
            bh, bw = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            big, small = max(bh, bw), min(bh, bw)
            if big > limit or small < MARK_MIN_PX:
                continue
            fill = areas[i] / float(bh * bw)
            if fill < MARK_SOLID:
                continue
            # a mark sits on a plain field: the ring round it is one flat colour. Small shapes inside a
            # drawing have busy rings and are left alone; they are the drawing, not marks on it.
            pad = max(3, int(round(0.8 * big)))
            y0, y1 = max(0, sl[0].start - pad), min(h, sl[0].stop + pad)
            x0, x1 = max(0, sl[1].start - pad), min(w, sl[1].stop + pad)
            ring = keys[y0:y1, x0:x1][lab[y0:y1, x0:x1] != (i + 1)]
            if ring.size == 0:
                continue
            vals, cnt = np.unique(ring, return_counts=True)
            if cnt.max() / float(ring.size) < FIELD_MIN:
                raw.append({"key": key, "field": -1, "x": sl[1].start, "y": sl[0].start, "w": bw, "h": bh, "fill": fill, "plain": False})
                continue
            raw.append({"key": key, "field": int(vals[cnt.argmax()]), "x": sl[1].start, "y": sl[0].start, "w": bw, "h": bh, "fill": fill, "plain": True})
    # drop marks that sit in a run of like marks on one line: letters, digits, dashes, table cells
    kept = []
    by_key = {}
    for m in raw:
        by_key.setdefault(m["key"], []).append(m)
    for key, ms in by_key.items():
        ms.sort(key=lambda m: m["x"])
        cy = np.array([m["y"] + m["h"] / 2.0 for m in ms])
        cx = np.array([m["x"] + m["w"] / 2.0 for m in ms])
        for k, m in enumerate(ms):
            reach = 3.0 * max(m["h"], m["w"])
            line = (np.abs(cy - cy[k]) <= 0.6 * m["h"]) & (np.abs(cx - cx[k]) <= reach)
            if int(line.sum()) - 1 >= 2 or not m["plain"]:
                continue
            kept.append(m)
    return kept


def _mark_findings(rgb: np.ndarray) -> list:
    out = []
    classes = {}
    for m in _marks(rgb):
        aspect = m["w"] / float(m["h"])
        shape = (m["key"], int(round(np.log2(aspect) / 0.5)), "round" if m["fill"] < 0.9 else "square", m["field"])
        classes.setdefault(shape, []).append(m)
    for shape, ms in classes.items():
        sizes = sorted(max(m["w"], m["h"]) for m in ms)
        groups = []
        for s in sizes:
            if groups and s <= groups[-1][0] * (1 + SIZE_TOL) + 1:
                groups[-1].append(s)
            else:
                groups.append([s])
        groups = [g for g in groups if len(g) >= 2]
        for a, b in zip(groups, groups[1:]):
            ratio = float(np.median(b)) / float(np.median(a))
            if RATIO_MIN <= ratio <= RATIO_MAX:
                small = [m for m in ms if a[0] <= max(m["w"], m["h"]) <= a[-1]]
                large = [m for m in ms if b[0] <= max(m["w"], m["h"]) <= b[-1]]
                out.append({"rule": "rhythm/mark-sizes", "shape": shape[2],
                            "sizes_px": [int(np.median(a)), int(np.median(b))], "counts": [len(small), len(large)],
                            "ratio": round(ratio, 2),
                            "where": [[m["x"], m["y"], m["x"] + m["w"], m["y"] + m["h"]] for m in (small[:3] + large[:3])],
                            "fix": FIX["rhythm/mark-sizes"]})
    return out


def measure(img: Img) -> dict:
    if ndimage is None:
        return {"available": False, "reason": "scipy is not installed", "findings": []}
    rgb = img.rgb
    small = rgb
    if img.width != NORM_WIDTH:
        small = _core.resize_rgb(rgb, NORM_WIDTH, max(1, int(round(img.height * NORM_WIDTH / float(img.width)))))
    scale = img.width / float(NORM_WIDTH)
    findings = _pair_findings(small, scale, False) + _pair_findings(np.ascontiguousarray(small.transpose(1, 0, 2)), scale, True)
    findings += _mark_findings(rgb)
    return {"available": True, "format": "rhythm/1", "image": str(img.path) if img.path else None,
            "findings": findings, "verdict": "clear" if not findings else "look"}


# ── self-test ────────────────────────────────────────────────

def _scene(kind: str) -> np.ndarray:
    rgb = np.full((720, 1280, 3), 8, dtype=np.uint8)
    a, b, mark = (96, 104, 132), (60, 68, 92), (220, 226, 240)

    def column(x, w, cuts, tone):
        edges = [60] + cuts + [660]
        for y0, y1 in zip(edges, edges[1:]):
            rgb[y0 + 4:y1 - 4, x:x + w] = tone

    def square(x, y, s):
        rgb[y:y + s, x:x + s] = mark

    if kind == "pair_same":
        column(500, 90, [200, 420], a)
        column(600, 140, [200, 420], b)
    elif kind == "pair_off":
        column(500, 90, [180, 300, 470], a)
        column(600, 140, [240, 400, 560], b)
    elif kind == "pair_near":
        column(500, 90, [200, 420], a)
        column(600, 140, [206, 426], b)
    elif kind == "one_whole":
        column(500, 90, [], a)
        column(600, 140, [200, 420], b)
    elif kind == "far_apart":                   # different widths, not side by side: not a pair
        column(100, 90, [180, 300, 470], a)
        column(900, 140, [240, 400, 560], b)
    elif kind == "marks_one":
        for i in range(6):
            square(100 + i * 180, 100 + (i % 2) * 300, 14)
    elif kind == "marks_two":
        for i in range(3):
            square(100 + i * 180, 100, 14)
        for i in range(3):
            square(100 + i * 180, 420, 9)
    elif kind == "marks_tiers":                 # a clear ladder, 4x apart, is not a near-size
        for i in range(3):
            square(100 + i * 180, 100, 5)
        for i in range(3):
            square(100 + i * 180, 420, 18)
    elif kind == "text_like":                   # runs of small blocks on a line are writing, not marks
        for row, s in ((100, 14), (300, 9)):
            for i in range(9):
                square(100 + i * (s + 6), row, s)
    return rgb


def self_test() -> dict:
    rows = []

    def found(kind, scale=1):
        rgb = _scene(kind)
        if scale != 1:
            rgb = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
        return {f["rule"] for f in measure(_core.from_array(rgb))["findings"]}

    def row(case, rule, expect_present, got):
        present = rule in got
        rows.append({"case": case, "expect": "found" if expect_present else "absent",
                     "observed": "found" if present else "absent", "ok": present == expect_present})

    if ndimage is None:
        rows.append({"case": "available", "expect": "yes", "observed": "no", "ok": False})
    else:
        row("clean/pair_breaks_line_up", "rhythm/pair-breaks", False, found("pair_same"))
        row("planted/pair_breaks_differ", "rhythm/pair-breaks", True, found("pair_off"))
        row("planted/pair_breaks_nearly_line_up", "rhythm/pair-breaks", True, found("pair_near"))
        row("clean/one_of_the_pair_is_whole", "rhythm/pair-breaks", False, found("one_whole"))
        row("clean/stacks_that_are_not_a_pair", "rhythm/pair-breaks", False, found("far_apart"))
        row("planted/rows_break_differently", "rhythm/pair-breaks", True,
            {f["rule"] for f in measure(_core.from_array(np.ascontiguousarray(_scene("pair_off").transpose(1, 0, 2))))["findings"]})
        row("clean/marks_at_one_size", "rhythm/mark-sizes", False, found("marks_one"))
        row("planted/one_mark_at_two_sizes", "rhythm/mark-sizes", True, found("marks_two"))
        row("clean/a_clear_size_ladder", "rhythm/mark-sizes", False, found("marks_tiers"))
        row("clean/runs_on_a_line_are_writing", "rhythm/mark-sizes", False, found("text_like"))
        row("scale/2x_pair_still_found", "rhythm/pair-breaks", True, found("pair_off", 2))
        row("scale/2x_marks_still_found", "rhythm/mark-sizes", True, found("marks_two", 2))
        x = measure(_core.from_array(_scene("pair_off")))
        y = measure(_core.from_array(_scene("pair_off")))
        rows.append({"case": "determinism/twice", "expect": "equal", "observed": "equal" if x == y else "differs", "ok": x == y})
    ok = sum(1 for r in rows if r["ok"])
    return {"format": "rhythm-self-test/1", "verdict": "calibrated" if ok == len(rows) else "miscalibrated",
            "cases": f"{ok}/{len(rows)}", "rows": rows}
