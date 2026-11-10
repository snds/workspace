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

All work happens on a copy scaled to NORM_WIDTH wide, so pixel counts compare across
captures taken at different sizes.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Optional

import numpy as np

from . import _core, perceive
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
        bands[m] = [round(lo - tol, 5), round(hi + tol, 5)]
    hues: list = []
    for r in reports:
        for fam in r["hue_families"]:
            if not any(_hue_gap(fam["hue"], h) <= HUE_MATCH_DEG / 2.0 for h in hues):
                hues.append(fam["hue"])
    return {
        "format": PROFILE_FORMAT,
        "engine": _core.ENGINE_VERSION,
        "name": name,
        "source": "exemplars",
        "exemplars": [r["image"] for r in reports],
        "exemplar_count": len(reports),
        "background_tones": sorted({r["background_tone"] for r in reports}),
        "hues": sorted(round(h, 1) for h in hues),
        "bands": bands,
    }


def check(report: dict, profile: dict) -> dict:
    """Findings for every metric outside its band. Empty findings means within the family."""
    findings = []

    def add(rule, found, expected):
        findings.append({"rule": f"census/{rule}", "found": found, "expected": expected, "fix": FIX[rule]})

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
    return {
        "format": "census-check/1",
        "image": report["image"],
        "profile": profile["name"],
        "exemplar_count": profile.get("exemplar_count", 0),
        "checked": sorted(
            (["background_tone"] if tones else []) + (["foreign_hue"] if hues is not None else [])
            + [m for m in NUMERIC if m in bands]),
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
    if kind == "half_size":        # a clean control: the same screen captured smaller
        return _core.resize_rgb(rgb, max(1, rgb.shape[1] // 2), max(1, rgb.shape[0] // 2))
    raise ValueError(f"unknown plant: {kind}")


PLANTS = ("hue_rotate", "desaturate", "light_ground", "half_size")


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
        res = check(census(_core.from_array(rgb)), profiles[pfile])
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
    # Same pixels, same bytes.
    a = json.dumps(census(_core.from_array(_scene())), sort_keys=True)
    b = json.dumps(census(_core.from_array(_scene())), sort_keys=True)
    row("determinism/twice", "equal", "equal" if a == b else "differs")
    # Size must not change the answer: the same scene at twice the size stays within.
    big = np.repeat(np.repeat(_scene(), 2, axis=0), 2, axis=1)
    got, detail = verdict_of(big)
    row("scale/2x", "within", got, detail)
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
