#!/usr/bin/env python3
"""test_item_trackers.py — adapters that let the test-item sweep read and retire items in any tracker.

Every adapter answers two questions the same way, so the sweep never knows which tool it talks to:

  find(tracker, env)          -> [{"key", "title", "url"}]   open items marked as test items
  retire(tracker, env, item)  -> "what was done"              a reversible close or archive

Built in: `mcp`, linear, github, jira, and `command`.

- `mcp` reaches any tool that has an MCP server (Linear, Atlassian, Asana, Notion, …) through the
  MCPorter CLI. You sign in once per machine in the browser (`mcporter auth <server>`, the tool's
  own SSO/OAuth); the sweep then calls with `--no-oauth`, so a timer never opens a browser and no
  key is ever pasted anywhere.
- `command` is how any other tool joins: a `find` command that prints the JSON list above, and a
  `retire` command that takes {key} and {url}. No Python change is needed.
- linear, github and jira call the REST/GraphQL APIs directly. github reuses an existing sign-in
  through `token_cmd` (`gh auth token`), or Actions' built-in token; nothing new to create.

Trackers are listed in 02-shared-references/test-item-trackers.json. A token, when one is used,
comes from the environment variable named there or from the tool's own CLI sign-in (`token_cmd`);
nothing secret is ever written to the ledger or the config.

`retire` is always reversible: Linear archives, GitHub closes as not planned, Jira adds a label
(and moves to a status, if the config names one). Hard deletes stay a person's call.

Stdlib only; Python 3.9+; macOS, Windows and Linux.
"""
from __future__ import annotations

import base64
import json
import os
import re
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
        if t.get("context", "personal") != "personal":
            out.append(f"{where} is not personal; employer trackers use tracker marks only, never the sweep")
        base = {k: v for k, v in t.items() if k != "via"}
        via = t.get("via")
        if via is not None and (not isinstance(via, list) or not via or not all(isinstance(v, dict) for v in via)):
            out.append(f"{where} via must be a list of sign-in entries")
            continue
        for j, c in enumerate([{**base, **v} for v in via] if via else [base]):
            w = f"{where}.via[{j}]" if via else where
            if c.get("context", "personal") != "personal":
                out.append(f"{w} is not personal")
            if c.get("adapter") not in ADAPTERS:
                out.append(f"{w} adapter must be one of {', '.join(sorted(ADAPTERS))}")
            if c.get("adapter") == "command" and not (c.get("find") and c.get("retire")):
                out.append(f"{w} command adapter needs find and retire")
            if c.get("adapter") == "mcp" and not (c.get("server") and c.get("find_tool") and c.get("retire_tool")):
                out.append(f"{w} mcp adapter needs server, find_tool and retire_tool")
    return out


def _token(tracker: dict, env: Mapping[str, str], key: str = "token_env") -> str:
    """The environment variable first; else, for the main token, the tool's own CLI sign-in."""
    name = tracker.get(key)
    val = env.get(name or "", "")
    if not val and key == "token_env" and tracker.get("token_cmd"):
        try:
            p = subprocess.run(shlex.split(tracker["token_cmd"], posix=os.name != "nt"), capture_output=True,
                               text=True, timeout=TIMEOUT_S)
            val = p.stdout.strip() if p.returncode == 0 else ""
        except (OSError, subprocess.SubprocessError):
            val = ""
    if not val:
        how = f" and `{tracker['token_cmd']}` gave nothing" if key == "token_env" and tracker.get("token_cmd") else ""
        raise NoToken(f"{name or key} is not set{how}")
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
    # e.g. "user:snds" or "repo:snds/workspace"; scope_env wins (Actions' token reaches one repo).
    scope = env.get(tracker.get("scope_env") or "", "") or tracker.get("scope") or ""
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


# --- any tool with an MCP server, through MCPorter (sign in once per machine, no keys) ---------

def _fill(value, subs: Dict[str, str]):
    """Put {label}, {key} and {url} into a JSON-shaped argument template."""
    if isinstance(value, str):
        for k, v in subs.items():
            value = value.replace("{" + k + "}", v)
        return value
    if isinstance(value, list):
        return [_fill(v, subs) for v in value]
    if isinstance(value, dict):
        return {k: _fill(v, subs) for k, v in value.items()}
    return value


def _payload(raw: str):
    """MCPorter's JSON, or the JSON inside an MCP text content block."""
    try:
        data = json.loads(raw)
    except ValueError as e:
        raise TrackerError("MCP call didn't return JSON") from e
    if isinstance(data, dict) and isinstance(data.get("content"), list):
        for block in data["content"]:
            if isinstance(block, dict) and block.get("type") == "text":
                try:
                    return json.loads(block.get("text") or "")
                except ValueError:
                    continue
    return data


def _mcp_call(tracker: dict, env: Mapping[str, str], tool: str, args: dict) -> object:
    server = tracker["server"]
    cli = tracker.get("mcp_cli") or "mcporter"
    cmd = shlex.split(cli, posix=os.name != "nt") + [
        "call", f"{server}.{tool}", "--output", "json", "--no-oauth", "--args", json.dumps(args)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT_S * 2,
                           env={**os.environ, **env}, cwd=str(ROOT))
    except FileNotFoundError as e:
        raise NoToken(f"{cmd[0]} isn't installed here (npm install -g mcporter)") from e
    except (OSError, subprocess.SubprocessError) as e:
        raise TrackerError(f"MCP call failed to start: {type(e).__name__}") from e
    err = (p.stderr or "") + (p.stdout if p.returncode else "")
    if p.returncode != 0:
        if re.search(r"oauth|unauthori[sz]ed|401|sign.?in|login", err, re.I):
            raise NoToken(f"not signed in to {server} on this machine (run: mcporter auth {server})")
        raise TrackerError(f"MCP {tool} exit {p.returncode}: {err.strip()[:120]}")
    return _payload(p.stdout)


def mcp_find(tracker: dict, env: Mapping[str, str], label: str) -> List[dict]:
    data = _mcp_call(tracker, env, tracker["find_tool"], _fill(tracker.get("find_args") or {}, {"label": label}))
    rows = data.get(tracker.get("list_key", "issues")) if isinstance(data, dict) else data
    if not isinstance(rows, list):
        raise TrackerError(f"{tracker['find_tool']} didn't return a list under {tracker.get('list_key', 'issues')}")
    closed = {s.lower() for s in tracker.get("closed_states", ["completed", "canceled", "cancelled", "done"])}
    out = []
    for r in rows:
        if not isinstance(r, dict) or not r.get("id") or not r.get("url"):
            continue
        state = str(r.get(tracker.get("state_field", "statusType")) or "").lower()
        if state in closed:
            continue
        out.append({"key": str(r["id"]), "title": str(r.get("title", "")), "url": str(r["url"])})
    return out


def mcp_retire(tracker: dict, env: Mapping[str, str], item: dict) -> str:
    _mcp_call(tracker, env, tracker["retire_tool"],
              _fill(tracker.get("retire_args") or {}, {"key": item["key"], "url": item["url"]}))
    return f"retired through {tracker['name']}'s MCP server"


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
    "mcp": (mcp_find, mcp_retire),
    "linear": (linear_find, linear_retire),
    "github": (github_find, github_retire),
    "jira": (jira_find, jira_retire),
    "command": (command_find, command_retire),
}


def adapter(tracker: dict) -> tuple[Callable, Callable]:
    return ADAPTERS[tracker["adapter"]]
