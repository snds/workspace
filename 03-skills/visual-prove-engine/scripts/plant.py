"""
plant.py — blind planted defects on real captures, sealed until after the gate.

`vqa calibrate` plants defects in synthetic scenes. This plants them in a real
capture of the app under review, so the question "do the detectors catch
defects in real imagery?" can run with no hand editing and no one, agent
included, knowing what was planted until the verdict is in.

  keys     make the sealing pair once: a certificate anyone may read and a
           private key kept where agent sessions can't read it
  prepare  resolve the surface from the repo, capture the reference, copy it,
           plant 2-4 defects on UI-like regions, and seal the list of what was
           planted to the certificate. Nothing it prints names a defect
  reveal   after the gate: open the seal with the private key, re-run the
           cuespec on the evidence capture, and score each planted defect as
           caught (a failing cue overlaps it) or missed, plus every false fire

Sealing is CMS (`openssl cms`) to an X.509 certificate, so no Python crypto
package is needed. What the seal guards is the ground truth. It can't stop
someone holding both images from diffing them; the run block's "scout from
the reference only" rule still carries that part.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import numpy as np

from . import _core, capture, prove

SEAL_FORMAT = "vqa-planted/1"
CONFIG_DIR = Path.home() / ".config" / "snds-workspace"
DEFAULT_CERT = CONFIG_DIR / "vqa-plant.cert.pem"
# Agent sandboxes deny reads under control/, so only a person's own shell opens the seal
DEFAULT_KEY = CONFIG_DIR / "control" / "vqa-plant.key.pem"
KINDS = ("shift", "color", "delete", "soften")


def _sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _openssl(args: list[str], data: Optional[bytes] = None) -> bytes:
    exe = shutil.which("openssl")
    if not exe:
        raise RuntimeError("openssl not found on PATH")
    proc = subprocess.run([exe, *args], input=data, capture_output=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"openssl {args[0]} failed: {proc.stderr.decode(errors='replace').strip()}")
    return proc.stdout


# ── Keys and seal ────────────────────────────────────────────

def make_keys(cert: Path = DEFAULT_CERT, key: Path = DEFAULT_KEY, force: bool = False) -> dict:
    cert, key = Path(cert), Path(key)
    if (cert.exists() or key.exists()) and not force:
        raise ValueError(f"{cert} or {key} exists; pass --force to replace (old seals stop opening)")
    cert.parent.mkdir(parents=True, exist_ok=True)
    key.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(key.parent, 0o700)
    _openssl(["req", "-x509", "-newkey", "rsa:3072", "-nodes", "-keyout", str(key),
              "-out", str(cert), "-subj", "/CN=vqa-plant", "-days", "3650"])
    os.chmod(key, 0o600)
    return {"cert": str(cert), "key": str(key)}


def seal(payload: dict, cert: Path, out: Path) -> Path:
    if not Path(cert).exists():
        raise ValueError(f"{cert}: no sealing certificate; run `plant.py keys` once at your own terminal")
    blob = json.dumps(payload, sort_keys=True).encode()
    pem = _openssl(["cms", "-encrypt", "-binary", "-aes256", "-outform", "PEM", str(cert)], blob)
    Path(out).write_bytes(pem)
    return Path(out)


def unseal(sealed: Path, key: Path, cert: Path, fmt: str = SEAL_FORMAT) -> dict:
    blob = _openssl(["cms", "-decrypt", "-binary", "-inform", "PEM", "-in", str(sealed),
                     "-inkey", str(key), "-recip", str(cert)])
    data = json.loads(blob)
    if data.get("format") != fmt:
        raise ValueError(f"{sealed}: not a {fmt} seal")
    return data


# ── Held-out files ───────────────────────────────────────────

# The owner's own verdicts (a trial's answer key) sealed like the planted list, so a review agent
# that reads the workspace can't see them (2026-10-28).
HELD_OUT_FORMAT = "vqa-held-out/1"


def seal_file(path: str | Path, out: str | Path, cert: Path = DEFAULT_CERT) -> Path:
    path = Path(path).expanduser()
    payload = {"format": HELD_OUT_FORMAT, "name": path.name, "text": path.read_text(encoding="utf-8"),
               "sealed": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    out = Path(out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    return seal(payload, cert, out)


def open_file(sealed: str | Path, key: Path = DEFAULT_KEY, cert: Path = DEFAULT_CERT) -> dict:
    return unseal(Path(sealed).expanduser(), key, cert, fmt=HELD_OUT_FORMAT)


# ── Surface from the repo ────────────────────────────────────

def _git(repo: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=False)
    return proc.stdout.strip() if proc.returncode == 0 else ""


def resolve_surface(repo: str | Path, url: Optional[str] = None, build: Optional[str] = None) -> dict:
    """The URL and build id of what the repo ships. GitHub Pages is read from the remote."""
    repo = Path(repo).expanduser().resolve()
    if not (repo / ".git").exists():
        raise ValueError(f"{repo}: not a git checkout")
    remote = _git(repo, "remote", "get-url", "origin")
    m = re.search(r"github\.com[:/]([^/]+)/([^/.]+?)(?:\.git)?$", remote)
    pages = any(
        "deploy-pages" in p.read_text(encoding="utf-8", errors="ignore")
        for p in (repo / ".github" / "workflows").glob("*.y*ml")
    ) if (repo / ".github" / "workflows").is_dir() else False
    if not url:
        if not (m and pages):
            raise ValueError(f"{repo}: no GitHub Pages deploy found; pass --url")
        url = f"https://{m.group(1).lower()}.github.io/{m.group(2)}/"
    if not build:
        head = _git(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD") or "origin/main"
        sha = _git(repo, "rev-parse", "--short", head)
        build = f"{head}@{sha}" if sha else "unknown"
    return {"repo": str(repo), "app": repo.name.lower(), "url": url, "build": build,
            "source": "github-pages" if pages else "url"}


# ── Candidate regions ────────────────────────────────────────

def _box_blur(a: np.ndarray, r: int, rx: Optional[int] = None) -> np.ndarray:
    """Mean filter of radius r down and rx across (default r), separable and edge-padded."""
    out = a.astype(np.float64)
    for axis, rad in ((0, r), (1, r if rx is None else rx)):
        if rad <= 0:
            continue
        k = 2 * rad + 1
        pad = [(0, 0)] * out.ndim
        pad[axis] = (rad + 1, rad)
        c = np.cumsum(np.pad(out, pad, mode="edge"), axis=axis)
        hi = np.take(c, range(k, c.shape[axis]), axis=axis)
        lo = np.take(c, range(0, c.shape[axis] - k), axis=axis)
        out = (hi - lo) / k
    return out


def candidates(rgb: np.ndarray) -> list[dict]:
    """UI-like blocks: crisp edges merged into label- and panel-sized boxes.

    Stars are too small, nebula has no crisp edge, orbit lines have too little
    edge density for their box. What is left is mostly HUD: labels, buttons, panels.
    """
    gray = _core.luma(rgb).astype(np.float64)
    gx = np.abs(np.diff(gray, axis=1, prepend=gray[:, :1]))
    gy = np.abs(np.diff(gray, axis=0, prepend=gray[:1, :]))
    edges = (gx + gy) > 48.0
    # Merge glyphs into words and words into labels: wide horizontally, narrow vertically
    merged = _box_blur(edges, 1, rx=5) > 0.02
    labels, n = _core.label_components(merged)
    h, w = gray.shape
    out = []
    ys, xs = np.nonzero(labels)
    ids = labels[ys, xs]
    big = np.iinfo(np.int64).max
    x0s, y0s = np.full(n + 1, big), np.full(n + 1, big)
    x1s, y1s = np.full(n + 1, -1), np.full(n + 1, -1)
    np.minimum.at(x0s, ids, xs)
    np.minimum.at(y0s, ids, ys)
    np.maximum.at(x1s, ids, xs)
    np.maximum.at(y1s, ids, ys)
    for i in range(1, n + 1):
        x0, x1, y0, y1 = int(x0s[i]), int(x1s[i]) + 1, int(y0s[i]), int(y1s[i]) + 1
        bw, bh = x1 - x0, y1 - y0
        if not (16 <= bw <= 360 and 8 <= bh <= 90):
            continue
        if x0 < 6 or y0 < 6 or x1 > w - 6 or y1 > h - 6:
            continue
        density = float(edges[y0:y1, x0:x1].mean())
        if density < 0.12:
            continue
        # A label or control is several crisp strokes; a star with a halo is one or two blobs.
        # At 1x the glyphs of a word fuse into a blob or two, so a wide run counts as a label:
        # a star is round, never two and a half times as wide as it is tall.
        parts, k = _core.label_components(edges[y0:y1, x0:x1])
        strokes = int((np.bincount(parts.ravel())[1:] >= 3).sum()) if k else 0
        if strokes < 4 and not (strokes >= 1 and bw >= 2.5 * bh):
            continue
        out.append({"bbox": [x0, y0, bw, bh], "density": round(density, 4), "strokes": strokes})
    return out


def _overlaps(a, b, pad: int = 0) -> bool:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return not (ax + aw + pad <= bx or bx + bw + pad <= ax or ay + ah + pad <= by or by + bh + pad <= ay)


# ── Defects ──────────────────────────────────────────────────

def _ring_color(rgb: np.ndarray, bbox, pad: int = 3) -> np.ndarray:
    x, y, w, h = bbox
    H, W = rgb.shape[:2]
    x0, y0, x1, y1 = max(0, x - pad), max(0, y - pad), min(W, x + w + pad), min(H, y + h + pad)
    block = rgb[y0:y1, x0:x1].astype(np.float64)
    mask = np.ones(block.shape[:2], bool)
    mask[y - y0:y - y0 + h, x - x0:x - x0 + w] = False
    return np.median(block[mask], axis=0)


def apply_defect(rgb: np.ndarray, kind: str, bbox, rng: np.random.Generator) -> tuple[np.ndarray, dict]:
    """Return the changed image and the defect's record (in build pixels)."""
    img = rgb.copy()
    x, y, w, h = bbox
    rec: dict = {"kind": kind, "bbox": [int(x), int(y), int(w), int(h)]}
    if kind == "shift":
        dx, dy = [(int(rng.choice([-1, 1])) * int(rng.integers(3, 5)), 0),
                  (0, int(rng.choice([-1, 1])) * int(rng.integers(3, 5)))][int(rng.integers(0, 2))]
        patch = rgb[y:y + h, x:x + w].copy()
        img[y:y + h, x:x + w] = _ring_color(rgb, bbox).astype(np.uint8)
        img[y + dy:y + dy + h, x + dx:x + dx + w] = patch
        rec.update(dx=dx, dy=dy, bbox=[int(min(x, x + dx)), int(min(y, y + dy)), int(w + abs(dx)), int(h + abs(dy))])
    elif kind == "color":
        block = img[y:y + h, x:x + w].astype(np.float64)
        bg = _ring_color(rgb, bbox)
        fg = np.linalg.norm(block - bg, axis=-1) > 30.0
        # A slight shift of the label's own colour: rotate the channels toward a warm or cool cast
        cast = np.array([1.0, 0.85, 0.75]) if rng.random() < 0.5 else np.array([0.8, 0.9, 1.1])
        block[fg] = np.clip(block[fg] * cast, 0, 255)
        img[y:y + h, x:x + w] = block.astype(np.uint8)
        rec.update(cast=[round(float(c), 2) for c in cast])
    elif kind == "delete":
        img[y:y + h, x:x + w] = _ring_color(rgb, bbox).astype(np.uint8)
    elif kind == "soften":
        p = 2
        H, W = rgb.shape[:2]
        x0, y0, x1, y1 = max(0, x - p), max(0, y - p), min(W, x + w + p), min(H, y + h + p)
        block = rgb[y0:y1, x0:x1].astype(np.float64)
        soft = np.stack([_box_blur(block[..., c], 2) for c in range(3)], axis=-1)
        img[y0:y1, x0:x1] = np.clip(soft, 0, 255).astype(np.uint8)
        rec.update(bbox=[int(x0), int(y0), int(x1 - x0), int(y1 - y0)], radius=2)
    else:
        raise ValueError(f"unknown defect kind {kind!r}")
    return img, rec


