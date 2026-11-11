#!/usr/bin/env python3
"""capability-trial.py — capability trials: does a tool do what its docs say, and did it raise the bar?

A capability on trial is a guess: "if agents use X, renders get measurably closer to their
northstar reference". This tool records the evidence for and against that guess, and reduces it
to one exit code. `change-ledger.py` owns the deadline: each trial has a change row whose test is
`check` on `capability-trial.py gate <id>`, so when the window ends the verdict is computed from
the evidence here. A failed or unproven trial becomes an ask to Sean. This tool removes nothing.

Doctrine (measured-visual-verdicts, change-evaluation, framework 12):
  - Only a measured result counts. This tool runs the probe or the comparison itself. `validate`
    re-derives each row's verdict from the row's own numbers and refuses one that does not follow,
    and the gate counts only rows that validate. "Unproven" is not a pass and not a failure.
  - A gain must beat the noise. A producer's gain is judged on the pre-registered primary metric
    against the spread of two or more baseline captures, and against a minimum effect.
  - A detector must detect. An instrument's evidence is a calibration: every planted defect must
    score clear of every benign variant.
  - A baseline may not drift to make a candidate look better: it is compared with the last record,
    and a baseline that got worse never becomes the new footing.
  - Movement on the primary metric never hides a secondary metric that got worse.
  - A measurement stands on a real northstar row: committed, Literal, and naming the reference file.
  - A recorded failure is cleared by a pass, never by an edit to the probe or the claim.

Register: `02-shared-references/capability-trials.json` (one entry per trial: guess, role, the
          modes it serves, and its documented claims as runnable probes).
Ledger:   `06-context/capability-trials.jsonl`, append-only, one JSON object per line, written
          only by this tool. Row kinds: probe, impact, calibration, reference.

Roles and the evidence each needs before `gate` exits 0:
  producer     changes pixels. Needs an `impact` row with movement `improved` for every mode in
               `serves` (realtime, prerendered), and no latest row that regressed. A trial marked
               `motion: true` needs that evidence from a clip, not a still.
  instrument   measures or shows. Needs a `calibration` row that passed, with its metric command
               registered in its trial; or, for a profiler or debugger, a measured gain made with it.
  reference    supplies what a northstar row is judged against. Needs a `reference` row for every
               mode in `serves`.
  fabrication  CAD, 3D printing, electronics. Outside the rendering bar: `gate` never exits 0;
               Sean decides.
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
  python3 09-tools/capability-trial.py probe <id> [--claim C] [--python PATH] [--allow-paid] [--write] [--json]
  python3 09-tools/capability-trial.py impact --id <id> --project DIR --northstar ROW \\
      --mode realtime|prerendered --reference FILE|DIR --baseline A A2 [...] --candidate B [...] \\
      [--max-frames N] [--write] [--json]
  python3 09-tools/capability-trial.py calibrate --id <id> --reference FILE --benign F F2 [...] \\
      --planted F [...] [--write] [--json]      (the metric command comes from the trial's `calibration`)
  python3 09-tools/capability-trial.py reference --id <id> --project DIR --northstar ROW \\
      --mode realtime|prerendered --plate FILE --capture FILE [--write] [--json]
  python3 09-tools/capability-trial.py gate <id>
  python3 09-tools/capability-trial.py report [--json]
  python3 09-tools/capability-trial.py validate [--json]
  python3 09-tools/capability-trial.py --self-test

Probe placeholders: {tmp} {python} {png} {png2} {gltf} {stl} {obj}. A probe is an argv list run
with no shell, in a fresh temp directory, in its own process group. It never installs anything,
and the runner refuses whatever the register's safety lint refuses. Without --allow-paid, a check
that declares a key for a paid service is held, and the trial's other checks do not inherit it.

Exit: gate 0 holds · 1 failed (a claim that used to pass no longer does, a calibration missed a
      planted defect, or the measure got worse and never better) ·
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
# metric -> (a lower value is closer to the reference, the value a perfect match scores)
METRICS = {"flip_mean": (True, 0.0), "flip_p95": (True, 0.0), "delta_e_mean": (True, 0.0),
           "delta_e_p95": (True, 0.0), "ssim": (False, 1.0)}
BAR_DEFAULT = {"primary_metric": "flip_mean", "noise_k": 2.0, "min_effect_rel": 0.05,
               "min_baseline_captures": 2, "max_baseline_noise_rel": 0.5,
               "window_days": {"pilot": 30, "adopted": 60}}
SHELLS = {"sh", "bash", "zsh", "dash", "ash", "ksh", "csh", "tcsh", "fish", "cmd", "powershell", "pwsh"}
# A probe names the tool it runs. Anything that only starts another program hides what runs.
WRAPPERS = {"env", "xargs", "nice", "nohup", "timeout", "time", "stdbuf", "busybox", "setsid", "command", "exec",
            "watch", "script", "start", "osascript", "doas", "sudo"}
INSTALLERS = {"pip", "pip3", "uv", "npm", "pnpm", "yarn", "bun", "brew", "apt", "apt-get", "dnf", "yum", "pacman",
              "winget", "choco", "scoop", "cargo", "conda", "mamba", "gem", "go"}
# The subcommand (the first argument that is not a flag) of an installer that changes what is installed.
INSTALL_WORDS = {"install", "reinstall", "uninstall", "remove", "rm", "add", "i", "in", "ins", "inst", "isntall", "it",
                 "upgrade", "update", "up", "sync", "tool", "get", "tap", "link", "init", "exec", "x", "dlx", "create",
                 "ci", "run"}
FORBIDDEN_ARGV0 = {"rm", "rmdir", "mv", "dd", "chmod", "chown", "git", "ssh", "scp", "rsync", "wget", "uvx",
                   "bunx", "pipx", "pnpx", "docker", "podman"}
# A shell named anywhere in argv is a shell behind a wrapper the list above does not know (arch, caffeinate, uv run).
SHELL_ARGS = {"sh", "bash", "zsh", "ksh", "csh", "tcsh", "dash", "pwsh", "powershell"}
PY_VALUE_OPTIONS = {"-w", "-x", "--check-hash-based-pycs"}  # lower-cased: -W and -X take a separate value
PY_INSTALL_MODULES = {"pip", "ensurepip", "venv", "pipx", "uv", "conda"}
SHELL_TOKENS = {"|", "||", "&&", ";", ">", ">>", "<", "2>", "&"}
# Text inside any argument (inline code included) that installs software or pipes a download to a shell.
INSTALL_TEXT = re.compile(r"\b(?:pip3?|npm|pnpm|yarn|brew|apt(?:-get)?|winget|choco|cargo|conda|gem)\s+"
                          r"(?:install|add|i)\b|\|\s*(?:sh|bash|zsh)\b", re.I)
# curl reads. Every flag a probe may pass is listed here; anything else is refused.
CURL_BOOL_SHORT = set("fsSLIgiNv")
CURL_VALUE_FLAGS = {"-m", "--max-time", "-A", "--user-agent", "-H", "--header", "-o", "--output", "-r", "--range",
                    "-D", "--dump-header", "--connect-timeout", "--retry", "--retry-delay", "--retry-max-time"}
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
PY_NO_MODULE = re.compile(r"No module named '?([\w.]+)")
PY_NO_SCRIPT = re.compile(r"^\S*py\S*: can't open file '?([^':]+)")  # the interpreter's own message only
NODE_NO_MODULE = re.compile(r"Cannot find (?:module|package) '([^'./][^']*)'")  # a bare name, not a path
NPM_NOISE = re.compile(r"^(?:npm (?:error|ERR!) A complete log of this run|Node\.js v\d)")
ABSENT_EXITS = {127: "command not found", 9009: "command not found"}

TRIAL_KEYS = ({"name", "status", "kind", "role", "serves", "guess", "docs", "needs", "claims"},
              {"capability", "motion", "note", "calibration"})
CALIBRATION_KEYS = ({"metric_cmd", "value_re"}, {"lower_is_worse"})
NEEDS_KEYS = ({"os", "gpu", "account", "paid", "app", "net"}, set())
CLAIM_KEYS = ({"id", "says", "source"}, {"probe", "expect", "manual"})
PROBE_KEYS = ({"run", "timeout_s"}, {"needs", "env", "stdin"})
PROBE_NEEDS_KEYS = (set(), {"cmd", "py", "node", "env", "path", "os", "gpu", "net"})
EXPECT_KEYS = (set(), {"exit", "stdout_re", "stderr_re", "file"})
STAMP = {"kind", "v", "ts", "id", "by", "surface", "family", "device"}
ROW_KEYS = {
    "probe": (STAMP | {"claim", "result", "os", "probe_sha"}, {"reason", "measured"}),
    "impact": (STAMP | {"project", "northstar", "northstar_sha", "mode", "medium", "reference_sha", "backend",
                        "primary", "baseline", "candidate", "movement", "noise", "delta", "threshold",
                        "newly_worse"},
               {"frames", "anchor", "note"}),
    "calibration": (STAMP | {"calibration_sha", "metric_cmd", "value_re", "lower_is_worse", "reference_sha",
                             "benign", "planted", "separation", "margin", "misses", "result"}, set()),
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
    # `merge=union` can put older rows after newer ones; every "latest" in the gate means latest by time.
    out.sort(key=lambda r: str(r.get("ts", "")))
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
    if any(_argv0(a) in SHELL_ARGS for a in run[1:]):
        errs.append(f"{where}: a shell is named in argv (a probe names the tool it runs, with no shell behind it)")
    if argv0 in INSTALLERS or re.fullmatch(r"pip[\d.]*", argv0):
        sub = next((a for a in lowered[1:] if not a.startswith("-")), "")
        if sub in INSTALL_WORDS:
            errs.append(f"{where}: a probe never installs anything ({run[0]} {sub})")
    if argv0 == "{python}" or re.fullmatch(r"python[\d.]*w?|pypy[\d.]*|py", argv0):
        k = 1
        while k < len(lowered):
            a = lowered[k]
            if a in PY_VALUE_OPTIONS:
                k += 2  # the option's value is not the script
                continue
            m = None if a.startswith("--") else re.fullmatch(r"-[a-z]*?m(.*)", a)  # -m pip, -mpip, -Im pip
            if m:
                mod = m.group(1) or (lowered[k + 1] if k + 1 < len(lowered) else "")
                if mod.split(".")[0] in PY_INSTALL_MODULES:
                    errs.append(f"{where}: a probe never installs anything (python -m {mod})")
                break  # everything after the module name belongs to the module
            if not a.startswith("-"):
                break
            k += 1
    if argv0 == "uv" and any(a == "-w" or a.startswith("--with") for a in lowered):
        errs.append(f"{where}: uv --with installs a package; a probe never installs anything")
    if any(INSTALL_TEXT.search(a) for a in run):
        errs.append(f"{where}: an argument installs software or pipes a download to a shell")
    if argv0 == "npx" and (len(run) < 3 or run[1] != "--no-install" or run[2].startswith("-")):
        # npx stops reading its own flags at the package name, so nothing after it can undo --no-install
        errs.append(f"{where}: npx must be written `npx --no-install <package> …` (a probe never installs anything)")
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
        if not a.startswith("-"):
            if not re.match(r"^https?://", a, re.I):
                errs.append(f"{where}: curl may only fetch http(s) URLs (got {a[:40]!r})")
            continue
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


def lint_calibration(cal, role: str, where: str) -> list[str]:
    """An instrument's metric command, declared in the register before any calibration runs."""
    if role != "instrument":
        return [f"{where}: only an instrument has a calibration"]
    errs = _keys_ok(cal, CALIBRATION_KEYS, where)
    if errs:
        return errs
    cmd = cal["metric_cmd"]
    errs += lint_probe({"run": cmd, "timeout_s": PROBE_TIMEOUT_MAX}, where)
    if isinstance(cmd, list) and not any("{test}" in str(a) for a in cmd):
        errs.append(f"{where}: metric_cmd must contain {{test}} (and {{ref}} when it compares against a reference)")
    if isinstance(cmd, list):
        other = sorted({ph for a in cmd for ph in re.findall(r"\{([a-z0-9]+)\}", str(a))} - {"ref", "test", "python"})
        if other:
            errs.append(f"{where}: metric_cmd may only use {{ref}}, {{test}} and {{python}} (got {other})")
    try:
        if re.compile(cal["value_re"]).groups != 1:
            errs.append(f"{where}: value_re needs exactly one capture group around the number")
    except (re.error, TypeError):
        errs.append(f"{where}: value_re is not a valid regular expression")
    if not isinstance(cal.get("lower_is_worse", False), bool):
        errs.append(f"{where}: lower_is_worse is true or false")
    return errs


