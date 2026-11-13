"""
calibrate_visual_diff.py — Prove visual_diff on planted defects before trusting it.

Usage:
    python -m scripts.calibrate_visual_diff                      # the shipped configs
    python -m scripts.calibrate_visual_diff --config my.yaml     # a project config
    python -m scripts.calibrate_visual_diff --output ./cal-out   # keep images and reports

What it does:
    - Renders the visual prove engine's calibration scene (flat UI, drawn in
      numpy, seeded) and runs visual_diff on each variant against the clean frame.
    - quiet cases must yield no diff region: the clean frame and the noise-only
      frames (±1 level everywhere plus soft 1 px edges).
    - planted cases must yield at least one diff region: the engine's eight planted
      defects, plus three that prove one test of the rule each (the whole frame
      moved by 1 px, fine strokes changing color, a faint hairline recolored).
    - limit cases must stay unlisted. They pin the floor that SKILL.md states
      under "Honest limits", so the docs cannot drift from the check.

Exit codes: 0 every case resolved · 1 a miss or a false fire · 2 the scene is not available.

What it does not do:
    - It does not cover text. The scene has no fonts, so text rendering
      differences between a design export and a browser are unmeasured.
    - It does not make a quiet result a match verdict. It proves the floor
      holds on this scene. Verdicts come from `vqa prove`.
"""
from __future__ import annotations

import argparse
import importlib
import importlib.util
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from . import qa_visual_diff
from ._common import load_config

TOOLKIT = Path(__file__).resolve().parents[1]
ENGINE_SCRIPTS = TOOLKIT.parent / "visual-prove-engine" / "scripts"
NOISE_SEEDS = (1, 2, 3)   # beyond the engine's own seed, so a quiet result is not seed luck


def load_scene():
    """Import the prove engine's scene renderer. Aliased: both skills name their package `scripts`."""
    spec = importlib.util.spec_from_file_location(
        "vpe_scripts", ENGINE_SCRIPTS / "__init__.py", submodule_search_locations=[str(ENGINE_SCRIPTS)],
    )
    package = importlib.util.module_from_spec(spec)
    sys.modules["vpe_scripts"] = package
    spec.loader.exec_module(package)
    return importlib.import_module("vpe_scripts.calibrate")


def build_cases(scene, cfg: dict) -> list[tuple[str, str, np.ndarray, np.ndarray]]:
    """(kind, name, input, reference) per case. Images are RGB uint8 arrays."""
    clean = scene.render_base("clean")
    cases = [("quiet", "clean", clean, clean), ("quiet", "clean_noise", scene.render_base("clean_noise"), clean)]
    cases += [
        ("quiet", f"clean_noise_seed{s}", scene.render_base("clean_noise", np.random.default_rng(s)), clean)
        for s in NOISE_SEEDS
    ]
    cases += [("planted", name, scene.render_base(name), clean) for name in scene.DEFECT_EXPECTATIONS]
    cases.append(("planted", "shift_1px", np.roll(clean, 1, axis=0), clean))

    # Only the local-average test catches this one: 1 px strokes, 1 px apart, that change
    # color by 34 levels. It stands in for small text going from #333 to #555.
    strokes, strokes_faded = clean.copy(), clean.copy()
    strokes[280:330, 300:800:2] = scene.PILL
    strokes_faded[280:330, 300:800:2] = np.array(scene.PILL) - 34
    cases.append(("planted", "fine_strokes_recolor", strokes_faded, strokes))

    # Only the single-pixel test catches this one: a faint 1 px rule (40 levels) that
    # drops to 12. The local average dilutes a hairline to about a fifth of its change.
    rule, rule_dimmed = clean.copy(), clean.copy()
    rule[300, 300:800] = 40
    rule_dimmed[300, 300:800] = 12
    cases.append(("planted", "faint_rule_recolor", rule_dimmed, rule))

    # Limit 1: a flat fill that moves by less than the level threshold is not listed.
    level = int(cfg["pixel_diff_threshold"])
    header = (clean == np.array(scene.HEADER, dtype=np.uint8)).all(axis=2)
    under_threshold = clean.copy()
    under_threshold[header, 2] -= np.uint8(level - 1)
    cases.append(("limit", "fill_under_threshold", under_threshold, clean))

    # Limit 2: a strong 1 px rule (200 levels) that fades by 3x the level threshold is not
    # listed. The fade is under the edge tolerance, and it moves the local average by less
    # than the threshold. Small text sits near this limit too.
    hairline, hairline_faded = clean.copy(), clean.copy()
    hairline[300, 300:800] = 200
    hairline_faded[300, 300:800] = 200 - 3 * level
    cases.append(("limit", "hairline_fade", hairline_faded, hairline))
    return cases


def calibrate(config_path: Path, scene, out_dir: Path) -> list[dict]:
    config = load_config(config_path)
    cfg = {**qa_visual_diff.DEFAULTS, **(config.get(qa_visual_diff.CHECK_NAME) or {})}
    rows = []
    for kind, name, image, reference in build_cases(scene, cfg):
        case_dir = out_dir / config_path.stem / name
        case_dir.mkdir(parents=True, exist_ok=True)
        Image.fromarray(image).save(case_dir / "input.png")
        Image.fromarray(reference).save(case_dir / "reference.png")
        report = qa_visual_diff.run(
            case_dir / "input.png", config, case_dir, reference_override=case_dir / "reference.png",
        )
        report.write(case_dir / "visual_diff_report.md")
        # Count diff regions only. A config note (a retired key) is not a detection.
        regions = sum(1 for f in report.findings if f.location)
        ok = regions > 0 if kind == "planted" else regions == 0
        rows.append({"kind": kind, "case": name, "regions": regions, "ok": ok})
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--config", action="append", help="Config to calibrate (repeatable). Default: every shipped config.")
    parser.add_argument("--output", help="Keep each case's images and report here (default: a temp folder).")
    args = parser.parse_args()

    try:
        scene = load_scene()
    except (ImportError, OSError) as e:  # a missing engine must never read as a pass
        print(f"calibrate_visual_diff: cannot load the calibration scene from {ENGINE_SCRIPTS}: {e}", file=sys.stderr)
        return 2

    configs = [Path(c) for c in args.config] if args.config else sorted((TOOLKIT / "configs").glob("*.yaml"))
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(args.output) if args.output else Path(tmp)
        for config_path in configs:
            rows = calibrate(config_path, scene, out_dir)
            failed += sum(not r["ok"] for r in rows)
            print(f"\n{config_path.name}")
            for r in rows:
                verdict = "ok" if r["ok"] else {
                    "quiet": "FALSE FIRE", "planted": "MISS", "limit": "LIMIT MOVED (update SKILL.md → Honest limits)",
                }[r["kind"]]
                print(f"  {r['kind']:<8}{r['case']:<22}{r['regions']:>3} region(s)  {verdict}")
    print(f"\nvisual_diff calibration: {'PASS' if not failed else 'FAIL'} — "
          f"{len(configs)} config(s), {failed} case(s) unresolved")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