def _visible(before: np.ndarray, after: np.ndarray, bbox) -> float:
    """Mean ΔE over the pixels the defect changed; 0 when it changed fewer than 20."""
    x, y, w, h = bbox
    a = _core.srgb_to_lab(before[y:y + h, x:x + w].astype(np.float64))
    b = _core.srgb_to_lab(after[y:y + h, x:x + w].astype(np.float64))
    de = np.linalg.norm(a - b, axis=-1)
    changed = de > 1.0
    return float(de[changed].mean()) if int(changed.sum()) >= 20 else 0.0


def plant(rgb: np.ndarray, rng: np.random.Generator, count: Optional[int] = None) -> tuple[np.ndarray, list[dict]]:
    cands = candidates(rgb)
    if len(cands) < 4:
        raise ValueError(f"only {len(cands)} UI-like regions found; this capture can't hide 2-4 defects")
    order = rng.permutation(len(cands))
    count = count or int(rng.integers(2, 5))
    kinds = [str(k) for k in rng.permutation(KINDS)]
    img = rgb.copy()
    planted: list[dict] = []
    for idx in order:
        if len(planted) == count:
            break
        bbox = cands[int(idx)]["bbox"]
        if any(_overlaps(bbox, p["bbox"], pad=24) for p in planted):
            continue
        kind = kinds[len(planted) % len(kinds)]
        trial, rec = apply_defect(img, kind, bbox, rng)
        de = _visible(img, trial, rec["bbox"])
        if de < 5.0:  # too faint to count as a difference that matters
            continue
        rec["mean_delta_e"] = round(de, 2)
        rec["id"] = f"d{len(planted) + 1}"
        img = trial
        planted.append(rec)
    if len(planted) < 2:
        raise ValueError("couldn't place two visible defects on distinct regions")
    return img, planted


