#!/usr/bin/env python3
"""skill-lifecycle.py — activity scores, shelving, pickup refreshers, pins and the review list.

Sean, 2026-12-21: skills are never "dead". A skill that stops being used and stops being
meaningfully improved is *shelved*: it stays in the catalog and still triggers, but it is not
preloaded, and picking it up again starts a refresher. Spec: 02-shared-references/skill-lifecycle.md.
Settings: 02-shared-references/skill-lifecycle.json.

Mechanical first. The engine writes measurements only (counts, sizes, dates, scores); anything
that needs judgment is an agent's label or proposal, and a proposal reaches Sean only when the
fixed rubric scores it above the bar.

Files
  02-shared-references/skill-lifecycle.json   authored settings (thresholds, pins, rubric)
  06-context/skill-lifecycle-index.json       computed state per item (written by `index`)
  06-context/skill-usage/<device>.json        use days per item, one file per device (`usage`)
  06-context/skill-lifecycle-log.jsonl        append-only: labels, proposals, decisions, snoozes

Activity score (per item, at time t)
  score(t) = Σ uses   use_weight              · 0.5^((t - day)  / half_life_days)
           + Σ edits  edit_weight · significance · 0.5^((t - when) / half_life_days)
  One use counts once per day. An edit's significance is 0..1: the words of instructions that
  changed, ignoring frontmatter, the generated "## Related" block, formatting, and one-word typo
  fixes. A commit that touches more than bulk_commit_items items is a sweep and counts 0. An agent
  label (`label`) replaces the measured significance of that edit. Below shelve_below: shelved.
  Any use lifts the score by use_weight, so one use unshelves (use_weight >= shelve_below).

Usage
  skill-lifecycle.py usage [--device ID]           fold this device's route log into its usage file
  skill-lifecycle.py index [--check] [--json]      recompute states; --check: exit 1 if stale
  skill-lifecycle.py status [--state S] [--json]   scores and states now
  skill-lifecycle.py show <item> [--json]          one item: score, events, thresholds in force
  skill-lifecycle.py pickup <item> [--json]        refresher: what changed since its last use
  skill-lifecycle.py label --next [--limit N]      edits that want an agent's meaningful-edit label
  skill-lifecycle.py label --sha SHA --item X --meaningful yes|no [--significance F] --reason TEXT
  skill-lifecycle.py propose <proposal.json> [--json]   score a proposal: pause-and-ask (exit 3), queue, or hold
  skill-lifecycle.py inbox [--json]                proposals waiting on Sean
  skill-lifecycle.py decide --id P --accept|--decline [--note TEXT]
  skill-lifecycle.py snooze <item> [--days N]      no proposal cards for that item for N days
  skill-lifecycle.py flag <item> --why correction|check-failed [--note TEXT]   mark for review mid-session
  skill-lifecycle.py pins [--json] | pin <item> [--force] | unpin <item>
  skill-lifecycle.py review [--json]               CleanMyMac-style list: keep / merge / archive
  skill-lifecycle.py review --decide <item> keep|merge|archive [--note TEXT]
  skill-lifecycle.py notices [--json]              card lines for upkeep (labels, inbox, review)
  skill-lifecycle.py check                         validate settings, log and index shape
  skill-lifecycle.py --self-test

Stdlib only; Python 3.9+. A shallow clone has no edit history, so `index` refuses to write there.
"""

from __future__ import annotations

import argparse
import difflib
import glob
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
CONFIG_REL = "02-shared-references/skill-lifecycle.json"
INDEX_REL = "06-context/skill-lifecycle-index.json"
USAGE_DIR_REL = "06-context/skill-usage"
LOG_REL = "06-context/skill-lifecycle-log.jsonl"
REGISTRY_REL = "03-skills/skills.registry.json"
CAPS_REL = "02-shared-references/capability-registry.md"
STATES = ("active", "shelved")
KINDS = ("skill", "hub", "agent", "harness")
THRESHOLD_KEYS = {
    "half_life_days": (int, float), "shelve_below": (int, float), "use_weight": (int, float),
    "edit_weight": (int, float), "min_meaningful_words": (int,), "full_edit_words": (int,),
    "bulk_commit_items": (int,), "lookback_days": (int,), "review_shelved_days": (int,),
    "review_stale_days": (int,), "review_low_use_max": (int,), "review_keep_days": (int,),
    "label_window_days": (int,), "label_band": (list,),
}
SCOPE_ORDER = ("kind", "domain", "hub", "item")
LOG_KINDS = {"label", "proposal", "decision", "snooze", "review", "flag"}
FLAG_REASONS = ("correction", "check-failed", "other")
NULL_SHA = "0" * 40
WORD_RE = re.compile(r"\S+")
PATH_RE = re.compile(r"\b(0[0-9]-[\w./-]+\.(?:md|json|py|jsonl))\b")
PROPOSAL_ID_RE = re.compile(r"^[a-z0-9][a-z0-9.@:-]{2,120}$")


# ------------------------------------------------------------------ small helpers

def today() -> date:
    override = os.environ.get("SKILL_LIFECYCLE_TODAY")
    return date.fromisoformat(override) if override else datetime.now(timezone.utc).date()


def now_ts() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def d(s: str) -> date:
    return date.fromisoformat(s[:10])


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def write_json(path: Path, obj) -> bool:
    """Write only when the content changes. True when it wrote."""
    text = json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    try:
        if path.read_text(encoding="utf-8") == text:
            return False
    except OSError:
        pass
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


def git(root: Path, *args: str, timeout: float = 120, inp: Optional[bytes] = None) -> Tuple[int, bytes]:
    try:
        p = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=root, input=inp,
                           capture_output=True, timeout=timeout)
        return p.returncode, p.stdout
    except (OSError, subprocess.TimeoutExpired):
        return 1, b""


def est_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def config(root: Path) -> dict:
    return load_json(root / CONFIG_REL, {})


def read_log(root: Path) -> List[dict]:
    rows = []
    try:
        for line in (root / LOG_REL).read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    rows.append({"kind": "_bad", "raw": line[:80]})
    except OSError:
        pass
    return rows


def append_log(root: Path, row: dict) -> None:
    p = root / LOG_REL
    p.parent.mkdir(parents=True, exist_ok=True)
    row = {"ts": now_ts(), **row}
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def detect(root: Path) -> dict:
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    try:
        import profile_resolve as pr  # the one home for detect_surface / current_device
        det = pr.detect_surface(root=root)
        try:
            dev = str(pr.current_device(root=root).get("id") or "unknown")
        except Exception:  # noqa: BLE001
            dev = "unknown"
        return {"family": det.get("family") or "unknown", "device": dev}
    except Exception:  # noqa: BLE001
        return {"family": "unknown", "device": "unknown"}


# ------------------------------------------------------------------ items + thresholds

def catalog(root: Path, cfg: dict) -> Dict[str, dict]:
    """Every item the engine tracks: {id: {kind, domain, hub, paths, links, requires, tokens_path}}."""
    items: Dict[str, dict] = {}
    reg = load_json(root / REGISTRY_REL, {}).get("skills") or {}
    for name, rec in reg.items():
        tier = rec.get("tier")
        links = []
        for key in ("prerequisites", "related", "governed_by", "defers_to"):
            links.extend(x for x in rec.get(key) or [] if isinstance(x, str))
        if rec.get("hub"):
            links.append(rec["hub"])
        items[name] = {"kind": "hub" if tier in ("hub", "foundation") else "skill",
                       "domain": rec.get("domain") or "", "hub": rec.get("hub") or "",
                       "paths": [f"03-skills/{name}/"], "main": f"03-skills/{name}/SKILL.md",
                       "links": sorted(set(links) - {name}), "requires": list(rec.get("requires") or [])}
    spec = cfg.get("items") or {}
    for pattern in spec.get("agent_globs") or []:
        for p in sorted(glob.glob(str(root / pattern))):
            rel = Path(p).relative_to(root).as_posix()
            name = Path(p).stem
            items[f"agent:{name}"] = {"kind": "agent", "domain": "", "hub": "", "paths": [rel],
                                      "main": rel, "links": [name] if name in reg else [], "requires": []}
    for name, paths in (spec.get("harnesses") or {}).items():
        if isinstance(paths, list) and paths:
            items[f"harness:{name}"] = {"kind": "harness", "domain": "", "hub": "", "paths": list(paths),
                                        "main": paths[0], "links": [], "requires": []}
    return items


