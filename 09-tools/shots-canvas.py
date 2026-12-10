#!/usr/bin/env python3
"""shots-canvas.py — lay a project's screen pictures out on a Design canvas for review.

PDF contact sheets can't be zoomed in Claude's file viewer. A Design canvas can: one artboard per
screen, showing every size and theme of that screen side by side, one canvas page per area.

Two steps, because a picture's address on the canvas is only known once it is uploaded:

  shots-canvas.py compose SHOTS_DIR OUT_DIR [--areas areas.json]
      SHOTS_DIR holds `<scene>-<size>-<light|dark>.png` (what `pnpm shots` and `pnpm drift` write).
      Writes OUT_DIR/composites/<scene>.webp (light row over dark row, each size labelled) and
      OUT_DIR/manifest.json. areas.json maps a scene to its area (page); without it, every scene
      lands on one page. `--before OLD_SHOTS_DIR` puts the pictures from before a change above the
      new ones on each board, which is what a pull request's Pictures section wants.
  (upload OUT_DIR/composites/*.webp to the canvas, and save {"<scene>": "/_blob/<id>", ...} as urls.json)
  shots-canvas.py write OUT_DIR urls.json --title "Warpcore screens" [--notes notes.json]
      Writes OUT_DIR/canvas/project/canvas.json and one `<scene>.dc.html` per scene, ready to publish.
      notes.json maps a scene to a short review note, shown as a sticky beside its artboard.

Stdlib plus Pillow (compose only).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

NAME = re.compile(r"^(?P<scene>.+)-(?P<size>phone|desktop|medium|short)-(?P<theme>light|dark)\.png$")
SIZES = ["desktop", "medium", "short", "phone"]
THEMES = ["light", "dark"]
GAP, LABEL, PAD = 48, 44, 32


def stem(scene: str) -> str:
    s = re.sub(r"[^A-Za-z0-9_.-]+", "-", scene).strip("-.")
    return s if re.match(r"[A-Za-z0-9_]", s) else "s-" + s


def compose(shots: Path, out: Path, areas_file: Path | None, before_dir: Path | None = None) -> int:
    from PIL import Image, ImageDraw, ImageFont

    def scan(folder: Path) -> dict:
        got: dict = {}
        for f in sorted(folder.glob("*.png")):
            m = NAME.match(f.name)
            if m:
                got.setdefault(m["scene"], {})[(m["size"], m["theme"])] = f
        return got

    found = scan(shots)
    # With --before, each board shows the same pictures twice: before the change over after it.
    earlier = scan(before_dir) if before_dir else {}
    areas = json.loads(areas_file.read_text()) if areas_file else {}
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try:
        font = ImageFont.truetype(font_path, 26)
    except OSError:
        font = ImageFont.load_default()
    (out / "composites").mkdir(parents=True, exist_ok=True)
    manifest = []
    for scene, pics in sorted(found.items()):
        sizes = [s for s in SIZES if any((s, t) in pics for t in THEMES)]
        widths = {s: max(Image.open(pics[(s, t)]).width for t in THEMES if (s, t) in pics) for s in sizes}
        themes = [t for t in THEMES if any((s, t) in pics for s in sizes)]
        then = earlier.get(scene, {})
        # A row: its label, its pictures, its theme. Before rows only where there is a before picture.
        rows = [("before · ", then, t) for t in themes if any((s, t) in then for s in sizes)] if before_dir else []
        rows += [("after · " if rows else "", pics, t) for t in themes]
        row_h = {i: max(Image.open(src[(s, t)]).height for s in sizes if (s, t) in src) for i, (_, src, t) in enumerate(rows)}
        # One size only (a phone run): the rows sit side by side instead, so a board is wide, not a tall strip.
        flat = len(sizes) == 1
        cells = [(label, src, t, s) for label, src, t in rows for s in sizes]
        if flat:
            W = PAD * 2 + sum(widths[s] for *_, s in cells) + GAP * (len(cells) - 1)
            H = PAD * 2 + LABEL + max(row_h.values())
        else:
            W = PAD * 2 + sum(widths.values()) + GAP * (len(sizes) - 1)
            H = PAD * 2 + sum(row_h[i] + LABEL for i in range(len(rows))) + GAP * (len(rows) - 1)
        canvas = Image.new("RGB", (W, H), (236, 237, 239))
        d = ImageDraw.Draw(canvas)
        x, y = PAD, PAD
        for n, (label, src, t, s) in enumerate(cells):
            if not flat and n and n % len(sizes) == 0:
                x, y = PAD, y + row_h[n // len(sizes) - 1] + LABEL + GAP
            if (s, t) in src:
                im = Image.open(src[(s, t)]).convert("RGB")
                d.text((x, y + 6), f"{label}{s} · {t}  ({im.width}×{im.height})", fill=(60, 62, 68), font=font)
                canvas.paste(im, (x, y + LABEL))
                d.rectangle([x - 1, y + LABEL - 1, x + im.width, y + LABEL + im.height], outline=(170, 172, 178))
            x += widths[s] + GAP
        dest = out / "composites" / f"{stem(scene)}.webp"
        canvas.save(dest, "WEBP", quality=88, method=4)
        manifest.append({"scene": scene, "file": dest.name, "w": W, "h": H, "area": areas.get(scene, "screens"),
                         "sizes": sizes, "themes": themes, "before": bool(then)})
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(f"composed {len(manifest)} screens into {out / 'composites'}")
    return 0


ARTBOARD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width: {w}px; height: {h}px; background: #ECEDEF">
<img src="{url}" alt="{alt}" style="display: block; width: {w}px; height: {h}px">
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
"""


