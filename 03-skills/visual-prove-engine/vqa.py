#!/usr/bin/env python3
"""
vqa.py — visual prove engine CLI.

Subcommands:
  doctor          — report available deps and what degrades without them
  capture         — screenshot a URL to PNG + sibling *.capture.json (any project)
  verify-capture  — validate a capture PNG against its *.capture.json manifest
  evidence        — assemble a harness run's evidence folder from captures
  perceive        — pixel-derived region inventory + shape grammar + ledger flags
  census          — composition census of a screen; build a family profile from exemplars; check against one
  accents         — every patch of accent colour: does one stand alone, far larger than the rest?
  balance         — where the visual weight sits, which rows stop short, and which empty areas are closed in
  field           — density, grain, position and evenness of the whole surface, as numbers on one scale
  rhythm          — paired stacks that break at different places, and one mark drawn at two sizes
  pathcheck       — SVG path data: a straight run that was never in the drawing (a closed-off open path)
  check           — one entry point for a design artefact: accents and census on each image, the closing guard on each source SVG
  prove           — run a declarative cuespec against a build capture
  compare         — reference vs build(s): registration, SSIM, FLIP, delta-E, ranking
  motion          — frame-sequence smoothness/stutter/flicker/easing + tracks/photon
  interact        — verify declared action-effects between state captures
  mesh            — glTF/GLB audit (fail closed on Error)
  geometry        — geometric consistency across >=2 pinned views
  judge           — cross-model VLM Spirit/Intent protocol (never Literal)
  score           — append a prove result to an improvement-loop ledger
  review-captures — visual-qa.review's c7: every listed capture present and verified, intermediates caught part-way
  planted         — the harness's c4: defects planted in copies of this run's reference, caught?
  calibrate       — self-test: planted defects + clean fixtures, FP/FN report

Exit codes: 0 ok · 1 failed verdict / regression / calibration miss · 2 usage error,
unreadable input or an engine crash (a gate reads 2 as unknown, never fail).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import traceback
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL_DIR))

from scripts import _core, accents, balance, calibrate, field, capture, census, compare, evidence, geometry, interact, judge, mesh, motion, pathcheck, perceive, plant, prove, review_captures, rhythm, trajectory  # noqa: E402


def _print(payload: dict) -> None:
    print(json.dumps(payload, indent=2))


def cmd_doctor(_args) -> int:
    report = _core.deps_report()
    _print(report)
    return 0


def cmd_capture(args) -> int:
    if args.self_test:
        try:
            payload = capture.self_test()
        except Exception as exc:
            _print({"status": "fail", "error": str(exc)})
            return 1
        _print(payload)
        return 0
    if not args.url or not args.output:
        print("vqa capture requires URL and --output (or --self-test)", file=sys.stderr)
        return 2
    try:
        w, h = args.viewport.lower().split("x", 1)
        viewport = {"width": int(w), "height": int(h)}
    except Exception:
        print("vqa capture --viewport must be WIDTHxHEIGHT (e.g. 1920x1080)", file=sys.stderr)
        return 2
    steps = None
    if args.steps:
        try:
            raw = Path(args.steps[1:]).read_text(encoding="utf-8") if args.steps.startswith("@") else args.steps
            steps = capture.check_steps(json.loads(raw))
        except (OSError, ValueError) as exc:
            print(f"vqa capture --steps: {exc}", file=sys.stderr)
            return 2
    try:
        payload = capture.capture_url(
            args.url,
            args.output,
            viewport=viewport,
            dpr=args.dpr,
            reduced_motion=not args.no_reduced_motion,
            wait_ms=args.wait_ms,
            full_page=args.full_page,
            assistance=args.assistance,
            renderer=args.renderer,
            theme=args.theme,
            app=args.app,
            build=args.build,
            steps=steps,
            freeze=args.freeze,
            state=({k: x for k, x in (("id", args.state_id), ("kind", args.state_kind)) if x} or None),
        )
    except RuntimeError as exc:
        _print({"status": "error", "error": str(exc)})
        return 2
    _print(payload)
    return 0 if payload["verify"]["status"] == "verified" else 1


def cmd_verify_capture(args) -> int:
    result = _core.verify_capture(args.image, args.manifest)
    _print(result)
    return 0 if result["status"] == "verified" else 1


def cmd_evidence(args) -> int:
    widths = None
    if args.supported_widths:
        try:
            widths = [int(w) for w in args.supported_widths.split(",") if w.strip()]
        except ValueError:
            print("vqa evidence --supported-widths must be numbers, e.g. 375,1440", file=sys.stderr)
            return 2
    try:
        result = evidence.assemble(args.out, args.captures, app=args.app, build=args.build,
                                   supported_widths=widths, cuespec=args.cuespec, reference=args.reference)
    except ValueError as exc:
        _print({"status": "error", "error": str(exc)})
        return 2
    _print(result)
    return 0 if result["verify"]["status"] == "verified" else 1


def cmd_perceive(args) -> int:
    img = _core.load_image(args.image)
    bg = _core.hex_to_rgb(args.background) if args.background else None
    payload = perceive.perceive(img, background=bg)
    out = Path(args.output) if args.output else None
    if out:
        stem = Path(args.image).stem
        _core.write_json(payload, out / f"{stem}.perceive.json")
        annotated = perceive.annotate(img, payload, out / f"{stem}.perceive.png")
        payload["artifacts"] = [str(out / f"{stem}.perceive.json"), str(annotated)]
    _print(payload if args.full else {
        k: payload[k] for k in
        ("image", "size", "background", "region_count", "gutters", "palette", "ledger_flags", *(
            ("artifacts",) if "artifacts" in payload else ()))
    })
    return 0


def cmd_census(args) -> int:
    if args.self_test:
        report = census.self_test()
        _print(report)
        return 0 if report["verdict"] == "calibrated" else 1
    if args.litmus:
        report = census.litmus(args.litmus)
        if args.output:
            _core.write_json(report, args.output)
        _print(report)
        return {"holds": 0, "fails": 1, "unknown": 2}[report["verdict"]]
    if not args.images:
        print("vqa census: give at least one image, --litmus MANIFEST, or --self-test", file=sys.stderr)
        return 2
    bg = _core.hex_to_rgb(args.background) if args.background else None
    reports = [census.census(_core.load_image(path), background=bg) for path in args.images]
    if args.profile_from:
        if not args.output:
            print("vqa census --profile-from needs --output PROFILE.json", file=sys.stderr)
            return 2
        profile = census.build_profile(reports, args.name or Path(args.output).stem)
        _core.write_json(profile, args.output)
        _print(profile)
        return 0
    if args.against:
        profile = json.loads(Path(args.against).read_text())
        if profile.get("format") != census.PROFILE_FORMAT:
            print(f"vqa census: {args.against} is not a {census.PROFILE_FORMAT} file", file=sys.stderr)
            return 2
        layers = tuple(args.layers.split(",")) if args.layers else None
        results = [census.check(r, profile, layers=layers) for r in reports]
        payload = results[0] if len(results) == 1 else {"results": results}
        if args.output:
            _core.write_json(payload, args.output)
        _print(payload)
        return 0 if all(r["verdict"] == "within" for r in results) else 1
    payload = reports[0] if len(reports) == 1 else {"reports": reports}
    if args.output:
        _core.write_json(payload, args.output)
    _print(payload)
    return 0


def cmd_accents(args) -> int:
    if args.self_test:
        report = accents.self_test()
        _print(report)
        return 0 if report["verdict"] == "calibrated" else 1
    if not args.images:
        print("vqa accents: give at least one image, or --self-test", file=sys.stderr)
        return 2
    reports = [accents.measure(_core.load_image(path)) for path in args.images]
    if any(not r.get("available", True) for r in reports):
        _print(reports[0])
        return 2
    _print(reports[0] if len(reports) == 1 else {"reports": reports})
    return 0 if all(r["verdict"] == "clear" for r in reports) else 1


def cmd_pathcheck(args) -> int:
    if args.self_test:
        report = pathcheck.self_test()
        _print(report)
        return 0 if report["verdict"] == "calibrated" else 1
    text = args.d if args.d else (Path(args.file).read_text() if args.file else None)
    if text is not None and args.mode == "closing":
        report = pathcheck.closing_svg(text)
    elif text is not None:
        report = pathcheck.check_svg(text)
    elif False:
        report = None
    else:
        print("vqa pathcheck: give an SVG file, --d PATHDATA, or --self-test", file=sys.stderr)
        return 2
    _print(report)
    return 0 if report["verdict"] == "clear" else 1


def cmd_balance(args) -> int:
    if args.self_test:
        report = balance.self_test()
        _print(report)
        return 0 if report["verdict"] == "calibrated" else 1
    if not args.images:
        print("vqa balance: give at least one image, or --self-test", file=sys.stderr)
        return 2
    region = tuple(int(v) for v in args.region.split(",")) if args.region else None
    reports = [balance.measure(_core.load_image(path), region=region) for path in args.images]
    _print(reports[0] if len(reports) == 1 else {"reports": reports})
    return 0 if all(r["verdict"] == "clear" for r in reports) else 1


def cmd_field(args) -> int:
    if args.self_test:
        report = field.self_test()
        _print(report)
        return 0 if report["verdict"] == "calibrated" else 1
    if not args.images:
        print("vqa field: give at least one image, or --self-test", file=sys.stderr)
        return 2
    region = tuple(int(v) for v in args.region.split(",")) if args.region else None
    bands = json.loads(Path(args.profile).read_text()).get("field_bands") if args.profile else None
    reports = []
    for path in args.images:
        rep = field.measure(_core.load_image(path), region=region)
        if bands and not region and "measures" in rep:
            rep["findings"] += field.against(rep["measures"], bands)
            rep["verdict"] = "clear" if not rep["findings"] else "look"
        reports.append(rep)
    _print(reports[0] if len(reports) == 1 else {"reports": reports})
    return 0 if all(r["verdict"] == "clear" for r in reports) else 1


def cmd_rhythm(args) -> int:
    if args.self_test:
        report = rhythm.self_test()
        _print(report)
        return 0 if report["verdict"] == "calibrated" else 1
    if not args.images:
        print("vqa rhythm: give at least one image, or --self-test", file=sys.stderr)
        return 2
    reports = [rhythm.measure(_core.load_image(path)) for path in args.images]
    if any(not r.get("available", True) for r in reports):
        _print(reports[0])
        return 2
    _print(reports[0] if len(reports) == 1 else {"reports": reports})
    return 0 if all(r["verdict"] == "clear" for r in reports) else 1


def _composition_cases() -> list:
    """The self-test rows of census, accents and pathcheck, in the intent gate's case shape."""
    rows = []
    for tool, report in (("census", census.self_test()), ("accents", accents.self_test()), ("pathcheck", pathcheck.self_test()), ("balance", balance.self_test()), ("rhythm", rhythm.self_test()), ("field", field.self_test())):
        for r in report["rows"]:
            rows.append({"id": f"{tool}/{r['case']}", "expect": str(r["expect"]), "observed": str(r["observed"]),
                         "detail": str(r.get("detail", "")), "ok": bool(r["ok"])})
    return rows


