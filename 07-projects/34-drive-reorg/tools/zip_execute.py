"""Execute the approved zip plan (zips/ZIP-AUDIT-REPORT.md groups A2, B, C, D).

plan     -> zips/exec-moves.csv (A2: vendor zip moved into the folder holding its files; B: personal zip
            staged to 99-Review) and zips/exec-extract.csv (C/D: each missing entry and where it goes).
            "Where a zip's files live" = the majority extraction root: for an entry "Nebula/x.png" found at
            ".../E7687/Nebula/x.png", the root is ".../E7687". With no files found, the root is a new folder
            beside the zip named after it.
extract  -> per zip: download, upload each missing entry to its target (never overwrite: clash -> " (2)"),
            verify Google's MD5 equals the entry's MD5, log to zips/exec-extract-log.csv. Resumable.
stage-d  -> after a fresh verification, stage group-D zips whose every entry is now in Drive.

Usage:
    python -I tools/zip_execute.py plan zips/drive-listing.json
    python -I tools/zip_execute.py extract <scratch>
"""
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import re
import zipfile
from collections import Counter, defaultdict

CODE_EXT = {".py", ".js", ".ts", ".json", ".md", ".css", ".html", ".xml", ".yml", ".yaml", ".rb", ".php", ".java",
            ".c", ".h", ".cpp", ".go", ".rs", ".sh", ".txt", ".lock", ".map", ""}

Z = os.path.join(os.path.dirname(__file__), "..", "zips")
RCLONE = os.environ.get("RCLONE_EXE", "rclone")


def root_of(entry, hit):
    if hit.endswith("/" + entry):
        return hit[: -len(entry) - 1]
    return os.path.dirname(hit)


def cmd_plan(listing):
    xs = json.load(open(listing, encoding="utf-8"))
    ids = {x["Path"]: x["ID"] for x in xs}
    paths = {x["Path"].lower() for x in xs}
    idx = defaultdict(list)
    for x in xs:
        m = (x.get("Hashes") or {}).get("md5")
        if not x["IsDir"] and m and x["Size"] > 0:
            idx[(m, x["Size"])].append(x["Path"])
    rep = {r["zip"]: r for r in csv.DictReader(open(os.path.join(Z, "zip-report.csv"), encoding="utf-8"))}
    ents = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(Z, "zip-contents.csv"), encoding="utf-8")):
        if int(r["size"]) > 0:
            ents[r["zip"]].append(r)
    moves, extract, skipped = [], [], []
    for z, r in rep.items():
        grp = r["action"][:1]
        if grp not in "ABCD" or r["action"].startswith("A. vendor, fully extracted: keep zip") and "move" not in r["action"]:
            continue
        # Candidate roots come only from hits whose path ends with the entry's full relative path, inside the
        # same area of Drive as the zip (first two path segments). Everything else is ignored.
        area = "/".join(z.split("/")[:2])
        exact = Counter()
        missing = []
        for e in ents[z]:
            hits = [h for h in idx.get((e["md5"], int(e["size"])), []) if h != z and not h.startswith("99-Review/")]
            if not hits:
                missing.append(e)
            for h in {root_of(e["entry"], h) for h in hits if h.endswith("/" + e["entry"]) and h.startswith(area + "/")}:
                exact[h] += 1
        n = max(len(ents[z]), 1)
        best, hits_best = exact.most_common(1)[0] if exact else ("", 0)
        beside = f"{os.path.dirname(z)}/{os.path.splitext(os.path.basename(z))[0]}"
        code = sum(1 for e in ents[z] if os.path.splitext(e["entry"])[1].lower() in CODE_EXT) / n
        if grp in "CD" and (re.search(r"-(master|main)\.zip$", z, re.I) or code > 0.5):
            skipped.append((z, "code repository or bundle: left zipped"))
            continue
        root = best if hits_best / n >= (0.8 if grp == "A" else 0.5) else beside
        if grp == "A":
            if root == beside:
                skipped.append((z, f"no single folder holds >=80% of its files ({hits_best}/{n}); zip left in place"))
                continue
            dst = f"{root}/{os.path.basename(z)}"
            if os.path.dirname(dst) != os.path.dirname(z):
                moves.append({"src": z, "dst": dst, "id": ids[z], "reason": "vendor zip -> beside its extracted files"})
        elif grp == "B":
            moves.append({"src": z, "dst": f"99-Review/Superseded-Versions/{z}", "id": ids[z],
                          "reason": "personal zip; every file inside already in Drive"})
        else:
            for e in missing:
                dst = f"{root}/{e['entry']}"
                s, ext = os.path.splitext(dst)
                k = 2
                while dst.lower() in paths:
                    dst, k = f"{s} ({k}){ext}", k + 1
                paths.add(dst.lower())
                extract.append({"zip": z, "group": grp, "entry": e["entry"], "dst": dst, "size": e["size"], "md5": e["md5"]})
    # a moved zip must not land on an existing name
    for m in moves:
        if m["dst"].lower() in paths:
            s, ext = os.path.splitext(m["dst"])
            k = 2
            while f"{s} ({k}){ext}".lower() in paths:
                k += 1
            m["dst"] = f"{s} ({k}){ext}"
        paths.add(m["dst"].lower())
    w = csv.writer(open(os.path.join(Z, "exec-skipped.csv"), "w", newline="", encoding="utf-8"))
    w.writerow(["zip", "why"])
    w.writerows(skipped)
    print(f"skipped (left as is): {len(skipped)}", Counter(why.split(":")[0].split(" (")[0] for _, why in skipped))
    for name, rows, f in (("exec-moves.csv", moves, ["src", "dst", "id", "reason"]),
                          ("exec-extract.csv", extract, ["zip", "group", "entry", "dst", "size", "md5"])):
        w = csv.DictWriter(open(os.path.join(Z, name), "w", newline="", encoding="utf-8"), fieldnames=f)
        w.writeheader()
        w.writerows(rows)
    print(f"moves: {len(moves)} ({Counter(m['reason'][:12] for m in moves)})")
    print(f"extract: {len(extract)} entries from {len({e['zip'] for e in extract})} zips, "
          f"{sum(int(e['size']) for e in extract) / 1e9:.2f} GB uncompressed; renamed for clash "
          f"{sum(1 for e in extract if ' (' in os.path.basename(e['dst']))}")