def thresholds_for(item_id: str, item: Optional[dict], cfg: dict) -> dict:
    """Cascade: global -> kind -> domain -> hub -> item. Overrides apply only when allowed."""
    th = cfg.get("thresholds") or {}
    out = dict(th.get("global") or {})
    if not th.get("allow_overrides") or not item:
        return out
    keys = {"kind": item.get("kind"), "domain": item.get("domain"), "hub": item.get("hub"), "item": item_id}
    rows = [r for r in th.get("overrides") or [] if isinstance(r, dict)]
    for level in SCOPE_ORDER:
        for r in rows:
            scope = str(r.get("scope") or "")
            if scope.split(":", 1)[0] == level and keys.get(level) and scope == f"{level}:{keys[level]}":
                out.update(r.get("values") or {})
    return out


def item_of_path(path: str, items: Dict[str, dict]) -> Optional[str]:
    if path.startswith("03-skills/"):
        parts = path.split("/")
        return parts[1] if len(parts) > 2 and parts[1] in items else None
    for iid, it in items.items():
        if it["kind"] in ("agent", "harness"):
            for p in it["paths"]:
                if path == p or (p.endswith("/") and path.startswith(p)):
                    return iid
    return None


# ------------------------------------------------------------------ meaningful-edit measure

def instructions(text: str, path: str) -> List[str]:
    """The words of instructions in a file: no frontmatter, no generated Related block, no
    formatting marks. Lowercased tokens of letters and digits."""
    if path.endswith(".md"):
        if text.startswith("---"):
            end = text.find("\n---", 3)
            if end != -1:
                text = text[end + 4:]
        m = re.search(r"^## Related\s*$", text, re.MULTILINE)
        if m:
            text = text[:m.start()]
    out = []
    for w in WORD_RE.findall(text):
        t = re.sub(r"[^0-9a-z]+", "", w.lower())
        if t:
            out.append(t)
    return out


def _typo(a: str, b: str) -> bool:
    if a == b:
        return True
    if abs(len(a) - len(b)) > 2:
        return False
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.8


def meaningful_words(old: List[str], new: List[str]) -> int:
    """Words of instructions that changed. One-for-one replacements that look like typo fixes
    don't count."""
    if old == new:
        return 0
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    n = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        if op == "replace" and (i2 - i1) == (j2 - j1):
            n += sum(0 if _typo(a, b) else 1 for a, b in zip(old[i1:i2], new[j1:j2]))
        else:
            n += max(i2 - i1, j2 - j1)
    return n


def significance(words: int, doc_words: int, th: dict) -> float:
    if words < int(th.get("min_meaningful_words", 12)):
        return 0.0
    full = max(float(th.get("full_edit_words", 150)), 0.1 * doc_words)
    return round(min(1.0, words / full), 3)


# ------------------------------------------------------------------ history (edits)

def is_shallow(root: Path) -> bool:
    rc, out = git(root, "rev-parse", "--is-shallow-repository")
    return rc == 0 and out.strip() == b"true"


def _read_blobs(root: Path, shas: List[str]) -> Dict[str, str]:
    want = [s for s in dict.fromkeys(shas) if s and s != NULL_SHA]
    if not want:
        return {}
    rc, out = git(root, "cat-file", "--batch", inp=("\n".join(want) + "\n").encode(), timeout=600)
    blobs: Dict[str, str] = {}
    i = 0
    while i < len(out):
        nl = out.index(b"\n", i)
        head = out[i:nl].decode()
        parts = head.split()
        if len(parts) < 3 or parts[1] == "missing":
            i = nl + 1
            continue
        size = int(parts[2])
        blobs[parts[0]] = out[nl + 1:nl + 1 + size].decode("utf-8", "replace")
        i = nl + 1 + size + 1
    return blobs


def cache_path() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "snds-workspace" / "skill-lifecycle-edits.json"


def edit_events(root: Path, items: Dict[str, dict], cfg: dict, since: date) -> List[dict]:
    """[{sha, date, item, words, doc_words, significance, files}] from git, oldest first."""
    pathspecs = sorted({p.rstrip("/") for it in items.values() for p in it["paths"]
                        if not p.startswith("03-skills/")} | {"03-skills"})
    rc, out = git(root, "log", "--raw", "--no-abbrev", "-M", "--no-merges", "--format=@@%H %cs",
                  f"--since={since.isoformat()}", "--", *pathspecs, timeout=600)
    if rc != 0:
        return []
    commits: List[dict] = []
    for line in out.decode("utf-8", "replace").splitlines():
        if line.startswith("@@"):
            sha, day = line[2:].split()
            commits.append({"sha": sha, "date": day, "files": []})
        elif line.startswith(":") and commits:
            meta, _, paths = line.partition("\t")
            f = meta.split()
            p = paths.split("\t")
            new_path = p[-1]
            if new_path.endswith("skills.registry.json") or not re.search(r"\.(md|json|py|jsonl)$", new_path):
                continue
            commits[-1]["files"].append({"old": f[2], "new": f[3], "path": new_path})
    cache = load_json(cache_path(), {})
    need = []
    for c in commits:
        for fl in c["files"]:
            if f"{fl['old']}:{fl['new']}" not in cache:
                need += [fl["old"], fl["new"]]
    blobs = _read_blobs(root, need)
    changed = False
    events: List[dict] = []
    for c in reversed(commits):
        per: Dict[str, dict] = {}
        for fl in c["files"]:
            iid = item_of_path(fl["path"], items)
            if iid is None:
                continue
            key = f"{fl['old']}:{fl['new']}"
            if key not in cache:
                old = instructions(blobs.get(fl["old"], ""), fl["path"])
                new = instructions(blobs.get(fl["new"], ""), fl["path"])
                cache[key] = [meaningful_words(old, new), len(new)]
                changed = True
            w, dw = cache[key]
            e = per.setdefault(iid, {"sha": c["sha"], "date": c["date"], "item": iid, "words": 0,
                                     "doc_words": 0, "files": []})
            e["words"] += w
            e["doc_words"] += dw
            e["files"].append(fl["path"])
        bulk = len(per) > int(((cfg.get("thresholds") or {}).get("global") or {}).get("bulk_commit_items", 25))
        for iid, e in per.items():
            th = thresholds_for(iid, items[iid], cfg)
            e["bulk"] = bulk
            e["significance"] = 0.0 if bulk else significance(e["words"], e["doc_words"], th)
            events.append(e)
    if changed:
        try:
            cp = cache_path()
            cp.parent.mkdir(parents=True, exist_ok=True)
            cp.write_text(json.dumps(cache), encoding="utf-8")
        except OSError:
            pass
    return events


def apply_labels(events: List[dict], log: List[dict]) -> None:
    labels = {(r.get("sha"), r.get("item")): r for r in log if r.get("kind") == "label"}
    for e in events:
        lab = labels.get((e["sha"], e["item"]))
        if lab:
            e["labeled"] = True
            e["significance"] = float(lab.get("significance", 1.0 if lab.get("meaningful") else 0.0)) \
                if lab.get("meaningful") else 0.0


# ------------------------------------------------------------------ usage (uses)

def route_log_rows(home: Optional[Path] = None) -> List[dict]:
    base = (home or Path.home()) / ".config" / "snds-workspace" / "telemetry" / "routes"
    rows = []
    for f in sorted(base.glob("*.jsonl")) if base.is_dir() else []:
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    return rows


def uses_from_routes(rows: List[dict]) -> Dict[str, set]:
    out: Dict[str, set] = {}
    for r in rows:
        day = str(r.get("ts") or "")[:10]
        if not re.match(r"\d{4}-\d{2}-\d{2}$", day):
            continue
        for t in r.get("targets") or []:
            m = re.match(r"03-skills/([\w-]+)/SKILL\.md$", str(t))
            if m:
                out.setdefault(m.group(1), set()).add(day)
    return out


def all_use_days(root: Path, home: Optional[Path] = None) -> Dict[str, set]:
    """Use days per item from every device's committed usage file plus this device's route log."""
    out: Dict[str, set] = {}
    for f in sorted((root / USAGE_DIR_REL).glob("*.json")):
        for iid, days in (load_json(f, {}).get("days") or {}).items():
            out.setdefault(iid, set()).update(days)
    for iid, days in uses_from_routes(route_log_rows(home)).items():
        out.setdefault(iid, set()).update(days)
    return out


def usage_since(root: Path, home: Optional[Path] = None) -> Optional[str]:
    """The first day any use data covers, or None when this checkout has none. Use counts start
    when the route log starts, so a criterion about low use waits until the data covers it."""
    firsts = [min(days) for f in (root / USAGE_DIR_REL).glob("*.json")
              for days in (load_json(f, {}).get("days") or {}).values() if days]
    firsts += [str(r.get("ts") or "")[:10] for r in route_log_rows(home)[:1]]
    firsts += [str(load_json(f, {}).get("since") or "") for f in (root / USAGE_DIR_REL).glob("*.json")]
    firsts = [x for x in firsts if re.match(r"\d{4}-\d{2}-\d{2}$", x)]
    return min(firsts) if firsts else None