def cmd_check(args) -> int:
    """
    One entry point for a design artefact. Every finding has the same shape: which check, which
    rule, where, what was found, what was expected, and what to do. Exit 0 clear, 1 findings,
    2 when nothing could be checked (which is never a pass).
    """
    if args.self_test:
        rows = _composition_cases()
        bad = [r for r in rows if not r["ok"]]
        _print({"format": "vqa-check-self-test/1", "verdict": "calibrated" if not bad else "miscalibrated",
                "cases": f"{len(rows) - len(bad)}/{len(rows)}", "failing": bad})
        return 0 if not bad else 1
    images, sources = args.image or [], args.svg_source or []
    if not images and not sources:
        print("vqa check: give --image and/or --svg-source, or --self-test", file=sys.stderr)
        return 2
    profile = None
    if args.profile:
        profile = json.loads(Path(args.profile).read_text())
        if profile.get("format") != census.PROFILE_FORMAT:
            print(f"vqa check: {args.profile} is not a {census.PROFILE_FORMAT} file", file=sys.stderr)
            return 2
    layers = tuple(args.layers.split(",")) if args.layers else None
    findings, ran, unknown = [], [], []
    for path in images:
        img = _core.load_image(path)
        acc = accents.measure(img)
        if not acc.get("available", True):
            unknown.append({"check": "accents", "target": path, "reason": acc.get("reason")})
        else:
            ran.append({"check": "accents", "target": path, "verdict": acc["verdict"]})
            for o in acc["orphans"]:
                findings.append({"check": "accents", "target": path, "rule": o["rule"], "where": o["bbox_px"],
                                 "found": f"{o['times_the_usual_patch']} times the usual patch, nothing drawn inside",
                                 "expected": "accent on parts of a kind that recurs", "fix": o["fix"]})
        bal = balance.measure(img)
        ran.append({"check": "balance", "target": path, "verdict": bal["verdict"], "lean": [bal.get("lean_x"), bal.get("lean_y")]})
        for b in bal["findings"]:
            found = (f"an empty area {b['share_of_content']:.0%} of the content, closed on {len(b['closed_sides'])} sides" if b["rule"] == "balance/hole"
                     else f"lean {b.get('lean_x')}" + (f", {b['width_used']:.0%} of the width used" if "width_used" in b else ""))
            findings.append({"check": "balance", "target": path, "rule": b["rule"], "where": b["where"], "found": found,
                             "expected": "weight shared across the content, unless the imbalance carries meaning", "fix": b["fix"]})
        fld = field.measure(img)
        fl = list(fld.get("findings", []))
        if profile and profile.get("field_bands") and "measures" in fld:
            fl += field.against(fld["measures"], profile["field_bands"])
        ran.append({"check": "field", "target": path, "verdict": "clear" if not fl else "look", "measures": fld.get("measures")})
        for f in fl:
            if f["rule"] == "field/mirror-grain":
                found, expected = f"{f['halves']} are {f['alike_in_weight']} alike in weight and {f['alike_in_grain']} alike in grain", "halves that answer each other in weight also answer in grain, or differ plainly"
            else:
                found, expected = f"{f['measure']} is {f['value']}, {f['side']} the family range {f['band'][0]} to {f['band'][1]} (median {f['median']})", "inside the range of the family in the profile"
            findings.append({"check": "field", "target": path, "rule": f["rule"], "where": "whole frame", "found": found, "expected": expected, "fix": f["fix"]})
        rhy = rhythm.measure(img)
        if not rhy.get("available", True):
            unknown.append({"check": "rhythm", "target": path, "reason": rhy.get("reason")})
        else:
            ran.append({"check": "rhythm", "target": path, "verdict": rhy["verdict"]})
            for r in rhy["findings"]:
                if r["rule"] == "rhythm/pair-breaks":
                    found = f"two {r['direction']} side by side with {r['breaks'][0]} and {r['breaks'][1]} breaks, {r['lined_up']} lined up, {r['nearly']} nearly"
                    expected = "paired stacks break at the same places, or one is left whole"
                else:
                    found = f"a {r['shape']} mark at {r['sizes_px'][0]} px ({r['counts'][0]} times) and {r['sizes_px'][1]} px ({r['counts'][1]} times)"
                    expected = "one mark, one size, unless the sizes are a ladder chosen on purpose"
                findings.append({"check": "rhythm", "target": path, "rule": r["rule"], "where": r["where"], "found": found,
                                 "expected": expected, "fix": r["fix"]})
        if profile:
            res = census.check(census.census(img), profile, layers=layers)
            ran.append({"check": "census", "target": path, "profile": profile["name"], "verdict": res["verdict"],
                        "layers": res["layers"], "unmeasured": res["unmeasured"]})
            for f in res["findings"]:
                findings.append({"check": "census", "target": path, "rule": f["rule"], "where": f["layer"],
                                 "found": f["found"], "expected": f["expected"], "fix": f["fix"]})
    for path in sources:
        rep = pathcheck.closing_svg(Path(path).read_text())
        ran.append({"check": "pathcheck", "target": path, "verdict": rep["verdict"], "paths": rep["paths"], "open": rep["open"]})
        for r in rep["do_not_close"]:
            findings.append({"check": "pathcheck", "target": path, "rule": "pathcheck/do-not-close", "where": f"path {r['path']}",
                             "found": f"closing adds a {r['gap']} px edge, {r['gap_vs_usual']} times the usual segment",
                             "expected": "the open path left open; the fill built as its own shape", "fix": r["fix"]})
    verdict = "unknown" if (unknown or not ran) else ("clear" if not findings else "look")
    payload = {"format": "vqa-check/1", "verdict": verdict, "ran": ran, "unknown": unknown, "findings": findings,
               "not_checked": ([] if profile else ["census (no --profile given)"])
               + ["relations against a single reference (give that reference's profile)", "meaning of colour (no check exists)"]}
    if args.output:
        _core.write_json(payload, args.output)
    _print(payload)
    return {"clear": 0, "look": 1, "unknown": 2}[verdict]


