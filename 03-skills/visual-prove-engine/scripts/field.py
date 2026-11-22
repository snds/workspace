"""
field.py — density, position and spatial evenness of a whole surface.

This reads a surface the way the eye does at a distance: as a field of more and less,
not as a set of parts. It knows nothing about how the surface was built.

Two maps are laid over a coarse grid of the frame (the whole image, or the region given):

  weight   how far each cell stands off the ground colour. Ink, mass.
  grain    how much edge each cell holds. Fineness of detail, busyness.

A heavy flat block has weight and no grain. A patch of fine line work has grain and
little weight. Most faults of density are a mismatch between the two, or an uneven
spread of either.

Measures, each on one scale so screens can be compared (after Tullis 1983 on overall and
local density, and Ngo, Teo and Byrne 2003 on equilibrium, symmetry and homogeneity):

  overall_density   share of the frame that holds anything
  local_density     how packed the neighbourhood of an occupied cell is
  evenness          how evenly weight is spread over the field: 1 is uniform
  grain_evenness    the same for grain
  equilibrium_x/y   centre of weight against the centre of the frame: 0 is centred
  mirror_weight_x   how alike the left and right halves are in weight: 1 is a mirror
  mirror_grain_x    the same for grain
  mirror_weight_y / mirror_grain_y   the same across the horizontal axis

One finding is drawn from them, and it is stated without reference to any part:

  field/mirror-grain   two halves that match in weight but not in grain. The composition
                       is balanced as mass and unbalanced as texture: one side is built
                       finer, busier or more broken than the side it answers.

Everything else is reported as a number. A profile can band the numbers for a family;
no threshold here is a rule of good design. It points; it does not decide.
"""
from __future__ import annotations

from typing import Optional

import numpy as np

from . import _core
from ._core import Img

NORM_WIDTH = 640
CELL = 16
WEIGHT_FULL = 60.0
OCCUPIED = 0.02
EDGE_STEP = 18.0
MIRROR_WEIGHT_MIN = 0.62    # the halves are alike enough in weight to read as answering each other
MIRROR_GAP_MIN = 0.16       # and this much less alike in grain

FIX = ("The two halves carry like weight but unlike grain: one is finer, busier or more broken than the side "
       "it answers. Decide whether they are meant to match. If so, bring the detail on both sides to one "
       "density and one scale. If not, make the difference large enough to read as a choice.")


FAMILY_FIX = {
    "grain": ("The surface has more or less fine detail for its weight than the family. Above the range: fine work "
              "dominates and there is too little plain mass to rest on. Below: large flat areas dominate. Change the "
              "share of plain mass to detailed area; do not thin or thicken lines to move the number."),
    "overall_density": "The surface is fuller or emptier than the family. Look at how much of the frame the family leaves open.",
    "local_density": "What is on the surface is packed tighter or looser than the family packs it. Look at spacing between neighbours.",
    "evenness": "Weight is spread more or less evenly over the frame than the family spreads it.",
    "grain_evenness": "Fine detail is gathered in fewer places, or spread over more, than the family does.",
    "equilibrium_x": "The centre of weight sits further left or right of the frame centre than the family allows.",
    "equilibrium_y": "The centre of weight sits further up or down from the frame centre than the family allows.",
}


