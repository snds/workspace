"""
review_captures.py — the `visual-qa.review` harness's c7 (`vqa.review-captures`, D154).

A review's states.json lists each state's capture. This checks the captures themselves, which
the harness's built-in checks can't open:

  - every listed capture is present, beside states.json, and verifies against its manifest
    (so a copied manifest, a blank page or an error page fails);
  - its manifest's viewport and density are the ones the state claims;
  - an intermediate state is not the same image as its triggered state or a default state
    (R4, 2026-10-27: an "intermediate" capture was the finished sheet).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import _core

# Two captures are the same image when fewer than this share of pixels differ by more than a level
SAME_IMAGE_FRACTION = 0.001


def _same_image(a: np.ndarray, b: np.ndarray) -> bool:
    if a.shape != b.shape:
        return False
    moved = (np.abs(a.astype(np.int16) - b.astype(np.int16)) > 2).any(axis=-1)
    return float(moved.mean()) < SAME_IMAGE_FRACTION


def check(states_path: str | Path) -> dict:
    """{verdict: pass|fail, problems: [...], checked: n}. Raises ValueError on unreadable input."""
    states_path = Path(states_path)
    base = states_path.parent
    try:
        states = json.loads(states_path.read_text(encoding="utf-8"))["states"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"{states_path}: unreadable states ({exc})") from exc
    problems: list[str] = []
    images: dict[str, np.ndarray] = {}
    checked = 0
    for st in states:
        sid, cap = st.get("id", "?"), st.get("capture") or ""
        if not cap:
            continue
        checked += 1
        png = (base / cap).resolve()
        if base.resolve() not in png.parents:
            problems.append(f"state {sid}: capture {cap} is outside the evidence folder")
            continue
        if not png.exists():
            problems.append(f"state {sid}: capture {cap} is missing")
            continue
        v = _core.verify_capture(png)
        if v["status"] != "verified":
            problems.append(f"state {sid}: {cap} is unverified ({'; '.join(v['reasons'][:2])})")
        mp = _core.find_manifest(png)
        if mp is not None:
            m = json.loads(mp.read_text(encoding="utf-8"))
            vp, svp = m.get("viewport") or {}, st.get("viewport") or {}
            if svp and (vp.get("width"), vp.get("height")) != (svp.get("width"), svp.get("height")):
                problems.append(f"state {sid}: the state says viewport {svp}, its capture {vp}")
            if st.get("dpr") is not None and float(m.get("dpr", 0)) != float(st["dpr"]):
                problems.append(f"state {sid}: the state says density {st['dpr']}, its capture {m.get('dpr')}")
        images[sid] = _core.load_image(png).rgb
    for st in states:
        sid = st.get("id")
        if st.get("kind") != "intermediate" or sid not in images:
            continue
        of = set(st.get("of") or [])
        for other in states:
            oid = other.get("id")
            if oid not in images or oid == sid:
                continue
            related = other.get("kind") == "default" or (
                other.get("kind") == "triggered" and of & set(other.get("of") or []))
            if related and _same_image(images[sid], images[oid]):
                problems.append(f"intermediate state {sid} is the same image as {other.get('kind')} state {oid}: "
                                "nothing was caught part-way")
    return {"verdict": "pass" if not problems else "fail", "problems": problems, "checked": checked}
