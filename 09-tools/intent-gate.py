#!/usr/bin/env python3
"""
intent-gate.py

Keeps a checker's original intent through its edits. A workspace tool that decides a harness's
checks (vqa, for one) is trusted once a change to it is merged. That's safe only if the change
can't quietly weaken what it catches, so every such tool carries a lock: the verdict and the
measures of each case its own self-test plants, recorded when the lock was written, with an
append-only list of amendments that say why it changed.

  check  replays each tool's `intent` run twice and compares it with its lock. It fails when the
         replay isn't the same twice (the checker isn't deterministic), when a case it used to
         catch now passes, when a locked case is gone, when a case's expectation or measures
         changed, or when the tool stopped implementing a check. A lock that no longer matches is
         the signal: someone has to say why, with `write --why`.
  write  re-records a tool's lock from its replay and appends an amendment listing each change
         (classified below) with the reason given. It refuses a failing replay, and it refuses a
         loosening without a reason.
  diff   compares each lock with the one at a git ref (a PR's base). Every loosening or change of
         meaning since then must be listed in an amendment added since then, and the amendments
         already there must be untouched: the history replays from the origin to now.

Changes, by what they do to the original intent:
  loosen   a locked case is gone; a case it caught now passes; a check is no longer implemented
  meaning  a case's expectation changed; a case measures differently
  tighten  a case or a check was added

Cases a machine can't run (an optional dependency, marked "env") are compared only where both
sides ran them.

The lock sits beside the tool's manifest (`*.tool.json`): `intent.lock.json` when the manifest
is alone in its folder, `<name>.intent.lock.json` (the manifest's file name) when it shares one, as
the checkers in 09-tools do. The manifest's `intent` run prints `intent-cases/1` JSON; checkers in
09-tools answer it through `intent_cases.py`, from their cases in `09-tools/intent-cases/`. A tool that implements checks but has no `intent` run
is listed: its changes can't be verified, so a person keeps trusting it by hand.

Usage:
    python3 09-tools/intent-gate.py check [<manifest> ...]
    python3 09-tools/intent-gate.py write <manifest> --why "<reason>"
    python3 09-tools/intent-gate.py diff --base <git ref>
    python3 09-tools/intent-gate.py --self-test
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = "intent.lock.json"
LOOSEN = {"gone", "lost", "check-dropped"}
MEANING = {"expect-changed", "observed-changed"}
SKIP_DIRS = {".git", "node_modules", "_archive", "__pycache__"}


def manifests(root: Path) -> list[Path]:
    out = []
    for p in sorted(root.rglob("*.tool.json")):
        if not SKIP_DIRS.intersection(p.relative_to(root).parts):
            out.append(p)
    return out


def replay(root: Path, manifest: Path) -> dict:
    """Runs the manifest's `intent` run and returns its cases by id, with what it implements."""
    m = json.loads(manifest.read_text(encoding="utf-8"))
    run = m.get("run", {}).get("intent")
    if not run:
        raise LookupError("no intent run")
    args = run["args"] if isinstance(run, dict) else run
    cmd = [sys.executable, str(manifest.parent / m["entry"]), *args]
    r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=m.get("timeout_s", 300) * 2)
    try:
        doc = json.loads(r.stdout)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"its intent run printed no intent-cases/1 JSON (exit {r.returncode}): {e}") from e
    cases = {}
    for c in doc.get("cases", []):
        cases[c["id"]] = {k: c.get(k) for k in ("expect", "observed", "detail", "ok", "env") if c.get(k) is not None}
    return {"tool": m["name"], "implements": sorted(m.get("implements", [])), "cases": cases, "exit": r.returncode}


def classify(before: dict, after: dict) -> list[dict]:
    """The changes from one lock (or replay) to another, each with its kind."""
    out = []
    for check in sorted(set(before.get("implements", [])) - set(after.get("implements", []))):
        out.append({"kind": "check-dropped", "case": check})
    for check in sorted(set(after.get("implements", [])) - set(before.get("implements", []))):
        out.append({"kind": "check-added", "case": check})
    bc, ac = before.get("cases", {}), after.get("cases", {})
    for cid in sorted(set(bc) | set(ac)):
        b, a = bc.get(cid), ac.get(cid)
        if (a is None or b is None) and (a or b).get("env"):
            continue  # an optional dependency ran on one side only
        if a is None:
            out.append({"kind": "gone", "case": cid, "before": b.get("expect")})
            continue
        if b is None:
            out.append({"kind": "added", "case": cid, "after": a.get("expect")})
            continue
        if b.get("ok") and not a.get("ok"):
            out.append({"kind": "lost", "case": cid, "before": b.get("observed"), "after": a.get("observed")})
        elif b.get("expect") != a.get("expect"):
            out.append({"kind": "expect-changed", "case": cid, "before": b.get("expect"), "after": a.get("expect")})
        elif (b.get("observed"), b.get("detail")) != (a.get("observed"), a.get("detail")):
            out.append({"kind": "observed-changed", "case": cid,
                        "before": f"{b.get('observed')} {b.get('detail') or ''}".strip(),
                        "after": f"{a.get('observed')} {a.get('detail') or ''}".strip()})
    return out