def cmd_usage(args, root: Path) -> int:
    device = args.device or detect(root)["device"]
    if device in ("unknown", "cloud") and not args.device:
        print(f"usage: skipped, device is {device!r} (pass --device to name it)")
        return 0
    path = root / USAGE_DIR_REL / f"{device}.json"
    cur = load_json(path, {"device": device, "days": {}})
    days = {k: set(v) for k, v in (cur.get("days") or {}).items()}
    for iid, ds in uses_from_routes(route_log_rows()).items():
        days.setdefault(iid, set()).update(ds)
    keep = (today() - timedelta(days=int(config(root)["thresholds"]["global"]["lookback_days"]))).isoformat()
    rows = route_log_rows()
    first = min([str(cur.get("since") or "9999")] + [str(r.get("ts") or "")[:10] for r in rows[:1]])
    obj = {"device": device, "since": first if first != "9999" else today().isoformat(), "days": {k: sorted(x for x in v if x >= keep) for k, v in sorted(days.items())
                                      if any(x >= keep for x in v)}}
    wrote = write_json(path, obj)
    print(f"usage: {path.relative_to(root)} {'updated' if wrote else 'unchanged'} "
          f"({len(obj['days'])} items with use days)")
    return 0


# ------------------------------------------------------------------ scoring + states

def score_at(t: date, uses: List[str], edits: List[dict], th: dict) -> float:
    hl = float(th.get("half_life_days", 60))
    s = 0.0
    for u in uses:
        age = (t - d(u)).days
        if age >= 0:
            s += float(th.get("use_weight", 1.0)) * 0.5 ** (age / hl)
    for e in edits:
        age = (t - d(e["date"])).days
        if age >= 0:
            s += float(th.get("edit_weight", 2.0)) * e["significance"] * 0.5 ** (age / hl)
    return s


def timeline(uses: List[str], edits: List[dict], th: dict, t: date) -> dict:
    """Replay events to find the state now and the day it began. Scores only rise at events, so
    between events the crossing below the line has a closed form."""
    hl = float(th.get("half_life_days", 60))
    line = float(th.get("shelve_below", 0.5))
    days = sorted({u for u in uses} | {e["date"] for e in edits if e["significance"] > 0})
    state, since, prev_day = "shelved", None, None
    for day in days:
        if d(day) > t:
            break
        if prev_day is not None and state == "active":
            s_prev = score_at(d(prev_day), uses, edits, th)
            if s_prev > 0:
                cross = d(prev_day) + timedelta(days=math.floor(hl * math.log2(s_prev / line)) + 1)
                if cross <= d(day):
                    state, since = "shelved", cross.isoformat()
        if score_at(d(day), uses, edits, th) >= line and state != "active":
            state, since = "active", day
        prev_day = day
    if prev_day is not None and state == "active":
        s_prev = score_at(d(prev_day), uses, edits, th)
        cross = d(prev_day) + timedelta(days=math.floor(hl * math.log2(s_prev / line)) + 1)
        if cross <= t:
            state, since = "shelved", cross.isoformat()
    return {"state": state, "since": since}


def pinned(cfg: dict) -> List[str]:
    return [str(x) for x in (cfg.get("pins") or {}).get("items") or []]


def compute(root: Path, cfg: Optional[dict] = None, home: Optional[Path] = None,
            t: Optional[date] = None) -> Tuple[Dict[str, dict], Dict[str, dict], List[dict]]:
    """(items, per-item computed state, edit events)."""
    cfg = cfg or config(root)
    t = t or today()
    items = catalog(root, cfg)
    g = (cfg.get("thresholds") or {}).get("global") or {}
    since = t - timedelta(days=int(g.get("lookback_days", 730)))
    events = edit_events(root, items, cfg, since)
    log = read_log(root)
    apply_labels(events, log)
    uses = all_use_days(root, home)
    pins = set(pinned(cfg))
    by_item: Dict[str, List[dict]] = {}
    for e in events:
        by_item.setdefault(e["item"], []).append(e)
    out: Dict[str, dict] = {}
    for iid, it in items.items():
        th = thresholds_for(iid, it, cfg)
        u = sorted(x for x in uses.get(iid, set()) if x <= t.isoformat())
        ev = by_item.get(iid, [])
        tl = timeline(u, ev, th, t)
        meaningful = [e for e in ev if e["significance"] > 0]
        out[iid] = {
            "kind": it["kind"],
            "state": "active" if iid in pins else tl["state"],
            "state_since": tl["since"],
            "pinned": iid in pins,
            "score": round(score_at(t, u, ev, th), 3),
            "last_used": u[-1] if u else None,
            "last_meaningful_edit": meaningful[-1]["date"] if meaningful else None,
            "use_days": len(u),
        }
    return items, out, events


def index_doc(states: Dict[str, dict]) -> dict:
    """The committed index: states and dates only, so it changes when a state changes, not daily."""
    keep = ("kind", "state", "state_since", "pinned", "last_used", "last_meaningful_edit")
    return {"$comment": "Generated by 09-tools/skill-lifecycle.py index. Do not hand-edit. "
                        "Scores are computed on demand: skill-lifecycle.py status.",
            "schema": 1,
            "counts": {s: sum(1 for v in states.values() if v["state"] == s) for s in STATES},
            "items": {k: {f: v[f] for f in keep} for k, v in sorted(states.items())}}


def cmd_index(args, root: Path) -> int:
    if is_shallow(root):
        print("index: refused, this clone is shallow (no edit history). Run git fetch --unshallow.",
              file=sys.stderr)
        return 2
    if usage_since(root) is None and not args.allow_no_usage:
        print("index: refused, no use data here (no route log, no 06-context/skill-usage file). States "
              "from edits alone would shelve skills that are in use. Run it on a device with the route "
              "log, or pass --allow-no-usage.", file=sys.stderr)
        return 2
    _, states, _ = compute(root)
    doc = index_doc(states)
    if args.check:
        cur = load_json(root / INDEX_REL, None)
        stale = cur != doc
        print(f"index: {'stale' if stale else 'current'} ({doc['counts']})")
        return 1 if stale else 0
    wrote = write_json(root / INDEX_REL, doc)
    if args.json:
        print(json.dumps({"wrote": wrote, "counts": doc["counts"]}))
    else:
        print(f"index: {INDEX_REL} {'updated' if wrote else 'unchanged'} {doc['counts']}")
    return 0


def cmd_status(args, root: Path) -> int:
    _, states, _ = compute(root)
    rows = sorted(states.items(), key=lambda kv: (kv[1]["state"], kv[1]["score"]))
    since = usage_since(root)
    if not since and not args.json:
        print("note: no use data on this checkout, so these states come from edits alone.")
    if args.state:
        rows = [r for r in rows if r[1]["state"] == args.state]
    if args.json:
        print(json.dumps(dict(rows), indent=1))
        return 0
    print(f"{'item':44} {'state':8} {'score':>6}  last edit   last use")
    for iid, s in rows:
        print(f"{iid[:44]:44} {s['state']:8} {s['score']:6.2f}  {s['last_meaningful_edit'] or '-':10}  "
              f"{s['last_used'] or '-'}{'  (pinned)' if s['pinned'] else ''}")
    return 0


def cmd_show(args, root: Path) -> int:
    cfg = config(root)
    items, states, events = compute(root, cfg)
    if args.item not in items:
        print(f"show: unknown item {args.item!r}", file=sys.stderr)
        return 2
    out = {**states[args.item], "item": args.item,
           "thresholds": thresholds_for(args.item, items[args.item], cfg),
           "edits": [{k: e[k] for k in ("sha", "date", "words", "significance", "bulk")} | {"labeled": e.get("labeled", False)}
                     for e in events if e["item"] == args.item][-12:]}
    print(json.dumps(out, indent=1))
    return 0


# ------------------------------------------------------------------ pickup refresher

def changes_since(root: Path, paths: List[str], since: str) -> List[dict]:
    if not paths:
        return []
    rc, out = git(root, "log", "--no-merges", "--format=%H %cs %s", f"--since={since}", "--",
                  *[p.rstrip("/") for p in paths])
    if rc != 0:
        return []
    rows = []
    for line in out.decode("utf-8", "replace").splitlines()[:8]:
        sha, day, subj = (line.split(" ", 2) + ["", ""])[:3]
        rows.append({"sha": sha[:10], "date": day, "subject": subj[:100]})
    return rows


