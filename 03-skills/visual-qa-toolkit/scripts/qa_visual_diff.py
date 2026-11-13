"""
qa_visual_diff.py — List the regions where a screenshot differs from a reference.

Usage:
    python -m scripts.qa_visual_diff --input screenshot.png --reference design_export.png --config centric.yaml --output ./qa-out

What it does:
    - Compares the two images per color channel and lists each region where
      a channel moved by more than `pixel_diff_threshold` levels. Two tests
      share that threshold: the local average (anti-aliasing cancels out in
      it, a color change does not) and the single pixel (a move of more than
      `edge_tolerance` of the local contrast, which catches a 1 px shift).
    - Reports the Structural Similarity Index (SSIM) as a number. It is not a
      threshold (see "Calibration" below).
    - Emits side-by-side and overlay visualizations with diff regions highlighted.

Calibration:
    `python -m scripts.calibrate_visual_diff` proves this check on the visual
    prove engine's planted-defect scene. It fails when a planted defect yields
    no finding or a harmless noise frame yields one. Measured 2026-11-11: the
    earlier rule (grayscale difference, global SSIM threshold) raised 22
    findings on the noise frame and none on two planted defects, a fill color
    shift and gradient banding. Four planted defects scored a higher global
    SSIM than the noise frame, so no whole-image threshold can separate them.

What a quiet result means:
    No region above the floor printed in the report's summary. It is not a
    match verdict. A verdict against named cues comes from `vqa prove`
    (03-skills/visual-prove-engine).

What it does not do:
    - It does not attempt to register or align the two images. If the reference
      and the screenshot have different dimensions or offsets, results will be
      unreliable. Ensure both images are captured at the same size.
    - It does not understand semantic drift. A 4px text shift is a listed
      difference but may or may not matter visually. Your eyes are the arbiter.
    - It does not see below its floor: a change of `pixel_diff_threshold`
      levels or fewer, a region smaller than `min_region_area`, or a hairline
      that fades too little to move the local average.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim

from ._common import (
    Finding,
    ReportWriter,
    Severity,
    config_section,
    draw_bbox,
    ensure_output_dir,
    load_config,
    load_image,
    log,
    save_bgr_image,
)


CHECK_NAME = "visual_diff"

DEFAULTS = {
    "reference_path": None,          # required — compared against input
    "pixel_diff_threshold": 8,       # levels (0–255) the worst color channel must move by
    "edge_tolerance": 0.5,           # a single pixel must move by more than this share of the local contrast
    "local_average_px": 2.0,         # blur radius (Gaussian sigma) of the local average
    "min_region_area": 200,          # ignore tiny diff regions (noise)
    "dilation_iterations": 3,        # merge nearby diff pixels into regions
    "overlay_alpha": 0.5,
}

# The global SSIM threshold this check read until 2026-11-11. A config that still sets it gets told.
RETIRED_KEYS = ("ssim_threshold",)


def difference_mask(
    input_bgr: np.ndarray, ref_bgr: np.ndarray,
    level_threshold: float, edge_tolerance: float, local_average_px: float,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Mark the pixels that differ beyond anti-aliasing. Returns (mask, worst-channel delta).

    A pixel differs when a color channel passes either test, both above `level_threshold`:

    1. Local average. Anti-aliasing moves color between neighboring pixels, so it mostly
       cancels in a small blurred average. A change of fill, tone or text color does not.
    2. Single pixel. The pixel moved by more than `edge_tolerance` of the local contrast
       (the range the channel spans within 1 px in the reference). A soft edge moves a
       pixel by a fraction of the edge contrast. A 1 px shift or a recolored hairline
       moves it by most of it, and the average alone would dilute that.
    """
    a, b = input_bgr.astype(np.float32), ref_bgr.astype(np.float32)
    delta = np.abs(a - b)
    average_delta = np.abs(
        cv2.GaussianBlur(a, (0, 0), local_average_px) - cv2.GaussianBlur(b, (0, 0), local_average_px)
    )
    kernel = np.ones((3, 3), np.uint8)
    local_contrast = cv2.dilate(ref_bgr, kernel).astype(np.float32) - cv2.erode(ref_bgr, kernel)
    differs = (average_delta > level_threshold) | (
        (delta > level_threshold) & (delta > edge_tolerance * local_contrast)
    )
    return differs.any(axis=2).astype(np.uint8) * 255, delta.max(axis=2)