def cmd_prove(args) -> int:
    try:
        payload = prove.run_prove(args.build, args.cuespec, out_dir=args.output,
                                  manifest_path=args.manifest)
    except (ValueError, OSError) as exc:
        # A bad cuespec or unreadable input is not a failed match: exit 2, so a gate reads unknown
        _print({"status": "error", "error": str(exc)})
        return 2
    summary = payload["summary"]
    _print({"summary": summary, "capture": payload["capture"]["status"],
            **({"artifacts": payload["artifacts"]} if "artifacts" in payload else {})})
    if summary["verdict"] != "matches":
        # One plain line last, so a gate that shows the tail names what failed
        failing = [c for c in payload["cues"] if c.get("status") in ("fail", "error")]
        named = "; ".join(
            f"cue {c['id']} {c['name']}: {c.get('value')} against {c.get('target')} ({c.get('tolerance')})"
            for c in failing[:3]
        )
        more = f"; and {len(failing) - 3} more" if len(failing) > 3 else ""
        reasons = ", ".join(summary.get("verdict_reasons") or []) or summary["verdict"]
        print(f"vqa prove: {summary['verdict']} — {reasons}" + (f". {named}{more}" if named else ""),
              file=sys.stderr)
    if summary["verdict"] == "fail":
        return 1
    if args.strict:
        ok, line = prove.strict_result(summary)
        if not ok:
            if line:
                print(line, file=sys.stderr)
            return 1
    return 0