def pickup(root: Path, item_id: str, home: Optional[Path] = None) -> dict:
    cfg = config(root)
    items, states, events = compute(root, cfg, home)
    if item_id not in items:
        raise KeyError(item_id)
    it, st = items[item_id], states[item_id]
    t = today().isoformat()
    prior = sorted(x for x in all_use_days(root, home).get(item_id, set()) if x < t)
    baseline = prior[-1] if prior else (st["state_since"] or st["last_meaningful_edit"] or t)
    found: List[dict] = []
    own = [e for e in events if e["item"] == item_id and e["date"] > baseline and e["significance"] > 0]
    for e in own:
        found.append({"what": "its own text", "date": e["date"], "sha": e["sha"][:10],
                      "significance": e["significance"]})
    for link in it["links"]:
        for e in events:
            if e["item"] == link and e["date"] > baseline and e["significance"] > 0:
                found.append({"what": f"linked skill {link}", "date": e["date"], "sha": e["sha"][:10],
                              "significance": e["significance"]})
    for cap in it["requires"]:
        rc, out = git(root, "log", "--no-merges", "--format=%h %cs", f"--since={baseline}",
                      f"-G{re.escape(cap)}", "--", CAPS_REL)
        for line in out.decode().splitlines() if rc == 0 else []:
            h, day = line.split()
            found.append({"what": f"capability {cap} ({CAPS_REL})", "date": day, "sha": h})
    try:
        body = (root / it["main"]).read_text(encoding="utf-8")
    except OSError:
        body = ""
    refs = sorted({m for m in PATH_RE.findall(body) if not m.startswith("03-skills/")
                   and (root / m).exists()})[:20]
    for ref in refs:
        for c in changes_since(root, [ref], baseline)[:2]:
            found.append({"what": f"referenced file {ref}", "date": c["date"], "sha": c["sha"],
                          "subject": c["subject"]})
    found.sort(key=lambda r: r["date"], reverse=True)
    snoozed = snoozed_until(read_log(root), item_id)
    return {
        "item": item_id, "state": st["state"], "pickup_id": f"{item_id}@{t}",
        "last_use_before_today": prior[-1] if prior else None, "baseline": baseline,
        "changed": found[:25], "needs_refresher": bool(found) or st["state"] == "shelved",
        "proposals_snoozed_until": snoozed,
    }


def format_pickup(p: dict) -> str:
    lines = [f"# Pickup refresher: {p['item']} ({p['state']})",
             f"Last use before today: {p['last_use_before_today'] or 'none recorded'} · changes since {p['baseline']}",
             ""]
    if p["changed"]:
        lines.append("Changed since then (verify these before trusting the skill):")
        for c in p["changed"]:
            extra = f" · significance {c['significance']}" if "significance" in c else ""
            lines.append(f"- {c['date']} {c['what']} ({c['sha']}){extra}")
    else:
        lines.append("Nothing it relies on changed in the workspace since then.")
    lines += ["", "Refresher, in order:",
              "1. Read the skill, then each changed item above; note anything the skill now gets wrong.",
              "2. Check outside guidance the skill depends on (tool docs, standards) with a web search.",
              "3. If you found better guidance, write a proposal (kind: edit-skill, add-adjacent-skill, "
              "expert-agent or hub-spoke-merge) and run "
              f"`python3 09-tools/skill-lifecycle.py propose <file>` with pickup_id {p['pickup_id']}. "
              "Only a proposal above the rubric bar reaches Sean; don't ask him directly.",
              "4. Carry on with the task. The refresher must not block it."]
    if p["proposals_snoozed_until"]:
        lines.append(f"Proposals for this item are snoozed until {p['proposals_snoozed_until']}: skip step 3.")
    return "\n".join(lines)


def cmd_pickup(args, root: Path) -> int:
    try:
        p = pickup(root, args.item)
    except KeyError:
        print(f"pickup: unknown item {args.item!r}", file=sys.stderr)
        return 2
    print(json.dumps(p, indent=1) if args.json else format_pickup(p))
    return 0


# ------------------------------------------------------------------ agent labels

def pending_labels(root: Path, limit: int = 5) -> List[dict]:
    cfg = config(root)
    g = cfg["thresholds"]["global"]
    t = today()
    items, _, events = compute(root, cfg)
    lo, hi = (g.get("label_band") or [0.0, 0.6])[:2]
    window = (t - timedelta(days=int(g.get("label_window_days", 30)))).isoformat()
    out = []
    for e in reversed(events):
        if e["date"] < window or e.get("labeled") or e["words"] == 0:
            continue
        if not (lo <= e["significance"] <= hi) and not e["bulk"]:
            continue
        out.append({"sha": e["sha"], "item": e["item"], "date": e["date"], "words": e["words"],
                    "measured": e["significance"], "bulk": e["bulk"], "files": e["files"][:4]})
        if len(out) >= limit:
            break
    return out


def cmd_label(args, root: Path) -> int:
    if args.next:
        rows = pending_labels(root, args.limit)
        if args.json:
            print(json.dumps(rows, indent=1))
            return 0
        if not rows:
            print("label: no edits waiting for a label")
            return 0
        print("Edits that want a meaningful-edit label (judge the instructions, not wording):")
        for r in rows:
            print(f"- {r['item']} {r['sha'][:10]} {r['date']}: {r['words']} words changed, measured "
                  f"{r['measured']}{' (bulk sweep)' if r['bulk'] else ''}. See: git show {r['sha'][:10]} -- "
                  + " ".join(r["files"]))
        print("Then: skill-lifecycle.py label --sha SHA --item X --meaningful yes|no "
              "[--significance 0..1] --reason \"one line\"")
        return 0
    if not (args.sha and args.item and args.meaningful and args.reason):
        print("label: give --next, or --sha, --item, --meaningful and --reason", file=sys.stderr)
        return 2
    rc, out = git(root, "rev-parse", "--verify", f"{args.sha}^{{commit}}")
    if rc != 0:
        print(f"label: {args.sha} is not a commit here", file=sys.stderr)
        return 2
    sig = args.significance if args.significance is not None else (1.0 if args.meaningful == "yes" else 0.0)
    if not 0.0 <= sig <= 1.0:
        print("label: --significance must be 0..1", file=sys.stderr)
        return 2
    append_log(root, {"kind": "label", "sha": out.decode().strip(), "item": args.item,
                      "meaningful": args.meaningful == "yes", "significance": round(sig, 3),
                      "reason": args.reason[:200], **detect(root)})
    print(f"label: recorded for {args.item} @ {args.sha[:10]}")
    return 0


# ------------------------------------------------------------------ proposals

def snoozed_until(log: List[dict], item_id: str) -> Optional[str]:
    until = [r.get("until") for r in log if r.get("kind") == "snooze" and r.get("item") == item_id]
    best = max((u for u in until if u), default=None)
    return best if best and best >= today().isoformat() else None


def _trigger_overlap(triggers: List[str], root: Path, exclude: str) -> Tuple[float, str]:
    reg = load_json(root / REGISTRY_REL, {}).get("skills") or {}
    mine = {t.lower().strip() for t in triggers if t}
    if not mine:
        return 0.0, ""
    best, who = 0.0, ""
    for name, rec in reg.items():
        if name == exclude:
            continue
        theirs = {str(t).lower().strip() for t in rec.get("triggers") or []}
        if theirs:
            j = len(mine & theirs) / len(mine)
            if j > best:
                best, who = j, name
    return best, who


