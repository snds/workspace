"""
balance.py — where the visual weight sits, and where nothing sits.

A composition can pass every check on its parts and still be lopsided: weight piled on
one side, a row that stops halfway with nothing to answer it, or a hole left where a
source had something that was not carried over. This check measures those three things.

Weight is how far a pixel stands off the ground colour. It is summed, not counted, so a
bright block weighs more than a faint line of the same area.

  lean      The centre of weight, as an offset from the centre of the content. Reported
            for the whole image and for each band (a run of rows with content, split from
            the next by an empty gap).
  short     A band whose content stops well short of the width the other bands use.
  voids     The largest empty rectangles inside the content. A void is a hole when content
            closes it on three sides or four. A void open to the edge is margin.

It points; it does not decide. Balance is one good, and meaning is another. A display that
marks a fault on one side is lopsided on purpose, and the finding should then be read and
left. The finding says where to look and what to ask.

No design system is named here. Ground is found by measurement: the commonest colour.
"""
from __future__ import annotations

from typing import Optional

import numpy as np

from . import _core
from ._core import Img

NORM_WIDTH = 640
CELL = 8                 # pixels at NORM_WIDTH; one grid cell
FINE = 2                 # the finer cell used to cut content into blocks
WEIGHT_FULL = 60.0       # a colour this far (CIE76) from ground has full weight
EMPTY_MAX = 0.02         # mean weight under this: the cell is empty
LEAN_MAX = 0.08          # centre of weight further than this share of the extent from centre
BAND_LEAN_MAX = 0.12     # the same inside one band, which is allowed more
BAND_MIN_SHARE = 0.01    # a band lighter than this share of all weight is not judged
SHORT_MAX = 0.75         # a band using less than this share of the common width
VOID_MIN = 0.035         # a void smaller than this share of the content area is not reported
HOLE_MIN = 0.05          # a closed void must be at least this share to be a finding
VOID_MAX_REPORT = 6
SIDE_CLOSED = 0.30       # share of the strip beside a void's side that holds content
HOLE_SIDES = 3
MAX_DEPTH = 6

FIX = {
    "balance/lean": ("The weight of the image sits off centre. Ask whether that is meant. If not, move or "
                     "resize a group toward the light side, or give the light side something that belongs there."),
    "balance/band-lean": ("One band carries its weight to one side. Ask what answers it on the other side, "
                          "or re-space the band across its width."),
    "balance/short-band": ("One band stops short of the width the others use. Extend it, re-space it, or give "
                           "the rest of the row content that belongs there."),
    "balance/hole": ("An empty area is closed in by content on three sides or more. If a source had something "
                     "here, do not copy it by reflex: first re-place what is already on the screen so the space "
                     "is shared out, then see what is still empty."),
}


def _largest_rect(empty: np.ndarray) -> tuple:
    """The largest all-True rectangle: (area, y0, x0, y1, x1), end-exclusive."""
    h, w = empty.shape
    heights = np.zeros(w, dtype=np.int64)
    best = (0, 0, 0, 0, 0)
    for y in range(h):
        heights = np.where(empty[y], heights + 1, 0)
        stack = []
        for x in range(w + 1):
            cur = int(heights[x]) if x < w else 0
            start = x
            while stack and stack[-1][1] >= cur:
                sx, sh = stack.pop()
                area = sh * (x - sx)
                if area > best[0]:
                    best = (area, y - sh + 1, sx, y + 1, x)
                start = sx
            stack.append((start, cur))
    return best