def weight(kind: str) -> str:
    return "loosen" if kind in LOOSEN else "meaning" if kind in MEANING else "tighten"


def digest(cases: dict) -> str:
    return hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest()


def lock_path(manifest: Path) -> Path:
    """`<name>.intent.lock.json` beside the manifest, or `intent.lock.json` when the manifest has
    its folder to itself (one lock per folder would be shared by every checker in 09-tools)."""
    own = manifest.parent / (manifest.name.removesuffix(".tool.json") + "." + LOCK)
    if own.exists() or len(list(manifest.parent.glob("*.tool.json"))) > 1:
        return own
    return manifest.parent / LOCK


def load_lock(manifest: Path) -> dict | None:
    p = lock_path(manifest)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def say(changes: list[dict]) -> list[str]:
    lines = []
    for c in changes:
        line = f"  {weight(c['kind']):<8} {c['kind']:<17} {c['case']}"
        if "before" in c or "after" in c:
            line += f"\n           was: {str(c.get('before'))[:160]}\n           now: {str(c.get('after'))[:160]}"
        lines.append(line)
    return lines


def cmd_check(root: Path, paths: list[Path]) -> int:
    bad = 0
    for mf in paths or manifests(root):
        m = json.loads(mf.read_text(encoding="utf-8"))
        rel = mf.relative_to(root)
        if not m.get("implements"):
            continue
        if "intent" not in m.get("run", {}):
            print(f"{rel}: implements {', '.join(m['implements'])} but has no intent run; its changes "
                  f"can't be verified, so a person trusts it by hand")
            continue
        lock = load_lock(mf)
        try:
            one, two = replay(root, mf), replay(root, mf)
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            print(f"{rel}: FAIL — {e}")
            bad += 1
            continue
        if one["cases"] != two["cases"]:
            print(f"{rel}: FAIL — two replays differ, so its verdicts can't be pinned:")
            print("\n".join(say(classify(one, two))))
            bad += 1
            continue
        if lock is None:
            print(f"{rel}: FAIL — no {lock_path(mf).name}; record one: python3 09-tools/intent-gate.py write {rel} --why \"<reason>\"")
            bad += 1
            continue
        changes = classify(lock, one)
        failing = [cid for cid, c in one["cases"].items() if not c.get("ok")]
        if changes or failing:
            print(f"{rel}: FAIL — the replay doesn't match its lock ({len(changes)} change(s), {len(failing)} failing case(s)):")
            print("\n".join(say(changes)))
            for cid in failing:
                print(f"  failing  {cid}")
            print(f"  If the change is meant, say why: python3 09-tools/intent-gate.py write {rel} --why \"<reason>\"")
            bad += 1
        else:
            print(f"{rel}: holds — {len(one['cases'])} cases replay as locked, twice "
                  f"({len(lock.get('amendments', []))} amendment(s) since its origin)")
    return 1 if bad else 0