def score_proposal(p: dict, root: Path, cfg: dict) -> dict:
    """Validate and score. Returns {ok, errors, scores, total, notes}."""
    rub = cfg.get("proposals") or {}
    errors: List[str] = []
    notes: List[str] = []
    for key in ("item", "pickup_id", "kind", "title", "summary", "evidence", "scores"):
        if key not in p:
            errors.append(f"missing {key}")
    if errors:
        return {"ok": False, "errors": errors}
    if p["kind"] not in rub.get("kinds", []):
        errors.append(f"kind must be one of {rub.get('kinds')}")
    if p["kind"] == "move-to-reference" and not (isinstance(p.get("sections"), list) and p["sections"]):
        errors.append("a move-to-reference proposal lists sections: [{heading, to, when}]")
    if not str(p["pickup_id"]).startswith(f"{p['item']}@"):
        errors.append("pickup_id must come from `pickup` for the same item")
    sc = p.get("scores") or {}
    clean: Dict[str, int] = {}
    for dim in ("evidence", "gain", "effort", "overlap"):
        row = sc.get(dim)
        if not isinstance(row, dict) or not isinstance(row.get("score"), int) or not 0 <= row["score"] <= 3:
            errors.append(f"scores.{dim} must be {{score: 0-3, reason: text}}")
            continue
        if not str(row.get("reason") or "").strip():
            errors.append(f"scores.{dim}.reason is required")
        clean[dim] = row["score"]
    if errors:
        return {"ok": False, "errors": errors}
    ev = [e for e in p["evidence"] if isinstance(e, dict) and str(e.get("source") or "").strip()]
    primary = [e for e in ev if e.get("kind") == "primary"]
    for e in ev:
        src = str(e["source"])
        if not src.startswith("https://") and not (root / src).exists():
            notes.append(f"evidence source not found, ignored: {src[:80]}")
    ev = [e for e in ev if str(e["source"]).startswith("https://") or (root / str(e["source"])).exists()]
    primary = [e for e in ev if e.get("kind") == "primary"]
    cap = 0 if not ev else 1 if len(ev) == 1 else 3 if primary else 2
    if clean["evidence"] > cap:
        notes.append(f"evidence capped {clean['evidence']} -> {cap} ({len(ev)} sources, {len(primary)} primary)")
        clean["evidence"] = cap
    if clean["gain"] > clean["evidence"] + 1:
        notes.append(f"gain capped {clean['gain']} -> {clean['evidence'] + 1} (no bigger than the evidence allows)")
        clean["gain"] = clean["evidence"] + 1
    if p["kind"] in ("add-adjacent-skill", "expert-agent") and p.get("triggers"):
        ov, who = _trigger_overlap(list(p["triggers"]), root, p["item"])
        measured = 3 if ov >= 0.6 else 2 if ov >= 0.3 else 1 if ov > 0 else 0
        if measured > clean["overlap"]:
            notes.append(f"overlap raised {clean['overlap']} -> {measured} (triggers overlap {who} {ov:.0%})")
            clean["overlap"] = measured
    scope = 0
    sc_row = p.get("scope_of_change")
    if sc_row is not None:
        if not isinstance(sc_row, dict) or not isinstance(sc_row.get("score"), int) or not 0 <= sc_row["score"] <= 3 \
                or not str(sc_row.get("reason") or "").strip():
            return {"ok": False, "errors": ["scope_of_change must be {score: 0-3, reason: text}"]}
        scope = sc_row["score"]
        if scope > clean["evidence"]:
            notes.append(f"scope of change capped {scope} -> {clean['evidence']} (no bigger than the evidence allows)")
            scope = clean["evidence"]
    pause = rub.get("pause") or {}
    recent_from = (today() - timedelta(days=int(pause.get("recent_source_days", 180)))).isoformat()
    recent = []
    for e in ev:
        pub = str(e.get("published") or "")
        if str(e["source"]).startswith("https://") and re.match(r"\d{4}-\d{2}-\d{2}$", pub) \
                and recent_from <= pub <= today().isoformat():
            recent.append({"source": str(e["source"]), "published": pub, "note": str(e.get("note") or "")[:160]})
    recent.sort(key=lambda r: r["published"], reverse=True)
    w = rub.get("weights") or {}
    total = (w.get("evidence", 0.35) * clean["evidence"] / 3 + w.get("gain", 0.35) * clean["gain"] / 3
             + w.get("effort", 0.15) * (3 - clean["effort"]) / 3 + w.get("overlap", 0.15) * (3 - clean["overlap"]) / 3)
    return {"ok": True, "errors": [], "scores": clean, "total": round(total, 3), "notes": notes,
            "scope": scope, "recent_sources": recent}


def action_for(p: dict, res: dict, cfg: dict) -> Tuple[str, str]:
    """pause-and-ask | queue | hold, and why. Mid-work proposals that say the approach itself may
    be wrong pause the task, but only with recent outside sources to show Sean."""
    rub = cfg.get("proposals") or {}
    pause = rub.get("pause") or {}
    bar = float(rub.get("surface_at", 0.6))
    if res["total"] < bar:
        return "hold", f"below the bar {bar}"
    if p.get("phase", "wrap-up") == "mid-work" and res["scope"] >= int(pause.get("scope_at", 2)):
        if len(res["recent_sources"]) >= int(pause.get("min_recent_sources", 1)):
            return "pause-and-ask", f"scope of change {res['scope']}/3 mid-work"
        return "queue", (f"scope of change {res['scope']}/3, but no source published in the last "
                         f"{pause.get('recent_source_days', 180)} days, so it waits for wrap-up")
    return "queue", "shown when the task wraps up"


def proposal_rows(log: List[dict]) -> Dict[str, dict]:
    props = {r["id"]: dict(r) for r in log if r.get("kind") == "proposal" and r.get("id")}
    for r in log:
        if r.get("kind") == "decision" and r.get("id") in props:
            props[r["id"]]["decided"] = r.get("decision")
    return props


def cmd_propose(args, root: Path) -> int:
    cfg = config(root)
    p = load_json(Path(args.file), None)
    if not isinstance(p, dict):
        print("propose: the file is not a JSON object", file=sys.stderr)
        return 2
    items = catalog(root, cfg)
    if p.get("item") not in items:
        print(f"propose: unknown item {p.get('item')!r}", file=sys.stderr)
        return 2
    res = score_proposal(p, root, cfg)
    if not res["ok"]:
        print("propose: rejected — " + "; ".join(res["errors"]), file=sys.stderr)
        return 2
    log = read_log(root)
    rub = cfg.get("proposals") or {}
    action, why = action_for(p, res, cfg)
    status = "held" if action == "hold" else "surfaced"
    if status == "surfaced" and snoozed_until(log, p["item"]):
        status, action, why = "held", "hold", f"snoozed until {snoozed_until(log, p['item'])}"
    same = [r for r in proposal_rows(log).values()
            if r.get("pickup_id") == p["pickup_id"] and r.get("status") == "surfaced"]
    if status == "surfaced" and len(same) >= int(rub.get("max_cards_per_pickup", 1)):
        top = max(same, key=lambda r: r.get("total", 0))
        if res["total"] <= top.get("total", 0):
            status, action, why = "held", "hold", f"{top['id']} already surfaced for this pickup and scores higher"
        else:
            append_log(root, {"kind": "decision", "id": top["id"], "decision": "superseded", "by": "engine"})
    pid = f"{p['pickup_id']}#{sum(1 for r in log if r.get('kind') == 'proposal' and r.get('pickup_id') == p['pickup_id']) + 1}"
    pid = re.sub(r"[^a-z0-9.@:#-]", "-", pid.lower())
    append_log(root, {"kind": "proposal", "id": pid, "item": p["item"], "pickup_id": p["pickup_id"],
                      "type": p["kind"], "title": str(p["title"])[:120], "summary": str(p["summary"])[:600],
                      "evidence": [str(e.get("source"))[:200] for e in p["evidence"] if isinstance(e, dict)][:8],
                      "targets": [str(x) for x in p.get("targets") or []][:8],
                      "sections": [{k: str(x.get(k) or "")[:200] for k in ("heading", "to", "when")}
                                   for x in p.get("sections") or [] if isinstance(x, dict)][:20],
                      "keep_rules_ok": [str(x)[:200] for x in p.get("keep_rules_ok") or []][:20],
                      "scores": res["scores"], "total": res["total"], "status": status, "why": why,
                      "action": action, "phase": p.get("phase", "wrap-up"), "scope": res["scope"],
                      "recent_sources": res["recent_sources"][:5],
                      "notes": res["notes"], **detect(root)})
    out = {"id": pid, "status": status, "action": action, "total": res["total"], "scores": res["scores"],
           "scope": res["scope"], "why": why, "notes": res["notes"], "recent_sources": res["recent_sources"][:5]}
    if args.json:
        print(json.dumps(out, indent=1))
    else:
        print(f"propose: {pid} {action} (score {res['total']}, scope {res['scope']}/3) — {why}"
              + "".join(f"\n  note: {n}" for n in res["notes"]))
        if action == "pause-and-ask":
            print("PAUSE: stop the task before more effort goes in. Ask Sean whether to switch approach, "
                  "and give him these recent sources:")
            for r in res["recent_sources"][:5]:
                print(f"  - {r['published']} {r['source']}" + (f" — {r['note']}" if r["note"] else ""))
    return 3 if action == "pause-and-ask" else 0


def inbox(root: Path) -> List[dict]:
    return [r for r in proposal_rows(read_log(root)).values() if r.get("status") == "surfaced" and not r.get("decided")]