def measure(img: Img, region: Optional[tuple] = None) -> dict:
    rgb = img.rgb
    if region:
        x0, y0, x1, y1 = [int(v) for v in region]
        rgb = rgb[y0:y1, x0:x1]
    src_h, src_w = rgb.shape[:2]
    if src_w != NORM_WIDTH:
        rgb = _core.resize_rgb(rgb, NORM_WIDTH, max(CELL, int(round(src_h * NORM_WIDTH / float(src_w)))))
    scale = src_w / float(NORM_WIDTH)
    ox, oy = (region[0], region[1]) if region else (0, 0)
    h, w = rgb.shape[:2]
    quant = (rgb // 8).reshape(-1, 3).astype(np.int64)
    keys = quant[:, 0] * 1024 + quant[:, 1] * 32 + quant[:, 2]
    top = int(np.bincount(keys).argmax())
    ground = np.array([(top // 1024) * 8 + 4, ((top // 32) % 32) * 8 + 4, (top % 32) * 8 + 4], dtype=np.uint8)
    lab = _core.srgb_to_lab(rgb)
    glab = _core.srgb_to_lab(ground.reshape(1, 1, 3))[0, 0]
    weight = np.clip(np.sqrt(((lab - glab) ** 2).sum(axis=2)) / WEIGHT_FULL, 0.0, 1.0)
    gh, gw = h // CELL, w // CELL
    grid = weight[: gh * CELL, : gw * CELL].reshape(gh, CELL, gw, CELL).mean(axis=(1, 3))
    full = grid > EMPTY_MAX
    if not full.any():
        return {"available": True, "format": "balance/1", "verdict": "clear", "findings": [], "note": "no content"}
    ys, xs = np.flatnonzero(full.any(axis=1)), np.flatnonzero(full.any(axis=0))
    by0, by1, bx0, bx1 = int(ys[0]), int(ys[-1]) + 1, int(xs[0]), int(xs[-1]) + 1
    g = grid[by0:by1, bx0:bx1]
    f = full[by0:by1, bx0:bx1]
    ch, cw = g.shape
    total = float(g.sum())

    def px(cx0, cy0, cx1, cy1):
        return [int(ox + (bx0 + cx0) * CELL * scale), int(oy + (by0 + cy0) * CELL * scale),
                int(ox + (bx0 + cx1) * CELL * scale), int(oy + (by0 + cy1) * CELL * scale)]

    def lean(block):
        t = float(block.sum())
        if t <= 0:
            return 0.0, 0.0
        bh, bw = block.shape
        cx = float((block.sum(axis=0) * (np.arange(bw) + 0.5)).sum()) / t
        cy = float((block.sum(axis=1) * (np.arange(bh) + 0.5)).sum()) / t
        return round(cx / bw - 0.5, 3), round(cy / bh - 0.5, 3)

    findings = []
    lx, ly = lean(g)
    if max(abs(lx), abs(ly)) >= LEAN_MAX:
        findings.append({"rule": "balance/lean", "where": px(0, 0, cw, ch), "lean_x": lx, "lean_y": ly, "fix": FIX["balance/lean"]})

    # blocks: cut the content along empty gaps, rows first, then columns, a few levels deep.
    # A band is one of the row pieces of a block; it is judged against that block's width.
    def runs(mask):
        out, start = [], None
        for i in range(len(mask) + 1):
            on = i < len(mask) and mask[i]
            if on and start is None:
                start = i
            elif not on and start is not None:
                out.append((start, i))
                start = None
        return out

    band_rows = []
    # bands are cut on a finer grid than voids are found on, so a narrow gutter still separates blocks
    fh, fw = h // FINE, w // FINE
    gfine = weight[: fh * FINE, : fw * FINE].reshape(fh, FINE, fw, FINE).mean(axis=(1, 3))
    k = CELL // FINE
    gfine = gfine[by0 * k:by1 * k, bx0 * k:bx1 * k]
    state = {"f": gfine > EMPTY_MAX}
    ftotal = float(gfine.sum())

    def fpx(cx0, cy0, cx1, cy1):
        return [int(ox + (bx0 * CELL + cx0 * FINE) * scale), int(oy + (by0 * CELL + cy0 * FINE) * scale),
                int(ox + (bx0 * CELL + cx1 * FINE) * scale), int(oy + (by0 * CELL + cy1 * FINE) * scale)]

    def cut(x0c, y0c, x1c, y1c, depth):
        ff = state["f"]
        sub = ff[y0c:y1c, x0c:x1c]
        rws = [r for r in runs(sub.any(axis=1))]
        if len(rws) > 1:
            for ra, rb in rws:
                block = np.where(sub[ra:rb], gfine[y0c + ra:y0c + rb, x0c:x1c], 0.0)
                cols = np.flatnonzero(sub[ra:rb].any(axis=0))
                share = float(block.sum()) / ftotal
                blx, _ = lean(block)
                used = (int(cols[-1]) + 1 - int(cols[0])) / float(x1c - x0c)
                row = {"where": fpx(x0c, y0c + ra, x1c, y0c + rb), "weight_share": round(share, 3), "lean_x": blx,
                       "width_used": round(used, 3)}
                band_rows.append(row)
                # a piece using under a fifth of the width is a side element, not a row that stops short
                if share >= BAND_MIN_SHARE and (x1c - x0c) >= 0.4 * gfine.shape[1] and used >= 0.2:
                    if abs(blx) >= BAND_LEAN_MAX:
                        findings.append({"rule": "balance/band-lean", **row, "fix": FIX["balance/band-lean"]})
                    if used < SHORT_MAX:
                        findings.append({"rule": "balance/short-band", **row, "fix": FIX["balance/short-band"]})
                if depth < MAX_DEPTH:
                    cut(x0c + int(cols[0]), y0c + ra, x0c + int(cols[-1]) + 1, y0c + rb, depth + 1)
            return
        cls = runs(sub.any(axis=0))
        if len(cls) > 1:
            if depth < MAX_DEPTH:
                for ca, cb in cls:
                    rr = np.flatnonzero(sub[:, ca:cb].any(axis=1))
                    cut(x0c + ca, y0c + int(rr[0]), x0c + cb, y0c + int(rr[-1]) + 1, depth + 1)
            return
        # nothing to cut: one piece joins this block, as a frame or a side rail does. Set that piece
        # aside once and cut what it holds.
        if depth >= MAX_DEPTH or sub.size < 400:
            return
        lab_img, n = _core.label_components(sub)
        if n < 2:
            return
        sizes = np.bincount(lab_img.ravel(), minlength=n + 1)[1:]
        comp = lab_img == int(sizes.argmax()) + 1
        cy, cx = np.flatnonzero(comp.any(axis=1)), np.flatnonzero(comp.any(axis=0))
        bh, bw = sub.shape
        if (cy[-1] + 1 - cy[0]) >= 0.7 * bh and (cx[-1] + 1 - cx[0]) >= 0.7 * bw:
            state["framed"] += 1
            ff[y0c:y1c, x0c:x1c] = sub & ~comp
            rest = ff[y0c:y1c, x0c:x1c]
            ry, rx = np.flatnonzero(rest.any(axis=1)), np.flatnonzero(rest.any(axis=0))
            if ry.size and rx.size:
                cut(x0c + int(rx[0]), y0c + int(ry[0]), x0c + int(rx[-1]) + 1, y0c + int(ry[-1]) + 1, depth + 1)

    FH, FW = gfine.shape
    state["framed"] = 0
    cut(0, 0, FW, FH, 0)
    framed = state["framed"]

    # voids: largest empty rectangles, peeled one at a time
    empty = ~f
    voids = []
    area_all = float(ch * cw)
    for _ in range(VOID_MAX_REPORT):
        a, vy0, vx0, vy1, vx1 = _largest_rect(empty)
        if a / area_all < VOID_MIN:
            break
        strips = {"top": f[max(0, vy0 - 2):vy0, vx0:vx1], "bottom": f[vy1:vy1 + 2, vx0:vx1],
                  "left": f[vy0:vy1, max(0, vx0 - 2):vx0], "right": f[vy0:vy1, vx1:vx1 + 2]}
        closed = [k for k, s in strips.items() if s.size and float(s.mean()) >= SIDE_CLOSED]
        v = {"where": px(vx0, vy0, vx1, vy1), "share_of_content": round(a / area_all, 3), "closed_sides": closed}
        voids.append(v)
        if len(closed) >= HOLE_SIDES and a / area_all >= HOLE_MIN:
            findings.append({"rule": "balance/hole", **v, "fix": FIX["balance/hole"]})
        empty = empty.copy()
        empty[vy0:vy1, vx0:vx1] = False
    return {"available": True, "format": "balance/1", "image": str(img.path) if img.path else None,
            "content_px": px(0, 0, cw, ch), "lean_x": lx, "lean_y": ly,
            "left_right": [round(float(g[:, : cw // 2].sum()) / total, 3), round(float(g[:, cw - cw // 2:].sum()) / total, 3)],
            "top_bottom": [round(float(g[: ch // 2].sum()) / total, 3), round(float(g[ch - ch // 2:].sum()) / total, 3)],
            "empty_share": round(float((~f).mean()), 3), "frame_set_aside": framed, "bands": band_rows, "voids": voids,
            "findings": findings, "verdict": "clear" if not findings else "look"}


# ── self-test ────────────────────────────────────────────────

def _scene(kind: str) -> np.ndarray:
    rgb = np.full((720, 1280, 3), 8, dtype=np.uint8)
    fill = (110, 120, 150)

    def grid(x0, y0, x1, y1, step=24):
        for y in range(y0, y1, step):
            rgb[y:y + 10, x0:x1] = fill
        for x in range(x0, x1, step * 2):
            rgb[y0:y1, x:x + 6] = fill

    if kind == "even":
        grid(80, 60, 1200, 660)
    elif kind == "lean":
        grid(80, 60, 520, 660)
        grid(560, 300, 1200, 330)
    elif kind == "hole":
        grid(80, 60, 1200, 660)
        rgb[220:520, 420:900] = 8
    elif kind == "margin":                      # an empty corner open to the edge: margin, not a hole
        grid(80, 60, 1200, 660)
        rgb[60:300, 760:1200] = 8
    elif kind == "short":
        grid(80, 60, 1200, 420)
        grid(80, 520, 520, 660)
    elif kind == "answered":                    # a short run on the left answered by one on the right
        grid(80, 60, 1200, 420)
        grid(80, 520, 520, 660)
        grid(760, 520, 1200, 660)
    return rgb


def self_test() -> dict:
    rows = []

    def rules(kind, scale=1):
        rgb = _scene(kind)
        if scale != 1:
            rgb = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
        return {f["rule"] for f in measure(_core.from_array(rgb))["findings"]}

    def row(case, rule, expect_present, found):
        got = rule in found
        rows.append({"case": case, "expect": "found" if expect_present else "absent",
                     "observed": "found" if got else "absent", "ok": got == expect_present})

    row("clean/even_field_no_finding", "any", False, {"any"} if rules("even") else set())
    row("planted/weight_to_one_side", "balance/lean", True, rules("lean"))
    row("planted/hole_closed_on_four_sides", "balance/hole", True, rules("hole"))
    row("clean/open_corner_is_margin", "balance/hole", False, rules("margin"))
    row("planted/band_stops_short", "balance/short-band", True, rules("short"))
    row("planted/band_leans", "balance/band-lean", True, rules("short"))
    row("clean/short_run_answered", "balance/short-band", False, rules("answered"))
    row("clean/answered_run_does_not_lean", "balance/band-lean", False, rules("answered"))
    row("scale/2x_hole_still_found", "balance/hole", True, rules("hole", 2))
    a = measure(_core.from_array(_scene("hole")))
    b = measure(_core.from_array(_scene("hole")))
    rows.append({"case": "determinism/twice", "expect": "equal", "observed": "equal" if a == b else "differs", "ok": a == b})
    ok = sum(1 for r in rows if r["ok"])
    return {"format": "balance-self-test/1", "verdict": "calibrated" if ok == len(rows) else "miscalibrated",
            "cases": f"{ok}/{len(rows)}", "rows": rows}