def run(input_path: Path, config: dict, output_dir: Path, reference_override: str | Path | None = None) -> ReportWriter:
    cfg = config_section(config, CHECK_NAME, DEFAULTS)

    reference_path = reference_override or cfg.get("reference_path")
    if not reference_path:
        report = ReportWriter(CHECK_NAME, config_summary=cfg)
        report.set_summary("Skipped: no reference_path configured or provided.")
        report.add_finding(Finding(
            check=CHECK_NAME,
            severity=Severity.INFO,
            message="visual_diff requires a reference image",
            details=(
                "Set `visual_diff.reference_path` in the config or pass "
                "--reference on the CLI to enable this check."
            ),
        ))
        return report

    input_img = load_image(input_path)
    ref_img = load_image(reference_path)

    report = ReportWriter(CHECK_NAME, config_summary={**cfg, "reference_path": str(reference_path)})
    report.set_metadata("input", str(input_path))
    report.set_metadata("reference", str(reference_path))
    report.set_metadata("input_size", f"{input_img.width}×{input_img.height}")
    report.set_metadata("reference_size", f"{ref_img.width}×{ref_img.height}")

    # Size mismatch handling
    if (input_img.width, input_img.height) != (ref_img.width, ref_img.height):
        report.add_finding(Finding(
            check=CHECK_NAME,
            severity=Severity.CRITICAL,
            message=(
                f"Image sizes differ: input is {input_img.width}×{input_img.height}, "
                f"reference is {ref_img.width}×{ref_img.height}"
            ),
            details=(
                "Visual diff requires both images to be the same size. "
                "Resizing is not attempted here — it would produce misleading "
                "interpolation artifacts in the diff. Re-capture at matching "
                "dimensions and re-run."
            ),
        ))
        report.set_summary("Skipped diff: size mismatch (see finding).")
        return report

    # Compute SSIM
    global_ssim, ssim_map = ssim(
        input_img.gray, ref_img.gray,
        full=True, data_range=255,
    )
    report.set_metadata("ssim_global", round(float(global_ssim), 4))

    # Pixel difference, per color channel. A grayscale difference hides a hue shift.
    mask, worst_delta = difference_mask(
        input_img.bgr, ref_img.bgr,
        cfg["pixel_diff_threshold"], cfg["edge_tolerance"], cfg["local_average_px"],
    )

    # Dilate to merge adjacent different pixels into regions
    kernel = np.ones((3, 3), np.uint8)
    dilated = cv2.dilate(mask, kernel, iterations=cfg["dilation_iterations"])

    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    regions = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = w * h
        if area >= cfg["min_region_area"]:
            # Local SSIM for this region
            y2 = min(y + h, ssim_map.shape[0])
            x2 = min(x + w, ssim_map.shape[1])
            local_ssim = float(ssim_map[y:y2, x:x2].mean())
            changed_px = int((mask[y:y2, x:x2] > 0).sum())
            max_delta = int(worst_delta[y:y2, x:x2].max())
            regions.append((x, y, w, h, area, local_ssim, changed_px, max_delta))

    regions.sort(key=lambda r: r[4], reverse=True)

    # Per-region findings. Every listed region is a measured drift beyond tolerance, so each
    # is high. Local SSIM stays as a number: it reads a flat color shift as ~1.0, so it
    # cannot rank how much a region matters.
    for x, y, w, h, area, local_ssim, changed_px, max_delta in regions:
        report.add_finding(Finding(
            check=CHECK_NAME,
            severity=Severity.HIGH,
            message=f"Diff region at ({x}, {y}) — {w}×{h}px, worst channel Δ {max_delta}/255",
            location=(x, y, w, h),
            measurement={
                "area_px": area,
                "changed_px": changed_px,
                "max_channel_delta": max_delta,
                "local_ssim": round(local_ssim, 4),
                "pct_of_image": round(100 * area / (input_img.width * input_img.height), 2),
            },
        ))

    retired = [k for k in RETIRED_KEYS if k in (config.get(CHECK_NAME) or {})]
    if retired:
        report.add_finding(Finding(
            check=CHECK_NAME,
            severity=Severity.LOW,
            message=f"Retired config key set: {', '.join(retired)}",
            details="Global SSIM is reported as a number and no longer raises a finding. Remove the key.",
        ))

    # Annotated visualizations
    # 1) Input with diff regions highlighted
    annotated = input_img.bgr.copy()
    for x, y, w, h, *_ in regions:
        draw_bbox(annotated, (x, y, w, h), color="critical", thickness=2)

    annotated_path = ensure_output_dir(output_dir) / "visual_diff_annotated.png"
    save_bgr_image(annotated, annotated_path)
    report.add_visual(annotated_path.name, "Input with diff regions highlighted")

    # 2) Heatmap overlay
    inv_ssim = (1.0 - ssim_map).clip(0, 1)
    heat = (inv_ssim * 255).astype(np.uint8)
    heat_color = cv2.applyColorMap(heat, cv2.COLORMAP_JET)
    overlay = cv2.addWeighted(input_img.bgr, 1 - cfg["overlay_alpha"], heat_color, cfg["overlay_alpha"], 0)
    heat_path = ensure_output_dir(output_dir) / "visual_diff_heatmap.png"
    save_bgr_image(overlay, heat_path)
    report.add_visual(heat_path.name, "SSIM heatmap overlay (red = most different)")

    # 3) Side-by-side
    sbs = np.hstack([ref_img.bgr, input_img.bgr])
    # Add a subtle separator
    cv2.line(sbs, (input_img.width, 0), (input_img.width, input_img.height), (40, 40, 40), 2)
    sbs_path = ensure_output_dir(output_dir) / "visual_diff_side_by_side.png"
    save_bgr_image(sbs, sbs_path)
    report.add_visual(sbs_path.name, "Reference (left) vs. Input (right)")

    floor = (
        f"Floor: a region is listed when a color channel moves by more than "
        f"{cfg['pixel_diff_threshold']}/255, in the local average ({cfg['local_average_px']:g} px blur) "
        f"or at a single pixel by more than {cfg['edge_tolerance']:.0%} of the local contrast, "
        f"across a padded box of at least {cfg['min_region_area']} px²."
    )
    found = (
        f"Found {len(regions)} diff region(s)." if regions
        else "No diff region above the floor. That is not a match verdict: "
             "fainter or smaller differences are not listed."
    )
    report.set_summary(
        f"{found} {floor} Global SSIM: {global_ssim:.3f} (a number, not a threshold). "
        "For a verdict against named cues, run `vqa prove` (visual-prove-engine)."
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--input", required=True)
    parser.add_argument("--reference", required=False, help="Override reference_path from config")
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    config = load_config(args.config)
    output_dir = ensure_output_dir(args.output)
    report = run(Path(args.input), config, output_dir, reference_override=args.reference)
    report_path = output_dir / "visual_diff_report.md"
    report.write(report_path)
    log.info(f"visual_diff: wrote report → {report_path}")
    print(f"Report written to {report_path} ({sum(report.counts.values())} finding(s))")


if __name__ == "__main__":
    main()