# ── prepare / reveal ─────────────────────────────────────────

def prepare(
    repo: str | Path,
    out_dir: str | Path,
    *,
    viewport: dict,
    dpr: float = 1.0,
    theme: str = "dark",
    wait_ms: int = 4000,
    url: Optional[str] = None,
    build: Optional[str] = None,
    cert: Path = DEFAULT_CERT,
    count: Optional[int] = None,
) -> dict:
    """Capture the reference from the repo's surface, plant a sealed copy as the build."""
    if not Path(cert).exists():
        raise ValueError(f"{cert}: no sealing certificate; run `plant.py keys` once at your own terminal")
    surface = resolve_surface(repo, url=url, build=build)
    out = Path(out_dir).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    ref = out / "reference.png"
    here = os.getcwd()
    try:
        os.chdir(surface["repo"])  # the node backend finds playwright in the repo's node_modules
        shot = capture.capture_url(surface["url"], ref, viewport=viewport, dpr=dpr, wait_ms=wait_ms,
                                   assistance="off", theme=theme, app=surface["app"], build=surface["build"])
    finally:
        os.chdir(here)
    if shot["verify"]["status"] != "verified":
        raise RuntimeError(f"reference capture unverified: {shot['verify']['reasons']}")

    rng = np.random.default_rng(secrets.randbits(128))  # never written down, so never replayed
    reference = _core.load_image(ref).rgb
    build_rgb, planted = plant(reference, rng, count=count)
    bld = out / "build.png"
    _core.save_image(build_rgb, bld)
    manifest = json.loads(ref.with_suffix(".capture.json").read_text(encoding="utf-8"))
    manifest.update({"tool": "vqa-plant", "derived_from": "reference.png", "image_sha256": _sha256(bld),
                     "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")})
    _core.write_json(manifest, bld.with_suffix(".capture.json"))

    sealed = seal({
        "format": SEAL_FORMAT,
        "created": manifest["time"],
        "surface": surface,
        "reference_sha256": _sha256(ref),
        "build_sha256": _sha256(bld),
        "size": [int(build_rgb.shape[1]), int(build_rgb.shape[0])],
        "defects": planted,
    }, cert, out / "planted.sealed")
    # Deliberately silent on how many defects, what kind or where
    return {"reference": str(ref), "build": str(bld), "sealed": str(sealed),
            "app": surface["app"], "build_id": surface["build"], "url": surface["url"],
            "theme": theme, "viewport": viewport}