def calibration_sha(cal: dict) -> str:
    return _sha_bytes(json.dumps(cal, sort_keys=True).encode("utf-8"))[:16]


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
        if n.get("net") is False and isinstance(t.get("claims"), list) and any(
                isinstance(c, dict) and isinstance(c.get("probe"), dict)
                and isinstance(c["probe"].get("needs"), dict) and c["probe"]["needs"].get("net") is True
                for c in t["claims"]):
            errs.append(f"{w}.needs.net: false, but one of its checks needs the network")
    if "motion" in t and not isinstance(t["motion"], bool):
        errs.append(f"{w}: motion is true or false")
    if "calibration" in t:
        errs += lint_calibration(t["calibration"], t["role"], f"{w}.calibration")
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
        errs += _impact_row_errors(row)
    elif kind == "calibration":
        errs += _calibration_row_errors(row)
    elif kind == "reference":
        if row["plate_sha"] == row["capture_sha"]:
            errs.append("the plate and the capture are the same file: nothing was measured")
        if row["mode"] not in MODES:
            errs.append("mode is not valid")
    return errs


def _measured_list(arm) -> bool:
    return isinstance(arm, list) and bool(arm) and all(
        isinstance(x, dict) and isinstance(x.get("sha"), str) and "value" in x for x in arm)


def _impact_row_errors(row: dict) -> list[str]:
    """An impact row must follow from its own numbers: a verdict typed over them is refused."""
    errs = []
    if row["movement"] not in MOVEMENTS:
        errs.append(f"movement one of {sorted(MOVEMENTS)}")
    if row["mode"] not in MODES or row["medium"] not in ("still", "clip"):
        errs.append("mode or medium is not valid")
    if row["primary"] not in METRICS:
        return errs + [f"primary one of {sorted(METRICS)}"]
    if not (_measured_list(row["baseline"]) and _measured_list(row["candidate"])):
        return errs + ["baseline and candidate must list measured captures"]
    prim = row["primary"]
    try:
        b = [float(x["value"][prim]) for x in row["baseline"]]
        c = [float(x["value"][prim]) for x in row["candidate"]]
        delta, noise, thr = float(row["delta"]), float(row["noise"]), float(row["threshold"])
    except (KeyError, TypeError, ValueError):
        return errs + ["captures must carry the primary metric, and delta, noise and threshold must be numbers"]
    if len(b) < 2:
        errs.append("fewer than two baseline captures: no noise floor")
    shas = [x["sha"] for x in row["baseline"] + row["candidate"]]
    if len(set(shas)) < len(shas) or row["reference_sha"] in shas:
        errs.append("the same capture appears twice, or a capture is the reference")
    lower, _ = METRICS[prim]
    want_delta = (sum(b) / len(b) - sum(c) / len(c)) if lower else (sum(c) / len(c) - sum(b) / len(b))
    if abs(want_delta - delta) > 1e-4 or abs((max(b) - min(b)) - noise) > 1e-4:
        errs.append("delta or noise does not follow from the recorded captures")
    elif thr + 1e-6 < noise or thr < 0:
        errs.append("threshold is below the baseline's own spread")
    elif row["movement"] != "rebaselined":
        want = "improved" if delta > thr else "regressed" if delta < -thr else "flat"
        if want != row["movement"]:
            errs.append(f"movement '{row['movement']}' does not follow from the recorded numbers ({want})")
    if not (isinstance(row["newly_worse"], list) and set(row["newly_worse"]) <= set(METRICS)):
        errs.append("newly_worse must list metric names")
    if row["medium"] == "clip" and not (isinstance(row.get("frames"), dict) and row["frames"].get("used", 0) >= 2):
        errs.append("a clip row must say how many frames were measured (two or more)")
    return errs


def _calibration_row_errors(row: dict) -> list[str]:
    errs = []
    if row["result"] not in ("pass", "fail"):
        errs.append("result is pass or fail")
    if not (_measured_list(row["benign"]) and _measured_list(row["planted"])):
        return errs + ["benign and planted must list measured files"]
    try:
        sign = -1.0 if row["lower_is_worse"] else 1.0
        bv = [sign * float(x["value"]) for x in row["benign"]]
        pv = [sign * float(x["value"]) for x in row["planted"]]
        margin = float(row["margin"])
    except (TypeError, ValueError):
        return errs + ["scores and margin must be numbers"]
    if len({x["sha"] for x in row["benign"]}) < 2:
        errs.append("fewer than two distinct benign variants: no noise floor")
    if abs((max(bv) - min(bv)) - margin) > 1e-4:
        errs.append("margin does not follow from the benign variants")
    elif any(bool(x.get("caught")) != (v > max(bv) + margin) for x, v in zip(row["planted"], pv)):
        errs.append("a planted defect's 'caught' does not follow from its score")
    if row["misses"] != sum(1 for x in row["planted"] if not x.get("caught")):
        errs.append("misses does not match the planted list")
    if (row["result"] == "pass") != (row["misses"] == 0):
        errs.append("result does not match misses")
    return errs


def trial_rows(rows: list[dict], tid: str, trials: dict, retired: Optional[dict] = None) -> list[dict]:
    """The rows the gate may count for one trial: well formed, and no capture used to prove a second
    delivery mode (the first use keeps it)."""
    out: list[dict] = []
    mode_of: dict[str, str] = {}
    for r in rows:
        if not isinstance(r, dict) or r.get("id") != tid or validate_row(r, trials, retired):
            continue
        if r["kind"] == "impact":
            shas = [x["sha"] for x in r["candidate"]]
            if any(mode_of.get(sha, r["mode"]) != r["mode"] for sha in shas):
                continue
            for sha in shas:
                mode_of.setdefault(sha, r["mode"])
        out.append(r)
    return out


def lint_bar(bar: dict) -> list[str]:
    """The declared thresholds. A bar loose enough to pass anything is refused."""
    errs = []
    num = (int, float)
    if bar.get("primary_metric") not in METRICS:
        errs.append(f"bar.primary_metric one of {sorted(METRICS)}")
    if not (isinstance(bar.get("noise_k"), num) and bar["noise_k"] >= 1):
        errs.append("bar.noise_k must be 1 or more: a gain has to clear the baseline's own spread")
    if not (isinstance(bar.get("min_effect_rel"), num) and 0 < bar["min_effect_rel"] <= 1):
        errs.append("bar.min_effect_rel must be above 0 and at most 1")
    if not (isinstance(bar.get("min_baseline_captures"), int) and bar["min_baseline_captures"] >= 2):
        errs.append("bar.min_baseline_captures must be 2 or more")
    if not (isinstance(bar.get("max_baseline_noise_rel"), num) and 0 < bar["max_baseline_noise_rel"] <= 1):
        errs.append("bar.max_baseline_noise_rel must be above 0 and at most 1")
    w = bar.get("window_days")
    if not (isinstance(w, dict) and all(isinstance(w.get(k), int) and 2 <= w[k] <= 365 for k in STATUSES)):
        errs.append(f"bar.window_days needs whole days (2 to 365) for {sorted(STATUSES)}")
    return errs


def _window(bar: dict, trial: dict) -> int:
    try:
        return int(bar["window_days"][trial["status"]])
    except (KeyError, TypeError, ValueError):
        return int(BAR_DEFAULT["window_days"].get(trial.get("status"), 30))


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
    fails += lint_bar(bar)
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
            elif caps[cid].get("kind") in ("mcp", "cli") and caps[cid]["kind"] != trials[tid].get("kind"):
                fails.append(f"trial '{tid}': kind differs from registry capability '{cid}' ({caps[cid]['kind']})")
        for cid, c in sorted(caps.items()):
            if "status" in c and cid not in linked:
                fails.append(f"capability '{cid}' is {c['status']} with no trial (no claims, no deadline)")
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
    all_rows = load_rows(root)
    for tid in sorted(trials):
        mine = [r for r in all_rows if r.get("id") == tid and r.get("kind") == "impact"
                and not validate_row(r, trials, retired)]
        if len(mine) != len([r for r in trial_rows(all_rows, tid, trials, retired) if r["kind"] == "impact"]):
            fails.append(f"trial '{tid}': one capture is recorded under both delivery modes; each mode needs its own")
    cl = root / CHANGE_LOG_REL
    if trials:  # a missing change ledger is an empty one: every trial then lacks its deadline
        gated: dict[str, dict] = {}
        closing: dict[str, str] = {}
        for line in (cl.read_text(encoding="utf-8").splitlines() if cl.is_file() else []):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(r, dict):
                continue
            if r.get("kind") == "verdict" and r.get("verdict") in ("holds", "regressed", "dead"):
                closing[str(r.get("id"))] = r["verdict"]
            test = r.get("test")
            if isinstance(test, dict) and test.get("tool") == f"09-tools/{NAME}" and test.get("args", [])[:1] == ["gate"] \
                    and len(test.get("args", [])) > 1:
                gated[test["args"][1]] = r
        for tid in sorted(trials):
            r = gated.get(tid)
            if r is None:
                fails.append(f"trial '{tid}' has no change-ledger row (no deadline): add one with change-ledger.py")
                continue
            limit = _window(bar, trials[tid]) // 2
            if not isinstance(r.get("window_days"), int) or r["window_days"] > max(1, limit):
                fails.append(f"trial '{tid}': its change row must be checked within {max(1, limit)} days (half its "
                             "window), so an unproven trial is asked about on the deadline")
            if closing.get(str(r.get("id"))) == "holds" and evaluate(
                    trials[tid], trial_rows(all_rows, tid, trials, retired), bar)[1] != 0:
                fails.append(f"trial '{tid}': its change row is closed as holds, but the gate does not hold "
                             "(a verdict typed into the change ledger cannot stand in for evidence)")
            if r["test"].get("inconclusive") != [2]:
                fails.append(f"trial '{tid}': its change row's test needs \"inconclusive\": [2], or the change "
                             "ledger records an unproven trial as regressed")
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
        npx, npm = which("npx"), which("npm")  # on Windows these are .cmd files; a bare name cannot be started
        if npx is None:
            return "not installed: npx"
        # Looked for from a neutral folder, the way the probe will see it: a program npx can run without
        # installing, or a library installed globally (a library has no program to run).
        bare = re.sub(r"(?<=.)@[^@/]*$", "", pkg)
        ok = False
        for argv in ([npx, "--no-install", pkg, "--version"], *([[npm, "ls", "-g", "--depth=0", bare]] if npm else [])):
            try:
                ok = run(argv, capture_output=True, timeout=120, cwd=tempfile.gettempdir(),
                         stdin=subprocess.DEVNULL).returncode == 0
            except (OSError, subprocess.SubprocessError):
                ok = False
            if ok:
                break
        if not ok:
            return f"not installed: npm package {pkg}"
    return None


_NPM_ROOT: list = []


def npm_global_root() -> str:
    """Where globally installed npm libraries live ('' when npm is absent), so `require()` finds them from
    the probe's temp folder."""
    if not _NPM_ROOT:
        npm, root = shutil.which("npm"), ""
        if npm:
            try:
                res = subprocess.run([npm, "root", "-g"], capture_output=True, text=True, timeout=60,
                                     cwd=tempfile.gettempdir(), stdin=subprocess.DEVNULL)
                root = res.stdout.strip() if res.returncode == 0 else ""
            except (OSError, subprocess.SubprocessError):
                root = ""
        _NPM_ROOT.append(root)
    return _NPM_ROOT[0]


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


