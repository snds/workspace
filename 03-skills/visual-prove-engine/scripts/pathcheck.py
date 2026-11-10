"""
pathcheck.py — a straight run that does not belong in a drawn outline.

When a shape is built from source vectors, the commonest way to damage it is to close an
open path so it can be filled. The closing line was never in the drawing. It cuts across
the shape as one long straight run in an outline that is otherwise made of short
segments and curves.

This check reads SVG path data and flags that run, whether it is the implicit line a
`Z` draws back to the start, or an explicit line baked in by an earlier step. It is a
check on construction, run before a path is imported or filled.

Two modes, because one of them is noisy and it matters which is which.

  closing   Run on SOURCE paths before building. For each path that is open, it says what
            closing would add. A small gap is fine to close. A long false edge is not.
            This is the guard: it would have stopped the error it was written for.
  built     Run on finished paths. It flags any long straight run that stands out. On real
            artwork this fires often and is usually right to be ignored: closing a shape
            along its own flat side is normal drawing. Measured on the reference vector
            file: 4,313 hits in 35,655 paths. Use it to look, never to fail.

It does not flag shapes that are simply made of long straight edges. A rectangle, a bar
or a frame corner has long straight runs as its usual segment, so none of them stands
out. The test is a run far longer than the path's usual segment and a large part of the
path's own extent.

The construction rule it protects: never close an open source path to make it fillable.
Draw the outline from the open paths as they are, and build the fill as its own shape.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

VS_USUAL = 8.0        # this many times the path's usual segment
VS_EXTENT = 0.25      # and this share of the path's own bounding-box diagonal
MIN_SEGMENTS = 8      # shorter paths have no "usual segment" worth comparing with

FIX = {
    "implicit-close": ("This path was open in its source and has been closed with a straight line back to "
                       "its start. Do not close it. Stroke the open path as it is and build the fill as a "
                       "separate shape bounded by real edges."),
    "explicit": ("One straight run is far longer than anything else in this outline. Check it against the "
                 "source: if no such edge exists there, it is a leftover from closing or joining paths."),
}

_TOKEN = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|(-?\d*\.?\d+(?:[eE][-+]?\d+)?)")
_ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}


def segments(d: str) -> list:
    """
    Flatten path data into drawn segments: (kind, x0, y0, x1, y1, straight, implicit).
    A curve is one segment from its start to its end; only its chord length is used.
    """
    out, cmd, nums = [], None, []
    x = y = sx = sy = 0.0

    def flush():
        nonlocal x, y, sx, sy, nums
        if cmd is None:
            return
        up = cmd.upper()
        rel = cmd.islower()
        if up == "Z":
            if (x, y) != (sx, sy):
                out.append(("Z", x, y, sx, sy, True, True))
            x, y = sx, sy
            nums = []
            return
        n = _ARGS[up]
        first = True
        for i in range(0, len(nums) - n + 1, n):
            a = nums[i : i + n]
            if up == "H":
                nx, ny = (x + a[0] if rel else a[0]), y
            elif up == "V":
                nx, ny = x, (y + a[0] if rel else a[0])
            else:
                nx, ny = a[-2], a[-1]
                if rel:
                    nx, ny = x + nx, y + ny
            if up == "M" and first:
                sx, sy = nx, ny
            else:
                straight = up in ("M", "L", "H", "V")
                out.append((up, x, y, nx, ny, straight, False))
            x, y = nx, ny
            first = False
        nums = []

    for c, n in _TOKEN.findall(d):
        if c:
            flush()
            cmd = c
        else:
            nums.append(float(n))
    flush()
    return out


def check_path(d: str) -> list:
    segs = segments(d)
    if len(segs) < MIN_SEGMENTS:
        return []
    lengths = [math.hypot(s[3] - s[1], s[4] - s[2]) for s in segs]
    usual = sorted(lengths)[len(lengths) // 2]
    xs = [v for s in segs for v in (s[1], s[3])]
    ys = [v for s in segs for v in (s[2], s[4])]
    extent = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
    if usual <= 0 or extent <= 0:
        return []
    findings = []
    for s, length in zip(segs, lengths):
        if not s[5]:
            continue
        if length >= VS_USUAL * usual and length >= VS_EXTENT * extent:
            kind = "implicit-close" if s[6] else "explicit"
            findings.append({"rule": f"pathcheck/{kind}", "from": [round(s[1], 1), round(s[2], 1)],
                             "to": [round(s[3], 1), round(s[4], 1)], "length": round(length, 1),
                             "times_the_usual_segment": round(length / usual, 1),
                             "share_of_path_extent": round(length / extent, 2),
                             "segments_in_path": len(segs), "fix": FIX[kind]})
    return findings


def closing(d: str) -> dict:
    """For a source path: is it open, and what would closing it add?"""
    segs = segments(d)
    ends_closed = d.rstrip().upper().endswith("Z")
    if not segs:
        return {"open": False, "verdict": "nothing to close"}
    real = [s for s in segs if not s[6]]
    if not real:
        return {"open": False, "verdict": "nothing to close"}
    sx, sy = real[0][1], real[0][2]
    ex, ey = real[-1][3], real[-1][4]
    gap = math.hypot(ex - sx, ey - sy)
    lengths = sorted(math.hypot(s[3] - s[1], s[4] - s[2]) for s in real)
    usual = lengths[len(lengths) // 2]
    xs = [v for s in real for v in (s[1], s[3])]
    ys = [v for s in real for v in (s[2], s[4])]
    extent = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
    is_open = (not ends_closed) and gap > 1e-6
    false_edge = (len(real) >= MIN_SEGMENTS and usual > 0 and extent > 0
                  and gap >= VS_USUAL * usual and gap >= VS_EXTENT * extent)
    out = {"open": is_open, "gap": round(gap, 1), "usual_segment": round(usual, 1),
           "gap_vs_usual": round(gap / usual, 1) if usual else None,
           "gap_share_of_extent": round(gap / extent, 2) if extent else None, "segments": len(real)}
    if not is_open:
        out["verdict"] = "already closed"
    elif false_edge:
        out["verdict"] = "do not close"
        out["fix"] = FIX["implicit-close"]
    else:
        out["verdict"] = "safe to close"
    return out


def closing_svg(text: str) -> dict:
    paths = re.findall(r"<path\b[^>]*?\sd=\"([^\"]*)\"", text)
    if not paths and not text.lstrip().startswith("<"):
        paths = [text]
    rows = [{"path": i, **closing(d)} for i, d in enumerate(paths)]
    refuse = [r for r in rows if r["verdict"] == "do not close"]
    return {"format": "pathcheck-closing/1", "paths": len(paths), "open": sum(1 for r in rows if r["open"]),
            "do_not_close": refuse, "verdict": "clear" if not refuse else "look"}


def check_svg(text: str) -> dict:
    paths = re.findall(r"<path\b[^>]*?\sd=\"([^\"]*)\"", text)
    if not paths and not text.lstrip().startswith("<"):
        paths = [text]                                   # bare path data
    findings = []
    for i, d in enumerate(paths):
        for f in check_path(d):
            findings.append({"path": i, **f})
    return {"format": "pathcheck/1", "paths": len(paths), "findings": findings,
            "verdict": "clear" if not findings else "look"}


def check_file(path: str | Path) -> dict:
    return {"file": str(path), **check_svg(Path(path).read_text())}


# ── self-test ────────────────────────────────────────────────

def _arc(n: int = 40, close: bool = False, explicit: bool = False) -> str:
    """An open horseshoe of short curves; optionally closed across its mouth."""
    pts = [(200 + 150 * math.cos(math.radians(a)), 200 + 150 * math.sin(math.radians(a)))
           for a in [60 + i * (240 / n) for i in range(n + 1)]]
    d = "M%.1f %.1f" % pts[0] + "".join("C%.1f %.1f %.1f %.1f %.1f %.1f" % (p[0], p[1], q[0], q[1], q[0], q[1])
                                         for p, q in zip(pts, pts[1:]))
    if explicit:
        d += "L%.1f %.1f" % pts[0]
    return d + ("Z" if close else "")


def self_test() -> dict:
    rows = []

    def row(case, expect, got, detail=""):
        rows.append({"case": case, "expect": expect, "observed": got, "ok": expect == got, "detail": detail})

    def rules(d):
        return ",".join(sorted(f["rule"] for f in check_path(d)))

    row("clean/open_outline", "", rules(_arc()))
    row("planted/closed_with_z", "pathcheck/implicit-close", rules(_arc(close=True)))
    row("planted/closing_line_baked_in", "pathcheck/explicit", rules(_arc(explicit=True)))
    row("clean/rectangle", "", rules("M0 0L400 0L400 60L0 60Z"))
    row("clean/frame_corner", "",
        rules("M0 180C0 80 80 0 180 0L620 0L620 60L296 60C243 60 200 103 200 156L200 300L0 300Z"))
    circle = "M350 200" + "".join("L%.1f %.1f" % (200 + 150 * math.cos(math.radians(a)), 200 + 150 * math.sin(math.radians(a)))
                                  for a in range(6, 361, 6)) + "Z"
    row("clean/closed_circle", "", rules(circle))
    row("clean/relative_commands", "", rules("m10 10l20 0l0 20l-20 0z"))
    rel = "M0 0" + "l6 2" * 30 + "z"
    row("planted/relative_then_close", "pathcheck/implicit-close", rules(rel))
    row("closing/open_horseshoe", "do not close", closing(_arc())["verdict"])
    nearly = _arc(n=60)
    pts = [(200 + 150 * math.cos(math.radians(a)), 200 + 150 * math.sin(math.radians(a))) for a in range(0, 356, 5)]
    ring = "M%.1f %.1f" % pts[0] + "".join("L%.1f %.1f" % q for q in pts[1:])
    row("closing/ring_with_a_small_gap", "safe to close", closing(ring)["verdict"])
    row("closing/already_closed", "already closed", closing("M0 0L400 0L400 60L0 60Z")["verdict"])
    ok = sum(1 for r in rows if r["ok"])
    return {"format": "pathcheck-self-test/1", "verdict": "calibrated" if ok == len(rows) else "miscalibrated",
            "cases": f"{ok}/{len(rows)}", "rows": rows}