def cmd_compare(args) -> int:
    payload = compare.compare_rank(args.reference, args.builds, out_dir=args.output)
    _print({"reference": payload["reference"], "ranking": payload["ranking"]})
    return 0


def cmd_motion(args) -> int:
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8")) if args.spec else {}
    payload = motion.analyze_motion(
        frames_dir=args.frames, video=args.video, spec=spec,
        out_dir=args.output, timestamps=args.timestamps,
    )
    _print(payload)
    failing = [v for v in payload["verdicts"] if v["status"] == "fail"]
    return 1 if failing else 0


def cmd_interact(args) -> int:
    payload = interact.run_interact(args.spec, out_dir=args.output)
    _print(payload)
    return 0 if payload["verdict"] == "pass" else 1


def cmd_mesh(args) -> int:
    payload = mesh.audit(args.asset)
    _print(payload)
    return 0 if payload["status"] == "pass" else 1


def cmd_geometry(args) -> int:
    payload = geometry.consistency(args.views, min_peak=args.min_peak, min_ssim=args.min_ssim)
    _print(payload)
    if payload["status"] == "error":
        return 2
    return 0 if payload["status"] == "pass" else 1


def cmd_judge(args) -> int:
    payload = judge.run_judge(args.spec, out_dir=args.output)
    _print(payload)
    if payload["verdict"] in ("yes",):
        return 0
    if payload["verdict"] in ("no", "split", "discarded"):
        return 1
    return 2


