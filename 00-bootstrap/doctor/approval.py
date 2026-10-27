"""approval — an installer run a person approved in the workspace app, not at a terminal (D147).

The workspace app (Synapse, decision D147 in its repo) is the person's trigger: it previews an
installer (`installers.py install NAME --plan`, which writes nothing), shows the diff, and on the
person's click, or a standing permission the person set for that installer at that version,
writes an approval file and runs `installers.py install NAME --approval FILE`. The installer then
answers its own "Apply?" only if the diff it prints is the one the approval names.

An approval file is JSON in `<control>/approvals/` (the folder agents are sandboxed out of):

  {"schema_version": 1, "id": "...", "label": "--install-plugin", "plan_sha": "<64 hex>",
   "by": "person" | "standing", "created": <unix seconds>}

It must be a regular file owned by this user, readable by nobody else, at most MAX_AGE_S old, and
for exactly this run's label. It is spent on first use, whatever the outcome.

What an approval replaces: only the terminal checks (no TTY on stdin/stdout, and an ancestry that
reaches launchd through no terminal). Every sign of an agent still refuses: an agent in the
process chain, agent environment markers, CI. Residual risk, named in D147: a program running as
this user that is not an agent the checks recognize, and can write to the control folder, could
forge an approval, until the app's caller check and device key exist.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import time
from pathlib import Path

import pin_lib

APPROVALS = "approvals"
MAX_AGE_S = 600
SKEW_S = 60
MAX_BYTES = 16 * 1024
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def plan_sha(label: str, text: str) -> str:
    """The fingerprint of what an installer showed before asking: its label and diff text."""
    return hashlib.sha256(f"{label}\n{text}".encode("utf-8")).hexdigest()


def approvals_dir(control: Path) -> Path:
    return Path(control) / APPROVALS


def load(path, *, control: Path, label: str, now: float | None = None) -> dict:
    """The approval at `path` for this run, or RefusedError naming why not. Reads only."""
    p = Path(path)
    where = approvals_dir(control)
    if not hasattr(os, "getuid"):
        raise pin_lib.RefusedError("approved runs need a POSIX system for now")
    try:
        if os.path.realpath(p.parent) != os.path.realpath(where):
            raise pin_lib.RefusedError(f"an approval must be in {where}")
        st = os.lstat(p)
    except OSError as e:
        raise pin_lib.RefusedError(f"approval unreadable ({type(e).__name__})") from e
    if not stat.S_ISREG(st.st_mode):
        raise pin_lib.RefusedError("an approval must be a regular file")
    if st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise pin_lib.RefusedError("an approval must be owned by you and private (mode 600)")
    if st.st_size > MAX_BYTES:
        raise pin_lib.RefusedError("approval too large")
    try:
        rec = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise pin_lib.RefusedError(f"approval unreadable ({type(e).__name__})") from e
    if not isinstance(rec, dict) or rec.get("schema_version") != 1:
        raise pin_lib.RefusedError("approval: unknown schema")
    if not (isinstance(rec.get("id"), str) and ID_RE.match(rec["id"])):
        raise pin_lib.RefusedError("approval: bad id")
    if rec.get("label") != label:
        raise pin_lib.RefusedError(f"approval is for {rec.get('label')!r}, not {label!r}")
    if not (isinstance(rec.get("plan_sha"), str) and SHA_RE.match(rec["plan_sha"])):
        raise pin_lib.RefusedError("approval: bad plan_sha")
    if rec.get("by") not in ("person", "standing"):
        raise pin_lib.RefusedError("approval: by must be person or standing")
    created = rec.get("created")
    t = time.time() if now is None else now
    if not isinstance(created, (int, float)) or created > t + SKEW_S or t - created > MAX_AGE_S:
        raise pin_lib.RefusedError("approval expired or not yet valid")
    return rec


def spend(path) -> None:
    """Removes an approval so it can't be used twice. Runs inside the installer's armed guard."""
    pin_lib.fs("remove", Path(path))