def cmd_inbox(args, root: Path) -> int:
    rows = inbox(root)
    if args.json:
        print(json.dumps(rows, indent=1))
        return 0
    if not rows:
        print("inbox: nothing waiting")
        return 0
    for r in rows:
        print(f"- {r['id']} [{r['type']}] {r['title']} (score {r['total']})\n    {r['summary'][:200]}")
    print("Decide: skill-lifecycle.py decide --id ID --accept|--decline")
    return 0


def cmd_decide(args, root: Path) -> int:
    props = proposal_rows(read_log(root))
    if args.id not in props:
        print(f"decide: unknown proposal {args.id!r}", file=sys.stderr)
        return 2
    append_log(root, {"kind": "decision", "id": args.id, "decision": "accepted" if args.accept else "declined",
                      "note": (args.note or "")[:200], "by": "sean"})
    print(f"decide: {args.id} {'accepted' if args.accept else 'declined'}")
    return 0


def cmd_flag(args, root: Path) -> int:
    if args.item not in catalog(root, config(root)):
        print(f"flag: unknown item {args.item!r}", file=sys.stderr)
        return 2
    append_log(root, {"kind": "flag", "item": args.item, "reason": args.why, "note": (args.note or "")[:200],
                      **detect(root)})
    print(f"flag: {args.item} marked for review ({args.why})")
    return 0


def recent_flags(log: List[dict], days: int = 90) -> Dict[str, List[dict]]:
    since = (today() - timedelta(days=days)).isoformat()
    out: Dict[str, List[dict]] = {}
    for r in log:
        if r.get("kind") == "flag" and str(r.get("ts") or "")[:10] >= since:
            out.setdefault(r["item"], []).append(r)
    return out


def cmd_snooze(args, root: Path) -> int:
    cfg = config(root)
    if args.item not in catalog(root, cfg):
        print(f"snooze: unknown item {args.item!r}", file=sys.stderr)
        return 2
    days = args.days or int((cfg.get("proposals") or {}).get("default_snooze_days", 30))
    until = (today() + timedelta(days=days)).isoformat()
    append_log(root, {"kind": "snooze", "item": args.item, "until": until})
    print(f"snooze: no proposal cards for {args.item} until {until}")
    return 0


# ------------------------------------------------------------------ pins

def pin_cost(root: Path, item_id: str, items: Dict[str, dict], already: set) -> int:
    """Tokens a pin preloads. A hub pin loads the hub's own file (spokes load when needed); a
    single skill loads its hard chain (hub and prerequisites first). Files other pins already
    load are free."""
    reg = load_json(root / REGISTRY_REL, {})
    chain = (reg.get("load_chains") or {}).get(item_id) or [item_id]
    it = items[item_id]
    files = [it["main"]] if it["kind"] in ("hub", "agent", "harness") else \
        [items[n]["main"] for n in chain if n in items]
    total = 0
    for f in files:
        if f in already:
            continue
        already.add(f)
        try:
            total += est_tokens((root / f).read_text(encoding="utf-8"))
        except OSError:
            pass
    return total


def pins_report(root: Path, cfg: dict, extra: Optional[str] = None) -> dict:
    items = catalog(root, cfg)
    names = pinned(cfg) + ([extra] if extra and extra not in pinned(cfg) else [])
    seen: set = set()
    rows = [{"item": n, "kind": items[n]["kind"], "tokens": pin_cost(root, n, items, seen)}
            for n in names if n in items]
    budget = int((cfg.get("pins") or {}).get("budget_tokens", 12000))
    used = sum(r["tokens"] for r in rows)
    for r in rows:
        r["share"] = round(r["tokens"] / budget, 3) if budget else 0
    return {"budget_tokens": budget, "used_tokens": used, "share": round(used / budget, 3) if budget else 0, "pins": rows}


def cmd_pins(args, root: Path) -> int:
    rep = pins_report(root, config(root))
    if args.json:
        print(json.dumps(rep, indent=1))
        return 0
    print(f"Pins use {rep['share']:.0%} of the {rep['budget_tokens']}-token budget ({rep['used_tokens']} tokens).")
    for r in rep["pins"]:
        print(f"- {r['item']} [{r['kind']}] {r['tokens']} tokens ({r['share']:.0%})")
    return 0


def _save_pins(root: Path, cfg: dict, names: List[str]) -> None:
    raw = load_json(root / CONFIG_REL, {})
    raw.setdefault("pins", {})["items"] = names
    (root / CONFIG_REL).write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def cmd_pin(args, root: Path) -> int:
    cfg = config(root)
    items = catalog(root, cfg)
    if args.item not in items:
        print(f"pin: unknown item {args.item!r}", file=sys.stderr)
        return 2
    rep = pins_report(root, cfg, args.item)
    row = next(r for r in rep["pins"] if r["item"] == args.item)
    msg = (f"pin {args.item}: {row['tokens']} tokens ({row['share']:.0%} of the budget); "
           f"pins would use {rep['share']:.0%} in all.")
    hub = items[args.item].get("hub")
    if items[args.item]["kind"] == "skill" and hub:
        msg += f" Pinning its hub {hub} instead keeps the hub's spokes one step away for less."
    if rep["share"] > 1 and not args.force:
        print(msg + " Over budget: unpin something, or pass --force.", file=sys.stderr)
        return 1
    if args.item not in pinned(cfg):
        _save_pins(root, cfg, pinned(cfg) + [args.item])
    print(msg)
    return 0


def cmd_unpin(args, root: Path) -> int:
    cfg = config(root)
    if args.item not in pinned(cfg):
        print(f"unpin: {args.item} is not pinned")
        return 0
    _save_pins(root, cfg, [x for x in pinned(cfg) if x != args.item])
    print(f"unpin: {args.item}")
    return 0


# ------------------------------------------------------------------ review list

def review_list(root: Path, home: Optional[Path] = None) -> List[dict]:
    cfg = config(root)
    t = today()
    items, states, _ = compute(root, cfg, home)
    uses = all_use_days(root, home)
    covered_from = usage_since(root, home)
    log = read_log(root)
    kept = {}
    for r in log:
        if r.get("kind") == "review" and r.get("action") == "keep":
            kept[r.get("item")] = r.get("until") or ""
    out = []
    for iid, st in states.items():
        if st["pinned"] or (kept.get(iid, "") >= t.isoformat() and iid not in recent_flags(log)):
            continue
        th = thresholds_for(iid, items[iid], cfg)
        why = []
        if st["state"] == "shelved" and st["state_since"] and \
                (t - d(st["state_since"])).days >= int(th["review_shelved_days"]):
            why.append(f"shelved since {st['state_since']}")
        stale_from = (t - timedelta(days=int(th["review_stale_days"]))).isoformat()
        recent_uses = sum(1 for u in uses.get(iid, set()) if u >= stale_from)
        last_edit = st["last_meaningful_edit"]
        if covered_from and covered_from <= stale_from and (last_edit is None or last_edit < stale_from) \
                and recent_uses <= int(th["review_low_use_max"]):
            why.append(f"no meaningful change since {last_edit or 'before the history starts'} and "
                       f"{recent_uses} use day(s) in {th['review_stale_days']} days")
        flags = recent_flags(log).get(iid, [])
        if flags:
            why.append(f"{len(flags)} flag(s) in 90 days ({', '.join(sorted({f['reason'] for f in flags}))})")
        if why:
            out.append({"item": iid, "kind": st["kind"], "state": st["state"], "why": "; ".join(why)})
    return sorted(out, key=lambda r: (r["state"] != "shelved", r["item"]))


def cmd_review(args, root: Path) -> int:
    if args.decide:
        iid, action = args.decide
        cfg = config(root)
        if iid not in catalog(root, cfg) or action not in ("keep", "merge", "archive"):
            print("review: --decide <item> keep|merge|archive", file=sys.stderr)
            return 2
        row = {"kind": "review", "item": iid, "action": action, "note": (args.note or "")[:200], "by": "sean"}
        if action == "keep":
            row["until"] = (today() + timedelta(days=int(cfg["thresholds"]["global"]["review_keep_days"]))).isoformat()
        append_log(root, row)
        follow = {"keep": "hidden from the review list until " + row.get("until", ""),
                  "merge": "an agent drafts the hub-and-spoke plan as a proposal (kind hub-spoke-merge)",
                  "archive": "an agent archives it per the mutation policy: move to _archive/ with an "
                             "ARCHIVE-LOG.md entry and tombstone, then rebuild. Nothing is deleted."}[action]
        print(f"review: {iid} → {action}; {follow}")
        return 0
    rows = review_list(root)
    if args.json:
        print(json.dumps(rows, indent=1))
        return 0
    if not rows:
        print("review: nothing to review")
        return 0
    print(f"{len(rows)} item(s) to review. For each: keep, merge into a hub, or archive.")
    for r in rows:
        print(f"- {r['item']} [{r['kind']}, {r['state']}]: {r['why']}")
    print("Decide: skill-lifecycle.py review --decide <item> keep|merge|archive")
    return 0