def cmd_score(args) -> int:
    result = trajectory.record_score(
        args.ledger, getattr(args, "from"), note=args.note or "",
        enforce=args.enforce, stall_limit=args.stall_limit,
    )
    _print(result)
    return 1 if result["enforce_fail"] else 0


def cmd_planted(args) -> int:
    try:
        report = plant.gate(args.reference, args.cuespec, rounds=args.rounds, seed=args.seed)
    except (OSError, ValueError) as exc:
        # A reference with too few UI-like regions, or unreadable input: unknown, never a pass
        print(f"vqa planted: can't decide — {exc}", file=sys.stderr)
        return 2
    if args.json:
        _print(report)
    for line in plant.gate_lines(report):
        print(line, file=sys.stderr)
    return 0 if report["verdict"] == "caught-all" else 1


def cmd_review_captures(args) -> int:
    try:
        report = review_captures.check(args.states)
    except ValueError as exc:
        print(f"vqa review-captures: can't decide — {exc}", file=sys.stderr)
        return 2
    if args.json:
        _print(report)
    print(f"vqa review-captures: {report['verdict']}, {report['checked']} capture(s) checked", file=sys.stderr)
    for line in report["problems"][:3]:
        print(line, file=sys.stderr)
    return 0 if report["verdict"] == "pass" else 1


