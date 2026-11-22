"""
census.py — composition census: what a rendered screen is made of, as numbers.

`perceive` lists the regions. `prove` answers "does this build match that reference".
The census answers a third question: "is this screen composed the way screens in this
family are composed". It counts the mix: how much of the screen is chromatic, how many
hue families and tone levels it uses, how the mass is spread, how dense it is, which
corner radii it draws. A profile built from exemplar screens gives each count a band,
and a later screen is checked against the bands.

It measures coherence with a family. It does not measure beauty, and it never asks a
model. Every number is a pure function of the pixels, so the same image gives the same
bytes.

Two layers, measured differently on purpose:

  composition  on a copy scaled to NORM_WIDTH wide, so counts compare across captures of
               different sizes. Scaling throws detail away, which is fine for "how much
               of the screen is coloured" and wrong for anything fine.
  relations    on the source pixels: how content fits its container, how edges line up
               within a local context, whether neighbours share a size and a gap. See
               relations.py. It knows no design system.
  detail       on the source pixels, never scaled: stroke widths, gap widths, how crisp
               an edge is, how clean a flat fill is. Fidelity lives here. Sizes are
               reported in source pixels and in thousandths of the image height, so a 4K
               capture and a laptop capture of the same design can be compared.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Optional

import numpy as np

from . import _core, perceive, relations
from ._core import Img

CENSUS_FORMAT = "census/1"
PROFILE_FORMAT = "census-profile/1"
NORM_WIDTH = 1280

CHROMA_MIN = 12.0        # Lab chroma at or above this counts as chromatic
HUE_BINS = 24            # 15 degrees each
HUE_FAMILY_MIN = 0.003   # a hue family must cover this share of the screen to count
HUE_FOREIGN_MIN = 0.01   # a family this large with no match in the profile is foreign
HUE_MATCH_DEG = 30.0
COLOUR_BIN = 8           # Lab quantisation step for the distinct-colour count
COLOUR_MIN = 0.002       # a colour bin must cover this share of the screen to count
GRID = 24                # columns of the emptiness grid
RADIUS_MIN_SIDE = 16     # regions smaller than this have no readable corner

# Absolute tolerance added on each side of a profile band. A band is
# [min - tol, max + tol] where tol = max(abs, REL_TOL * the larger bound).
REL_TOL = 0.15
ABS_TOL = {
    "ink_coverage": 0.05,
    "chromatic_fraction": 0.05,
    "top_hue_share": 0.12,
    "hue_family_count": 1,
    "distinct_colours": 4,
    "tone_levels": 1,
    "edge_density": 0.006,
    "empty_cells": 0.08,
    "balance_x": 0.12,
    "balance_y": 0.12,
    "mass_top5": 0.12,
    "alignment_ratio": 0.10,
}
NUMERIC = tuple(ABS_TOL)

# Detail layer (native pixels). Same band rule as above.
DETAIL_ABS_TOL = {
    "stroke_permille": 0.6,      # the commonest thin stroke, in thousandths of the height
    "stroke_consistency": 0.10,  # share of thin strokes at the two commonest widths (+-1 px)
    "gap_permille": 0.8,         # the commonest small gap
    "gap_consistency": 0.10,
    "edge_sharpness": 0.10,      # 1-px step as a share of the 3-px step across an edge
    "fill_noise": 0.6,           # roughness inside flat fills, in 8-bit luma steps
}
DETAIL = tuple(DETAIL_ABS_TOL)
TILE = 2048                      # images above TILE_LIMIT pixels are read as native tiles
TILE_LIMIT = 16_000_000
SIGNED = ("balance_x", "balance_y")   # every other metric cannot go below zero
HUE_SUPPORT = 0.10       # share of exemplars that must show a hue before the family owns it
# Reported but never banded: the engine's corner-radius estimate has no planted-defect
# proof at census scale yet, so it may inform a reader and may not fail a screen.
ADVISORY = ("radius_classes", "rounded_share")

# What to do about a metric outside its band. Plain words; an agent reads these.
FIX = {
    "background_tone": "The page ground is the wrong tone for this family. Use the family's ground before anything else.",
    "foreign_hue": "A hue outside the family's set covers real area. Replace it with a family hue or a neutral.",
    "ink_coverage": "The screen carries much more or less drawn area than its family. Add or remove content blocks, not decoration.",
    "chromatic_fraction": "Too much or too little of the screen is coloured. Move fills to neutrals, or restore the family's colour blocks.",
    "top_hue_share": "The balance between the lead hue and the others is off. One hue should lead by the family's usual margin.",
    "hue_family_count": "The number of hue families differs from the family's. Merge near hues or drop the extra one.",
    "distinct_colours": "The count of distinct colours differs. Reuse existing steps instead of adding new ones, or restore missing ones.",
    "tone_levels": "The count of light-to-dark levels differs. Too few reads flat; too many reads noisy.",
    "edge_density": "The screen is busier or emptier than its family. Change the amount of detail, not the colours.",
    "empty_cells": "The share of empty space differs. Regroup content to open or close space.",
    "balance_x": "Visual mass sits further left or right than in the family. Move weight back toward the family's centre.",
    "balance_y": "Visual mass sits higher or lower than in the family.",
    "mass_top5": "The largest shapes hold a different share of the drawn area. The family's big-to-small contrast is missing.",
    "alignment_ratio": "Shapes share fewer or more left edges than in the family. Snap to the family's columns.",
    "stroke_permille": "The commonest thin stroke is thicker or thinner than the family's. Match its line weight for this output size.",
    "stroke_consistency": "Thin strokes come in more widths than in the family. Use the family's one or two line weights only.",
    "gap_permille": "The commonest small gap differs from the family's. Use its gutter for this output size.",
    "gap_consistency": "Small gaps vary more than in the family. One gutter value, repeated, is what reads as built.",
    "edge_sharpness": "Edges are softer or harder than in the family. Check for scaling, blur, or missing antialiasing.",
    "fill_noise": "Flat fills are rougher or cleaner than in the family. Check for compression, banding or added texture.",
}


# ── Measuring one image ──────────────────────────────────────

def _normalise(img: Img) -> np.ndarray:
    if img.width == NORM_WIDTH:
        return img.rgb
    height = max(1, int(round(img.height * NORM_WIDTH / float(img.width))))
    return _core.resize_rgb(img.rgb, NORM_WIDTH, height)


def _hue_families(hue_deg: np.ndarray, chromatic: np.ndarray, total: int) -> list:
    """Occupied hue bins merged with their occupied neighbours, around the circle."""
    if not chromatic.any():
        return []
    width = 360.0 / HUE_BINS
    bins = (hue_deg[chromatic] // width).astype(np.int64) % HUE_BINS
    counts = np.bincount(bins, minlength=HUE_BINS).astype(np.float64)
    occupied = counts / float(total) >= HUE_FAMILY_MIN / 3.0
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
    families = []
    for run in runs:
        weight = counts[run]
        share = float(weight.sum()) / float(total)
        if share < HUE_FAMILY_MIN:
            continue
        # circular mean of the bin centres, weighted by pixels
        ang = np.deg2rad((np.asarray(run) + 0.5) * width)
        centre = float(np.rad2deg(np.arctan2((np.sin(ang) * weight).sum(), (np.cos(ang) * weight).sum())) % 360.0)
        families.append({"hue": round(centre, 1), "fraction": round(share, 4)})
    families.sort(key=lambda f: (-f["fraction"], f["hue"]))
    return families


# ── Detail, at native resolution ─────────────────────────────

EDGE_STEP = 24      # a channel jump this large between neighbours is an edge


def _thin_segments(tile: np.ndarray, bg: np.ndarray, stroke_cap: int, gap_cap: int) -> tuple:
    """
    Cut every row into runs of near-constant colour. A thin run whose two neighbours are
    the same colour as each other is a mark drawn across a surface: a gap if it is the
    page ground, a stroke otherwise. This sees a rule on a coloured bar and text on a
    fill, which a ground-versus-ink mask cannot. Returns (stroke lengths, gap lengths).
    """
    h, w = tile.shape[:2]
    a = tile.astype(np.int16)
    starts_at = np.ones((h, w), dtype=bool)
    starts_at[:, 1:] = np.abs(a[:, 1:] - a[:, :-1]).max(axis=-1) > EDGE_STEP
    starts = np.flatnonzero(starts_at.ravel())
    lengths = np.diff(np.append(starts, h * w))
    row = starts // w
    colour = a.reshape(-1, 3)[starts + lengths // 2]
    if starts.size < 3:
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)
    mid = slice(1, -1)
    same_row = (row[:-2] == row[mid]) & (row[2:] == row[mid])
    like_sides = np.abs(colour[:-2] - colour[2:]).max(axis=-1) < EDGE_STEP
    is_ground = np.abs(colour[mid] - bg).max(axis=-1) <= 20
    ok = same_row & like_sides
    seg = lengths[mid]
    return seg[ok & ~is_ground & (seg <= stroke_cap)], seg[ok & is_ground & (seg <= gap_cap)]


def _tiles(rgb: np.ndarray) -> list:
    """The whole image, or an even grid of native tiles when it is very large."""
    h, w = rgb.shape[:2]
    if h * w <= TILE_LIMIT:
        return [rgb]
    th, tw = min(TILE, h), min(TILE, w)
    ys = sorted({int(round(v)) for v in np.linspace(0, h - th, 2)})
    xs = sorted({int(round(v)) for v in np.linspace(0, w - tw, 3)})
    return [rgb[y : y + th, x : x + tw] for y in ys for x in xs]


def _modes(lengths: np.ndarray, cap: int) -> tuple:
    """(commonest length, share of runs within one pixel of the two commonest lengths)."""
    lengths = lengths[(lengths >= 1) & (lengths <= cap)]
    if lengths.size < 50:
        return 0, 0.0, 0
    hist = np.bincount(lengths, minlength=cap + 2).astype(np.float64)
    order = np.argsort(-hist, kind="stable")
    top = [int(order[0])]
    for cand in order[1:]:
        if abs(int(cand) - top[0]) > 1:
            top.append(int(cand))
            break
    covered = set()
    for t in top:
        covered.update(v for v in (t - 1, t, t + 1) if 1 <= v <= cap)
    share = float(sum(hist[v] for v in covered) / hist.sum())
    return top[0], share, int(lengths.size)


def detail(img: Img, background: Optional[tuple] = None) -> dict:
    """Fine measures on the source pixels. Nothing here is scaled."""
    rgb = img.rgb
    height = rgb.shape[0]
    bg = np.asarray(background if background is not None else _core.estimate_background(rgb), dtype=np.int16)
    stroke_cap = max(4, int(round(0.012 * height)))
    gap_cap = max(6, int(round(0.025 * height)))
    strokes, gaps, ratios, rough = [], [], [], []
    tiles = _tiles(rgb)
    for tile in tiles:
        for view in (tile, tile.transpose(1, 0, 2)):             # across, then down
            st, gp = _thin_segments(view, bg, stroke_cap, gap_cap)
            strokes.append(st)
            gaps.append(gp)
            lum = _core.luma(view)
            step = np.abs(view[:, 1:].astype(np.int16) - view[:, :-1].astype(np.int16)).max(axis=-1) > EDGE_STEP
            one = np.abs(lum[:, 2:-1] - lum[:, 1:-2])            # the edge between x+1 and x+2
            three = np.abs(lum[:, 3:] - lum[:, :-3])
            sel = step[:, 1:-1] & (three > 30.0)
            if sel.any():
                ratios.append((one[sel] / three[sel]).astype(np.float32))
            calm = ~(step[:, :-3] | step[:, 1:-2] | step[:, 2:-1] | step[:, 3:])   # no edge within two pixels
            if calm.any():
                second = np.abs(lum[:, 1:-3] - 2.0 * lum[:, 2:-2] + lum[:, 3:-1])
                rough.append(second[calm].astype(np.float32))
    stroke_px, stroke_share, stroke_n = _modes(np.concatenate(strokes), stroke_cap)
    gap_px, gap_share, gap_n = _modes(np.concatenate(gaps), gap_cap)
    sharp = float(np.median(np.concatenate(ratios))) if ratios else 0.0
    noise = float(np.concatenate(rough).mean()) if rough else 0.0
    return {
        "measured_at": [img.width, img.height],
        "tiles": len(tiles),
        "stroke_px": stroke_px,
        "gap_px": gap_px,
        "thin_strokes": stroke_n,
        "small_gaps": gap_n,
        "metrics": {
            "stroke_permille": round(stroke_px * 1000.0 / height, 3),
            "stroke_consistency": round(stroke_share, 4),
            "gap_permille": round(gap_px * 1000.0 / height, 3),
            "gap_consistency": round(gap_share, 4),
            "edge_sharpness": round(sharp, 4),
            "fill_noise": round(noise, 4),
        },
    }


def census(img: Img, background: Optional[tuple] = None) -> dict:
    rgb = _normalise(img)
    h, w = rgb.shape[:2]
    total = h * w
    bg = background if background is not None else _core.estimate_background(rgb)
    lab = _core.srgb_to_lab(rgb)
    bg_lab = _core.srgb_to_lab(np.asarray(bg, dtype=np.float64).reshape(1, 1, 3))
    fg = np.linalg.norm(lab - bg_lab, axis=-1) > 6.0

    # colour
    chroma = np.hypot(lab[..., 1], lab[..., 2])
    hue = np.rad2deg(np.arctan2(lab[..., 2], lab[..., 1])) % 360.0
    chromatic = chroma >= CHROMA_MIN
    families = _hue_families(hue, chromatic, total)
    chromatic_fraction = float(chromatic.sum()) / float(total)
    top_share = (families[0]["fraction"] / chromatic_fraction) if families and chromatic_fraction > 0 else 0.0

    q = np.floor(lab / float(COLOUR_BIN)).astype(np.int64).reshape(-1, 3)
    keys = (q[:, 0] + 64) * 4096 + (q[:, 1] + 32) * 64 + (q[:, 2] + 32)
    vals, counts = np.unique(keys, return_counts=True)
    kept = vals[counts / float(total) >= COLOUR_MIN]
    distinct_colours = int(kept.size)
    tone_levels = int(np.unique(((kept // 4096) - 64) * COLOUR_BIN // 10).size)

    # density and spread
    gray = _core.luma(rgb)
    gx = np.abs(np.diff(gray, axis=1)).mean() if w > 1 else 0.0
    gy = np.abs(np.diff(gray, axis=0)).mean() if h > 1 else 0.0
    edge_density = float(gx + gy) / 2.0 / 255.0

    cell = max(1, w // GRID)
    rows, cols = max(1, h // cell), max(1, w // cell)
    cells = fg[: rows * cell, : cols * cell].reshape(rows, cell, cols, cell).mean(axis=(1, 3))
    empty_cells = float((cells < 0.01).mean())

    ink = int(fg.sum())
    if ink:
        ys, xs = np.nonzero(fg)
        balance_x = float(xs.mean() / (w - 1) * 2.0 - 1.0) if w > 1 else 0.0
        balance_y = float(ys.mean() / (h - 1) * 2.0 - 1.0) if h > 1 else 0.0
    else:
        balance_x = balance_y = 0.0

    # structure, from the engine's own region inventory
    seen = perceive.perceive(_core.from_array(rgb), background=bg)
    regions = seen["regions"]
    areas = sorted((r["area"] for r in regions), reverse=True)
    mass_top5 = (sum(areas[:5]) / float(ink)) if ink else 0.0
    lefts = {r["bbox"][0] // 4 for r in regions}
    alignment_ratio = (len(lefts) / float(len(regions))) if regions else 0.0

    radii, rounded, cornered = {}, 0, 0
    for r in regions:
        if min(r["bbox"][2], r["bbox"][3]) < RADIUS_MIN_SIDE or not r["corner_radii"]:
            continue
        cornered += 1
        biggest = max(r["corner_radii"].values())
        cls = int(round(biggest / 2.0)) * 2
        radii[cls] = radii.get(cls, 0) + 1
        if cls >= 4:
            rounded += 1
    radius_set = sorted(c for c, n in radii.items() if cornered and n / float(cornered) >= 0.05)
    shapes: dict = {}
    for r in regions:
        shapes[r["shape"]] = shapes.get(r["shape"], 0) + 1

    bg_l = float(bg_lab[0, 0, 0])
    return {
        "format": CENSUS_FORMAT,
        "engine": _core.ENGINE_VERSION,
        "image": str(img.path) if img.path else None,
        "size": [img.width, img.height],
        "background": _core.rgb_to_hex(bg),
        "background_tone": "dark" if bg_l < 50.0 else "light",
        "hue_families": families,
        "radius_set_px": radius_set,
        "shapes": dict(sorted(shapes.items())),
        "region_count": len(regions),
        "metrics": {
            "ink_coverage": round(ink / float(total), 4),
            "chromatic_fraction": round(chromatic_fraction, 4),
            "top_hue_share": round(top_share, 4),
            "hue_family_count": len(families),
            "distinct_colours": distinct_colours,
            "tone_levels": tone_levels,
            "edge_density": round(edge_density, 5),
            "empty_cells": round(empty_cells, 4),
            "balance_x": round(balance_x, 4),
            "balance_y": round(balance_y, 4),
            "mass_top5": round(mass_top5, 4),
            "alignment_ratio": round(alignment_ratio, 4),
        },
        "detail": detail(img, background=background),
        "relations": relations.measure(img, background=background),
        "advisory": {
            "radius_classes": len(radius_set),
            "rounded_share": round(rounded / float(cornered), 4) if cornered else 0.0,
        },
    }


# ── Profiles ─────────────────────────────────────────────────

def _hue_gap(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def build_profile(reports: list, name: str) -> dict:
    """Bands from exemplar censuses. One exemplar gives a band of tolerance only."""
    if not reports:
        raise ValueError("a profile needs at least one exemplar")
    bands = {}
    for m in NUMERIC:
        vals = [float(r["metrics"][m]) for r in reports]
        lo, hi = min(vals), max(vals)
        tol = max(float(ABS_TOL[m]), REL_TOL * max(abs(lo), abs(hi)))
        low = lo - tol if m in SIGNED else max(0.0, lo - tol)
        bands[m] = [round(low, 5), round(hi + tol, 5)]
    detail_bands = {}
    for m in DETAIL:
        vals = [float(r["detail"]["metrics"][m]) for r in reports]
        lo, hi = min(vals), max(vals)
        tol = max(float(DETAIL_ABS_TOL[m]), REL_TOL * max(abs(lo), abs(hi)))
        detail_bands[m] = [round(max(0.0, lo - tol), 5), round(hi + tol, 5)]
    relation_bands = {}
    for m in relations.METRICS:
        vals = [float(r["relations"]["metrics"][m]) for r in reports
                if r.get("relations", {}).get("metrics", {}).get(m) is not None]
        if len(vals) < max(1, (len(reports) + 1) // 2):
            continue                           # too few exemplars could be measured: no band, not a guess
        lo, hi = min(vals), max(vals)
        tol = max(float(relations.ABS_TOL[m]), REL_TOL * max(abs(lo), abs(hi)))
        low = lo - tol if m in relations.SIGNED else max(0.0, lo - tol)
        relation_bands[m] = [round(low, 5), round(hi + tol, 5)]
    # A hue belongs to the family when enough exemplars show it at a size that matters.
    # Without this, one stray tint in one exemplar makes that hue legal for everyone.
    need = max(1, int(np.ceil(HUE_SUPPORT * len(reports))))
    seen: list = []          # [hue, exemplars showing it]
    for r in reports:
        counted = set()
        for fam in r["hue_families"]:
            if fam["fraction"] < HUE_FOREIGN_MIN:
                continue
            for i, (h, _) in enumerate(seen):
                if _hue_gap(fam["hue"], h) <= HUE_MATCH_DEG / 2.0:
                    if i not in counted:
                        seen[i][1] += 1
                        counted.add(i)
                    break
            else:
                seen.append([fam["hue"], 1])
                counted.add(len(seen) - 1)
    hues = [h for h, n in seen if n >= need]
    return {
        "format": PROFILE_FORMAT,
        "engine": _core.ENGINE_VERSION,
        "name": name,
        "source": "exemplars",
        "exemplars": [r["image"] for r in reports],
        "exemplar_count": len(reports),
        "hue_support": need,
        "background_tones": sorted({r["background_tone"] for r in reports}),
        "hues": sorted(round(h, 1) for h in hues),
        "bands": bands,
        "detail_bands": detail_bands,
        "relation_bands": relation_bands,
        # Relations are local. Across a family of different layouts their ranges are too wide
        # to mean much (measured 2026-11-09: 26 designs, near-miss share 0.07 to 0.60). Against
        # one reference they are sharp. So a family profile checks composition and detail by
        # default, and a single-reference profile checks all three.
        "default_layers": list(LAYERS) if len(reports) == 1 else ["composition", "detail"],
    }


LAYERS = ("composition", "detail", "relations")


def check(report: dict, profile: dict, layers: Optional[tuple] = None) -> dict:
    """Findings for every metric outside its band. Empty findings means within the family."""
    layers = tuple(layers) if layers else tuple(profile.get("default_layers") or LAYERS)
    findings = []

    def add(rule, found, expected, layer="composition"):
        if layer in layers:
            findings.append({"rule": f"census/{rule}", "layer": layer, "found": found,
                             "expected": expected, "fix": FIX.get(rule) or relations.FIX[rule]})

    # A profile written by hand from a stated direction may carry only the parts the
    # direction states: a missing key is "not stated", never "anything goes" by accident.
    tones = profile.get("background_tones")
    if tones and report["background_tone"] not in tones:
        add("background_tone", report["background_tone"], tones)
    hues = profile.get("hues")
    for fam in report["hue_families"]:
        if hues is None or fam["fraction"] < HUE_FOREIGN_MIN:
            continue
        if not any(_hue_gap(fam["hue"], h) <= HUE_MATCH_DEG for h in hues):
            add("foreign_hue", fam, hues)
    bands = profile.get("bands") or {}
    for m in NUMERIC:
        if m not in bands:
            continue
        lo, hi = bands[m]
        v = float(report["metrics"][m])
        if v < lo or v > hi:
            add(m, report["metrics"][m], [lo, hi])
    detail_bands = profile.get("detail_bands") or {}
    for m in DETAIL:
        if m not in detail_bands:
            continue
        lo, hi = detail_bands[m]
        v = float(report["detail"]["metrics"][m])
        if v < lo or v > hi:
            add(m, report["detail"]["metrics"][m], [lo, hi], layer="detail")
    relation_bands = profile.get("relation_bands") or {}
    measured = (report.get("relations") or {}).get("metrics") or {}
    unmeasured = []
    for m in relations.METRICS:
        if m not in relation_bands:
            continue
        if measured.get(m) is None:
            unmeasured.append(m)               # the screen has too few instances to say: not a pass, not a fail
            continue
        lo, hi = relation_bands[m]
        if float(measured[m]) < lo or float(measured[m]) > hi:
            add(m, measured[m], [lo, hi], layer="relations")
    return {
        "format": "census-check/1",
        "image": report["image"],
        "profile": profile["name"],
        "exemplar_count": profile.get("exemplar_count", 0),
        "layers": list(layers),
        "checked": sorted(
            ((["background_tone"] if tones else []) + (["foreign_hue"] if hues is not None else [])
             + [m for m in NUMERIC if m in bands] if "composition" in layers else [])
            + ([m for m in DETAIL if m in detail_bands] if "detail" in layers else [])
            + ([m for m in relations.METRICS if m in relation_bands and m not in unmeasured]
               if "relations" in layers else [])),
        "unmeasured": unmeasured if "relations" in layers else [],
        "verdict": "within" if not findings else "outside",
        "findings": findings,
    }


# ── Litmus: a profile tried on real screens and on planted copies of them ──

def _plant(rgb: np.ndarray, kind: str) -> np.ndarray:
    """Deterministic, composition-level defects. Small layout shifts are prove's job, not this one's."""
    if kind == "hue_rotate":       # every hue moves a third of the way round the wheel
        return np.ascontiguousarray(rgb[..., [2, 0, 1]])
    if kind == "desaturate":       # the family's colour is gone; the layout is untouched
        g = np.clip(_core.luma(rgb), 0, 255).astype(np.uint8)
        return np.stack([g, g, g], axis=-1)
    if kind == "light_ground":     # same shapes on a pale page
        bg = _core.estimate_background(rgb)
        out = rgb.copy()
        out[~_core.foreground_mask(rgb, bg)] = (244, 246, 248)
        return out
    if kind == "soften":           # detail defect: a 3x3 box blur, twice. Composition is untouched
        out = rgb.astype(np.float32)
        for _ in range(2):
            pad = np.pad(out, ((1, 1), (1, 1), (0, 0)), mode="edge")
            out = sum(pad[dy : dy + out.shape[0], dx : dx + out.shape[1]] for dy in range(3) for dx in range(3)) / 9.0
        return np.clip(out, 0, 255).astype(np.uint8)
    if kind == "grain":            # detail defect: deterministic +-6 luma noise on every pixel
        ys, xs = np.mgrid[0 : rgb.shape[0], 0 : rgb.shape[1]]
        wobble = (((xs * 7 + ys * 13) % 5) - 2) * 3
        return np.clip(rgb.astype(np.int16) + wobble[..., None], 0, 255).astype(np.uint8)
    if kind == "band_shift":       # relations defect: alternate 64-px bands pushed 3 px sideways
        out = rgb.copy()
        for y in range(64, rgb.shape[0], 128):
            out[y : y + 64] = np.roll(rgb[y : y + 64], 3, axis=1)
        return out
    if kind == "half_size":        # a clean control: the same screen captured smaller
        return _core.resize_rgb(rgb, max(1, rgb.shape[1] // 2), max(1, rgb.shape[0] // 2))
    raise ValueError(f"unknown plant: {kind}")


PLANTS = ("hue_rotate", "desaturate", "light_ground", "soften", "grain", "band_shift", "half_size")


def litmus(manifest_path: str | Path) -> dict:
    """
    Run a litmus manifest. Each case names an image, an optional plant, the verdict the
    profile must give, and optionally the rules that must fire. A case whose image is not
    on this machine is `unreadable`: a required one makes the whole run unknown.
    """
    import os

    mpath = Path(manifest_path).resolve()
    manifest = json.loads(mpath.read_text())
    if manifest.get("format") != "census-litmus/1":
        raise ValueError(f"{mpath} is not a census-litmus/1 file")

    def resolve(rel: str) -> Path:
        expanded = os.path.expandvars(rel)
        path = Path(expanded)
        return path if path.is_absolute() else (mpath.parent / path)

    profiles: dict = {}
    rows, unknown = [], False
    for case in manifest["cases"]:
        pfile = case.get("profile", manifest.get("profile"))
        row = {"id": case["id"], "expect": case["expect"], "plant": case.get("plant"), "profile": pfile}
        img_path, prof_path = resolve(case["image"]), resolve(pfile)
        if "$" in str(img_path) or not img_path.exists() or not prof_path.exists():
            row.update(observed="unreadable", ok=False, optional=bool(case.get("optional")),
                       detail="image or profile is not on this machine")
            unknown = unknown or not case.get("optional")
            rows.append(row)
            continue
        if pfile not in profiles:
            profiles[pfile] = json.loads(prof_path.read_text())
        rgb = _core.load_image(img_path).rgb
        if case.get("plant"):
            rgb = _plant(rgb, case["plant"])
        res = check(census(_core.from_array(rgb)), profiles[pfile], layers=case.get("layers"))
        fired = sorted(f["rule"] for f in res["findings"])
        missing = [r for r in case.get("must_fire", []) if r not in fired]
        row.update(observed=res["verdict"], fired=fired,
                   ok=(res["verdict"] == case["expect"] and not missing),
                   detail=("did not fire: " + ", ".join(missing)) if missing else "")
        rows.append(row)
    ran = [r for r in rows if r["observed"] != "unreadable"]
    failed = [r for r in ran if not r["ok"]]
    # Nothing ran is not a pass: a litmus with every image missing proves nothing.
    verdict = "unknown" if (unknown or not ran) else ("holds" if not failed else "fails")
    return {
        "format": "census-litmus-result/1",
        "name": manifest.get("name"),
        "verdict": verdict,
        "cases": f"{len(ran) - len(failed)}/{len(ran)} ran clean, {len(rows) - len(ran)} unreadable",
        "rows": rows,
    }


# ── Self-test: planted defects with known ground truth ───────

def _scene(ground=(8, 12, 16), nudge=0, extra=None, flood=False, lean=False) -> np.ndarray:
    """A synthetic dark panel screen: teal and blue blocks, pills and a rule."""
    h, w = 720, 1280
    rgb = np.empty((h, w, 3), dtype=np.uint8)
    rgb[:] = ground
    teal, blue, pale = (12, 106, 126), (32, 93, 152), (150, 190, 215)

    def block(x, y, bw, bh, colour):
        rgb[y : y + bh, x : x + bw] = colour

    shift = -420 if lean else 0
    block(60 + nudge, 50, 300, 90, teal)
    block(60 + nudge, 160, 300, 400, blue)
    block(400 + nudge, 50, 820 + shift, 40, teal)
    for i in range(6):
        block(400 + nudge, 130 + i * 70, 380 + shift // 2, 40, blue if i % 2 else teal)
        if not lean:
            block(820 + nudge, 130 + i * 70, 400, 40, pale if i % 3 == 0 else blue)
    block(60 + nudge, 600, 1160 + shift * 2, 60, teal)
    for i in range(40):                       # a field of 2-px rules on a 10-px pitch
        block(70 + nudge, 170 + i * 10, 280, 2, pale)
    if flood:
        block(400, 130, 820, 440, teal)
    if extra:
        block(*extra)
    return rgb


def self_test() -> dict:
    rows = []

    def row(case, expect, got, detail=""):
        rows.append({"case": case, "expect": expect, "observed": got, "ok": expect == got, "detail": detail})

    exemplars = [census(_core.from_array(_scene(nudge=n))) for n in (0, 4, 8)]
    for i, rep in enumerate(exemplars):
        rep["image"] = f"exemplar-{i}"
    profile = build_profile(exemplars, "self-test")

    def verdict_of(rgb, want_rule=None):
        res = check(census(_core.from_array(rgb)), profile)
        rules = sorted(f["rule"] for f in res["findings"])
        if want_rule is None:
            return res["verdict"], ",".join(rules)
        return ("caught" if f"census/{want_rule}" in rules else "missed"), ",".join(rules)

    # Clean variants must not fire.
    for label, rgb in (("clean/same", _scene()), ("clean/nudged", _scene(nudge=6))):
        got, detail = verdict_of(rgb)
        row(label, "within", got, detail)
    # Each planted defect must be caught by the rule that names it.
    planted = (
        ("planted/foreign_hue", _scene(extra=(820, 270, 400, 110, (200, 40, 160))), "foreign_hue"),
        ("planted/colour_flood", _scene(flood=True), "chromatic_fraction"),
        ("planted/light_ground", _scene(ground=(244, 246, 248)), "background_tone"),
        ("planted/mass_shift", _scene(lean=True), "balance_x"),
    )
    for label, rgb, rule in planted:
        got, detail = verdict_of(rgb, rule)
        row(label, "caught", got, detail)
    # Detail defects must be caught on the detail layer, by the rule that names them.
    for label, kind, rule in (("planted/soften", "soften", "edge_sharpness"), ("planted/grain", "grain", "fill_noise")):
        res = check(census(_core.from_array(_plant(_scene(), kind))), profile)
        det = [f["rule"] for f in res["findings"] if f["layer"] == "detail"]
        row(label, "caught", "caught" if f"census/{rule}" in det else "missed", ",".join(det))
    thick = _scene()
    for i in range(40):                       # the same rules drawn 4 px thick
        thick[170 + i * 10 : 174 + i * 10, 70:350] = (150, 190, 215)
    res = check(census(_core.from_array(thick)), profile)
    row("planted/thicker_strokes", "caught",
        "caught" if any(f["rule"] == "census/stroke_permille" for f in res["findings"]) else "missed",
        ",".join(f["rule"] for f in res["findings"]))
    # Relations: its own neutral scene, its own planted defects.
    for case, expect, got, why in relations.self_test_rows():
        row(case, expect, got, why)
    # One stray tint in a large exemplar set must not become a family hue.
    many = [census(_core.from_array(_scene(nudge=n))) for n in range(0, 22, 2)]
    many.append(census(_core.from_array(_scene(extra=(820, 270, 400, 110, (200, 40, 160))))))
    wide = build_profile(many, "self-test-many")
    res = check(census(_core.from_array(_scene(extra=(820, 340, 400, 110, (200, 40, 160))))), wide)
    row("hue_support/stray_tint", "caught",
        "caught" if any(f["rule"] == "census/foreign_hue" for f in res["findings"]) else "missed")
    # Same pixels, same bytes.
    a = json.dumps(census(_core.from_array(_scene())), sort_keys=True)
    b = json.dumps(census(_core.from_array(_scene())), sort_keys=True)
    row("determinism/twice", "equal", "equal" if a == b else "differs")
    # Size must not change the answer: the same scene at twice the size stays within.
    big = np.repeat(np.repeat(_scene(), 2, axis=0), 2, axis=1)
    res = check(census(_core.from_array(big)), profile, layers=("composition",))
    row("scale/2x_composition", "within", res["verdict"], ",".join(f["rule"] for f in res["findings"]))
    # A profile round-trips through JSON unchanged.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "p.json"
        _core.write_json(profile, path)
        again = json.loads(path.read_text())
    row("profile/round_trip", "equal", "equal" if again == json.loads(json.dumps(profile)) else "differs")

    ok = sum(1 for r in rows if r["ok"])
    return {
        "format": "census-self-test/1",
        "verdict": "calibrated" if ok == len(rows) else "miscalibrated",
        "cases": f"{ok}/{len(rows)}",
        "rows": rows,
    }
