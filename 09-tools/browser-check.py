#!/usr/bin/env python3
"""browser-check.py — L3 measurement for the browser-engineering hub (lead-browser-engineer).

Two checks turn a browser's privacy and security promises into evidence:

  netlog-audit  Read a Chromium NetLog export (chrome://net-export, or --log-net-log=FILE) and list
                every host the browser contacted. Hosts on the vendor list (Google by default) are
                flagged. With --allow, every host NOT on the allowlist is flagged too. Proves
                "the browser never calls Google" and "no unexpected calls" for a recorded session.
  patch-lag     Days between an upstream Chromium security release and our matching release.
                Reads a CSV (version,upstream_date,our_date) and fails when any row exceeds --sla.
                A row with no our_date counts against today. This is the public "days behind
                upstream" number.

What this cannot prove: that a session you did not record made no calls, or that a patch is
correct. Record cold start, a browse, idle time and an update check (browser-fork-maintenance).

Usage:
  python3 09-tools/browser-check.py netlog-audit <netlog.json> [--allow hosts.txt] [--json]
  python3 09-tools/browser-check.py patch-lag <releases.csv> [--sla 14] [--today YYYY-MM-DD] [--json]
  python3 09-tools/browser-check.py --self-test

Exit: 0 pass · 1 a check failed · 2 usage or unreadable input. Stdlib only.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import statistics
import sys
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

# Registrable domains that mean "this is a Google service". A subdomain of any of these matches.
VENDOR_DOMAINS = (
    "google.com", "googleapis.com", "gstatic.com", "gvt1.com", "gvt2.com", "gvt3.com",
    "googleusercontent.com", "1e100.net", "google-analytics.com", "googletagmanager.com",
    "doubleclick.net", "googlesyndication.com", "googleadservices.com", "clients1.google.com",
    "chrome.com", "chromium.org", "withgoogle.com", "googlevideo.com", "ggpht.com",
)
# NetLog params keys that can carry a URL or host.
URL_KEYS = ("url", "original_url", "new_url", "location", "origin")
HOST_KEYS = ("host", "hostname", "host_port", "server", "proxy_server")


def _host_of(value: str) -> str:
    value = value.strip()
    if "://" in value:
        host = urlsplit(value).hostname or ""
    else:
        host = value.rsplit(":", 1)[0] if value.count(":") == 1 else value
    return host.strip("[]").lower().rstrip(".")


def _matches(host: str, domains) -> bool:
    return any(host == d or host.endswith("." + d) for d in domains)


def netlog_hosts(data: dict) -> set[str]:
    hosts: set[str] = set()
    for ev in data.get("events", []):
        params = ev.get("params") or {}
        for k in URL_KEYS + HOST_KEYS:
            v = params.get(k)
            if isinstance(v, str) and v:
                h = _host_of(v)
                if h and not h.startswith(("chrome", "about", "data")) and "." in h:
                    hosts.add(h)
    return hosts


def netlog_audit(path: Path, allow: Path | None, as_json: bool) -> int:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"netlog-audit: cannot read {path}: {exc}", file=sys.stderr)
        return 2
    allowed: list[str] = []
    if allow:
        allowed = [l.strip().lower() for l in allow.read_text().splitlines() if l.strip() and not l.startswith("#")]
    hosts = sorted(netlog_hosts(data))
    vendor = [h for h in hosts if _matches(h, VENDOR_DOMAINS)]
    unexpected = [h for h in hosts if allowed and not _matches(h, allowed) and h not in vendor]
    ok = not vendor and not unexpected
    if as_json:
        print(json.dumps({"hosts": hosts, "vendor": vendor, "unexpected": unexpected, "pass": ok}, indent=1))
    else:
        print(f"netlog-audit: {len(hosts)} host(s) contacted")
        for h in vendor:
            print(f"  FAIL vendor host: {h}")
        for h in unexpected:
            print(f"  FAIL not on allowlist: {h}")
        if not hosts:
            print("  note: no hosts found. Was the log recorded with network events (net-export, 'Include raw bytes' not needed)?")
        print("netlog-audit: PASS" if ok else "netlog-audit: FAIL")
    return 0 if ok else 1


def _d(s: str) -> date | None:
    s = (s or "").strip()
    return date.fromisoformat(s) if s else None


def patch_lag(path: Path, sla: int, today: date, as_json: bool) -> int:
    try:
        rows = list(csv.DictReader(path.read_text().splitlines()))
    except OSError as exc:
        print(f"patch-lag: cannot read {path}: {exc}", file=sys.stderr)
        return 2
    out = []
    try:
        for r in rows:
            up, ours = _d(r["upstream_date"]), _d(r.get("our_date", ""))
            if up is None:
                raise ValueError(f"{r.get('version')}: missing upstream_date")
            lag = ((ours or today) - up).days
            out.append({"version": r["version"], "lag_days": lag, "shipped": ours is not None, "over_sla": lag > sla})
    except (KeyError, ValueError) as exc:
        print(f"patch-lag: bad row ({exc}); columns are version,upstream_date,our_date", file=sys.stderr)
        return 2
    if not out:
        print("patch-lag: no rows", file=sys.stderr)
        return 2
    lags = [o["lag_days"] for o in out]
    summary = {"rows": out, "max": max(lags), "median": statistics.median(lags), "sla": sla,
               "pass": not any(o["over_sla"] for o in out)}
    if as_json:
        print(json.dumps(summary, indent=1))
    else:
        for o in out:
            state = "shipped" if o["shipped"] else "NOT SHIPPED (counted to today)"
            flag = "  FAIL" if o["over_sla"] else "  ok  "
            print(f"{flag} {o['version']}: {o['lag_days']} day(s) behind, {state}")
        print(f"patch-lag: median {summary['median']} · max {summary['max']} · SLA {sla} day(s) — "
              + ("PASS" if summary["pass"] else "FAIL"))
    return 0 if summary["pass"] else 1


def self_test() -> int:
    fails = 0

    def check(label: str, got, want) -> None:
        nonlocal fails
        if got != want:  # calls below run quietly; only failures print
            fails += 1
            print(f"FAIL {label}: got {got!r}, want {want!r}", file=sys.__stdout__)

    quiet = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        t = Path(tmp)
        log = {"events": [
            {"params": {"url": "https://update.example.org/check?x=1"}},
            {"params": {"host": "safebrowsing.googleapis.com:443"}},
            {"params": {"url": "chrome://newtab/"}},
            {"params": {"host_port": "relay.example.net:443"}},
        ]}
        (t / "n.json").write_text(json.dumps(log))
        check("hosts", sorted(netlog_hosts(log)), ["relay.example.net", "safebrowsing.googleapis.com", "update.example.org"])
        check("vendor fails", netlog_audit(t / "n.json", None, True), 1)
        clean = {"events": [{"params": {"url": "https://update.example.org/"}}, {"params": {"host": "relay.example.net"}}]}
        (t / "c.json").write_text(json.dumps(clean))
        (t / "allow.txt").write_text("# ours\nexample.org\n")
        check("clean no allowlist passes", netlog_audit(t / "c.json", None, True), 0)
        check("allowlist flags unexpected", netlog_audit(t / "c.json", t / "allow.txt", True), 1)
        check("unreadable", netlog_audit(t / "missing.json", None, True), 2)
        check("lookalike is not vendor", _matches("notgoogle.com", VENDOR_DOMAINS), False)
        (t / "r.csv").write_text("version,upstream_date,our_date\n156.0.1,2026-10-01,2026-10-04\n156.0.2,2026-10-20,\n")
        check("lag within sla", patch_lag(t / "r.csv", 14, date(2026, 10, 25), True), 0)
        check("unshipped counts to today", patch_lag(t / "r.csv", 3, date(2026, 10, 25), True), 1)
        (t / "bad.csv").write_text("version,upstream_date\n1,\n")
        check("bad row", patch_lag(t / "bad.csv", 14, date(2026, 10, 25), True), 2)
    print("browser-check self-test: " + ("PASS" if not fails else f"{fails} FAIL"))
    return 0 if not fails else 1


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    as_json = "--json" in argv
    args = [a for a in argv if a != "--json"]

    def opt(name: str, default=None):
        if name in args:
            i = args.index(name)
            if i + 1 < len(args):
                val = args[i + 1]
                del args[i:i + 2]
                return val
        return default

    if args[:1] == ["netlog-audit"]:
        allow = opt("--allow")
        if len(args) != 2:
            print(__doc__, file=sys.stderr)
            return 2
        return netlog_audit(Path(args[1]), Path(allow) if allow else None, as_json)
    if args[:1] == ["patch-lag"]:
        try:
            sla = int(opt("--sla", "14"))
            today = date.fromisoformat(opt("--today", date.today().isoformat()))
        except ValueError:
            print("patch-lag: --sla is a whole number of days and --today is YYYY-MM-DD", file=sys.stderr)
            return 2
        if len(args) != 2:
            print(__doc__, file=sys.stderr)
            return 2
        return patch_lag(Path(args[1]), sla, today, as_json)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