def cmd_write(root: Path, mf: Path, why: str, today: str | None = None) -> int:
    rel = mf.relative_to(root)
    one, two = replay(root, mf), replay(root, mf)
    if one["cases"] != two["cases"]:
        print(f"{rel}: refused — two replays differ, so there's nothing stable to lock")
        return 1
    failing = [cid for cid, c in one["cases"].items() if not c.get("ok")]
    if failing:
        print(f"{rel}: refused — {len(failing)} case(s) fail: {', '.join(failing[:5])}. Lock a checker that holds.")
        return 1
    old = load_lock(mf)
    changes = classify(old or {"implements": [], "cases": {}}, one)
    if old and not changes:
        print(f"{rel}: the lock already matches; nothing recorded")
        return 0
    if not why.strip():
        print(f"{rel}: refused — say why it changed (--why)")
        return 1
    today = today or datetime.date.today().isoformat()
    amendments = list(old.get("amendments", [])) if old else []
    amendments.append({"n": len(amendments) + 1, "at": today, "why": why.strip(),
                       "changes": [{"kind": c["kind"], "case": c["case"]} for c in changes]})
    lock = {
        "format": "intent-lock/1",
        "tool": one["tool"],
        "implements": one["implements"],
        "origin": old["origin"] if old else {"at": today, "cases_sha256": digest(one["cases"])},
        "cases": one["cases"],
        "amendments": amendments,
    }
    lock_path(mf).write_text(json.dumps(lock, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    kinds = sorted({weight(c["kind"]) for c in changes})
    print(f"{rel}: locked {len(one['cases'])} cases; amendment {amendments[-1]['n']} ({', '.join(kinds) or 'origin'})")
    print("\n".join(say(changes)))
    return 0


def git_show(root: Path, ref: str, rel: str) -> str | None:
    r = subprocess.run(["git", "-C", str(root), "show", f"{ref}:{rel}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def cmd_diff(root: Path, base: str) -> int:
    bad = 0
    for mf in manifests(root):
        rel_lock = lock_path(mf).relative_to(root).as_posix()
        head = load_lock(mf)
        text = git_show(root, base, rel_lock)
        if head is None:
            if text:
                print(f"{rel_lock}: FAIL — the lock was removed; the checker's intent can't be followed any more")
                bad += 1
            continue
        if text is None:
            print(f"{rel_lock}: new lock (origin {head['origin']['at']}, {len(head['cases'])} cases)")
            continue
        old = json.loads(text)
        problems = []
        if head.get("origin") != old.get("origin"):
            problems.append("its origin changed: the first lock is the intent every change is measured from")
        n = len(old.get("amendments", []))
        if head.get("amendments", [])[:n] != old.get("amendments", []):
            problems.append("an earlier amendment was edited or removed: the history must replay as written")
        new_amendments = head.get("amendments", [])[n:]
        listed = {(c["kind"], c["case"]) for a in new_amendments for c in a.get("changes", [])}
        changes = classify(old, head)
        unexplained = [c for c in changes if weight(c["kind"]) != "tighten" and (c["kind"], c["case"]) not in listed]
        if unexplained:
            problems.append("changes no new amendment lists:\n" + "\n".join(say(unexplained)))
        if any(not a.get("why", "").strip() for a in new_amendments):
            problems.append("an amendment has no reason")
        if problems:
            print(f"{rel_lock}: FAIL —")
            for p in problems:
                print(f"  {p}")
            bad += 1
        elif changes:
            print(f"{rel_lock}: {len(changes)} change(s), each in an amendment with its reason:")
            for a in new_amendments:
                print(f"  amendment {a['n']} ({a['at']}): {a['why']}")
            print("\n".join(say(changes)))
        else:
            print(f"{rel_lock}: unchanged since {base}")
    return 1 if bad else 0


# --------------------------------------------------------------------------- self-test

TOOL = """import json, os, sys
mode = open(os.path.join(os.path.dirname(__file__), "mode")).read().strip()
cases = [
  {"id": "clean", "expect": "passes", "observed": "pass", "ok": True},
  {"id": "planted-a", "expect": "cue a fails", "observed": "fail", "ok": True},
  {"id": "planted-b", "expect": "cue b fails", "observed": "fail", "ok": True},
  {"id": "ocr", "expect": "reads text", "observed": "read", "ok": True, "env": True},
]
if mode == "lost": cases[1].update(observed="pass", ok=False)
if mode == "gone": cases.pop(2)
if mode == "expect": cases[2]["expect"] = "cue b may fail"
if mode == "measure": cases[2]["observed"] = "fail (weaker)"
if mode == "noenv": cases.pop(3)
if mode == "added": cases.append({"id": "planted-c", "expect": "cue c fails", "observed": "fail", "ok": True})
if mode == "flaky": cases[0]["observed"] = str(os.getpid())
print(json.dumps({"format": "intent-cases/1", "tool": "t", "cases": cases}))
"""


def self_test() -> int:
    fails, ran = [], []

    def expect(name, got, want):
        ran.append(name)
        if got != want:
            fails.append(f"{name}: got {got}, wanted {want}")

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        tool = root / "tools" / "t"
        tool.mkdir(parents=True)
        (tool / "t.py").write_text(TOOL, encoding="utf-8")
        mf = tool / "t.tool.json"
        mf.write_text(json.dumps({"name": "t", "entry": "t.py", "implements": ["t.a", "t.b"],
                                  "run": {"intent": {"args": []}}}), encoding="utf-8")
        mode = tool / "mode"
        quiet = lambda f, *a: _quiet(f, *a)

        mode.write_text("base")
        expect("no lock fails", quiet(cmd_check, root, [mf]), 1)
        expect("write refuses no reason", quiet(cmd_write, root, mf, "", "2026-10-28"), 1)
        expect("write the origin", quiet(cmd_write, root, mf, "origin", "2026-10-28"), 0)
        expect("the origin holds", quiet(cmd_check, root, [mf]), 0)
        for m in ("lost", "gone", "expect", "measure", "added"):
            mode.write_text(m)
            expect(f"{m} fails check", quiet(cmd_check, root, [mf]), 1)
        mode.write_text("noenv")
        expect("an env case not run here isn't a change", quiet(cmd_check, root, [mf]), 0)
        expect("nor is a lock written without it, replayed with it", len(classify(
            {"implements": [], "cases": {}}, {"implements": [], "cases": {"x": {"ok": True, "env": True}}})), 0)
        mode.write_text("flaky")
        expect("a nondeterministic replay fails", quiet(cmd_check, root, [mf]), 1)
        expect("and can't be locked", quiet(cmd_write, root, mf, "x", "2026-10-28"), 1)
        mode.write_text("lost")
        expect("a failing replay can't be locked", quiet(cmd_write, root, mf, "x", "2026-10-28"), 1)

        mode.write_text("base")
        subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(root), "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base"], check=True)
        expect("unchanged diff passes", quiet(cmd_diff, root, "HEAD"), 0)

        mode.write_text("measure")
        expect("a lock rewritten with a reason", quiet(cmd_write, root, mf, "detector b retuned", "2026-10-29"), 0)
        expect("the amended lock holds", quiet(cmd_check, root, [mf]), 0)
        expect("its diff lists the change", quiet(cmd_diff, root, "HEAD"), 0)

        lock = json.loads((tool / LOCK).read_text())
        lock["amendments"][-1]["changes"] = []
        (tool / LOCK).write_text(json.dumps(lock))
        expect("a change no amendment lists fails diff", quiet(cmd_diff, root, "HEAD"), 1)

        lock["amendments"] = [{"n": 1, "at": "2026-10-28", "why": "rewritten", "changes": []}]
        (tool / LOCK).write_text(json.dumps(lock))
        expect("a rewritten history fails diff", quiet(cmd_diff, root, "HEAD"), 1)

        (tool / LOCK).unlink()
        expect("a removed lock fails diff", quiet(cmd_diff, root, "HEAD"), 1)

        mode.write_text("added")
        expect("a tightening is locked", quiet(cmd_write, root, mf, "planted c", "2026-10-29"), 0)
        expect("after a fresh origin, check holds", quiet(cmd_check, root, [mf]), 0)

        m = json.loads(mf.read_text())
        m["implements"] = ["t.a"]
        mf.write_text(json.dumps(m))
        expect("a dropped check fails", quiet(cmd_check, root, [mf]), 1)

        shared = root / "tools" / "shared"
        shared.mkdir()
        for n in ("u", "v"):
            (shared / f"{n}.py").write_text(TOOL.replace("os.path.dirname(__file__), \"mode\"",
                                                         f"os.path.dirname(__file__), \"{n}.mode\""), encoding="utf-8")
            (shared / f"{n}.mode").write_text("base")
            (shared / f"{n}.tool.json").write_text(json.dumps({"name": n, "entry": f"{n}.py", "implements": [f"{n}.a"],
                                                               "run": {"intent": {"args": []}}}), encoding="utf-8")
        u, v = shared / "u.tool.json", shared / "v.tool.json"
        expect("two checkers in one folder lock apart", (lock_path(u).name, lock_path(v).name),
               ("u.intent.lock.json", "v.intent.lock.json"))
        quiet(cmd_write, root, u, "origin", "2026-10-29")
        quiet(cmd_write, root, v, "origin", "2026-10-29")
        (shared / "v.mode").write_text("lost")
        expect("one checker's change doesn't move the other's lock", (quiet(cmd_check, root, [u]), quiet(cmd_check, root, [v])), (0, 1))

    if fails:
        print("intent-gate self-test: FAIL")
        for f in fails:
            print(f"  {f}")
        return 1
    print(f"intent-gate self-test: ok ({len(ran)} cases)")
    return 0


def _quiet(f, *args):
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*args)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("check")
    c.add_argument("manifests", nargs="*")
    w = sub.add_parser("write")
    w.add_argument("manifest")
    w.add_argument("--why", default="")
    d = sub.add_parser("diff")
    d.add_argument("--base", required=True)
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd == "check":
        return cmd_check(ROOT, [Path(p).resolve() for p in a.manifests])
    if a.cmd == "write":
        return cmd_write(ROOT, Path(a.manifest).resolve(), a.why)
    if a.cmd == "diff":
        return cmd_diff(ROOT, a.base)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
