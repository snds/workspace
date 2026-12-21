#!/usr/bin/env python3
"""test_item_trackers.py — adapters that let the test-item sweep read and retire items in any tracker.

Every adapter answers two questions the same way, so the sweep never knows which tool it talks to:

  find(tracker, env)          -> [{"key", "title", "url"}]   open items marked as test items
  retire(tracker, env, item)  -> "what was done"              a reversible close or archive

Built in: linear, github, jira, and `command`. The `command` adapter is how any other tool joins
(Asana, Notion, Trello, ClickUp, monday, GitLab, a self-hosted tracker): give it a `find` command
that prints the JSON list above, and a `retire` command that takes {key} and {url}. No Python
change is needed. To add a native adapter instead, write two functions here and add them to ADAPTERS.

Trackers are listed in 02-shared-references/test-item-trackers.json. Tokens come only from
environment variables named there; nothing secret is ever written to the ledger or the config.

`retire` is always reversible: Linear archives, GitHub closes as not planned, Jira adds a label
(and moves to a status, if the config names one). Hard deletes stay a person's call.

Stdlib only; Python 3.9+; macOS, Windows and Linux.
"""
from __future__ import annotations

import base64
import json
import os
import shlex
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Mapping, Optional

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "02-shared-references" / "test-item-trackers.json"
TIMEOUT_S = 30


class TrackerError(Exception):
    """A tracker could not be read or changed. The sweep reports it and moves on."""


class NoToken(TrackerError):
    """The tracker's token isn't set on this machine, so the sweep skips it."""


def load_config(path: Path = CONFIG) -> dict:
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise TrackerError(f"can't read {path.name}: {e}") from e
    return cfg


def config_problems(cfg: dict) -> List[str]:
    out = []
    if not isinstance(cfg.get("label"), str) or not cfg["label"]:
        out.append("label is missing")
    if not isinstance(cfg.get("title_prefix"), str) or not cfg["title_prefix"]:
        out.append("title_prefix is missing")
    names = set()
    for i, t in enumerate(cfg.get("trackers") or []):
        where = f"trackers[{i}]"
        if not isinstance(t, dict):
            out.append(f"{where} is not an object")
            continue
        if not t.get("name") or t["name"] in names:
            out.append(f"{where} needs a unique name")
        names.add(t.get("name"))
        if t.get("adapter") not in ADAPTERS:
            out.append(f"{where} adapter must be one of {', '.join(sorted(ADAPTERS))}")
        if t.get("context", "personal") != "personal":
            out.append(f"{where} is not personal; employer trackers use tracker marks only, never the sweep")
        if t.get("adapter") == "command" and not (t.get("find") and t.get("retire")):
            out.append(f"{where} command adapter needs find and retire")
    return out


def _token(tracker: dict, env: Mapping[str, str], key: str = "token_env") -> str:
    name = tracker.get(key)
    val = env.get(name or "", "")
    if not val:
        raise NoToken(f"{name or key} is not set")
    return val


def _http(method: str, url: str, headers: Dict[str, str], body: Optional[dict] = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json", "Accept": "application/json",
                                          "User-Agent": "workspace-test-item-sweep", **headers})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            raw = r.read()
    except Exception as e:  # noqa: BLE001 — every network failure is a TrackerError to the sweep
        raise TrackerError(f"{method} {urllib.parse.urlsplit(url).netloc}: {e}") from e
    return json.loads(raw) if raw else {}


# --- Linear (GraphQL) -----------------------------------------------------------------------

LINEAR_API = "https://api.linear.app/graphql"


def _linear(tracker: dict, env: Mapping[str, str], query: str, variables: dict) -> dict:
    out = _http("POST", tracker.get("api", LINEAR_API), {"Authorization": _token(tracker, env)},
                {"query": query, "variables": variables})
    if out.get("errors"):
        raise TrackerError(f"linear: {out['errors'][0].get('message', 'error')}")
    return out.get("data") or {}


def linear_find(tracker: dict, env: Mapping[str, str], label: str) -> List[dict]:
    q = ("query($label: String!) { issues(first: 250, filter: {labels: {name: {eq: $label}}, "
         "state: {type: {nin: [\"completed\", \"canceled\"]}}}) { nodes { id identifier title url } } }")
    nodes = _linear(tracker, env, q, {"label": label}).get("issues", {}).get("nodes") or []
    return [{"key": n["id"], "title": n["title"], "url": n["url"]} for n in nodes]


def linear_retire(tracker: dict, env: Mapping[str, str], item: dict) -> str:
    _linear(tracker, env, "mutation($id: String!) { issueArchive(id: $id) { success } }", {"id": item["key"]})
    return "archived in Linear"


