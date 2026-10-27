"""
capture.py — write a provenanced PNG + sibling *.capture.json.

This is the workspace capture path. Pack-specific wrappers (e.g. LCARS
`scripts/capture-sys47.mjs`) must call `vqa capture`, not own the contract.

Browser backends (first that works):
  1. Python `playwright`
  2. Node `playwright` via scripts/capture.mjs (resolves from cwd node_modules)

Absence is a usage error for `vqa capture`, not a silent skip. Prove still
accepts a PNG you already have; it just stays unverified without a manifest.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Optional

from . import _core
from ._core import write_json

SKILL_DIR = Path(__file__).resolve().parent.parent
NODE_CAPTURE = Path(__file__).resolve().parent / "capture.mjs"
ASSISTANCE_VALUES = ("off", "on", "unknown")


def write_manifest(
    image_path: str | Path,
    *,
    viewport: dict,
    dpr: float,
    frozen: bool = True,
    url: Optional[str] = None,
    tool: str = "vqa-capture",
    reduced_motion: Optional[bool] = None,
    assistance: str = "unknown",
    renderer: Optional[str] = None,
    rng_frozen: Optional[bool] = None,
    extra: Optional[dict[str, Any]] = None,
) -> Path:
    """Write `<stem>.capture.json` next to the PNG (verify-capture cand2)."""
    if assistance not in ASSISTANCE_VALUES:
        raise ValueError(f"assistance must be one of {ASSISTANCE_VALUES}, got {assistance!r}")
    image_path = Path(image_path)
    manifest: dict[str, Any] = {
        "viewport": {
            "width": int(viewport["width"]),
            "height": int(viewport["height"]),
        },
        "dpr": float(dpr),
        "format": "png",
        "frozen": bool(frozen),
        "tool": tool,
        "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "assistance": assistance,
    }
    if url:
        manifest["url"] = url
    if reduced_motion is not None:
        manifest["reduced_motion"] = bool(reduced_motion)
    if renderer:
        manifest["renderer"] = renderer
    if rng_frozen is not None:
        manifest["rng_frozen"] = bool(rng_frozen)
    if extra:
        manifest.update(extra)
    if image_path.exists():
        # Binds the manifest to this image: a manifest copied beside another PNG no longer verifies
        manifest["image_sha256"] = hashlib.sha256(image_path.read_bytes()).hexdigest()
    out = image_path.with_suffix(".capture.json")
    write_json(manifest, out)
    return out


# Paused animations, transitions and caret, so a still is the same each time (a spinner otherwise moves).
FREEZE_CSS = ("*, *::before, *::after { animation-play-state: paused !important; animation-delay: -0.0001s !important;"
              " transition: none !important; caret-color: transparent !important; }")
# Every running animation paused at its start, so two frozen captures of one state are the same.
FREEZE_JS = "document.getAnimations().forEach(a => { a.pause(); a.currentTime = 0; })"
# An intermediate state: nothing is stopped before the steps, so a transition can start; the steps end
# with a `wait` part-way through it, then every animation and transition is paused where it stands.
HOLD_JS = "document.getAnimations().forEach(a => a.pause())"
HOLD_CSS = "*, *::before, *::after { caret-color: transparent !important; }"


def freeze_mode(freeze: bool, state: Optional[dict]) -> Optional[str]:
    """"start" pauses everything at its start before the steps; "hold" (an intermediate state)
    lets the steps start a transition and pauses it where the last step leaves it."""
    if not freeze:
        return None
    return "hold" if (state or {}).get("kind") == "intermediate" else "start"
# Text an error page shows instead of the app. A missing graphics adapter counts on any page; the
# generic messages only on a short page, so an app that merely mentions an error in its content
# isn't refused. Returns the matched words, or null.
PAGE_ERROR_JS = r"""() => {
  const t = (document.body && document.body.innerText || '').trim();
  // A missing graphics adapter is never the app, however much else the page shows
  const gpu = /no (webgpu|webgl|gpu)\b[^.\n]{0,40}(adapter|device|context|support|available)|(webgpu|webgl|gpu)[^.\n]{0,40}(not supported|unsupported|unavailable|not available|failed|error)/im;
  const re = /failed to (load|initiali[sz]e|create)|something went wrong|application error|unhandled (runtime )?error|page not found|this site can.t be reached|^(404|500|502|503)\b/im;
  const g = t.match(gpu);
  if (g) return g[0];
  const m = t.match(re);
  return m && t.length < 2000 ? m[0] : null;
}"""
STEP_KEYS = ("hover", "focus", "click", "press", "type", "key", "wait", "wait_for", "scroll")


def check_steps(steps: Any) -> list[dict]:
    """Validate a step list: each step is one object with one of STEP_KEYS. Raises ValueError."""
    if not isinstance(steps, list):
        raise ValueError("steps must be a JSON list")
    for i, st in enumerate(steps):
        if not isinstance(st, dict) or not any(k in st for k in STEP_KEYS):
            raise ValueError(f"step {i + 1} must be an object with one of {STEP_KEYS}")
        if "type" in st and not isinstance(st.get("text"), str):
            raise ValueError(f"step {i + 1}: a type step needs a text")
    return steps


def _run_steps_python(page: Any, steps: list[dict]) -> None:
    """Reach a state before the screenshot: hover, focus and press give interaction states; click,
    type and key give triggered ones; wait or wait_for stop part-way for an intermediate one. A
    `press` keeps the mouse down, so the screenshot shows the active state."""
    for st in steps:
        if "hover" in st:
            page.hover(st["hover"])
        elif "focus" in st:
            page.focus(st["focus"])
            page.keyboard.press("Shift")  # keyboard modality, so :focus-visible matches
        elif "press" in st:
            box = page.locator(st["press"]).first.bounding_box()
            if box is None:
                raise RuntimeError(f"press: {st['press']} is not visible")
            page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            page.mouse.down()
        elif "click" in st:
            page.click(st["click"])
        elif "type" in st:
            page.fill(st["type"], st["text"])
        elif "key" in st:
            page.keyboard.press(st["key"])
        elif "scroll" in st:
            page.locator(st["scroll"]).first.scroll_into_view_if_needed()
        elif "wait_for" in st:
            page.wait_for_selector(st["wait_for"])
        elif "wait" in st:
            page.wait_for_timeout(int(st["wait"]))


def playwright_backends() -> dict:
    py = False
    try:
        import playwright  # noqa: F401
        py = True
    except Exception:
        pass
    node = shutil.which("node") is not None and NODE_CAPTURE.exists()
    return {"python_playwright": py, "node_playwright_script": node}


def _capture_python_playwright(
    url: str,
    out: Path,
    viewport: dict,
    dpr: float,
    reduced_motion: bool,
    wait_ms: int,
    full_page: bool,
    theme: Optional[str] = None,
    steps: Optional[list] = None,
    freeze: Optional[str] = None,
) -> dict:
    from playwright.sync_api import sync_playwright  # type: ignore

    with sync_playwright() as p:
        # VQA_CAPTURE_CHROMIUM: a Chromium to use when Playwright's own download is missing or another version
        browser = p.chromium.launch(executable_path=os.environ.get("VQA_CAPTURE_CHROMIUM") or None)
        context_kwargs: dict[str, Any] = {
            "viewport": {"width": int(viewport["width"]), "height": int(viewport["height"])},
            "device_scale_factor": float(dpr),
        }
        if reduced_motion:
            context_kwargs["reduced_motion"] = "reduce"
        if theme:
            # prefers-color-scheme; an app that themes another way needs its own URL or toggle
            context_kwargs["color_scheme"] = theme
        page = browser.new_page(**context_kwargs)
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        resp = page.goto(url, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(wait_ms)
        if freeze == "start":
            page.add_style_tag(content=FREEZE_CSS)
            page.evaluate(FREEZE_JS)
        if steps:
            _run_steps_python(page, steps)
            if freeze != "hold":
                page.wait_for_timeout(100)
            if freeze == "start":
                page.evaluate(FREEZE_JS)  # a step can start new animations
        if freeze == "hold":
            page.evaluate(HOLD_JS)
            page.add_style_tag(content=HOLD_CSS)
        health = {"status": resp.status if resp else None, "errors": errors[:5],
                  "error_text": page.evaluate(PAGE_ERROR_JS)}
        page.screenshot(path=str(out), full_page=full_page)
        browser.close()
    return health


def _capture_node_playwright(
    url: str,
    out: Path,
    viewport: dict,
    dpr: float,
    reduced_motion: bool,
    wait_ms: int,
    full_page: bool,
    theme: Optional[str] = None,
    steps: Optional[list] = None,
    freeze: Optional[str] = None,
) -> dict:
    if not NODE_CAPTURE.exists():
        raise RuntimeError(f"missing {NODE_CAPTURE}")
    env = os.environ.copy()
    env["VQA_CAPTURE_URL"] = url
    env["VQA_CAPTURE_OUT"] = str(out)
    env["VQA_CAPTURE_WIDTH"] = str(int(viewport["width"]))
    env["VQA_CAPTURE_HEIGHT"] = str(int(viewport["height"]))
    env["VQA_CAPTURE_DPR"] = str(dpr)
    env["VQA_CAPTURE_WAIT_MS"] = str(int(wait_ms))
    env["VQA_CAPTURE_FULL_PAGE"] = "1" if full_page else "0"
    env["VQA_CAPTURE_REDUCED_MOTION"] = "1" if reduced_motion else "0"
    if theme:
        env["VQA_CAPTURE_COLOR_SCHEME"] = theme
    if steps:
        env["VQA_CAPTURE_STEPS"] = json.dumps(steps)
    if freeze == "start":
        env["VQA_CAPTURE_FREEZE_CSS"] = FREEZE_CSS
        env["VQA_CAPTURE_FREEZE_JS"] = FREEZE_JS
    elif freeze == "hold":
        env["VQA_CAPTURE_HOLD_JS"] = HOLD_JS
        env["VQA_CAPTURE_HOLD_CSS"] = HOLD_CSS
    env["VQA_CAPTURE_PAGE_ERROR_JS"] = PAGE_ERROR_JS
    proc = subprocess.run(
        ["node", str(NODE_CAPTURE)],
        cwd=os.getcwd(),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(f"node capture failed ({proc.returncode}): {detail}")
    for line in proc.stdout.splitlines():
        if line.startswith("VQA_PAGE "):
            return json.loads(line[len("VQA_PAGE "):])
    return {}


def capture_url(
    url: str,
    out: str | Path,
    *,
    viewport: dict,
    dpr: float = 2,
    reduced_motion: bool = True,
    wait_ms: int = 1000,
    full_page: bool = False,
    assistance: str = "unknown",
    renderer: Optional[str] = None,
    theme: Optional[str] = None,
    app: Optional[str] = None,
    build: Optional[str] = None,
    steps: Optional[list] = None,
    freeze: bool = False,
    state: Optional[dict] = None,
) -> dict:
    """Capture `url` to PNG + manifest. Raises RuntimeError if no browser backend."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    mode = freeze_mode(freeze, state)
    backends = playwright_backends()
    used = None
    if backends["python_playwright"]:
        health = _capture_python_playwright(url, out, viewport, dpr, reduced_motion, wait_ms, full_page, theme, steps, mode)
        used = "python-playwright"
    elif backends["node_playwright_script"]:
        health = _capture_node_playwright(url, out, viewport, dpr, reduced_motion, wait_ms, full_page, theme, steps, mode)
        used = "node-playwright"
    else:
        raise RuntimeError(
            "vqa capture needs Playwright. Install one of: "
            "`python3 -m pip install playwright && python3 -m playwright install chromium` "
            "or add `playwright` to the app's node_modules and run from that repo. "
            "Or capture the PNG yourself and pass it to `vqa prove` with a hand-written manifest."
        )
    if not out.exists():
        raise RuntimeError(f"capture backend {used} did not write {out}")
    manifest = write_manifest(
        out,
        viewport=viewport,
        dpr=dpr,
        # Still either way: reduced motion asked the page to stop, --freeze paused what it didn't
        frozen=reduced_motion or bool(freeze),
        url=url,
        tool=f"vqa-capture/{used}",
        reduced_motion=reduced_motion,
        assistance=assistance,
        renderer=renderer,
        extra={k: v for k, v in (("theme", theme), ("app", app), ("build", build),
                                 ("state", dict(state or {}, steps=steps or []) if (state or steps) else None),
                                 ("animations_frozen", True if freeze else None), ("freeze_mode", mode),
                                 ("full_page", True if full_page else None), ("page", health or None)) if v},
    )
    verified = _core.verify_capture(out, manifest)
    return {
        "image": str(out.resolve()),
        "manifest": str(manifest.resolve()),
        "backend": used,
        "verify": verified,
    }


