"""Tiny client for a local `rclone rcd` so thousands of moves share one process and one auth.

Moves are server-side: Drive changes the item's parent, so the file/folder ID, share links
and version history stay the same. Nothing here deletes, trashes or overwrites.
"""
import base64
import json
import os
import secrets
import subprocess
import time
import urllib.error
import urllib.request

RCLONE = os.environ.get("RCLONE_EXE", "rclone")
REMOTE = "gdrive:"


class RC:
    def __init__(self, port=5572):
        self.url = f"http://127.0.0.1:{port}/"
        user, pw = "reorg", secrets.token_urlsafe(24)
        self.auth = "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()
        self.proc = subprocess.Popen(
            [RCLONE, "rcd", f"--rc-addr=127.0.0.1:{port}", f"--rc-user={user}", f"--rc-pass={pw}",
             "--drive-skip-shortcuts", "--retries=5", "--low-level-retries=20",
             # default pacer allows ~10 requests/s; Drive allows far more per user. rclone still backs off on 403/429.
             "--drive-pacer-min-sleep=15ms", "--drive-pacer-burst=200"],
            stdout=subprocess.DEVNULL, stderr=open(os.path.join(os.path.dirname(__file__), "..", "rcd.log"), "a"))
        for _ in range(60):
            try:
                self.call("rc/noop")
                return
            except Exception:
                time.sleep(0.5)
        raise RuntimeError("rclone rcd did not start")

    def call(self, cmd, **params):
        req = urllib.request.Request(self.url + cmd, data=json.dumps(params).encode(),
                                     headers={"Content-Type": "application/json", "Authorization": self.auth})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"{cmd} failed: {e.read().decode(errors='replace')[:400]}") from None

    def stat(self, path):
        """Return rclone's item dict (with ID, IsDir) or None if nothing is at path."""
        return self.call("operations/stat", fs=REMOTE, remote=path, opt={"noModTime": True}).get("item")

    def mkdir(self, path):
        self.call("operations/mkdir", fs=REMOTE, remote=path)

    def move_file(self, src, dst):
        self.call("operations/movefile", srcFs=REMOTE, srcRemote=src, dstFs=REMOTE, dstRemote=dst)

    def move_dir(self, src, dst, clear_cache=True):
        # Server-side DirMove when dst is absent (pre-checked). deleteEmptySrcDirs=False means that if
        # rclone ever fell back to per-file moves, it would leave the old folders rather than remove them.
        self.call("sync/move", srcFs=REMOTE + src, dstFs=REMOTE + dst, deleteEmptySrcDirs=False,
                  createEmptySrcDirs=True)
        if clear_cache:
            self.call("fscache/clear")  # a rename changes paths below it; drop cached directory IDs

    def close(self):
        self.proc.terminate()