# --- GitHub (REST) --------------------------------------------------------------------------

GITHUB_API = "https://api.github.com"


def _gh_headers(tracker: dict, env: Mapping[str, str]) -> Dict[str, str]:
    return {"Authorization": f"Bearer {_token(tracker, env)}", "X-GitHub-Api-Version": "2022-11-28"}


def github_find(tracker: dict, env: Mapping[str, str], label: str) -> List[dict]:
    scope = tracker.get("scope") or ""  # e.g. "user:snds" or "repo:snds/workspace"
    q = urllib.parse.quote(f'label:"{label}" is:open {scope}'.strip())
    out = _http("GET", f"{tracker.get('api', GITHUB_API)}/search/issues?q={q}&per_page=100",
                _gh_headers(tracker, env))
    return [{"key": i["url"], "title": i["title"], "url": i["html_url"]} for i in out.get("items") or []]


def github_retire(tracker: dict, env: Mapping[str, str], item: dict) -> str:
    _http("PATCH", item["key"], _gh_headers(tracker, env), {"state": "closed", "state_reason": "not_planned"})
    return "closed as not planned on GitHub"


# --- Jira Cloud (REST v3) -------------------------------------------------------------------

def _jira_headers(tracker: dict, env: Mapping[str, str]) -> Dict[str, str]:
    user = _token(tracker, env, "email_env")
    pair = f"{user}:{_token(tracker, env)}".encode()
    return {"Authorization": "Basic " + base64.b64encode(pair).decode()}


def jira_find(tracker: dict, env: Mapping[str, str], label: str) -> List[dict]:
    site = tracker["site"].rstrip("/")
    jql = urllib.parse.quote(f'labels = "{label}" AND statusCategory != Done')
    out = _http("GET", f"{site}/rest/api/3/search/jql?jql={jql}&fields=summary&maxResults=100",
                _jira_headers(tracker, env))
    return [{"key": i["key"], "title": (i.get("fields") or {}).get("summary", ""),
             "url": f"{site}/browse/{i['key']}"} for i in out.get("issues") or []]


def jira_retire(tracker: dict, env: Mapping[str, str], item: dict) -> str:
    site = tracker["site"].rstrip("/")
    h = _jira_headers(tracker, env)
    _http("PUT", f"{site}/rest/api/3/issue/{item['key']}", h,
          {"update": {"labels": [{"add": tracker.get("retired_label", "test-item-retired")}]}})
    if tracker.get("transition_id"):
        _http("POST", f"{site}/rest/api/3/issue/{item['key']}/transitions", h,
              {"transition": {"id": str(tracker["transition_id"])}})
        return "labelled retired and moved on in Jira"
    return "labelled retired in Jira"


# --- any other tool: a command --------------------------------------------------------------

def _run(cmd: str, env: Mapping[str, str]) -> str:
    try:
        p = subprocess.run(shlex.split(cmd, posix=os.name != "nt"), capture_output=True, text=True,
                           timeout=TIMEOUT_S * 2, env={**os.environ, **env}, cwd=str(ROOT))
    except (OSError, subprocess.SubprocessError) as e:
        raise TrackerError(f"command failed to start: {type(e).__name__}") from e
    if p.returncode != 0:
        raise TrackerError(f"command exit {p.returncode}: {(p.stderr or '').strip()[:120]}")
    return p.stdout


def command_find(tracker: dict, env: Mapping[str, str], label: str) -> List[dict]:
    if tracker.get("token_env"):
        _token(tracker, env)
    try:
        rows = json.loads(_run(tracker["find"].replace("{label}", label), env) or "[]")
    except ValueError as e:
        raise TrackerError("find command didn't print a JSON list") from e
    if not isinstance(rows, list) or not all(isinstance(r, dict) and r.get("key") and r.get("url") for r in rows):
        raise TrackerError("find command must print [{key, title, url}, …]")
    return [{"key": str(r["key"]), "title": str(r.get("title", "")), "url": str(r["url"])} for r in rows]


def command_retire(tracker: dict, env: Mapping[str, str], item: dict) -> str:
    cmd = tracker["retire"].replace("{key}", shlex.quote(item["key"])).replace("{url}", shlex.quote(item["url"]))
    _run(cmd, env)
    return f"retired by {tracker['name']}'s command"


ADAPTERS: Dict[str, tuple] = {
    "linear": (linear_find, linear_retire),
    "github": (github_find, github_retire),
    "jira": (jira_find, jira_retire),
    "command": (command_find, command_retire),
}


def adapter(tracker: dict) -> tuple[Callable, Callable]:
    return ADAPTERS[tracker["adapter"]]