def self_test() -> dict:
    """Manifest write + verify without a browser. Used by CI / doctor-adjacent checks."""
    with tempfile.TemporaryDirectory() as td:
        png = Path(td) / "fixture.png"
        np = __import__("numpy")
        ramp = np.tile(np.linspace(0, 255, 3840, dtype="uint8"), (2160, 1))
        _core.save_image(np.dstack([ramp, ramp, ramp]), png)
        mp = write_manifest(
            png,
            viewport={"width": 1920, "height": 1080},
            dpr=2,
            frozen=True,
            url="http://127.0.0.1/fixture",
            assistance="off",
            renderer="test",
            rng_frozen=True,
        )
        result = _core.verify_capture(png, mp)
        if result["status"] != "verified":
            raise AssertionError(f"self-test verify failed: {result}")
        if result.get("assistance") != "off":
            raise AssertionError(f"assistance not round-tripped: {result}")
        flat = Path(td) / "blank.png"
        _core.save_image(np.full((216, 384, 3), 255, dtype="uint8"), flat)
        write_manifest(flat, viewport={"width": 192, "height": 108}, dpr=2, frozen=True, assistance="off")
        if _core.verify_capture(flat)["status"] != "unverified":
            raise AssertionError("a blank capture verified")
        for name, page in (("http", {"status": 404}), ("text", {"status": 200, "error_text": "WebGPU is not supported"})):
            err = Path(td) / f"err-{name}.png"
            _core.save_image(np.dstack([ramp, ramp, ramp]), err)
            write_manifest(err, viewport={"width": 1920, "height": 1080}, dpr=2, frozen=True,
                           assistance="off", extra={"page": page})
            if _core.verify_capture(err)["status"] != "unverified":
                raise AssertionError(f"an error page ({name}) verified")
        other = Path(td) / "other.png"
        _core.save_image(np.dstack([ramp[:, ::-1]] * 3), other)
        shutil.copy2(mp, other.with_suffix(".capture.json"))
        if _core.verify_capture(other)["status"] != "unverified":
            raise AssertionError("a manifest copied from another image verified")
        if freeze_mode(True, {"kind": "intermediate"}) != "hold" or freeze_mode(True, {"kind": "hover"}) != "start":
            raise AssertionError("freeze_mode")
        tall = Path(td) / "tall.png"
        _core.save_image(np.dstack([ramp, ramp, ramp])[:, :, :].repeat(2, axis=0), tall)
        write_manifest(tall, viewport={"width": 1920, "height": 1080}, dpr=2, frozen=True,
                       assistance="off", extra={"full_page": True})
        if _core.verify_capture(tall)["status"] != "verified":
            raise AssertionError(f"a full-page capture failed its own verifier: {_core.verify_capture(tall)}")
        try:
            check_steps([{"wiggle": "#x"}])
            raise AssertionError("an unknown step was accepted")
        except ValueError:
            pass
        return {"status": "ok", "verify": result}


if __name__ == "__main__":
    print(json.dumps(self_test(), indent=2))
    sys.exit(0)
