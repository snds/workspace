"""
OCR probe for currently attested strings.

Altitude A when it runs (the string is a pixel fact). Without tesseract /
pytesseract the probe cannot honestly measure text: it skips if the cue is
`optional`, else errors. Never silently pass.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Optional


def available() -> dict:
    pyt = False
    try:
        import pytesseract  # noqa: F401
        pyt = True
    except Exception:
        pass
    cli = shutil.which("tesseract")
    return {"pytesseract": pyt, "tesseract": cli is not None, "cli": cli}


def prepare(rgb, scale: int = 2, pad: int = 20):
    """
    Tesseract expects dark text on a light page with a margin. UI captures are often light
    text on a dark ground, cropped tight, in condensed display faces; raw, those read as ''.
    Grayscale, invert when the ground is dark, enlarge, binarize and pad.
    """
    import numpy as np
    from PIL import Image, ImageOps
    gray = np.asarray(Image.fromarray(rgb.astype("uint8"), "RGB").convert("L"), dtype=np.float64)
    # The border is mostly ground: judge polarity there, not from the text's own pixels
    border = np.concatenate([gray[0], gray[-1], gray[:, 0], gray[:, -1]])
    if border.mean() < 128:
        gray = 255.0 - gray
    img = Image.fromarray(gray.astype("uint8"), "L")
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), Image.LANCZOS)
    cut = (float(np.asarray(img).min()) + float(np.asarray(img).max())) / 2.0
    img = img.point(lambda v: 255 if v > cut else 0)
    return ImageOps.expand(img, border=pad, fill=255)


def read_text(rgb, lang: str = "eng", psm: int = 6) -> Optional[str]:
    """rgb uint8 HxWx3 → stripped text, or None if no backend. Preprocessed by prepare()."""
    info = available()
    if info["pytesseract"]:
        import pytesseract  # type: ignore
        return pytesseract.image_to_string(prepare(rgb), lang=lang, config=f"--psm {psm}").strip()
    if info["cli"]:
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix="vqa_ocr_")) / "crop.png"
        prepare(rgb).save(tmp)
        proc = subprocess.run(
            [info["cli"], str(tmp), "stdout", "-l", lang, "--psm", str(psm)],
            capture_output=True, text=True, check=False,
        )
        if proc.returncode != 0:
            return None
        return (proc.stdout or "").strip()
    return None