def absent_reason(code: int, err: str, present_py: tuple = ()) -> Optional[str]:
    """'not installed: …' when the process ended because the tool is not here, else None.
    `present_py` are the modules the probe's needs just confirmed are installed."""
    if code in ABSENT_EXITS:
        return f"not installed: {ABSENT_EXITS[code]}"
    if code == 0:
        return None
    lines = [ln.strip() for ln in err.splitlines() if ln.strip() and not NPM_NOISE.match(ln.strip())]
    last = lines[-1] if lines else ""
    m = PY_NO_MODULE.search(last)
    if m:
        mod = m.group(1)
        parts = mod.split(".")
        # `pkg.sub` missing means `pkg` imported: the tool is here and a documented part of it is not.
        # So a dotted name is "absent" only when nothing above it was confirmed present, and a package
        # that merely has no __main__ is never absent.
        known = any(".".join(parts[:k]) in present_py for k in range(1, len(parts) + 1))
        if parts[-1] != "__main__" and not known:
            return f"not installed: python module {mod}"[:200]
    m = PY_NO_SCRIPT.search(last)
    if m:
        return f"not installed: {Path(m.group(1)).name}"[:200]
    tail = lines[-15:]
    if any("npx canceled due to missing packages" in ln for ln in tail[-5:]):
        return "not installed: npm package"
    m = next((NODE_NO_MODULE.search(ln) for ln in tail if NODE_NO_MODULE.search(ln)), None)
    if m and any("MODULE_NOT_FOUND" in ln for ln in tail):
        return f"not installed: npm package {m.group(1)}"[:200]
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
    """Run one command with no shell, in its own process group, with output and input as files (so a
    helper that keeps a pipe open cannot hang the read, and a large input cannot block before the
    timeout starts). Raises FileNotFoundError or subprocess.TimeoutExpired."""
    exe = shutil.which(argv[0], path=env.get("PATH")) or argv[0]  # npx is npx.cmd on Windows
    kw: dict = {"start_new_session": True} if os.name != "nt" else \
        {"creationflags": getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)}
    (scratch / "stdin").write_bytes(stdin.encode("utf-8"))
    with open(scratch / "stdout", "wb") as fo, open(scratch / "stderr", "wb") as fe, open(scratch / "stdin", "rb") as fi:
        proc = subprocess.Popen([exe, *argv[1:]], cwd=str(cwd), env=env, stdout=fo, stderr=fe, stdin=fi, **kw)
        try:
            code = proc.wait(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            _kill_tree(proc)
            proc.wait(timeout=20)
            raise
        finally:
            if proc.poll() is not None:
                _kill_tree(proc)  # nothing a probe started outlives it
    return code, _decode((scratch / "stdout").read_bytes()), _decode((scratch / "stderr").read_bytes())


def run_probe(claim: dict, python: str = sys.executable, drop_env: tuple = ()) -> dict:
    """Run one documented claim's probe. Returns {result, reason?, measured?, probe_sha}.
    `drop_env` names environment variables the probe must not inherit (a paid service's key)."""
    probe, expect = claim["probe"], claim.get("expect")
    psha = probe_sha(claim)
    unsafe = lint_probe(probe, "probe") + lint_expect(expect, "expect")
    if unsafe:  # the safety lint is not only for `validate`: nothing it refuses is ever run
        return {"result": "error", "reason": f"refused, not run: {unsafe[0]}"[:200], "probe_sha": psha}
    needs = probe.get("needs", {})
    why = unmet_needs(needs, python)
    if why:
        return {"result": "skipped", "reason": why, "probe_sha": psha}
    td = tempfile.mkdtemp(prefix="captrial-")  # mkdtemp + rmtree: works on Python 3.9, tolerates a locked file
    try:
        tmp = Path(td) / "work"
        tmp.mkdir()
        posix = (lambda v: v.replace("\\", "/")) if os.name == "nt" else (lambda v: v)  # '\U' breaks inline code
        subs = {k: posix(v) for k, v in {"tmp": str(tmp), "python": python, **make_fixtures(tmp)}.items()}
        argv = [_fill(a, subs) for a in probe["run"]]
        env = {k: v for k, v in os.environ.items() if k not in drop_env}
        if needs.get("node") and npm_global_root():
            env["NODE_PATH"] = os.pathsep.join(x for x in (npm_global_root(), env.get("NODE_PATH", "")) if x)
        env.update({k: _fill(v, subs) for k, v in probe.get("env", {}).items()})
        t0 = _now()
        try:
            code, out, err = run_argv(argv, tmp, env, probe.get("stdin") or "", probe["timeout_s"], Path(td))
        except FileNotFoundError:
            return {"result": "skipped", "reason": f"not installed: {argv[0]}", "probe_sha": psha}
        except subprocess.TimeoutExpired:
            return {"result": "error", "reason": f"timed out after {probe['timeout_s']} s", "probe_sha": psha}
        except OSError as exc:
            return {"result": "error", "reason": f"could not run: {exc.__class__.__name__}", "probe_sha": psha}
        gone = absent_reason(code, err, tuple(needs.get("py", [])))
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
            # A command-line tool names no URL; the page the claim cites stands in as "is the network up".
            host = unreachable_host(probe["run"]) or unreachable_host([str(claim.get("source", ""))])
            if host:  # the documentation was never tested: the network was not there
                return {"result": "error", "reason": f"network: could not reach {host}"[:200], "probe_sha": psha}
    finally:
        shutil.rmtree(td, ignore_errors=True)
    if misses:
        return {"result": "fail", "reason": "; ".join(misses)[:200], "measured": measured, "probe_sha": psha}
    return {"result": "pass", "measured": measured, "probe_sha": psha}


# ------------------------------------------------------------------------------ measurement

def northstar_rows(project: Path) -> tuple[dict, str]:
    """Rows of NORTHSTAR.md by id ({id: {text, cells, section}}), and the file's hash. An id is a
    backticked word, or a short code such as S01, in the first cell of a table row."""
    p = project / "NORTHSTAR.md"
    if not p.is_file():
        raise ValueError(f"{p} not found: a measurement must cite a northstar row")
    text = p.read_text(encoding="utf-8")
    rows: dict[str, dict] = {}
    section = ""
    for line in text.splitlines():
        if line.startswith("#"):
            section = line.lstrip("#").strip()
            continue
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        first = cells[0].strip("*").strip() if cells else ""
        ids = re.findall(r"`([A-Za-z0-9][A-Za-z0-9_.-]*)`", first)
        if re.fullmatch(r"[A-Za-z]{1,4}-?\d{1,3}", first):
            ids.append(first)
        for i in ids:
            rows.setdefault(i, {"text": line, "cells": cells, "section": section})
    return rows, _sha_bytes(text.encode("utf-8"))


def northstar_ids(project: Path) -> tuple[set, str]:
    rows, sha = northstar_rows(project)
    return set(rows), sha


def northstar_committed(project: Path) -> bool:
    """NORTHSTAR.md is tracked by git and has no uncommitted edit."""
    try:
        tracked = subprocess.run(["git", "-C", str(project), "ls-files", "--error-unmatch", "NORTHSTAR.md"],
                                 capture_output=True, timeout=30).returncode == 0
        dirty = subprocess.run(["git", "-C", str(project), "status", "--porcelain", "--", "NORTHSTAR.md"],
                               capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return False
    return tracked and not dirty


def cite_northstar(project: Path, row_id: str, reference: Path, committed: Callable) -> str:
    """Refuse a measurement that does not stand on a real northstar row. Returns the file's hash.
    The row must exist, be a reference to move toward, have a same-pose reference, name the
    reference file, and be committed (so it was not written to fit the result)."""
    rows, sha = northstar_rows(project)
    if row_id not in rows:
        raise ValueError(f"northstar row '{row_id}' is not in {project.name}/NORTHSTAR.md")
    row = rows[row_id]
    if re.search(r"\banti[- ]?ref", row["section"], re.I):
        raise ValueError(f"'{row_id}' is an anti-reference: moving toward it is not a gain")
    rest = row["cells"][1:]
    if any(re.match(r"^\W*spirit\b", c, re.I) for c in rest) and not any(re.search(r"\bliteral\b", c, re.I) for c in rest):
        raise ValueError(f"'{row_id}' is judged in the spirit of its reference, so it has no same-pose image "
                         "to measure against. Use a row whose contract is Literal.")
    cell = (row["cells"][1] if len(row["cells"]) > 1 else "").lower()
    tokens = set(re.findall(r"[\w.\-]+", cell))               # whole path parts, never a substring of prose
    folders = set(re.findall(r"([\w.\-]+)/(?![\w.\-])", cell))  # a name written as a folder: "plates/"
    named = reference.name.lower() in tokens \
        or (not reference.is_dir() and len(reference.stem) >= 4 and reference.stem.lower() in tokens) \
        or reference.parent.name.lower() in folders
    if not named:
        raise ValueError(f"row '{row_id}' does not name the reference ({reference.name}) in its reference cell. "
                         "Add the plate to the row first: the reference is the northstar's, not one picked "
                         "for the result.")
    if not committed(project):
        raise ValueError(f"{project.name}/NORTHSTAR.md is not committed: the northstar comes before the measurement")
    return sha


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
        if len(ref_frames) < 2 or max_frames < 2:
            raise ValueError("a clip needs two or more frames, and --max-frames 2 or more; one frame is a still")
        idx = _sample(len(ref_frames), max_frames)
        for frames in [ref_frames, *arm_frames]:
            if len({_sha_file(frames[i]) for i in idx}) < 2:
                raise ValueError("a clip whose frames are all the same image is a still, not a clip")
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
    lower, perfect = METRICS[metric]
    b_mean = sum(baseline) / len(baseline)
    c_mean = sum(candidate) / len(candidate)
    noise = max(baseline) - min(baseline)
    # the minimum effect is a share of the distance still left to a perfect match
    threshold = max(bar["noise_k"] * noise, bar["min_effect_rel"] * abs(b_mean - perfect))
    delta = (b_mean - c_mean) if lower else (c_mean - b_mean)
    movement = "improved" if delta > threshold else "regressed" if delta < -threshold else "flat"
    return {"movement": movement, "delta": round(delta, 6), "noise": round(noise, 6),
            "threshold": round(threshold, 6), "baseline_mean": round(b_mean, 6), "candidate_mean": round(c_mean, 6)}


def previous_anchor(rows: list[dict], key: tuple) -> Optional[float]:
    """Where the last record for this measurement put its BASELINE (the continuity anchor). The
    baseline is "without the tool" every time, so it should sit where it sat before; if it moved,
    the scene changed and the new row only resets the footing. A row that was itself `rebaselined`
    becomes the footing only when its baseline moved CLOSER to the reference: a baseline that got
    worse never does, or capturing a worse baseline twice would turn a recorded loss into a gain."""
    for r in reversed(rows):
        if r.get("kind") == "impact" and (r["id"], r["project"], r["northstar"], r["mode"], r["medium"],
                                          r["reference_sha"], r["backend"], r["primary"]) == key:
            vals = [x["value"][r["primary"]] for x in r["baseline"]]
            mean = sum(vals) / len(vals)
            if r["movement"] == "rebaselined" and "anchor" in r:
                _, perfect = METRICS[r["primary"]]
                if abs(mean - perfect) > abs(float(r["anchor"]) - perfect):
                    continue  # worse than the footing it was measured against: look further back
            return mean
    return None


def record_impact(root: Path, tid: str, trial: dict, bar: dict, project: Path, northstar: str, mode: str,
                  reference: Path, baseline: list[Path], candidate: list[Path], max_frames: int,
                  rows: list[dict], compare: Callable = vqa_compare, det: Optional[dict] = None,
                  committed: Callable = northstar_committed) -> dict:
    if trial["role"] == "fabrication":
        raise ValueError(f"'{tid}' is a fabrication tool: it sits outside the rendering bar, so there is no "
                         "visual gain to record")
    if mode not in trial["serves"]:
        raise ValueError(f"'{tid}' does not claim to serve {mode} (register says {trial['serves']})")
    if len(baseline) < bar["min_baseline_captures"]:
        raise ValueError(f"need {bar['min_baseline_captures']} or more baseline captures: one capture has no noise floor")
    for p in [reference, *baseline, *candidate]:
        if not p.exists():
            raise ValueError(f"{p} not found")
    ns_sha = cite_northstar(project, northstar, reference, committed)
    arms = [*baseline, *candidate]
    shas = [_hash_arm(a) for a in arms]
    if set(shas[:len(baseline)]) & set(shas[len(baseline):]):
        raise ValueError("a candidate capture is byte-identical to a baseline capture")
    if len(set(shas)) < len(shas):
        raise ValueError("the same capture was given twice: repeat captures must be separate captures, "
                         "or the noise floor is zero")
    if _hash_arm(reference) in shas:
        raise ValueError("a capture is byte-identical to the reference: nothing would be measured")
    elsewhere = {x["sha"] for r in rows if r.get("kind") == "impact" and r.get("id") == tid and r.get("mode") != mode
                 for x in r.get("candidate", [])}
    if elsewhere & set(shas[len(baseline):]):
        raise ValueError(f"a candidate capture is already recorded for this trial under the other delivery mode: "
                         f"{mode} needs its own captures")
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


def record_calibration(root: Path, tid: str, trial: dict, reference: Path, benign: list[Path], planted: list[Path],
                       runner: Callable = subprocess.run, det: Optional[dict] = None) -> dict:
    if trial["role"] != "instrument":
        raise ValueError(f"'{tid}' is a {trial['role']}: calibration is evidence for an instrument")
    cal = trial.get("calibration")
    if not cal:
        raise ValueError(f"'{tid}' names no metric command. Add a `calibration` block (metric_cmd, value_re, "
                         f"lower_is_worse) to its trial in {TRIALS_REL} first, so the measure is declared "
                         "before the run and reviewed like any other change.")
    errs = lint_calibration(cal, trial["role"], "calibration")
    if errs:
        raise ValueError(errs[0])
    if len(benign) < 2 or not planted:
        raise ValueError("calibration needs two or more benign variants (clean or noise-only), so the metric's "
                         "noise floor is measured, and one or more planted defects")
    for p in [reference, *benign, *planted]:
        if not p.is_file():
            raise ValueError(f"{p} not found")
    if len({_sha_file(p) for p in benign}) < 2:
        raise ValueError("the benign variants are byte-identical: they measure no noise floor")
    if {_sha_file(p) for p in benign} & {_sha_file(p) for p in planted}:
        raise ValueError("a file is given as both benign and planted")
    metric_cmd, value_re, lower_is_worse = cal["metric_cmd"], cal["value_re"], bool(cal.get("lower_is_worse", False))
    rx = re.compile(value_re)

    def score(test: Path) -> float:
        argv = [a.replace("{ref}", str(reference.resolve())).replace("{test}", str(test.resolve()))
                .replace("{python}", sys.executable) for a in metric_cmd]
        argv[0] = shutil.which(argv[0]) or argv[0]
        with tempfile.TemporaryDirectory(prefix="captrial-cal-") as cwd:  # a metric that writes a file writes it here
            res = runner(argv, capture_output=True, text=True, timeout=PROBE_TIMEOUT_MAX, cwd=cwd,
                         stdin=subprocess.DEVNULL)
        m = rx.search((res.stdout or "") + "\n" + (res.stderr or ""))
        if not m:
            raise ValueError(f"no number matched value_re in the metric's output for {test.name}")
        return float(m.group(1))

    sign = -1.0 if lower_is_worse else 1.0
    b = [{"sha": _sha_file(p), "value": score(p)} for p in benign]
    pl = [{"sha": _sha_file(p), "value": score(p)} for p in planted]
    floor = max(sign * x["value"] for x in b)
    # A planted defect must clear the worst benign score by the benign variants' own spread.
    margin = round(floor - min(sign * x["value"] for x in b), 6)
    for x in pl:
        x["caught"] = sign * x["value"] > floor + margin
    misses = sum(1 for x in pl if not x["caught"])
    separation = min(sign * x["value"] for x in pl) - floor
    return {**_stamp("calibration", tid, root, det), "calibration_sha": calibration_sha(cal),
            "metric_cmd": metric_cmd, "value_re": value_re, "lower_is_worse": lower_is_worse,
            "reference_sha": _sha_file(reference), "benign": b, "planted": pl,
            "separation": round(separation, 6), "margin": margin, "misses": misses,
            "result": "pass" if misses == 0 else "fail"}


def record_reference(root: Path, tid: str, trial: dict, project: Path, northstar: str, mode: str, plate: Path,
                     capture: Path, compare: Callable = vqa_compare, det: Optional[dict] = None,
                     committed: Callable = northstar_committed) -> dict:
    if trial["role"] not in ("reference", "producer"):
        raise ValueError(f"'{tid}' is a {trial['role']}: a reference record is for something that supplies plates")
    if mode not in trial["serves"]:
        raise ValueError(f"'{tid}' does not claim to serve {mode} (register says {trial['serves']})")
    for p in (plate, capture):
        if not p.is_file():
            raise ValueError(f"{p} not found")
    if _sha_file(plate) == _sha_file(capture):
        raise ValueError("the plate and the capture are the same file: nothing would be measured")
    ns_sha = cite_northstar(project, northstar, plate, committed)
    vals = compare(root, plate, [capture])[0]
    return {**_stamp("reference", tid, root, det), "project": project.name, "northstar": northstar,
            "northstar_sha": ns_sha, "mode": mode, "plate_sha": _sha_file(plate), "capture_sha": _sha_file(capture),
            "backend": vals["backend"], "distance": {m: round(vals[m], 6) for m in METRICS}}


# ------------------------------------------------------------------------------ the gate

def docs_state(trial: dict, rows: list[dict]) -> tuple[str, str]:
    """passed | failed | disputed | dropped | unproven | unprobeable, and a short count.

    A probe is a detector, and a detector that has never passed has unknown false fires: its
    failure may be a wrongly written probe as easily as a false claim. So a claim whose probe has
    only ever failed is `disputed` (someone must read the error and fix the probe or blame the
    tool), and only a probe that passed before and now passes on no device makes the trial fail.

    A recorded failure is cleared by a pass, never by an edit: deleting the claim, making it
    manual, or changing its probe leaves the failure standing until the claim passes again."""
    probed = {c["id"]: probe_sha(c) for c in trial["claims"] if "probe" in c}
    latest: dict[tuple, str] = {}       # (claim, device) -> latest result of the CURRENT probe
    ever_passed: set = set()
    earlier: dict[tuple, str] = {}      # (claim, device) -> latest result of an older probe, or of a claim now gone
    earlier_passed: set = set()
    for r in rows:
        if r.get("kind") != "probe" or r["result"] not in ("pass", "fail"):
            continue
        if probed.get(r["claim"]) == r["probe_sha"]:
            latest[(r["claim"], r["device"])] = r["result"]
            if r["result"] == "pass":
                ever_passed.add(r["claim"])
        else:
            earlier[(r["claim"], r["device"])] = r["result"]
            if r["result"] == "pass":
                earlier_passed.add(r["claim"])
    # an outstanding earlier failure: it failed on some device and passed on none, under a probe that is gone
    unpaid = {c for (c, _), v in earlier.items() if v == "fail"} - {c for (c, _), v in earlier.items() if v == "pass"}
    dropped = {c for c in unpaid if c not in probed}
    if not probed:
        return ("dropped", f"{len(dropped)} failed then dropped") if dropped else ("unprobeable", "no claim has a probe")
    passed = broke = disputed = edited = 0
    for c in probed:
        seen = [v for (cid, _), v in latest.items() if cid == c]
        if "pass" in seen:
            passed += 1
        elif seen and c in ever_passed:
            broke += 1
        elif c in unpaid and c in earlier_passed:
            broke += 1       # it passed, then failed, then the probe was edited: still failed until it passes
        elif seen:
            disputed += 1
        elif c in unpaid:
            edited += 1      # it only ever failed, then the probe was edited: the new probe has to pass
    count = f"claims {passed}/{len(probed)} pass" + (f", {broke} stopped passing" if broke else "") \
            + (f", {disputed} never passed" if disputed else "") \
            + (f", {len(dropped)} failed then dropped" if dropped else "") \
            + (f", {edited} failed then edited" if edited else "")
    if broke:
        return "failed", count
    if dropped or edited:
        return "dropped", count
    if disputed:
        return "disputed", count
    return ("passed" if passed == len(probed) else "unproven"), count


def bar_state(trial: dict, rows: list[dict], bar: Optional[dict] = None) -> tuple[str, str]:
    """met | regressed | unproven | outside, and why."""
    role = trial["role"]
    primary = (bar or BAR_DEFAULT)["primary_metric"]
    if role == "fabrication":
        return "outside", "outside the rendering bar: no visual evidence is possible"
    cal_why = ""
    if role == "instrument":
        # An instrument holds by a calibration (it measures), or by a measured gain made with it (a
        # profiler or debugger whose use led to a better frame). A calibration that missed a planted
        # defect fails it either way.
        if not trial.get("calibration"):
            cal_why = "no metric command registered for this instrument (add `calibration` to its trial)"
        else:
            want = calibration_sha(trial["calibration"])
            cal = [r for r in rows if r.get("kind") == "calibration" and r.get("calibration_sha") == want]
            # A missed defect stays missed until a later calibration catches that same file. Leaving the
            # hard case out of the next run does not clear it, and neither does editing the metric
            # command: misses are counted over every calibration this trial ever recorded.
            open_misses: set = set()
            for r in (r for r in rows if r.get("kind") == "calibration"):
                for x in r["planted"]:
                    (open_misses.discard if x.get("caught") else open_misses.add)(x["sha"])
            if open_misses:
                return "regressed", f"calibration missed {len(open_misses)} planted defect(s) not caught since"
            if cal and cal[-1]["result"] == "pass":
                return "met", "calibration passed"
            cal_why = "no calibration recorded for the registered metric command"
    # Only rows judged on the registered primary metric count: the measure is named before the run.
    latest: dict[tuple, dict] = {}
    for r in rows:
        if r.get("kind") == "impact" and r["movement"] != "rebaselined" and r["primary"] == primary:
            latest[(r["project"], r["northstar"], r["mode"], r["medium"], r["reference_sha"])] = r
    need_clip = bool(trial.get("motion"))

    def proves(r: dict) -> bool:
        if r["movement"] != "improved" or r.get("newly_worse"):
            return False
        return not need_clip or (r["medium"] == "clip" and r.get("frames", {}).get("used", 0) >= 2)

    good = {r["mode"] for r in latest.values() if proves(r)}
    if role == "reference":
        good |= {r["mode"] for r in rows if r.get("kind") == "reference"}
    worse = [k for k, r in latest.items() if r["movement"] == "regressed"]
    tainted = sorted({w for r in latest.values() if r["movement"] == "improved" for w in r.get("newly_worse", [])})
    missing = [m for m in trial["serves"] if m not in good]
    if worse and not good:
        return "regressed", f"measured worse on {len(worse)} northstar row(s), better on none"
    if missing or worse or tainted:
        what = "reference plate" if role == "reference" else "measured gain"
        bits = ([cal_why] if cal_why else []) \
               + ([f"no {what} for {', '.join(missing)}" + (" (needs a clip)" if need_clip else "")] if missing else []) \
               + ([f"a gain on {primary} made {', '.join(tainted)} worse"] if tainted else []) \
               + ([f"{len(worse)} row(s) regressed"] if worse else [])
        return "unproven", "; ".join(bits)
    return "met", ("reference plate in use for " if role == "reference" else "measured gain for ") + ", ".join(trial["serves"])


def evaluate(trial: dict, rows: list[dict], bar: Optional[dict] = None) -> tuple[str, int, str]:
    """(state, exit code, one line). holds 0 · failed 1 · unproven or outside 2."""
    d, dcount = docs_state(trial, rows)
    b, bwhy = bar_state(trial, rows, bar)
    if d == "failed":
        return "failed", 1, f"failed: a documented claim that passed before now passes on no device ({dcount})"
    if b == "regressed":
        return "failed", 1, f"failed: {bwhy} ({dcount})"
    if b == "outside":
        return "outside", 2, f"outside: {bwhy} ({dcount})"
    if d == "passed" and b == "met":
        return "holds", 0, f"holds: {bwhy} ({dcount})"
    if d == "dropped":
        return "unproven", 2, f"unproven: a failed check was dropped or edited; it must pass again, or Sean decides ({dcount})"
    if d == "disputed":
        return "unproven", 2, f"unproven: a claim's check fails and has never passed: fix the check or blame the tool ({dcount})"
    why = bwhy if b != "met" else ("claims not all proven" if d == "unproven" else "no claim can be probed by a script")
    return "unproven", 2, f"unproven: {why} ({dcount})"


def deadlines(root: Path, reg: Optional[dict] = None) -> dict[str, datetime]:
    """When Sean is asked about each trial: the start of its change-ledger row plus the trial's
    window from the register's bar (30 days for a pilot, 60 for an adopted pick)."""
    reg = reg or load_register(root)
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
        if isinstance(r, dict) and r.get("kind") == "change" and isinstance(test, dict) \
                and test.get("tool") == f"09-tools/{NAME}":
            args = test.get("args", [])
            start = _parse_ts(r.get("ts"))
            if args[:1] == ["gate"] and len(args) > 1 and start and args[1] in reg["trials"]:
                out[args[1]] = start + timedelta(days=_window(reg["bar"], reg["trials"][args[1]]))
    return out


def report(root: Path, now: Optional[datetime] = None) -> list[dict]:
    reg = load_register(root)
    rows = load_rows(root)
    ends = deadlines(root, reg)
    now = now or _now()
    out = []
    for tid in sorted(reg["trials"]):
        t = reg["trials"][tid]
        mine = trial_rows(rows, tid, reg["trials"], reg.get("retired") or {})
        state, code, line = evaluate(t, mine, reg["bar"])
        end = ends.get(tid)
        over = bool(end and now >= end)
        if state == "holds":
            ask = "promote" if t["status"] == "pilot" else "keep"
        elif state == "failed":
            ask = "remove"
        elif state == "outside":
            ask = "decide"  # no visual evidence is possible, so no window will settle it
        elif over:
            ask = "remove" if t["status"] == "pilot" else "review"
        elif "never passed" in line or "dropped or edited" in line:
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
    py = args.python or sys.executable
    if os.sep in py or (os.altsep and os.altsep in py):
        py = os.path.abspath(py)  # the probe runs in a temp folder; a relative path would not resolve there
    blocked = _may_write() if args.write else None
    if blocked:
        print(blocked, file=sys.stderr)
        return 1
    det = _detect(root)
    # Without --allow-paid, no check of a paid trial inherits the keys its other checks declare: a
    # command-line tool reads its key from the environment whether or not the probe says so.
    keys = tuple(sorted({n for c in trial["claims"] for n in c.get("probe", {}).get("needs", {}).get("env", [])})) \
        if trial["needs"].get("paid") and not args.allow_paid else ()
    rows, counts, recorded, held = [], dict.fromkeys(sorted(RESULTS), 0), 0, 0
    for c in trial["claims"]:
        if args.claim and c["id"] != args.claim:
            continue
        if "probe" not in c:
            if not args.json:
                print(f"  manual   {c['id']}: {c['manual'][:90]}")
            continue
        if trial["needs"].get("paid") and c["probe"].get("needs", {}).get("env") and not args.allow_paid:
            held += 1  # a key for a paid service: the only place a probe could spend
            if not args.json:
                print(f"  held     {c['id']}: uses a key for a paid service. Ask Sean, then re-run with --allow-paid")
            continue
        res = run_probe(c, python=py, drop_env=keys)
        counts[res["result"]] += 1
        row = {**_stamp("probe", args.id, root, det), "claim": c["id"], "os": _os_name(), **res}
        rows.append(row)
        # A skipped probe never ran, so there is nothing measured to keep: it is printed, not recorded.
        if args.write and res["result"] != "skipped":
            _append(root, row)  # at once, so a later crash cannot lose what already ran
            recorded += 1
        if not args.json:
            print(f"  {res['result']:<8} {c['id']}" + (f": {res['reason']}" if res.get("reason") else ""))
    if not rows:
        print("no claim with a probe ran" + (f" ({held} held for --allow-paid)" if held else ""), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(rows, indent=2, sort_keys=True))
    else:
        print(f"{args.id}: " + ", ".join(f"{v} {k}" for k, v in counts.items() if v)
              + (f" ({recorded} recorded)" if args.write else " (not recorded; add --write)"))
        if counts["fail"]:
            print("  a failed check is a question, not yet an answer: re-run its command by hand and read the "
                  f"error. If the check is wrong, fix it in {TRIALS_REL} (that resets the claim). If the tool "
                  "is wrong, leave the failure standing.")
    return 1 if counts["fail"] else 0 if counts["pass"] else 2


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
        _, trial = _trial(root, args.id)
        row = record_calibration(root, args.id, trial, Path(args.reference), [Path(p) for p in args.benign],
                                 [Path(p) for p in args.planted])
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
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
        reg, trial = _trial(root, args.id)
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"unproven: {exc}")
        return 2
    mine = trial_rows(load_rows(root), args.id, reg["trials"], reg.get("retired") or {})
    _, code, line = evaluate(trial, mine, reg["bar"])
    print(line[:118])
    return code


def cmd_report(args, root: Path) -> int:
    rep = report(root)
    if args.json:
        print(json.dumps(rep, indent=2))
        return 0
    words = {"remove": "Propose removal (Sean decides)", "review": "Adopted but unproven (Sean decides)",
             "diagnose": "A check fails and has never passed: fix the check or blame the tool",
             "decide": "Outside the rendering bar (CAD, printing, electronics): Sean decides",
             "promote": "Proven: propose promoting to adopted", "keep": "Adopted and proven",
             "keep-trying": "Window open: evidence still needed"}
    for ask in ("remove", "review", "diagnose", "decide", "promote", "keep", "keep-trying"):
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
        ("npx with a shortened --yes", ["npx", "--no-install", "--ye", "some-tool"]),
        ("npx running a shell string", ["npx", "--no-install", "-c", "echo hi"]),
        ("a module flag glued to pip", ["{python}", "-mpip", "install", "bpy"]),
        ("a clustered module flag", ["{python}", "-Im", "pip", "install", "bpy"]),
        ("uv run with a download", ["uv", "run", "--with", "bpy", "x.py"]),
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
    expect("a module that is not an installer may be run with -m", not lint(["{python}", "-m", "json.tool", "{gltf}"]))
    expect("an argument named like pip after the script is not an install", not lint(["{python}", "x.py", "-m", "pip"]))
    unsafe = {"probe": {"run": ["bash", "-c", "echo ran > leak.txt"], "timeout_s": 10}, "expect": {"exit": 0}}
    refused_run = run_probe(unsafe, py)
    expect("PLANTED: the runner never runs what the lint refuses",
           refused_run["result"] == "error" and "refused" in refused_run["reason"])
    if os.name != "nt":
        with tempfile.TemporaryDirectory() as sd:
            shim = Path(sd) / "sometool"
            shim.write_text("#!/usr/bin/env a_runtime_nobody_installed_xyz\n", encoding="utf-8")
            shim.chmod(0o755)
            no_rt = {"probe": {"run": [str(shim), "--version"], "timeout_s": 60}, "expect": {"exit": 0}}
            expect("PLANTED: a launcher whose runtime is missing is 'not installed', never a failed claim",
                   run_probe(no_rt, py)["result"] == "skipped")
    expect("PLANTED: a documented submodule that is gone is a failed claim, not 'not installed'",
           absent_reason(1, "ModuleNotFoundError: No module named 'pkg.sub'", ("pkg",)) is None)
    expect("a dotted module with nothing above it confirmed present is still 'not installed'",
           absent_reason(1, "ModuleNotFoundError: No module named 'pkg.sub'") is not None)
    expect("PLANTED: a package with no __main__ is installed, not absent",
           absent_reason(1, "/usr/bin/python3: No module named json.__main__; 'json' is a package and cannot be directly executed") is None)
    expect("PLANTED: a program's own \"can't open file\" is its failure, not an absent tool",
           absent_reason(1, "Error: can't open file 'printer.ini' (error 2: No such file or directory)") is None)
    expect("the interpreter's own \"can't open file\" is an absent script",
           absent_reason(2, "/usr/bin/python3: can't open file '/x/no_such.py': [Errno 2] No such file or directory") is not None)
    expect("PLANTED: npm's log line after 'npx canceled' does not hide an absent package", absent_reason(
        1, "npm error npx canceled due to missing packages and no YES option: [\"x@1\"]\n"
           "npm error A complete log of this run can be found in: /root/.npm/_logs/x.log") is not None)
    expect("PLANTED: node's missing-module error is an absent package", absent_reason(
        1, "Error: Cannot find module 'mediabunny'\nRequire stack:\n- /tmp/[eval]\n  code: 'MODULE_NOT_FOUND',\n"
           "  requireStack: [ '/tmp/[eval]' ]\n}\n\nNode.js v22.0.0") is not None)
    expect("PLANTED: a missing relative file in node is the tool's failure, not an absent package", absent_reason(
        1, "Error: Cannot find module './lib/gone.js'\n  code: 'MODULE_NOT_FOUND'\n}\nNode.js v22.0.0") is None)
    os.environ["CAPTRIAL_SELFTEST_KEY"] = "sk-not-a-real-key"
    try:
        sees = claim("sees-key", "import os; print('KEY=%s' % bool(os.environ.get('CAPTRIAL_SELFTEST_KEY')))",
                     {"exit": 0, "stdout_re": "^KEY=False$"})
        expect("PLANTED: a check that is not held does not inherit a paid service's key",
               run_probe(sees, py, drop_env=("CAPTRIAL_SELFTEST_KEY",))["result"] == "pass"
               and run_probe(sees, py)["result"] == "fail")
    finally:
        del os.environ["CAPTRIAL_SELFTEST_KEY"]
    hog = claim("big-stdin", "import time; time.sleep(30)", {"exit": 0})
    hog["probe"].update(stdin="x" * 300_000, timeout_s=2)
    t_hog = _now()
    expect("PLANTED: a large input the tool never reads cannot outlast the timeout",
           run_probe(hog, py)["result"] == "error" and (_now() - t_hog).total_seconds() < 20)
    for name, run in (
        ("an install behind a Python option that takes a value", ["{python}", "-W", "ignore", "-m", "pip", "install", "bpy"]),
        ("npx with no --no-install at all", ["npx", "some-tool", "arg"]),
        ("a shell given by its full path", ["/bin/bash", "-c", "echo hi"]),
        ("an installer given by its full path", ["/usr/bin/pip", "install", "x"]),
        ("an install through a named python", ["python3", "-m", "pip", "install", "x"]),
        ("a curl write that climbs out of {tmp}", ["curl", "-o", "{tmp}/../x", "https://example.org"]),
        ("a curl header dump outside {tmp}", ["curl", "-D", "/etc/x", "https://example.org"]),
        ("an API key in a header", ["curl", "-H", "X-Api-Key: k", "https://example.org"]),
        ("uv run with the short download flag", ["uv", "run", "-w", "bpy", "x.py"]),
        ("a shell behind an unlisted wrapper", ["arch", "-arm64", "bash", "-c", "echo hi"]),
        ("an uninstall", ["pip", "uninstall", "-y", "numpy"]),
        ("npm's short install alias", ["npm", "in", "-g", "three"]),
        ("pnpx", ["pnpx", "cowsay"]),
        ("curl with a non-web scheme", ["curl", "-fsS", "telnet://example.org:23"]),
        ("curl --write-out (it can write any file)", ["curl", "-fsS", "-w", "%output{/tmp/x}", "https://example.org"]),
    ):
        expect(f"PLANTED: {name} is refused", lint(run))
    not_on_path = {"probe": {"run": ["definitely-not-a-real-command-xyz", "--version"], "timeout_s": 10}, "expect": {"exit": 0}}
    expect("PLANTED: a program that is not on PATH is 'not installed', never a failed claim",
           run_probe(not_on_path, py)["result"] == "skipped")
    for need in ({"env": ["CAPTRIAL_NO_SUCH_VAR_XYZ"]}, {"py": ["a_module_nobody_installed_xyz"]},
                 {"os": ["plan9"]}, {"gpu": "nvidia"} if not shutil.which("nvidia-smi") else {"os": ["plan9"]}):
        unmet = claim("unmet", "print(1)", {"exit": 0})
        unmet["probe"]["needs"] = need
        expect(f"PLANTED: an unmet need ({next(iter(need))}) skips the probe", run_probe(unmet, py)["result"] == "skipped")
    quiet = claim("stderr", "import sys; sys.stderr.write('ok\\n')", {"exit": 0, "stderr_re": "^converted"})
    expect("PLANTED: a stderr expectation that does not match fails", run_probe(quiet, py)["result"] == "fail")
    small = claim("small", "open(r'{tmp}/o.bin','wb').write(b'x' * 10)", {"file": {"path": "o.bin", "min_bytes": 500}})
    expect("PLANTED: a file under its minimum size fails", run_probe(small, py)["result"] == "fail")
    if os.path.isdir("/proc"):
        with tempfile.TemporaryDirectory() as pd:
            pidfile = (Path(pd) / "pid").as_posix()
            spawn = ("import subprocess,sys,time; p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)']); "
                     f"open(r'{pidfile}','w').write(str(p.pid)); ")

            def alive() -> bool:
                """Is the child the probe started still running? The kill signal lands a moment after it is
                sent, so look for up to three seconds before saying yes."""
                import time
                for _ in range(30):
                    try:
                        stat = Path(f"/proc/{int(Path(pidfile).read_text())}/stat").read_text()
                    except (OSError, ValueError):
                        return False
                    if stat.rsplit(")", 1)[-1].split()[0] == "Z":  # a zombie is dead, only not yet reaped
                        return False
                    time.sleep(0.1)
                return True

            hung = claim("hung", spawn + "time.sleep(60)", {"exit": 0})
            hung["probe"]["timeout_s"] = 3
            run_probe(hung, py)
            expect("PLANTED: a timed-out probe's child process is killed with it", not alive())
            left = claim("left", spawn + "print('started')", {"exit": 0, "stdout_re": "started"})
            run_probe(left, py)
            expect("PLANTED: a helper the probe left running is killed when the probe ends", not alive())
    expect("reading an installer's settings is allowed", not lint(["npm", "config", "get", "prefix"])
           and not lint(["pip", "config", "get", "global.index-url"]))
    expect("PLANTED: a trial that says it needs no network while a check does is refused", bool(validate_trial(
        "n", trial("producer", ["realtime"], [{**good, "probe": {**good["probe"], "needs": {"net": True}}}]))))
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

    expect("ssim's minimum effect is a share of what is left to perfect",
           judge("ssim", [0.970, 0.970], [0.985], bar)["movement"] == "improved")
    expect("PLANTED: a bar with no noise factor is refused", bool(lint_bar({**BAR_DEFAULT, "noise_k": 0})))
    expect("PLANTED: a bar that accepts one baseline capture is refused",
           bool(lint_bar({**BAR_DEFAULT, "min_baseline_captures": 1})))
    expect("PLANTED: a bar with no minimum effect is refused", bool(lint_bar({**BAR_DEFAULT, "min_effect_rel": 0})))
    expect("PLANTED: a bar that accepts any baseline spread is refused", bool(lint_bar({**BAR_DEFAULT, "max_baseline_noise_rel": 5})))
    expect("PLANTED: a bar with no window is refused", bool(lint_bar({**BAR_DEFAULT, "window_days": {"pilot": 30}})))
    expect("the declared bar is valid", lint_bar(dict(BAR_DEFAULT)) == [])

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "02-shared-references").mkdir()
        (root / "06-context").mkdir()
        proj = root / "game"
        proj.mkdir()
        (proj / "NORTHSTAR.md").write_text(
            "## Stills\n| ID | Reference | Contract |\n|---|---|---|\n"
            "| `se-planet` | ref.png, and the clip folders ref-clip and one-clip | Literal |\n| S01 | ref.png | Literal |\n"
            "| `mood` | ref.png | Spirit |\n| `unnamed` | a plate nobody has added yet | Literal |\n"
            "| `file-row` | plates/hero.png | Literal |\n| `folder-row` | every frame in plates/ | Literal |\n"
            "## Anti-references (what we are not)\n| ID | Example |\n|---|---|\n| A01 | ref.png |\n", encoding="utf-8")

        def metric(scores: dict) -> list:
            return [py, "-c", f"import os,sys; print('score', {scores!r}[os.path.basename(sys.argv[2])[:2]])", "{ref}", "{test}"]

        cal_def = {"metric_cmd": metric({"a1": 0.01, "a2": 0.02, "b1": 0.50, "b2": 0.015, "c1": 0.025}),
                   "value_re": r"score ([0-9.]+)"}
        jod_def = {"metric_cmd": metric({"a1": 9.9, "a2": 9.8, "b1": 9.4}), "value_re": r"score ([0-9.]+)",
                   "lower_is_worse": True}
        trials = {
            "prod": trial("producer", ["realtime", "prerendered"], [good]),
            "inst": trial("instrument", ["realtime"], [good], calibration=cal_def),
            "jod": trial("instrument", ["realtime"], [good], calibration=jod_def),
            "bare": trial("instrument", ["realtime"], [good]),
            "refr": trial("reference", ["realtime"], [good]),
            "refr2": trial("reference", ["realtime", "prerendered"], [good]),
            "fab": trial("fabrication", [], [good]),
            "mot": trial("producer", ["realtime"], [good], motion=True),
            "liar": trial("producer", ["realtime"], [lying]),
            "two": trial("producer", ["realtime"], [good, lying]),
            "broke": trial("producer", ["realtime"], [lying]),
            "solo": trial("producer", ["realtime"], [good]),
            "away": trial("producer", ["realtime"], [absent]),
        }
        key_probe = claim("uses-key", f"open(r'{root.as_posix()}/paid-probe-ran.txt', 'w').write('ran')", {"exit": 0})
        key_probe["probe"]["needs"] = {"env": ["CAPTRIAL_SELFTEST_KEY"]}
        trials["paid"] = trial("producer", ["realtime"], [key_probe])
        trials["paid"]["needs"]["paid"] = True
        expect("a trial with a registered metric command validates", validate_trial("inst", trials["inst"]) == [])
        expect("PLANTED: a calibration block on a producer is refused",
               bool(validate_trial("p", trial("producer", ["realtime"], [good], calibration=cal_def))))
        (root / TRIALS_REL).write_text(json.dumps({"spec_version": 1, "trials": trials}), encoding="utf-8")
        det = {"surface": "x", "family": "x", "device": "unknown"}
        files = {}
        for k, n in enumerate(("ref", "a1", "a2", "b1", "b2", "c1", "d1")):
            files[n] = root / f"{n}.png"
            files[n].write_bytes(_png(8, 8, lambda x, y, k=k: (x * 9 % 256, y * 9 % 256, 36 * k)))
        clips = {}
        for k, n in enumerate(("ref", "a1", "a2", "b1", "one", "o1", "o2", "o3", "same")):
            clips[n] = root / f"{n}-clip"
            clips[n].mkdir()
            for fno in range(1 if n.startswith("o") else 2):
                shade = 0 if n == "same" else fno
                (clips[n] / f"f{fno}.png").write_bytes(_png(8, 8, lambda x, y, k=k, s_=shade: (x * 7 % 256, 30 * k + 3, 90 * s_)))
        table = {"a1": 0.20, "a2": 0.21, "b1": 0.12, "b2": 0.30, "c1": 0.12, "d1": 0.12, "re": 0.0, "on": 0.2, "sa": 0.2,
                 "o1": 0.20, "o2": 0.21, "o3": 0.12}
        (root / "plates").mkdir()
        for k, n in enumerate(("hero", "other", "literal")):
            (root / "plates" / f"{n}.png").write_bytes(_png(8, 8, lambda x, y, k=k: (200, 20 * k, x * 9 % 256)))

        def fake(_root, _ref, builds, worse_ssim=False):
            def key(b):
                return b.stem if b.stem in table else b.parent.name[:2]
            return [{"flip_mean": table[key(b)], "flip_p95": table[key(b)] * 2, "delta_e_mean": 5.0,
                     "delta_e_p95": 9.0, "ssim": (0.5 if worse_ssim and key(b).startswith("b") else 0.9),
                     "backend": "flip-lite"} for b in builds]

        expect("the ids in NORTHSTAR.md are read",
               northstar_ids(proj)[0] == {"se-planet", "S01", "mood", "unnamed", "A01", "file-row", "folder-row"})
        in_git = lambda _p: True  # noqa: E731

        def cited(row_id: str, ref: Path) -> bool:
            try:
                cite_northstar(proj, row_id, ref, in_git)
            except ValueError:
                return False
            return True

        plates = root / "plates"
        expect("a row that names the plate accepts it", cited("file-row", plates / "hero.png"))
        expect("PLANTED: another file in the named plate's folder is refused", not cited("file-row", plates / "other.png"))
        expect("PLANTED: a file named after a word elsewhere in the row is refused", not cited("file-row", plates / "literal.png"))
        expect("a row that names a folder accepts a frame inside it", cited("folder-row", plates / "other.png"))
        if shutil.which("git"):
            gp = root / "gitproj"
            gp.mkdir()
            (gp / "NORTHSTAR.md").write_text("| `r` | ref.png | Literal |\n", encoding="utf-8")
            g = ["git", "-C", str(gp), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
            subprocess.run([*g, "init", "-q"], capture_output=True)
            expect("PLANTED: a NORTHSTAR.md that is not tracked is not committed", northstar_committed(gp) is False)
            subprocess.run([*g, "add", "NORTHSTAR.md"], capture_output=True)
            subprocess.run([*g, "commit", "-q", "-m", "northstar"], capture_output=True)
            expect("a committed NORTHSTAR.md is committed", northstar_committed(gp) is True)
            (gp / "NORTHSTAR.md").write_text("| `r` | another.png | Literal |\n", encoding="utf-8")
            expect("PLANTED: an uncommitted edit to NORTHSTAR.md is not committed", northstar_committed(gp) is False)

        def impact(tid: str, mode: str, cand: str, rows: list, **kw) -> dict:
            kw.setdefault("committed", in_git)
            kw.setdefault("compare", fake)
            base = kw.pop("base", ["a1", "a2"])
            return record_impact(root, tid, trials[tid], bar, proj, kw.pop("row", "se-planet"), mode, files[kw.pop("ref", "ref")],
                                 [files[b] for b in base], [files[cand]], 60, rows, det=det, **kw)

        def clip_impact(tid: str, cand: str, max_frames: int = 60, ref: str = "ref") -> dict:
            return record_impact(root, tid, trials[tid], bar, proj, "se-planet", "realtime", clips[ref],
                                 [clips["a1"], clips["a2"]], [clips[cand]], max_frames, [], compare=fake, det=det,
                                 committed=in_git)

        def refused(fn) -> bool:
            try:
                fn()
            except ValueError:
                return True
            return False

        r_rt = impact("prod", "realtime", "b1", [])
        expect("a measured gain is recorded as improved", r_rt["movement"] == "improved" and r_rt["by"] == NAME)
        ref_row_early = record_reference(root, "refr", trials["refr"], proj, "S01", "realtime", files["ref"], files["a1"],
                                         compare=fake, det=det, committed=in_git)
        expect("PLANTED: a reference record for a row that does not exist is refused", refused(lambda: record_reference(
            root, "refr", trials["refr"], proj, "made-up", "realtime", files["ref"], files["a1"], compare=fake, det=det,
            committed=in_git)))
        expect("PLANTED: a northstar row that does not exist is refused",
               refused(lambda: impact("prod", "realtime", "b1", [], row="made-up")))
        expect("PLANTED: an anti-reference row is refused (moving toward it is not a gain)",
               refused(lambda: impact("prod", "realtime", "b1", [], row="A01")))
        expect("PLANTED: a row judged in the spirit of its reference is refused",
               refused(lambda: impact("prod", "realtime", "b1", [], row="mood")))
        expect("PLANTED: a reference the northstar row does not name is refused",
               refused(lambda: impact("prod", "realtime", "b1", [], row="unnamed")))
        expect("PLANTED: a NORTHSTAR.md that is not committed is refused",
               refused(lambda: impact("prod", "realtime", "b1", [], committed=lambda _p: False)))
        expect("a folder with no git history is not a committed northstar", northstar_committed(proj) is False)
        expect("PLANTED: one baseline capture is refused (no noise floor)",
               refused(lambda: impact("prod", "realtime", "b1", [], base=["a1"])))
        expect("PLANTED: the same baseline capture given twice is refused (the noise floor would be zero)",
               refused(lambda: impact("prod", "realtime", "b1", [], base=["a1", "a1"])))
        expect("PLANTED: a candidate identical to a baseline is refused",
               refused(lambda: impact("prod", "realtime", "a1", [])))
        expect("PLANTED: the reference passed off as the candidate is refused",
               refused(lambda: impact("prod", "realtime", "ref", [])))
        expect("PLANTED: one capture cannot prove a second delivery mode",
               refused(lambda: impact("prod", "prerendered", "b1", [r_rt])))
        expect("PLANTED: a mode the trial does not serve is refused",
               refused(lambda: impact("mot", "prerendered", "b1", [])))
        expect("PLANTED: a fabrication tool cannot record a visual gain",
               refused(lambda: impact("fab", "realtime", "b1", [])))
        mixed = lambda r, f, b: [dict(v, backend=("nvidia-flip" if i else "flip-lite")) for i, v in enumerate(fake(r, f, b))]  # noqa: E731
        expect("PLANTED: mixed FLIP backends are refused", refused(lambda: impact("prod", "realtime", "b1", [], compare=mixed)))
        hid = impact("prod", "realtime", "b1", [], compare=lambda r, f, b: fake(r, f, b, worse_ssim=True))
        expect("PLANTED: a gain that hides a worse secondary metric says so", hid["newly_worse"] == ["ssim"])
        expect("PLANTED: a gain recorded earlier does not turn a later loss into a new footing",
               impact("prod", "realtime", "b2", [r_rt])["movement"] == "regressed")
        table["a1"], table["a2"] = 0.40, 0.41
        drift = impact("prod", "realtime", "c1", [r_rt])
        expect("PLANTED: a baseline that drifted from the last record judges nothing", drift["movement"] == "rebaselined")
        expect("PLANTED: a baseline that got worse never becomes the footing, however often it is repeated",
               impact("prod", "realtime", "c1", [r_rt, drift])["movement"] == "rebaselined")
        table["a1"], table["a2"] = 0.15, 0.16
        closer = impact("prod", "realtime", "c1", [r_rt])
        expect("a baseline that moved closer resets the footing", closer["movement"] == "rebaselined")
        expect("after the footing is reset, the same pair is judged again",
               impact("prod", "realtime", "c1", [r_rt, closer])["movement"] == "improved")
        table["a1"], table["a2"] = 0.10, 0.30
        expect("PLANTED: baseline captures that disagree too much judge nothing",
               refused(lambda: impact("prod", "realtime", "b1", [])))
        table["a1"], table["a2"] = 0.20, 0.21
        expect("PLANTED: a gain between one and two times the baseline spread is flat",
               judge("flip_mean", [0.20, 0.22], [0.18], bar)["movement"] == "flat")

        # --- clips
        clip_row = clip_impact("mot", "b1")
        expect("a clip is measured frame by frame", clip_row["medium"] == "clip" and clip_row["frames"]["used"] == 2
               and clip_row["movement"] == "improved")
        def one_frame() -> str:
            try:
                record_impact(root, "mot", trials["mot"], bar, proj, "se-planet", "realtime", clips["one"],
                              [clips["o1"], clips["o2"]], [clips["o3"]], 60, [], compare=fake, det=det, committed=in_git)
            except ValueError as exc:
                return str(exc)
            return ""

        expect("PLANTED: a folder holding one frame is not a clip", "two or more frames" in one_frame())
        expect("PLANTED: a clip made of one repeated still is refused", refused(lambda: clip_impact("mot", "same")))
        expect("PLANTED: sampling one frame of a clip is refused", refused(lambda: clip_impact("mot", "b1", max_frames=1)))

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
        r_pre = impact("prod", "prerendered", "d1", [r_rt])
        expect("claims pass and both modes gained: holds (exit 0)", evaluate(trials["prod"], [okp, r_rt, r_pre])[1] == 0)
        expect("PLANTED: a gain with unproven claims does not hold", evaluate(trials["prod"], [r_rt, r_pre])[1] == 2)
        expect("PLANTED: a gain that made a secondary metric worse does not hold",
               evaluate(trials["prod"], [okp, hid, r_pre])[1] == 2)
        expect("PLANTED: a gain judged on a metric that is not the registered one does not count",
               evaluate(trials["prod"], [okp, dict(r_rt, primary="ssim"), r_pre])[1] == 2)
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
        manualized = json.loads(json.dumps(trials["prod"]))
        manualized["claims"] = [{"id": "writes-png", "says": "The tool writes the file it says it writes.",
                                 "source": "https://example.org/docs", "manual": "Needs a window open to check."}]
        dropped_line = evaluate(manualized, [probe_row("prod", "writes-png", "fail"), r_rt, r_pre])
        expect("PLANTED: a failed claim is not cleared by making it manual or deleting it",
               dropped_line[1] == 2 and "dropped" in dropped_line[2])
        expect("a skipped probe proves nothing", evaluate(trials["prod"], [probe_row("prod", "writes-png", "skipped"), r_rt, r_pre])[1] == 2)
        r_bad = impact("prod", "realtime", "b2", [])
        expect("PLANTED: measured worse and never better is failed (exit 1)", evaluate(trials["prod"], [okp, r_bad])[1] == 1)
        expect("PLANTED: a loss against one reference is not erased by a gain against another",
               evaluate(trials["prod"], [okp, r_bad, dict(r_rt, reference_sha="f" * 64), r_pre])[1] == 2)
        expect("a rebaselined row is neither a gain nor a loss", evaluate(trials["prod"], [okp, drift])[1] == 2)
        table["a1"], table["a2"] = 0.40, 0.41
        rb = impact("prod", "realtime", "b2", [r_bad])
        rb2 = impact("prod", "realtime", "b2", [r_bad, rb])
        table["a1"], table["a2"] = 0.20, 0.21
        expect("PLANTED: a recorded loss is not turned into a gain by capturing a worse baseline twice",
               rb2["movement"] == "rebaselined" and evaluate(trials["prod"], [okp, r_bad, rb, rb2])[1] == 1)
        expect("PLANTED: a gain followed by a loss on the same measurement is failed",
               evaluate(trials["solo"], [probe_row("solo", "writes-png", "pass"), dict(r_rt, id="solo"), dict(r_bad, id="solo")])[1] == 1)
        clean_s01 = impact("prod", "realtime", "c1", [], row="S01")
        expect("PLANTED: a gain that made a secondary metric worse is not hidden by a clean gain on another row",
               evaluate(trials["prod"], [okp, hid, clean_s01, r_pre])[1] == 2)
        two_ok, two_gain = probe_row("two", "writes-png", "pass"), dict(r_rt, id="two")
        expect("PLANTED: one claim passing and one never run does not hold", evaluate(trials["two"], [two_ok, two_gain])[1] == 2)
        one_left = json.loads(json.dumps(trials["two"]))
        one_left["claims"] = one_left["claims"][:1]
        cut = evaluate(one_left, [two_ok, probe_row("two", "says-ok", "fail"), two_gain])
        expect("PLANTED: deleting the one failing claim of two does not clear it", cut[1] == 2 and "dropped" in cut[2])
        expect("PLANTED: a trial whose claims are all manual does not hold on a gain alone",
               evaluate(manualized, [r_rt, r_pre])[1] == 2)
        expect("PLANTED: a producer is not proven by a reference row",
               evaluate(trials["solo"], [probe_row("solo", "writes-png", "pass"), dict(ref_row_early, id="solo")])[1] == 2)
        for field, value in (("stdin", "x"), ("env", {"A": "1"}), ("run", ["{python}", "-c", "print(1)"])):
            changed = json.loads(json.dumps(trials["prod"]))
            changed["claims"][0]["probe"][field] = value
            expect(f"PLANTED: a pass recorded before the probe's {field} changed does not carry over",
                   evaluate(changed, [okp, r_rt, r_pre])[1] == 2)
        expect("a pass on one device then a fail on another is not failed",
               evaluate(trials["liar"], [probe_row("liar", "says-ok", "pass", "b"), probe_row("liar", "says-ok", "fail", "a")])[0] != "failed")
        lp, lf = probe_row("liar", "says-ok", "pass"), probe_row("liar", "says-ok", "fail")
        noop = json.loads(json.dumps(trials["liar"]))
        noop["claims"][0]["probe"]["env"] = {"NOOP": "1"}
        expect("PLANTED: a no-op edit to a probe does not clear a claim that stopped passing", evaluate(noop, [lp, lf])[1] == 1)
        only_failed = evaluate(noop, [lf])
        expect("PLANTED: editing a check that only ever failed still reports the failure",
               only_failed[1] == 2 and "edited" in only_failed[2])
        expect("a pass by the edited check clears the earlier failure",
               "edited" not in evaluate(noop, [lf, dict(lp, probe_sha=probe_sha(noop["claims"][0]))])[2])
        mot_ok = probe_row("mot", "writes-png", "pass")
        expect("PLANTED: a still does not prove a motion claim",
               evaluate(trials["mot"], [mot_ok, impact("mot", "realtime", "b1", [])])[1] == 2)
        expect("a clip proves a motion claim", evaluate(trials["mot"], [mot_ok, clip_row])[1] == 0)
        expect("PLANTED: a row that says clip but measured one frame does not prove motion",
               evaluate(trials["mot"], [mot_ok, dict(clip_row, frames={"used": 1, "total": 1})])[1] == 2)
        expect("fabrication never holds on visual grounds", evaluate(trials["fab"], [probe_row("fab", "writes-png", "pass")])[0] == "outside")

        # --- instruments: a detector must detect, with the metric command it registered
        def calibrate(tid: str, benign: list, planted: list) -> dict:
            return record_calibration(root, tid, trials[tid], files["ref"], [files[b] for b in benign],
                                      [files[p_] for p_ in planted], det=det)

        cal = calibrate("inst", ["a1", "a2"], ["b1"])
        expect("a planted defect clear of every benign variant passes calibration", cal["result"] == "pass")
        miss = calibrate("inst", ["a1", "a2"], ["b1", "b2"])
        expect("PLANTED: a defect the metric cannot tell from noise fails calibration", miss["result"] == "fail" and miss["misses"] == 1)
        jod = calibrate("jod", ["a1", "a2"], ["b1"])
        expect("a higher-is-better score is judged against the benign spread, not a share of the score",
               jod["result"] == "pass" and jod["margin"] < 0.2)
        ip = probe_row("inst", "writes-png", "pass")
        expect("a calibrated instrument holds", evaluate(trials["inst"], [ip, cal])[1] == 0)
        expect("PLANTED: an instrument that missed a planted defect is failed", evaluate(trials["inst"], [ip, miss])[1] == 1)
        expect("PLANTED: an instrument with no calibration is unproven", evaluate(trials["inst"], [ip])[1] == 2)
        bare_gain = impact("bare", "realtime", "b1", [])
        expect("an instrument with no metric of its own holds by a measured gain made with it",
               evaluate(trials["bare"], [probe_row("bare", "writes-png", "pass"), bare_gain])[1] == 0)
        expect("PLANTED: a missed planted defect still fails an instrument that also shows a gain",
               evaluate(trials["inst"], [ip, miss, dict(bare_gain, id="inst")])[1] == 1)
        expect("PLANTED: a metric command with a placeholder the calibration does not fill is refused",
               bool(lint_calibration({"metric_cmd": ["tool", "{tmp}/x", "{test}"], "value_re": "(\\d+)"}, "instrument", "c")))
        expect("PLANTED: an instrument with no registered metric command cannot be calibrated",
               refused(lambda: calibrate("bare", ["a1", "a2"], ["b1"])))
        expect("PLANTED: a calibration made with another command does not count",
               evaluate(trials["inst"], [ip, dict(cal, calibration_sha="0" * 16)])[1] == 2)
        expect("PLANTED: calibration is refused for a producer", refused(lambda: calibrate("prod", ["a1", "a2"], ["b1"])))
        expect("PLANTED: one benign variant is refused (no noise floor)", refused(lambda: calibrate("inst", ["a1"], ["b1"])))
        expect("PLANTED: a file given as both benign and planted is refused",
               refused(lambda: calibrate("inst", ["a1", "a2"], ["a2"])))
        expect("PLANTED: a missed defect is not cleared by leaving it out of the next calibration",
               evaluate(trials["inst"], [ip, miss, cal])[1] == 1)
        fixed = json.loads(json.dumps(miss))
        for x in fixed["planted"]:
            x["caught"] = True
        fixed.update(misses=0, result="pass")
        expect("a missed defect caught by a later calibration is cleared", evaluate(trials["inst"], [ip, miss, fixed])[1] == 0)
        expect("PLANTED: a calibration row whose result contradicts its misses is refused",
               bool(validate_row(dict(miss, result="pass"), trials)))
        expect("PLANTED: a calibration row whose 'caught' does not follow from its score is refused",
               bool(validate_row(fixed, trials)))
        near = calibrate("inst", ["a1", "a2"], ["c1"])
        expect("PLANTED: a planted defect above the worst benign score but inside the margin is a miss",
               near["result"] == "fail" and near["planted"][0]["value"] > 0.02)
        edited_cal = json.loads(json.dumps(trials["inst"]))
        edited_cal["calibration"]["value_re"] = r"score +([0-9.]+)"
        expect("PLANTED: editing the metric command does not forget a missed defect",
               evaluate(edited_cal, [ip, miss, dict(cal, calibration_sha=calibration_sha(edited_cal["calibration"]))])[1] == 1)
        expect("PLANTED: a metric command that starts a shell is refused",
               bool(lint_calibration({"metric_cmd": ["bash", "-c", "echo {test}"], "value_re": "(\\d+)"}, "instrument", "c")))

        # --- references
        ref_row = record_reference(root, "refr", trials["refr"], proj, "S01", "realtime", files["ref"], files["a1"],
                                   compare=fake, det=det, committed=in_git)
        expect("a reference plate in use holds", evaluate(trials["refr"], [probe_row("refr", "writes-png", "pass"), ref_row])[1] == 0)
        expect("PLANTED: a plate measured against itself is refused", refused(lambda: record_reference(
            root, "refr", trials["refr"], proj, "S01", "realtime", files["ref"], files["ref"], compare=fake, det=det,
            committed=in_git)))
        expect("PLANTED: a reference that serves two modes is not proven by a plate for one",
               evaluate(trials["refr2"], [probe_row("refr2", "writes-png", "pass"), dict(ref_row, id="refr2")])[1] == 2)

        # --- the ledger only accepts what the tool measured, and the gate only counts what validates
        old = _ts(_now() - timedelta(days=40))

        def change_rows(window: int, test_extra: dict, verdicts: tuple = ()) -> str:
            rows_ = [{"kind": "change", "id": f"trial-{t}", "ts": old, "window_days": window,
                      "test": {"type": "check", "tool": f"09-tools/{NAME}", "args": ["gate", t], **test_extra}}
                     for t in trials]
            rows_ += [{"kind": "verdict", "id": f"trial-{t}", "ts": _ts(_now()), "verdict": v} for t, v in verdicts]
            return "\n".join(json.dumps(r) for r in rows_) + "\n"

        for row in (okp, r_rt, r_pre, cal, ref_row, clip_row):
            _append(root, row)
        expect("PLANTED: a missing change ledger means no trial has a deadline",
               any("no deadline" in f for f in check(root)["failures"]))
        (root / CHANGE_LOG_REL).write_text(change_rows(15, {"inconclusive": [2]}), encoding="utf-8")
        expect("the ledger validates", check(root)["failures"] == [])
        (root / CHANGE_LOG_REL).write_text(change_rows(15, {"inconclusive": [2]}, (("liar", "holds"), ("prod", "holds"))),
                                           encoding="utf-8")
        typed_holds = check(root)["failures"]
        expect("PLANTED: a 'holds' typed into the change ledger for an unproven trial fails validation",
               any("'liar'" in f and "closed as holds" in f for f in typed_holds))
        expect("a 'holds' verdict for a trial that does hold is fine", not any("'prod'" in f for f in typed_holds))
        (root / CHANGE_LOG_REL).write_text(change_rows(15, {"inconclusive": [2]}), encoding="utf-8")
        typed = dict(okp, by="an-agent")
        expect("PLANTED: a typed row is refused", bool(validate_row(typed, trials)))
        expect("PLANTED: the gate does not count a row that validation refuses",
               trial_rows([typed, r_rt], "prod", trials) == [r_rt])
        expect("PLANTED: a verdict typed over the measured numbers is refused",
               bool(validate_row(dict(r_bad, movement="improved"), trials)))
        one_base = dict(r_rt, baseline=r_rt["baseline"][:1], noise=0.0,
                        delta=round(r_rt["baseline"][0]["value"]["flip_mean"] - r_rt["candidate"][0]["value"]["flip_mean"], 6))
        expect("PLANTED: an impact row with one baseline capture is refused",
               validate_row(one_base, trials) == ["fewer than two baseline captures: no noise floor"])
        expect("PLANTED: an impact row with a typed delta is refused", bool(validate_row(dict(r_rt, delta=0.5), trials)))
        expect("PLANTED: an impact row with a threshold under its own noise is refused",
               bool(validate_row(dict(r_rt, threshold=0.0), trials)))
        expect("PLANTED: an impact row that repeats a capture is refused", bool(validate_row(
            dict(r_rt, reference_sha=r_rt["candidate"][0]["sha"]), trials)))
        expect("PLANTED: the gate keeps one delivery mode per capture",
               len(trial_rows([r_rt, dict(r_pre, candidate=r_rt["candidate"])], "prod", trials)) == 1)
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

        # --- the commands themselves, run through main() on the temp root
        import contextlib
        import io

        def run_cmd(*argv: str, env: Optional[dict] = None) -> tuple[int, str]:
            saved = {k: os.environ.get(k) for k in ("GITHUB_ACTIONS", *(env or {}))}
            os.environ.pop("GITHUB_ACTIONS", None)
            os.environ.update(env or {})
            out, err = io.StringIO(), io.StringIO()
            try:
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = main(list(argv), root)
            finally:
                for k, v in saved.items():
                    os.environ.pop(k, None)
                    if v is not None:
                        os.environ[k] = v
            return code, out.getvalue() + err.getvalue()

        for row in (probe_row("broke", "says-ok", "pass"), probe_row("broke", "says-ok", "fail")):
            _append(root, row)
        ledger_file = root / LOG_REL
        expect("the gate command exits 0 for a trial that holds", run_cmd("gate", "prod")[0] == 0)
        expect("PLANTED: the gate command exits 2 for an unproven trial", run_cmd("gate", "liar")[0] == 2)
        expect("PLANTED: the gate command exits 1 for a failed trial", run_cmd("gate", "broke")[0] == 1)
        expect("the validate command passes a clean tree", run_cmd("validate")[0] == 0)
        clean_ledger = ledger_file.read_text(encoding="utf-8")
        ledger_file.write_text(clean_ledger + json.dumps(dict(r_rt, id="liar", by="an-agent")) + "\n", encoding="utf-8")
        expect("PLANTED: the validate command fails on a typed row", run_cmd("validate")[0] == 1)
        expect("PLANTED: the gate command does not count a typed row", run_cmd("gate", "liar")[0] == 2)
        ledger_file.write_text(clean_ledger, encoding="utf-8")
        unsafe_reg = json.loads(keep)
        unsafe_reg["trials"]["liar"]["claims"][0]["probe"]["run"] = ["bash", "-c", "echo hi"]
        reg_p.write_text(json.dumps(unsafe_reg), encoding="utf-8")
        expect("PLANTED: the validate command fails on an unsafe probe in the register", run_cmd("validate")[0] == 1)
        loose_reg = json.loads(keep)
        loose_reg["bar"] = {**BAR_DEFAULT, "noise_k": 0}
        reg_p.write_text(json.dumps(loose_reg), encoding="utf-8")
        expect("PLANTED: the validate command fails on a bar with no noise factor", run_cmd("validate")[0] == 1)
        reg_p.write_text(keep, encoding="utf-8")
        code, _ = run_cmd("probe", "prod", "--write", env={"GITHUB_ACTIONS": "true"})
        expect("PLANTED: the probe command writes nothing from CI",
               code == 1 and ledger_file.read_text(encoding="utf-8") == clean_ledger)
        code, text = run_cmd("probe", "paid", env={"CAPTRIAL_SELFTEST_KEY": "sk-not-a-real-key"})
        expect("PLANTED: a check that needs a paid service's key is held, not run",
               code == 2 and "held" in text and not (root / "paid-probe-ran.txt").exists())
        code, text = run_cmd("probe", "away", "--write")
        expect("PLANTED: a skipped check is printed and never recorded",
               code == 2 and "skipped" in text and ledger_file.read_text(encoding="utf-8") == clean_ledger)
        code, _ = run_cmd("probe", "prod", "--write")
        expect("a check that ran is recorded by the probe command",
               code == 0 and len(ledger_file.read_text(encoding="utf-8").splitlines()) == len(clean_ledger.splitlines()) + 1)
        late, early = dict(lf, id="solo", claim="writes-png", probe_sha=probe_sha(trials["solo"]["claims"][0])), None
        early = dict(late, result="pass", ts=_ts(_now() - timedelta(days=2)))
        late["ts"] = _ts(_now() - timedelta(days=1))
        ledger_file.write_text("\n".join(json.dumps(r) for r in (late, early)) + "\n", encoding="utf-8")
        expect("PLANTED: a newer failure written above an older pass is still the latest",
               evaluate(trials["solo"], load_rows(root))[1] == 1)
        ledger_file.write_text(clean_ledger, encoding="utf-8")

        # --- deadlines and asks: the change ledger carries the row, the register's bar carries the window
        asks = {r["id"]: r["ask"] for r in report(root)}
        expect("a proven pilot is proposed for promotion", asks["prod"] == "promote")
        expect("PLANTED: an unproven pilot past its window is proposed for removal", asks["liar"] == "remove")
        expect("every trial has a deadline", check(root)["failures"] == [])
        (root / CHANGE_LOG_REL).write_text(change_rows(30, {"inconclusive": [2]}), encoding="utf-8")
        expect("PLANTED: a change row first checked after the deadline fails validation",
               any("half its window" in f for f in check(root)["failures"]))
        (root / CHANGE_LOG_REL).write_text(change_rows(15, {}), encoding="utf-8")
        expect("PLANTED: a change row that would record 'unproven' as regressed fails validation",
               any("inconclusive" in f for f in check(root)["failures"]))
        (root / CHANGE_LOG_REL).write_text("", encoding="utf-8")
        expect("an open window keeps trying", {r["id"]: r["ask"] for r in report(root)}["liar"] == "keep-trying")
        (root / CHANGE_LOG_REL).write_text(json.dumps({"kind": "change", "id": "x", "ts": old, "window_days": 30,
                                                        "test": {"type": "none"}}) + "\n", encoding="utf-8")
        expect("PLANTED: a trial with no deadline fails validation", any("no deadline" in f for f in check(root)["failures"]))

        # --- registry links: every capability that carries a status is on trial
        (root / REGISTRY_REL).write_text("```json\n" + json.dumps({"capabilities": {
            "lonely": {"status": "pilot"}, "waved-through": {"status": "adopted"},
            "prod-cap": {"status": "pilot", "kind": "mcp"}}}) + "\n```\n", encoding="utf-8")
        linked_reg = json.loads(keep)
        linked_reg["trials"]["prod"]["capability"] = "prod-cap"
        reg_p.write_text(json.dumps(linked_reg), encoding="utf-8")
        links = check(root)["failures"]
        expect("PLANTED: a trial whose kind differs from its registry capability fails validation",
               any("kind differs" in f for f in links))
        expect("PLANTED: a pilot capability with no trial fails validation",
               any("'lonely' is pilot with no trial" in f for f in links))
        expect("PLANTED: an adopted capability with no trial fails validation",
               any("'waved-through' is adopted with no trial" in f for f in links))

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

def main(argv: Optional[list[str]] = None, root: Path = ROOT) -> int:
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
    p.add_argument("--allow-paid", action="store_true",
                   help="also run checks that use a key for a paid service (ask Sean first)")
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
    p.add_argument("--reference", required=True)
    p.add_argument("--benign", required=True, nargs="+", help="clean or noise-only variants")
    p.add_argument("--planted", required=True, nargs="+", help="variants with a planted defect")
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
    return cmds[args.cmd](args, root)


if __name__ == "__main__":
    sys.exit(main())
