"""intent_cases.py — the planted cases a workspace checker is held to, replayed for the intent gate.

A checker that decides a harness's checks (its manifest `implements` them) is trusted once a change
to it is merged, but only while its intent holds: the cases it was approved with still come out the
same (09-tools/intent-gate.py). This module runs those cases for a checker in 09-tools.

Each checker's cases live in `09-tools/intent-cases/<tool>.py` as a list `CASES`. A case is one of:

  fixture  a throwaway workspace: `files` ({path: text}) plus a copy of the tool at its own path
           (and `copy`, other 09-tools files it needs). Optional `git` (init and add every file),
           `before` (argument lists run first, e.g. a build), `then` ({path: text or None} written
           or removed after them). Then the tool runs with `args`. The case holds when the exit
           code is `exit` and every string in `shows` is in the output and none in `hides`.
           `observed` is the exit code and the output lines matching `keep` (a regex; by default
           the lines holding a `shows` string), with the fixture's folder taken out.
  call     `call(tool, tmp)` with the tool imported as a module and an empty temporary folder;
           returns (observed, ok). For a check whose only door is a function.

`python3 09-tools/<tool>.py --intent-cases` (a checker answers it before anything else) prints them as `intent-cases/1` JSON (the manifest's
`intent` run). Exit 0 when every case holds, 1 otherwise. Stdlib only.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def _load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _git(ws: Path) -> None:
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    for cmd in (["init", "-q"], ["add", "-A"]):
        subprocess.run(["git", *cmd], cwd=ws, env=env, check=True, capture_output=True)


def _write(ws: Path, files: dict) -> None:
    for rel, text in files.items():
        p = ws / rel
        if text is None:
            if p.is_file():
                p.unlink()
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


def _fixture(tool: Path, case: dict) -> tuple[str, bool]:
    with tempfile.TemporaryDirectory(prefix="intent_case_") as tmp:
        ws = Path(tmp)
        # Both spellings of the folder: macOS reaches the temp folder through a symlink.
        names = {str(ws.resolve()), str(ws)}
        (ws / "09-tools").mkdir()
        for rel in [tool.name, *case.get("copy", [])]:
            shutil.copy2(TOOLS / rel, ws / "09-tools" / rel)
        _write(ws, case.get("files", {}))
        if case.get("git"):
            _git(ws)
        script = ws / "09-tools" / tool.name
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(case.get("env", {}))

        def run(args):
            return subprocess.run([sys.executable, str(script), *args], cwd=ws, env=env,
                                  capture_output=True, text=True, timeout=case.get("timeout", 120))

        for args in case.get("before", []):
            run(args)
        _write(ws, case.get("then", {}))
        r = run(case.get("args", []))
        out = r.stdout + r.stderr
        for n in sorted(names, key=len, reverse=True):
            out = out.replace(n, "<ws>")
        shows, hides = case.get("shows", []), case.get("hides", [])
        keep = re.compile(case["keep"]) if case.get("keep") else None
        lines = [ln.strip() for ln in out.splitlines()
                 if (keep.search(ln) if keep else any(s in ln for s in shows))]
        ok = r.returncode == case["exit"] and all(s in out for s in shows) and not any(h in out for h in hides)
        return "; ".join([f"exit={r.returncode}", *lines]), ok


def cases(tool_file: str) -> list[dict]:
    tool = Path(tool_file).resolve()
    stem = tool.stem
    spec = _load(TOOLS / "intent-cases" / f"{stem}.py", f"intent_cases_{stem.replace('-', '_')}")
    rows = []
    for case in spec.CASES:
        if "call" in case:
            with tempfile.TemporaryDirectory(prefix="intent_case_") as tmp:
                mod = _load(tool, f"intent_tool_{stem.replace('-', '_')}")
                try:
                    observed, ok = case["call"](mod, Path(tmp))
                except Exception as e:  # a crash is a failing case, not a crashed replay
                    observed, ok = f"raised {type(e).__name__}: {e}", False
                observed = str(observed).replace(str(Path(tmp).resolve()), "<ws>").replace(tmp, "<ws>")
        else:
            observed, ok = _fixture(tool, case)
        rows.append({"id": case["id"], "expect": case["expect"], "observed": observed, "ok": bool(ok)})
    return rows


def main(tool_file: str) -> int:
    rows = cases(tool_file)
    print(json.dumps({"format": "intent-cases/1", "tool": Path(tool_file).stem, "cases": rows},
                     indent=1, sort_keys=True))
    return 0 if all(r["ok"] for r in rows) else 1