def cmd_extract(scratch):
    plan = list(csv.DictReader(open(os.path.join(Z, "exec-extract.csv"), encoding="utf-8")))
    logp = os.path.join(Z, "exec-extract-log.csv")
    done = set()
    if os.path.exists(logp):
        done = {r["dst"] for r in csv.DictReader(open(logp, encoding="utf-8")) if r["status"] == "verified"}
    new = not os.path.exists(logp)
    lf = open(logp, "a", newline="", encoding="utf-8")
    lw = csv.DictWriter(lf,
                        fieldnames=["zip", "entry", "dst", "md5", "status", "detail"])
    if new:
        lw.writeheader()
    by_zip = defaultdict(list)
    for e in plan:
        if e["dst"] not in done:
            by_zip[e["zip"]].append(e)
    os.makedirs(scratch, exist_ok=True)
    nz, bad = 0, 0
    for z, es in by_zip.items():
        local = os.path.join(scratch, "z.zip")
        subprocess.run([RCLONE, "copyto", f"gdrive:{z}", local], check=True)
        stage = os.path.join(scratch, "stage")
        shutil.rmtree(stage, ignore_errors=True)
        with zipfile.ZipFile(local) as zf:
            for e in es:
                # Windows can't store : * ? " < > | in names; rclone's local encoding maps these full-width
                # look-alikes back to the real characters on upload, so Drive gets the zip's exact names.
                local_name = e["dst"].translate(str.maketrans(':*?"<>|', "：＊？＂＜＞｜"))
                out = os.path.join(stage, local_name)
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with zf.open(e["entry"]) as src, open(out, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                if hashlib.md5(open(out, "rb").read()).hexdigest() != e["md5"]:
                    lw.writerow({**{k: e[k] for k in ("zip", "entry", "dst", "md5")}, "status": "FAILED",
                                 "detail": "local md5 mismatch"})
                    bad += 1
        # upload this zip's extracted files; --ignore-existing guarantees no overwrite
        r = subprocess.run([RCLONE, "copy", stage, "gdrive:", "--ignore-existing", "--transfers", "16",
                            "--checkers", "16"], capture_output=True, text=True, encoding="utf-8")
        # verify against Google: list each destination folder once and compare MD5s
        got = {}
        for d in sorted({os.path.dirname(e["dst"]) for e in es}):
            out = subprocess.run([RCLONE, "lsjson", "--hash", "--files-only", "--no-mimetype", f"gdrive:{d}"],
                                 capture_output=True, text=True, encoding="utf-8").stdout or "[]"
            for x in json.loads(out):
                got[f"{d}/{x['Path']}"] = (x.get("Hashes") or {}).get("md5", "")
        for e in es:
            ok = got.get(e["dst"]) == e["md5"]
            bad += not ok
            lw.writerow({**{k: e[k] for k in ("zip", "entry", "dst", "md5")}, "status": "verified" if ok else "FAILED",
                         "detail": "" if ok else f"drive md5 {got.get(e['dst'])!r}; rclone exit {r.returncode}"})
        shutil.rmtree(stage, ignore_errors=True)
        os.remove(local)
        lf.flush()
        nz += 1
        print(f"zip {nz}/{len(by_zip)}: {len(es)} files; failures so far {bad}", flush=True)
        if bad:
            print("STOP on failure")
            return 1
    print(f"done: {nz} zips, failures {bad}")
    return 0


if __name__ == "__main__":
    sys.exit({"plan": cmd_plan, "extract": cmd_extract}[sys.argv[1]](*sys.argv[2:]) or 0)