def write(out: Path, urls_file: Path, title: str, notes_file: Path | None, per_row: int = 3) -> int:
    manifest = json.loads((out / "manifest.json").read_text())
    urls = json.loads(urls_file.read_text())
    notes = json.loads(notes_file.read_text()) if notes_file else {}
    root = out / "canvas" / "project"
    root.mkdir(parents=True, exist_ok=True)
    pages, boards, order, note_entries = [], {}, [], {}
    by_area: dict = {}
    for item in manifest:
        by_area.setdefault(item["area"], []).append(item)
    for area in sorted(by_area):
        pid = re.sub(r"[^A-Za-z0-9_-]", "-", area)[:40] or "screens"
        pages.append({"id": pid, "name": area.capitalize()})
        x = y = row_h = 0
        for i, item in enumerate(by_area[area]):
            if item["scene"] not in urls:
                print(f"no upload for {item['scene']}: skipped", file=sys.stderr)
                continue
            if i and i % per_row == 0:
                x, y, row_h = 0, y + row_h + 120, 0
            path = f"{stem(item['scene'])}.dc.html"
            (root / path).write_text(ARTBOARD.format(title=html.escape(item["scene"]), w=item["w"], h=item["h"],
                                                     url=urls[item["scene"]], alt=html.escape(f"{item['scene']}, every size, light and dark")))
            boards[path] = {"x": x, "y": y, "w": item["w"], "h": item["h"], "title": item["scene"], "page": pid}
            order.append(path)
            if item["scene"] in notes:
                nid = re.sub(r"[^A-Za-z0-9_-]", "-", "n-" + item["scene"])[:40]
                note_entries[nid] = {"x": x, "y": y - 330, "text": notes[item["scene"]], "w": 520, "fill": "orange", "page": pid}
            x += item["w"] + 80
            row_h = max(row_h, item["h"])
    first = order[0] if order else None
    index = {"v": 3, "createdOnFiles": {"v": 1, "at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
             "title": title, "launch": {"view": "canvas", "page": pages[0]["id"]} if pages else {"view": "canvas"},
             "pages": pages, "boards": boards, "order": order, "notes": note_entries, "designSystems": []}
    (root / "canvas.json").write_text(json.dumps(index, indent=1) + "\n")
    print(f"wrote {len(order)} artboards on {len(pages)} pages to {root}" + (f" (entry {first})" if first else ""))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compose")
    c.add_argument("shots", type=Path)
    c.add_argument("out", type=Path)
    c.add_argument("--areas", type=Path)
    c.add_argument("--before", type=Path, help="pictures from before the change, same names: each board shows before over after")
    w = sub.add_parser("write")
    w.add_argument("out", type=Path)
    w.add_argument("urls", type=Path)
    w.add_argument("--title", required=True)
    w.add_argument("--notes", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "compose":
        return compose(a.shots, a.out, a.areas, a.before)
    return write(a.out, a.urls, a.title, a.notes)


if __name__ == "__main__":
    sys.exit(main())