def cmd_calibrate(args) -> int:
    report = calibrate.run_calibration(out_dir=args.output, keep_images=args.keep_images)
    extra = _composition_cases()
    if args.cases:
        # The intent gate's replay (intent-lock/1): one row per calibration case, with the run's own
        # folder taken out so two runs of the same engine print the same bytes.
        out = str(report["out_dir"])
        clean = lambda s: re.sub(r"vqa_calib_\w+", "<out>", str(s).replace(out, "<out>"))
        print(json.dumps({
            "format": "intent-cases/1",
            "tool": "vqa",
            "cases": [{"id": f"{r['detector']}/{r['case']}", "expect": r["expected"],
                       "observed": clean(r["observed"]), "detail": clean(r["detail"]), "ok": r["ok"],
                       # Cases an optional dependency decides: compared only where both sides ran them.
                       **({"env": True} if r["detector"] in ("ocr", "optional") else {})}
                      for r in report["rows"]] + extra,
        }, indent=1, sort_keys=True))
        return 0 if (report["verdict"] == "calibrated" and all(r["ok"] for r in extra)) else 1
    _print({
        "verdict": report["verdict"],
        "cases": f"{report['cases_ok']}/{report['cases_total']}",
        "per_detector": report["per_detector"],
        "misses": report["misses"],
        "composition_checks": f"{sum(1 for r in extra if r['ok'])}/{len(extra)}",
        "composition_misses": [r for r in extra if not r["ok"]],
        "out_dir": report["out_dir"],
    })
    return 0 if (report["verdict"] == "calibrated" and all(r["ok"] for r in extra)) else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="vqa", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="dependency and degradation report")

    p = sub.add_parser("capture", help="screenshot a URL to PNG + capture manifest")
    p.add_argument("url", nargs="?", help="http(s) URL of the surface to capture")
    p.add_argument("--output", "-o", help="PNG path; writes sibling .capture.json")
    p.add_argument("--viewport", default="1920x1080", help="WIDTHxHEIGHT CSS pixels")
    p.add_argument("--dpr", type=float, default=2.0)
    p.add_argument("--wait-ms", type=int, default=1000)
    p.add_argument("--full-page", action="store_true")
    p.add_argument("--no-reduced-motion", action="store_true",
                   help="do not request prefers-reduced-motion (still must declare frozen honestly)")
    p.add_argument("--assistance", choices=("off", "on", "unknown"), default="unknown",
                   help="whether extra agent rails (chunks/lint/MCP) were on during capture")
    p.add_argument("--renderer", help="optional renderer id for the manifest")
    p.add_argument("--theme", choices=("light", "dark"),
                   help="emulate prefers-color-scheme and record the theme")
    p.add_argument("--app", help="the app under review, for the manifest")
    p.add_argument("--build", help="the build under review (a commit, tag or version)")
    p.add_argument("--steps", help="JSON list (or @file) of steps that reach the state before the shot: "
                                   "hover, focus, press (mouse held: active), click, type+text, key, scroll, "
                                   "wait (ms), wait_for (selector)")
    p.add_argument("--state-id", help="the state's id in the review's inventory, for the manifest")
    p.add_argument("--state-kind", help="default, hover, focus, active, disabled, triggered, intermediate, ...")
    p.add_argument("--freeze", action="store_true", help="pause animations, transitions and the caret")
    p.add_argument("--self-test", action="store_true",
                   help="manifest write+verify only; no browser")

    p = sub.add_parser("verify-capture", help="validate capture manifest")
    p.add_argument("image")
    p.add_argument("--manifest")

    p = sub.add_parser("evidence", help="assemble a harness run's evidence folder")
    p.add_argument("out", help="the run's evidence folder (made if missing)")
    p.add_argument("captures", nargs="+",
                   help="PNGs from `vqa capture`; the first is the one proved")
    p.add_argument("--app")
    p.add_argument("--build")
    p.add_argument("--supported-widths", help="e.g. 375,1440 (default: the widths captured)")
    p.add_argument("--cuespec", help="copied in as cuespec.json")
    p.add_argument("--reference", help="the reference capture, copied in as reference.png (c4 plants in it)")

    p = sub.add_parser("perceive", help="pixel-derived structure inventory")
    p.add_argument("image")
    p.add_argument("--background", help="known background hex, e.g. '#000000'")
    p.add_argument("--output", help="write perceive.json + annotated png here")
    p.add_argument("--full", action="store_true", help="print full region list")

    p = sub.add_parser("census", help="composition census; family profile; check against a profile")
    p.add_argument("images", nargs="*")
    p.add_argument("--background", help="known background hex, e.g. '#000000'")
    p.add_argument("--profile-from", action="store_true",
                   help="treat the images as exemplars and write a profile to --output")
    p.add_argument("--name", help="profile name (default: the output file's stem)")
    p.add_argument("--against", help="a profile to check the image(s) against: exit 0 within, 1 outside")
    p.add_argument("--output", "-o", help="write the JSON here")
    p.add_argument("--layers", help="comma list of composition,detail,relations (default: the profile's own)")
    p.add_argument("--litmus", help="run a census-litmus/1 manifest: exit 0 holds, 1 fails, 2 unknown")
    p.add_argument("--self-test", action="store_true",
                   help="planted defects and clean variants on a synthetic scene")

    p = sub.add_parser("accents", help="accent patches with no peer: exit 0 clear, 1 look, 2 unknown")
    p.add_argument("images", nargs="*")
    p.add_argument("--self-test", action="store_true")

    p = sub.add_parser("balance", help="where the weight sits and where nothing sits: exit 0 clear, 1 look")
    p.add_argument("images", nargs="*")
    p.add_argument("--region", help="x0,y0,x1,y1 in image pixels: judge one block by itself")
    p.add_argument("--self-test", action="store_true")

    p = sub.add_parser("field", help="density, position and evenness of the whole surface: exit 0 clear, 1 look")
    p.add_argument("images", nargs="*")
    p.add_argument("--region", help="x0,y0,x1,y1 in image pixels: read one area as its own frame")
    p.add_argument("--profile", help="a census profile with field_bands: also report measures outside the family")
    p.add_argument("--self-test", action="store_true")

    p = sub.add_parser("rhythm", help="paired stacks that break at different places, one mark at two sizes: exit 0 clear, 1 look")
    p.add_argument("images", nargs="*")
    p.add_argument("--self-test", action="store_true")

    p = sub.add_parser("pathcheck", help="a straight run that was never in the drawing: exit 0 clear, 1 look")
    p.add_argument("file", nargs="?", help="an SVG file")
    p.add_argument("--d", help="path data to check directly")
    p.add_argument("--mode", choices=["closing", "built"], default="closing",
                   help="closing: source paths, before building (the guard). built: finished paths (noisy; look only)")
    p.add_argument("--self-test", action="store_true")

    p = sub.add_parser("check", help="one entry point for a design artefact: exit 0 clear, 1 findings, 2 unknown")
    p.add_argument("--image", action="append", help="a rendered export to check (repeatable)")
    p.add_argument("--svg-source", action="append", help="source vector paths, before they are built from (repeatable)")
    p.add_argument("--profile", help="a census profile to check each image against")
    p.add_argument("--layers", help="comma list of composition,detail,relations (default: the profile's own)")
    p.add_argument("--output", "-o", help="write the JSON here")
    p.add_argument("--self-test", action="store_true", help="every planted case of census, accents and pathcheck")

    p = sub.add_parser("prove", help="run a cuespec against a build capture")
    p.add_argument("build")
    p.add_argument("cuespec")
    p.add_argument("--output", help="write prove.json + prove.md here")
    p.add_argument("--manifest", help="explicit capture manifest path")
    p.add_argument("--strict", action="store_true",
                   help="exit 1 unless verdict is matches with no uncued residuals")

    p = sub.add_parser("compare", help="rank builds against a reference")
    p.add_argument("reference")
    p.add_argument("builds", nargs="+")
    p.add_argument("--output", help="write heatmaps/side-by-sides/rank json here")

    p = sub.add_parser("motion", help="analyze a frame sequence or video")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--frames", help="directory of ordered PNG frames")
    src.add_argument("--video", help="video file (requires ffmpeg)")
    p.add_argument("--spec", help="motionspec JSON with budgets")
    p.add_argument("--timestamps", help="frame-timestamp manifest JSON for vsync jank")
    p.add_argument("--output")

    p = sub.add_parser("interact", help="verify declared action-effects")
    p.add_argument("spec")
    p.add_argument("--output")

    p = sub.add_parser("mesh", help="audit a glTF/GLB asset (fail closed on Error)")
    p.add_argument("asset")

    p = sub.add_parser("geometry", help="geometric consistency across pinned views")
    p.add_argument("views", nargs="+", help=">=2 image paths (orbit or stereo)")
    p.add_argument("--min-peak", type=float, default=0.08)
    p.add_argument("--min-ssim", type=float, default=0.25)

    p = sub.add_parser("judge", help="cross-model VLM Spirit/Intent protocol")
    p.add_argument("spec")
    p.add_argument("--output")

    p = sub.add_parser("score", help="append a prove run to an improvement ledger")
    p.add_argument("--ledger", required=True)
    p.add_argument("--from", dest="from", required=True, help="prove.json path")
    p.add_argument("--note")
    p.add_argument("--enforce", action="store_true",
                   help="exit 1 on regression or coverage drop (loop gate)")
    p.add_argument("--stall-limit", type=int, default=3)

    p = sub.add_parser("planted", help="c4: plant defects in copies of the reference, prove each")
    p.add_argument("reference", help="the run's reference capture (it must pass its own cuespec)")
    p.add_argument("cuespec")
    p.add_argument("--rounds", type=int, default=3, help="fresh copies, each with 2-4 defects (default 3)")
    p.add_argument("--seed", type=int, help="replay one draw (tests only; a gate draws fresh)")
    # A gate keeps the output's last lines, so the plain lines come last and the JSON only on request
    p.add_argument("--json", action="store_true", help="also print the full report as JSON")

    p = sub.add_parser("review-captures", help="c7: a review's captures present, verified, intermediates part-way")
    p.add_argument("states", help="the review's states.json; captures resolve beside it")
    p.add_argument("--json", action="store_true", help="also print the full report as JSON")

    p = sub.add_parser("calibrate", help="self-test with planted defects")
    p.add_argument("--output", help="keep fixtures + report here (default: temp dir)")
    p.add_argument("--keep-images", action="store_true")
    p.add_argument("--cases", action="store_true",
                   help="print each case as JSON for the intent gate (intent-cases/1)")

    args = parser.parse_args(argv)
    handlers = {
        "doctor": cmd_doctor,
        "capture": cmd_capture,
        "verify-capture": cmd_verify_capture,
        "evidence": cmd_evidence,
        "perceive": cmd_perceive,
        "census": cmd_census,
        "accents": cmd_accents,
        "balance": cmd_balance,
        "field": cmd_field,
        "rhythm": cmd_rhythm,
        "check": cmd_check,
        "pathcheck": cmd_pathcheck,
        "prove": cmd_prove,
        "compare": cmd_compare,
        "motion": cmd_motion,
        "interact": cmd_interact,
        "mesh": cmd_mesh,
        "geometry": cmd_geometry,
        "judge": cmd_judge,
        "score": cmd_score,
        "planted": cmd_planted,
        "review-captures": cmd_review_captures,
        "calibrate": cmd_calibrate,
    }
    try:
        return handlers[args.cmd](args)
    except Exception as exc:  # noqa: BLE001
        # An engine crash is not a failed verdict: exit 2, so a gate reads unknown, never fail
        traceback.print_exc()
        print(f"vqa {args.cmd}: internal error — {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