# ------------------------------------------------------------------ notices + check

def notices(root: Path) -> List[str]:
    out = []
    n_in = len(inbox(root))
    if n_in:
        out.append(f"{n_in} skill proposal(s) wait for your call: python3 09-tools/skill-lifecycle.py inbox.")
    try:
        n_lab = len(pending_labels(root, 50))
    except Exception:  # noqa: BLE001
        n_lab = 0
    if n_lab:
        out.append(f"{n_lab} recent skill edit(s) want a meaningful-edit label. Next agent: run "
                   "python3 09-tools/skill-lifecycle.py label --next.")
    try:
        n_rev = len(review_list(root))
    except Exception:  # noqa: BLE001
        n_rev = 0
    if n_rev:
        out.append(f"{n_rev} skill(s) are due for a keep, merge or archive review: "
                   "python3 09-tools/skill-lifecycle.py review.")
    return out


def check(root: Path) -> List[str]:
    errs: List[str] = []
    cfg = load_json(root / CONFIG_REL, None)
    if not isinstance(cfg, dict):
        return [f"{CONFIG_REL}: missing or not JSON"]
    th = cfg.get("thresholds") or {}
    g = th.get("global") or {}
    for k, types in THRESHOLD_KEYS.items():
        if k not in g:
            errs.append(f"thresholds.global.{k} missing")
        elif not isinstance(g[k], types) or isinstance(g[k], bool):
            errs.append(f"thresholds.global.{k} has the wrong type")
    extra = set(g) - set(THRESHOLD_KEYS)
    if extra:
        errs.append(f"thresholds.global has unknown keys {sorted(extra)}")
    if g.get("use_weight", 1) < g.get("shelve_below", 0.5):
        errs.append("use_weight must be >= shelve_below so one use unshelves")
    for i, r in enumerate(th.get("overrides") or []):
        scope = str((r or {}).get("scope") or "")
        if scope.split(":", 1)[0] not in SCOPE_ORDER or ":" not in scope:
            errs.append(f"overrides[{i}].scope must be kind:|domain:|hub:|item:<name>")
        bad = set((r or {}).get("values") or {}) - set(THRESHOLD_KEYS)
        if bad:
            errs.append(f"overrides[{i}].values has unknown keys {sorted(bad)}")
    items = catalog(root, cfg)
    for p in pinned(cfg):
        if p not in items:
            errs.append(f"pins.items: unknown item {p}")
    rub = cfg.get("proposals") or {}
    if abs(sum((rub.get("weights") or {}).values()) - 1.0) > 1e-6:
        errs.append("proposals.weights must sum to 1")
    for n, r in enumerate(read_log(root), 1):
        if r.get("kind") not in LOG_KINDS:
            errs.append(f"{LOG_REL}:{n}: unknown kind {r.get('kind')!r}")
    idx = load_json(root / INDEX_REL, None)
    if idx is not None:
        for k, v in (idx.get("items") or {}).items():
            if v.get("state") not in STATES:
                errs.append(f"{INDEX_REL}: {k} has state {v.get('state')!r}")
    return errs


def cmd_check(args, root: Path) -> int:
    errs = check(root)
    for e in errs:
        print(f"FAIL {e}")
    print(f"skill-lifecycle check: {'ok' if not errs else str(len(errs)) + ' problem(s)'}")
    return 1 if errs else 0


def cmd_notices(args, root: Path) -> int:
    rows = notices(root)
    print(json.dumps({"notices": rows}) if args.json else "\n".join(rows) or "(no notices)")
    return 0


# ------------------------------------------------------------------ self-test