def _cue_rect(cue: dict, w: int, h: int) -> Optional[list[int]]:
    if "rect" in cue:
        return list(_core.denorm_rect(cue["rect"], w, h))
    if "at" in cue:
        r = int(cue.get("radius", 3)) + 2
        x, y = int(round(cue["at"][0] * w)), int(round(cue["at"][1] * h))
        return [x - r, y - r, 2 * r + 1, 2 * r + 1]
    return None


def reveal(evidence: str | Path, sealed: str | Path, *, key: Path = DEFAULT_KEY, cert: Path = DEFAULT_CERT) -> dict:
    """Open the seal and score caught / missed / false fires against the evidence's cuespec."""
    ev = Path(evidence).expanduser()
    truth = unseal(Path(sealed).expanduser(), key, cert)
    cap, spec_path = ev / "capture.png", ev / "cuespec.json"
    problems = []
    if not cap.exists() or not spec_path.exists():
        raise ValueError(f"{ev}: needs capture.png and cuespec.json")
    if _sha256(cap) != truth["build_sha256"]:
        problems.append("evidence capture.png is not the planted build that was sealed")
    result = prove.run_prove(cap, spec_path, manifest_path=ev / "capture.json")
    spec = {c.get("id"): c for c in prove.load_cuespec(spec_path)["cues"]}
    w, h = truth["size"]
    failing = []
    for c in result["cues"]:
        if c.get("status") not in ("fail", "error") or not c.get("measured", True):
            continue
        failing.append({"id": c["id"], "name": c.get("name"), "rect": _cue_rect(spec.get(c["id"], {}), w, h)})
    defects = []
    for d in truth["defects"]:
        hits = [f["id"] for f in failing if f["rect"] and _overlaps(d["bbox"], f["rect"], pad=4)]
        defects.append({**d, "caught": bool(hits), "by": hits})
    false_fires = [f for f in failing
                   if f["rect"] and not any(_overlaps(d["bbox"], f["rect"], pad=4) for d in truth["defects"])]
    unplaced = [f for f in failing if not f["rect"]]
    caught = sum(d["caught"] for d in defects)
    verdict = "caught-all" if caught == len(defects) and not false_fires and not problems else "missed"
    report = {
        "verdict": verdict,
        "caught": f"{caught}/{len(defects)}",
        "defects": defects,
        "false_fires": false_fires,
        "failing_without_region": unplaced,
        "problems": problems,
        "gate_verdict_was": result["summary"]["verdict"],
        "surface": truth["surface"],
        "revealed": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    _core.write_json(report, ev / "planted-reveal.json")
    (ev / "planted-reveal.md").write_text(_reveal_md(report), encoding="utf-8")
    return report


def _reveal_md(r: dict) -> str:
    lines = [f"# Planted-defect reveal: {r['verdict']} ({r['caught']} caught)", "",
             f"Surface: {r['surface']['url']} at {r['surface']['build']}. "
             f"Prove verdict on the build: {r['gate_verdict_was']}.", "",
             "| Defect | Kind | Box (x, y, w, h) | Mean ΔE | Caught by |", "|---|---|---|---|---|"]
    for d in r["defects"]:
        lines.append(f"| {d['id']} | {d['kind']} | {d['bbox']} | {d['mean_delta_e']} | "
                     f"{', '.join(map(str, d['by'])) if d['caught'] else '**missed**'} |")
    lines += ["", f"False fires (failing cues on untouched regions): {len(r['false_fires'])}"]
    lines += [f"- cue {f['id']} {f['name']} at {f['rect']}" for f in r["false_fires"]]
    if r["failing_without_region"]:
        lines += ["", "Failing cues with no region, so not placed: "
                  + ", ".join(str(f["id"]) for f in r["failing_without_region"])]
    lines += [f"- problem: {p}" for p in r["problems"]]
    return "\n".join(lines) + "\n"


# ── gate: c4 on this run's own reference ─────────────────────

def _failing(result: dict, spec: dict, w: int, h: int) -> list[dict]:
    """Measured cues that failed or errored, each with its rect in pixels (None when it has none)."""
    out = []
    for c in result["cues"]:
        if c.get("status") not in ("fail", "error") or not c.get("measured", True):
            continue
        out.append({"id": c["id"], "name": c.get("name"), "rect": _cue_rect(spec.get(c["id"], {}), w, h)})
    return out


def gate(
    reference: str | Path,
    cuespec: str | Path,
    *,
    rounds: int = 3,
    seed: Optional[int] = None,
) -> dict:
    """The harness's c4: does this cuespec catch defects planted in a copy of this run's reference?

    The reference must pass its own cuespec (a cue that fails there is a false fire). Then each
    round plants 2-4 defects in a fresh copy and proves it: a defect is caught when a failing cue
    overlaps it. A miss names where no cue looked, which is the coverage gap to cue. What is
    planted is drawn at gate time and reported only after the verdict; nothing is sealed, since
    the gate itself is the one scoring it.
    """
    reference, cuespec = Path(reference), Path(cuespec)
    ref_rgb = _core.load_image(reference).rgb
    h, w = ref_rgb.shape[:2]
    spec = {c.get("id"): c for c in prove.load_cuespec(cuespec)["cues"]}
    manifest = _core.find_manifest(reference)
    clean = prove.run_prove(reference, cuespec, manifest_path=manifest)
    false_fires = _failing(clean, spec, w, h)
    rng = np.random.default_rng(secrets.randbits(128) if seed is None else seed)
    planted_rounds = []
    with tempfile.TemporaryDirectory(prefix="vqa_planted_") as td:
        for r in range(rounds):
            img, planted = plant(ref_rgb, rng)  # ValueError when the reference can't hide them
            copy = Path(td) / f"round{r + 1}.png"
            _core.save_image(img, copy)
            failing = _failing(prove.run_prove(copy, cuespec, manifest_path=manifest), spec, w, h)
            defects = []
            for d in planted:
                hits = [f["id"] for f in failing if f["rect"] and _overlaps(d["bbox"], f["rect"], pad=4)]
                defects.append({**d, "caught": bool(hits), "by": hits})
            planted_rounds.append({"round": r + 1, "defects": defects})
    all_defects = [d for rd in planted_rounds for d in rd["defects"]]
    caught = sum(d["caught"] for d in all_defects)
    ok = caught == len(all_defects) and not false_fires
    return {
        "verdict": "caught-all" if ok else "missed",
        "caught": f"{caught}/{len(all_defects)}",
        "false_fires": false_fires,
        "rounds": planted_rounds,
        "reference": str(reference.resolve()),
        "cuespec": str(cuespec.resolve()),
    }


def gate_lines(report: dict) -> list[str]:
    """The few lines a gate keeps: the verdict, then where it fell short."""
    lines = [f"vqa planted: {report['verdict']}, {report['caught']} planted defects caught, "
             f"{len(report['false_fires'])} false fire(s) on the reference"]
    missed = [d for rd in report["rounds"] for d in rd["defects"] if not d["caught"]]
    if missed:
        lines.append("missed (no failing cue covers it): "
                     + "; ".join(f"{d['kind']} at {d['bbox']}" for d in missed[:4]))
    if report["false_fires"]:
        lines.append("fails on its own reference: "
                     + ", ".join(f"cue {f['id']}" for f in report["false_fires"][:6]))
    return lines
