#!/usr/bin/env python3
"""
plant.py — blind planted defects on a real capture, sealed until after the gate.

Kept apart from vqa.py on purpose: it never decides a check on its own. It is
in the engine's folder, so the Synapse gate's hash covers it (2026-10-26) and
an edit to it untrusts the engine like any other.

Subcommands:
  keys     once, at your own terminal: make the sealing certificate and the
           private key (under ~/.config/snds-workspace/control/, which agent
           sandboxes can't read)
  prepare  capture the reference from a repo's shipped surface, plant 2-4
           defects in a copy as the build, seal what was planted
  reveal   after the gate, at your own terminal: open the seal and score it
  seal-file   seal any file to the certificate (an owner's held-out notes); anyone may run it
  open-file   print a sealed file, at your own terminal

Exit codes: 0 ok / every defect caught · 1 a miss or false fire · 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SKILL_DIR))

from scripts import plant  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="plant", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("keys", help="make the sealing certificate and private key")
    p.add_argument("--cert", default=str(plant.DEFAULT_CERT))
    p.add_argument("--key", default=str(plant.DEFAULT_KEY))
    p.add_argument("--force", action="store_true", help="replace an existing pair")

    p = sub.add_parser("prepare", help="capture from the repo and plant a sealed build")
    p.add_argument("repo", help="the product repo; its shipped surface is captured")
    p.add_argument("out", help="input folder for the run, e.g. ~/Projects/vqa-trial/L4-input")
    p.add_argument("--viewport", default="1440x900", help="WIDTHxHEIGHT CSS pixels")
    p.add_argument("--dpr", type=float, default=1.0)
    p.add_argument("--theme", choices=("light", "dark"), default="dark")
    p.add_argument("--wait-ms", type=int, default=4000)
    p.add_argument("--url", help="override the surface the repo resolves to")
    p.add_argument("--build", help="override the build id (default: origin HEAD's commit)")
    p.add_argument("--cert", default=str(plant.DEFAULT_CERT))

    p = sub.add_parser("reveal", help="open the seal and score the run")
    p.add_argument("evidence", help="the gated run's evidence folder")
    p.add_argument("--sealed", required=True, help="planted.sealed from prepare")
    p.add_argument("--key", default=str(plant.DEFAULT_KEY))
    p.add_argument("--cert", default=str(plant.DEFAULT_CERT))

    p = sub.add_parser("seal-file", help="seal a file (held-out notes) to the certificate")
    p.add_argument("path")
    p.add_argument("--out", required=True, help="where the sealed file goes, e.g. held-out/round2.sealed")
    p.add_argument("--cert", default=str(plant.DEFAULT_CERT))

    p = sub.add_parser("open-file", help="print a sealed file, at your own terminal")
    p.add_argument("sealed")
    p.add_argument("--key", default=str(plant.DEFAULT_KEY))
    p.add_argument("--cert", default=str(plant.DEFAULT_CERT))

    args = parser.parse_args(argv)
    try:
        if args.cmd == "keys":
            print(json.dumps(plant.make_keys(Path(args.cert), Path(args.key), force=args.force), indent=2))
            return 0
        if args.cmd == "prepare":
            w, h = args.viewport.lower().split("x", 1)
            result = plant.prepare(args.repo, args.out, viewport={"width": int(w), "height": int(h)},
                                   dpr=args.dpr, theme=args.theme, wait_ms=args.wait_ms,
                                   url=args.url, build=args.build, cert=Path(args.cert))
            print(json.dumps(result, indent=2))
            return 0
        if args.cmd == "seal-file":
            print(plant.seal_file(args.path, args.out, cert=Path(args.cert)))
            return 0
        if args.cmd == "open-file":
            print(plant.open_file(args.sealed, key=Path(args.key), cert=Path(args.cert))["text"])
            return 0
        report = plant.reveal(args.evidence, args.sealed, key=Path(args.key), cert=Path(args.cert))
        print((Path(args.evidence).expanduser() / "planted-reveal.md").read_text(encoding="utf-8"))
        return 0 if report["verdict"] == "caught-all" else 1
    except (ValueError, RuntimeError, OSError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, indent=2))
        return 2


if __name__ == "__main__":
    sys.exit(main())