def self_test() -> int:
    fails: List[str] = []

    def ok(name: str, cond: bool, detail: str = "") -> None:
        print(f"{'ok  ' if cond else 'FAIL'} {name}" + ("" if cond else f" — {detail}"))
        if not cond:
            fails.append(name)

    th = {"half_life_days": 60, "shelve_below": 0.5, "use_weight": 1.0, "edit_weight": 2.0,
          "min_meaningful_words": 12, "full_edit_words": 150}
    a = instructions("---\nname: x\ndescription: y\n---\n# Title\nUse **tokens** for color.\n## Related\n- [[z]]\n", "a/SKILL.md")
    ok("frontmatter, formatting and Related block are not instructions", a == ["title", "use", "tokens", "for", "color"], str(a))
    ok("a typo fix is not meaningful", meaningful_words("use the colr tokens".split(), "use the color tokens".split()) == 0)
    ok("a new sentence is meaningful", meaningful_words("a b c".split(), "a b c always check contrast first".split()) == 4)
    ok("small edits count 0", significance(5, 1000, th) == 0.0)
    ok("big edits cap at 1", significance(900, 1000, th) == 1.0)
    t = date(2026, 12, 21)
    ok("one use today scores the use weight", abs(score_at(t, ["2026-12-21"], [], th) - 1.0) < 1e-9)
    ok("one half-life halves it", abs(score_at(t, ["2026-10-22"], [], th) - 0.5) < 1e-9)
    tl = timeline(["2026-01-01"], [], th, t)
    ok("an old single use is shelved, since one half-life later", tl == {"state": "shelved", "since": "2026-03-03"}, str(tl))
    tl = timeline(["2026-01-01", "2026-12-20"], [], th, t)
    ok("one use unshelves", tl == {"state": "active", "since": "2026-12-20"}, str(tl))
    edits = [{"date": "2026-10-01", "significance": 1.0}]
    tl = timeline([], edits, th, t)
    ok("a full rewrite keeps it active two half-lives", tl["state"] == "active", str(tl))
    ok("a sweep or typo edit (significance 0) never activates",
       timeline([], [{"date": "2026-12-20", "significance": 0.0}], th, t)["state"] == "shelved")
    cfg = {"thresholds": {"global": {"half_life_days": 60}, "allow_overrides": True, "overrides": [
        {"scope": "domain:ai", "values": {"half_life_days": 30}},
        {"scope": "kind:skill", "values": {"half_life_days": 90}},
        {"scope": "item:x", "values": {"half_life_days": 10}}]}}
    it = {"kind": "skill", "domain": "ai", "hub": ""}
    ok("cascade: domain beats kind", thresholds_for("y", it, cfg)["half_life_days"] == 30)
    ok("cascade: item beats domain", thresholds_for("x", it, cfg)["half_life_days"] == 10)
    cfg["thresholds"]["allow_overrides"] = False
    ok("cascade: off means global only", thresholds_for("x", it, cfg)["half_life_days"] == 60)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}

        def commit(msg: str, when: str) -> None:
            e = {**env, "GIT_AUTHOR_DATE": when + "T12:00:00Z", "GIT_COMMITTER_DATE": when + "T12:00:00Z"}
            subprocess.run(["git", "add", "-A"], cwd=root, env=e, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-qm", msg], cwd=root, env=e, check=True, capture_output=True)

        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        (root / "02-shared-references").mkdir()
        real = load_json(ROOT / CONFIG_REL, {})
        real["items"] = {"agent_globs": [], "harnesses": {}}
        real["pins"]["items"] = []
        (root / CONFIG_REL).write_text(json.dumps(real), encoding="utf-8")
        reg = {"skills": {"alpha": {"tier": "hub", "triggers": ["alpha work"], "related": ["beta"]},
                          "beta": {"tier": "spoke", "hub": "alpha", "triggers": ["beta work"]}},
               "load_chains": {"alpha": ["alpha"], "beta": ["alpha", "beta"]}}
        (root / "03-skills" / "alpha").mkdir(parents=True)
        (root / "03-skills" / "beta").mkdir(parents=True)
        (root / REGISTRY_REL).write_text(json.dumps(reg), encoding="utf-8")
        words = " ".join(f"word{i}" for i in range(200))
        (root / "03-skills/alpha/SKILL.md").write_text(f"---\nname: alpha\n---\n{words}\n", encoding="utf-8")
        (root / "03-skills/beta/SKILL.md").write_text(f"---\nname: beta\n---\n{words}\n", encoding="utf-8")
        commit("create", "2025-06-01")
        (root / "03-skills/beta/SKILL.md").write_text(
            f"---\nname: beta\n---\n{words} " + " ".join(f"new{i}" for i in range(160)) + "\n", encoding="utf-8")
        commit("rewrite beta", "2026-12-01")
        os.environ["SKILL_LIFECYCLE_TODAY"] = "2026-12-21"
        old_cache = os.environ.get("XDG_CACHE_HOME")
        os.environ["XDG_CACHE_HOME"] = str(root / ".cache")
        try:
            home = root / "home"
            items, states, events = compute(root, home=home)
            ok("history: an untouched skill is shelved", states["alpha"]["state"] == "shelved", str(states["alpha"]))
            ok("history: a recently rewritten skill is active", states["beta"]["state"] == "active", str(states["beta"]))
            ok("history: two creates and one rewrite", len(events) == 3, str(events))
            routes = home / ".config/snds-workspace/telemetry/routes"
            routes.mkdir(parents=True)
            (routes / "2026-12.jsonl").write_text(json.dumps(
                {"ts": "2026-11-15T10:00:00Z", "targets": ["03-skills/alpha/SKILL.md"]}) + "\n", encoding="utf-8")
            _, states, _ = compute(root, home=home)
            ok("route log: a use unshelves", states["alpha"]["state"] == "active", str(states["alpha"]))
            os.environ["SKILL_LIFECYCLE_TODAY"] = "2026-12-22"
            p = pickup(root, "alpha", home=home)
            ok("pickup: names the linked skill that changed since the last use",
               any(c["what"] == "linked skill beta" for c in p["changed"]), str(p))
            p = pickup(root, "beta", home=home)
            ok("pickup: an id per item and day", p["pickup_id"] == "beta@2026-12-22", p["pickup_id"])
            cfgx = config(root)
            good = {"item": "beta", "pickup_id": p["pickup_id"], "kind": "edit-skill", "title": "t", "summary": "s",
                    "evidence": [{"source": "https://example.com/a", "kind": "primary"},
                                 {"source": "https://example.com/b", "kind": "secondary"}],
                    "scores": {k: {"score": v, "reason": "r"} for k, v in
                               {"evidence": 3, "gain": 3, "effort": 1, "overlap": 0}.items()}}
            res = score_proposal(good, root, cfgx)
            ok("rubric: well-evidenced proposal clears the bar", res["ok"] and res["total"] >= 0.6, str(res))
            weak = {**good, "evidence": [], "scores": {**good["scores"]}}
            res = score_proposal(weak, root, cfgx)
            ok("rubric: no sources caps evidence and gain", res["scores"]["evidence"] == 0 and res["scores"]["gain"] == 1
               and res["total"] < 0.6, str(res))
            adj = {**good, "kind": "add-adjacent-skill", "triggers": ["alpha work"]}
            res = score_proposal(adj, root, cfgx)
            ok("rubric: overlap with an existing skill is measured", res["scores"]["overlap"] == 3, str(res))
            mid = {**good, "phase": "mid-work", "scope_of_change": {"score": 3, "reason": "the practice moved"}}
            res = score_proposal(mid, root, cfgx)
            ok("pause: no dated recent source means queue, not pause", action_for(mid, res, cfgx)[0] == "queue",
               str(action_for(mid, res, cfgx)))
            mid["evidence"] = [{"source": "https://example.com/a", "kind": "primary", "published": "2026-11-02"},
                               {"source": "https://example.com/b", "kind": "secondary", "published": "2024-01-01"}]
            res = score_proposal(mid, root, cfgx)
            ok("pause: a big mid-work change with a recent source pauses and asks",
               action_for(mid, res, cfgx)[0] == "pause-and-ask" and len(res["recent_sources"]) == 1, str(res))
            ok("pause: a wrap-up proposal only queues",
               action_for({**mid, "phase": "wrap-up"}, res, cfgx)[0] == "queue")
            thin = {**mid, "evidence": mid["evidence"][:1], "scores": {**good["scores"]}}
            res = score_proposal(thin, root, cfgx)
            ok("pause: scope can't exceed the evidence", res["scope"] <= res["scores"]["evidence"], str(res))
            bad = {**good, "scores": {"evidence": {"score": 9}}}
            ok("rubric: malformed scores are rejected", not score_proposal(bad, root, cfgx)["ok"])
            f = root / "p.json"
            f.write_text(json.dumps(good), encoding="utf-8")

            class A:
                file = str(f)
                json = True
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                cmd_propose(A, root)
                cmd_propose(A, root)
            props = list(proposal_rows(read_log(root)).values())
            ok("cards: one per pickup", sum(1 for r in props if r["status"] == "surfaced") == 1, str(props))
            ok("inbox lists the surfaced card", len(inbox(root)) == 1)
            append_log(root, {"kind": "snooze", "item": "beta", "until": "2027-01-30"})
            ok("snooze is read back", snoozed_until(read_log(root), "beta") == "2027-01-30")
            rep = pins_report(root, cfgx, "beta")
            ok("pins: a spoke pin costs its chain", rep["pins"][0]["tokens"] > 0, str(rep))
            rv = {r["item"] for r in review_list(root, home=home)}
            ok("review: no low-use verdict before the use data covers the window", "alpha" not in rv, str(rv))
            (root / USAGE_DIR_REL).mkdir(parents=True)
            (root / USAGE_DIR_REL / "dev.json").write_text(json.dumps({"device": "dev", "since": "2026-01-01", "days": {}}))
            rv = {r["item"] for r in review_list(root, home=home)}
            ok("review: a skill with no change and little use is listed", "alpha" in rv, str(rv))
            append_log(root, {"kind": "flag", "item": "beta", "reason": "correction"})
            ok("flag: a correction puts the skill on the review list",
               "beta" in {r["item"] for r in review_list(root, home=home)})
            ok("check: fixture settings and log are valid", check(root) == [], str(check(root)))
        finally:
            os.environ.pop("SKILL_LIFECYCLE_TODAY", None)
            if old_cache is None:
                os.environ.pop("XDG_CACHE_HOME", None)
            else:
                os.environ["XDG_CACHE_HOME"] = old_cache
    print(f"skill-lifecycle self-test: {'ok' if not fails else str(len(fails)) + ' failed'}")
    return 1 if fails else 0


# ------------------------------------------------------------------ CLI

def main(argv: Optional[List[str]] = None) -> int:
    try:
        import signal
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # `| head` ends quietly
    except (AttributeError, ValueError):
        pass  # Windows has no SIGPIPE
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(prog="skill-lifecycle.py", description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(ROOT))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("usage"); s.add_argument("--device")
    s = sub.add_parser("index"); s.add_argument("--check", action="store_true")
    s.add_argument("--allow-no-usage", action="store_true"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("status"); s.add_argument("--state", choices=STATES); s.add_argument("--json", action="store_true")
    s = sub.add_parser("show"); s.add_argument("item")
    s = sub.add_parser("pickup"); s.add_argument("item"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("label")
    s.add_argument("--next", action="store_true"); s.add_argument("--limit", type=int, default=5)
    s.add_argument("--sha"); s.add_argument("--item"); s.add_argument("--meaningful", choices=("yes", "no"))
    s.add_argument("--significance", type=float); s.add_argument("--reason"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("propose"); s.add_argument("file"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("inbox"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("decide"); s.add_argument("--id", required=True)
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--accept", action="store_true"); g.add_argument("--decline", action="store_true")
    s.add_argument("--note")
    s = sub.add_parser("snooze"); s.add_argument("item"); s.add_argument("--days", type=int)
    s = sub.add_parser("flag"); s.add_argument("item"); s.add_argument("--why", choices=FLAG_REASONS, required=True)
    s.add_argument("--note")
    s = sub.add_parser("pins"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("pin"); s.add_argument("item"); s.add_argument("--force", action="store_true")
    s = sub.add_parser("unpin"); s.add_argument("item")
    s = sub.add_parser("review"); s.add_argument("--json", action="store_true")
    s.add_argument("--decide", nargs=2, metavar=("ITEM", "ACTION")); s.add_argument("--note")
    s = sub.add_parser("notices"); s.add_argument("--json", action="store_true")
    sub.add_parser("check")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    fn = {"usage": cmd_usage, "index": cmd_index, "status": cmd_status, "show": cmd_show,
          "pickup": cmd_pickup, "label": cmd_label, "propose": cmd_propose, "inbox": cmd_inbox,
          "decide": cmd_decide, "snooze": cmd_snooze, "flag": cmd_flag, "pins": cmd_pins, "pin": cmd_pin,
          "unpin": cmd_unpin, "review": cmd_review, "notices": cmd_notices, "check": cmd_check}[args.cmd]
    return fn(args, root)


if __name__ == "__main__":
    raise SystemExit(main())