def _maps(rgb: np.ndarray):
    h, w = rgb.shape[:2]
    quant = (rgb // 8).reshape(-1, 3).astype(np.int64)
    top = int(np.bincount(quant[:, 0] * 1024 + quant[:, 1] * 32 + quant[:, 2]).argmax())
    ground = np.array([(top // 1024) * 8 + 4, ((top // 32) % 32) * 8 + 4, (top % 32) * 8 + 4], dtype=np.uint8)
    lab = _core.srgb_to_lab(rgb)
    glab = _core.srgb_to_lab(ground.reshape(1, 1, 3))[0, 0]
    weight = np.clip(np.sqrt(((lab - glab) ** 2).sum(axis=2)) / WEIGHT_FULL, 0.0, 1.0)
    luma = _core.luma(rgb)
    edge = np.zeros((h, w), dtype=np.float64)
    edge[:, 1:] += np.abs(np.diff(luma, axis=1)) > EDGE_STEP
    edge[1:, :] += np.abs(np.diff(luma, axis=0)) > EDGE_STEP
    edge = np.clip(edge, 0, 1)
    gh, gw = h // CELL, w // CELL

    def grid(a):
        return a[: gh * CELL, : gw * CELL].reshape(gh, CELL, gw, CELL).mean(axis=(1, 3))

    return grid(weight), grid(edge)


def _evenness(a: np.ndarray) -> float:
    """Entropy of the spread over a 4 x 4 partition, as a share of the most even spread."""
    h, w = a.shape
    ys = np.linspace(0, h, 5).astype(int)
    xs = np.linspace(0, w, 5).astype(int)
    parts = np.array([a[ys[i]:ys[i + 1], xs[j]:xs[j + 1]].sum() for i in range(4) for j in range(4)], dtype=np.float64)
    total = parts.sum()
    if total <= 0:
        return 1.0
    p = parts[parts > 0] / total
    return float(-(p * np.log(p)).sum() / np.log(16.0))


def _mirror(a: np.ndarray, axis: int) -> float:
    b = a[:, ::-1] if axis == 1 else a[::-1, :]
    den = float((a + b).sum())
    return 1.0 if den <= 0 else float(1.0 - np.abs(a - b).sum() / den)


def measure(img: Img, region: Optional[tuple] = None) -> dict:
    rgb = img.rgb
    if region:
        x0, y0, x1, y1 = [int(v) for v in region]
        rgb = rgb[y0:y1, x0:x1]
    src_h, src_w = rgb.shape[:2]
    if src_w != NORM_WIDTH:
        rgb = _core.resize_rgb(rgb, NORM_WIDTH, max(CELL, int(round(src_h * NORM_WIDTH / float(src_w)))))
    wmap, gmap = _maps(rgb)
    occ = wmap > OCCUPIED
    if not occ.any():
        return {"available": True, "format": "field/1", "verdict": "clear", "findings": [], "note": "no content"}
    # density and position are judged against the frame, so the frame's own margins count
    h, w = wmap.shape
    pad = np.pad(occ.astype(np.float64), 1)
    near = sum(pad[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    total = float(wmap.sum())
    cx = float((wmap.sum(axis=0) * (np.arange(w) + 0.5)).sum()) / total / w - 0.5
    cy = float((wmap.sum(axis=1) * (np.arange(h) + 0.5)).sum()) / total / h - 0.5
    m = {"overall_density": round(float(occ.mean()), 3), "local_density": round(float(near[occ].mean()), 3),
         "evenness": round(_evenness(wmap), 3), "grain_evenness": round(_evenness(gmap), 3),
         "grain": round(float(gmap.sum()) / max(total, 1e-9), 3),
         "equilibrium_x": round(cx, 3), "equilibrium_y": round(cy, 3),
         "mirror_weight_x": round(_mirror(wmap, 1), 3), "mirror_grain_x": round(_mirror(gmap, 1), 3),
         "mirror_weight_y": round(_mirror(wmap, 0), 3), "mirror_grain_y": round(_mirror(gmap, 0), 3)}
    findings = []
    for axis, name in (("x", "left and right"), ("y", "top and bottom")):
        mw, mg = m[f"mirror_weight_{axis}"], m[f"mirror_grain_{axis}"]
        if mw >= MIRROR_WEIGHT_MIN and mw - mg >= MIRROR_GAP_MIN:
            findings.append({"rule": "field/mirror-grain", "halves": name, "alike_in_weight": mw, "alike_in_grain": mg, "fix": FIX})
    return {"available": True, "format": "field/1", "image": str(img.path) if img.path else None,
            "measures": m, "findings": findings, "verdict": "clear" if not findings else "look"}


def against(measures: dict, bands: dict) -> list:
    """Measures that fall outside a family's bands. The bands are data from a profile, not rules."""
    out = []
    for name, band in bands.items():
        v = measures.get(name)
        if v is None:
            continue
        if v < band["min"] or v > band["max"]:
            out.append({"rule": "field/outside-family", "measure": name, "value": v, "band": [band["min"], band["max"]],
                        "median": band.get("median"), "side": "below" if v < band["min"] else "above",
                        "fix": FAMILY_FIX.get(name, "This measure is outside the range of the family it is compared with. "
                                                    "Look at what the family does differently before changing anything.")})
    return out


# ── self-test ────────────────────────────────────────────────

def _scene(kind: str) -> np.ndarray:
    rgb = np.full((720, 1280, 3), 8, dtype=np.uint8)
    tone = (110, 120, 150)

    def flat(x0, x1):
        rgb[80:640, x0:x1] = tone

    def fine(x0, x1, step=8):
        for y in range(80, 640, step):
            rgb[y:y + step // 2, x0:x1] = tone

    if kind == "mirror_flat":
        flat(100, 560); flat(720, 1180)
    elif kind == "mirror_fine":
        fine(100, 560); fine(720, 1180)
    elif kind == "weight_same_grain_differs":      # like weight in every cell; one side flat, one finely broken
        rgb[80:640, 100:560] = (58, 63, 78)
        for y in range(80, 640, 8):
            rgb[y:y + 4, 720:1180] = tone
    elif kind == "one_sided":
        flat(100, 560)
    elif kind == "even":
        fine(100, 1180, 16)
    elif kind == "clumped":
        flat(100, 300)
    return rgb


def self_test() -> dict:
    rows = []

    def run(kind, scale=1):
        rgb = _scene(kind)
        if scale != 1:
            rgb = np.repeat(np.repeat(rgb, scale, axis=0), scale, axis=1)
        return measure(_core.from_array(rgb))

    def row(case, expect, got):
        rows.append({"case": case, "expect": expect, "observed": got, "ok": expect == got})

    def has(r):
        return "found" if any(f["rule"] == "field/mirror-grain" and f["halves"] == "left and right" for f in r["findings"]) else "absent"

    row("clean/halves_match_flat", "absent", has(run("mirror_flat")))
    row("clean/halves_match_fine", "absent", has(run("mirror_fine")))
    row("planted/like_weight_unlike_grain", "found", has(run("weight_same_grain_differs")))
    row("clean/one_sided_is_not_a_pair", "absent", has(run("one_sided")))
    row("scale/2x_still_found", "found", has(run("weight_same_grain_differs", 2)))
    e, c = run("even")["measures"], run("clumped")["measures"]
    row("order/even_field_is_more_even_than_a_clump", "yes", "yes" if e["evenness"] > c["evenness"] + 0.2 else "no")
    row("order/one_sided_leans", "yes", "yes" if run("one_sided")["measures"]["equilibrium_x"] < -0.1 else "no")
    f1, f2 = run("mirror_flat")["measures"], run("mirror_fine")["measures"]
    row("order/fine_work_has_more_grain", "yes", "yes" if f2["grain"] > f1["grain"] * 3 else "no")
    a, b = run("weight_same_grain_differs"), run("weight_same_grain_differs")
    row("determinism/twice", "equal", "equal" if a == b else "differs")
    ok = sum(1 for r in rows if r["ok"])
    return {"format": "field-self-test/1", "verdict": "calibrated" if ok == len(rows) else "miscalibrated",
            "cases": f"{ok}/{len(rows)}", "rows": rows}
