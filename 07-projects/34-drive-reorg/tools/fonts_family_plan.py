"""Plan consolidating 04-Creative/05-Fonts into one <Family>/desktop|web folder per family. Read-only.

Per top-level folder: read every font's family (fonts_sort.family_of), take the majority family; folders
whose fonts span many families (top family < 60%, or > 4 families) are collections and are left alone.
Folders with the same normalized family merge into one canonical folder (an existing folder already named
after the family, else the family name). Font files go to desktop/ or web/ by extension; other files
(licenses, readme, css, html) keep their relative path. Destination clash: identical MD5 -> staged to
99-Review/Duplicates; different -> " (2)" for non-font files; fonts go to <sub>/other-versions/<old folder>/. Emptied folders are staged afterwards. Also writes the
old -> new path mapping for the license registry.

Usage:
    .venv/Scripts/python -I tools/fonts_family_plan.py <local-fonts-dir> assess/fonts-listing.json assess
"""
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from fonts_sort import family_of, norm  # noqa: E402

F = "04-Creative/05-Fonts"
FONT = {".otf", ".ttf", ".ttc", ".otc", ".woff", ".woff2", ".eot", ".pfb", ".pfm", ".afm", ".svg"}
WEB = {".woff", ".woff2", ".eot", ".svg"}
SKIP_TOP = {"00-Licensing"}
STYLE_TOK = re.compile(r"^(?:(?:semi|demi|extra|ultra|x)?(?:bold|light|black|thin|heavy|medium|regular|book|hairline|"
                       r"roman|normal|plain|ultra|demi)(?:italic|oblique|ital|it)?|italic|oblique|ital|it|"
                       r"[1-9]00|v?\d{2,}[a-z]?|webfont|web|osf|ostf|tf|lf|tlf|plain|lt|md|bd|rg)$", re.I)
CAMEL_STYLE = re.compile(r"(?<=[a-z])(?:(?:Semi|Demi|Extra|Ultra)?(?:Bold|Light|Medium|Regular|Black|Thin|Book|Heavy)"
                         r"(?:Italic)?|Italic|Oblique)$")


def strip_style(fam):
    """'AauxPro-BlackItalic' -> 'AauxPro', 'Atkinson-Hyperlegible-Bold-102' -> 'Atkinson Hyperlegible',
    'Neutra Text Light' -> 'Neutra Text'. Width/caps variants (Cond, Wide, Caps) stay their own family."""
    toks = [t for t in re.split(r"[-_ ]+", fam) if t]
    while len(toks) > 1 and STYLE_TOK.match(toks[-1]):
        toks.pop()
    if toks:
        toks[-1] = CAMEL_STYLE.sub("", toks[-1]) or toks[-1]  # KlavikaBold -> Klavika
    out = " ".join(toks)
    # too little left ("DS 1D" -> "DS", "TX-02" -> "TX", "C Web" -> "C") means the tokens were the name
    return out if len(re.sub(r"[^A-Za-z]", "", out)) >= 3 else fam


def main(local, listing, out):
    xs = json.load(open(listing, encoding="utf-8"))  # paths relative to 05-Fonts
    files = [x for x in xs if not x["IsDir"] and x["Path"].split("/")[0] not in SKIP_TOP and "/" in x["Path"]]
    tops = defaultdict(list)
    for x in files:
        tops[x["Path"].split("/")[0]].append(x)
    fam_of_file = {}
    for x in files:
        if os.path.splitext(x["Name"])[1].lower() in FONT:
            fam, _ = family_of(os.path.join(local, x["Path"]))
            fam = fam.strip() or os.path.splitext(x["Name"])[0]  # .eot/.svg/.woff without a readable name table
            fam_of_file[x["Path"]] = strip_style(fam)
    folder_family, collections_ = {}, []
    for t, fs in tops.items():
        fams = Counter(norm(fam_of_file[x["Path"]]) for x in fs if fam_of_file.get(x["Path"]))
        fams.pop("", None)
        if not fams:
            continue
        top, n = fams.most_common(1)[0]
        if len(fams) > 4 or n / sum(fams.values()) < 0.6:
            collections_.append((t, len(fams)))
            continue
        folder_family[t] = top
    groups = defaultdict(list)
    for t, k in folder_family.items():
        groups[k].append(t)
    names = {}
    for k, ts in groups.items():
        exact = [t for t in ts if norm(t) == k]
        if len(ts) == 1:
            names[k] = ts[0]  # nothing to merge: keep the folder's own name
        elif exact:
            names[k] = sorted(exact, key=lambda t: (" " not in t, -len(tops[t])))[0]  # prefer spaced, fuller name
        else:
            fam_strings = Counter(fam_of_file[x["Path"]] for t in ts for x in tops[t] if fam_of_file.get(x["Path"]))
            names[k] = re.sub(r'[<>:"/\\|?*]', "", fam_strings.most_common(1)[0][0]).strip()
    taken = {x["Path"].lower(): (x.get("Hashes") or {}).get("md5") for x in xs}
    plan, mapping, empties = [], [], set()
    for k, ts in groups.items():
        canon = names[k]
        for t in ts:
            for x in tops[t]:
                rel = x["Path"][len(t) + 1:]
                ext = os.path.splitext(x["Name"])[1].lower()
                if ext in FONT:
                    sub = "web" if ext in WEB else "desktop"
                    parts = rel.split("/")
                    if parts[0] in ("desktop", "web"):
                        parts = parts[1:]
                    dst_rel = f"{canon}/{sub}/{x['Name']}"
                else:
                    dst_rel = f"{canon}/{rel}"
                if dst_rel == x["Path"]:
                    continue
                dst = dst_rel
                if dst.lower() in taken:
                    if taken[dst.lower()] and taken[dst.lower()] == (x.get("Hashes") or {}).get("md5"):
                        plan.append({"src": f"{F}/{x['Path']}", "dst": f"99-Review/Duplicates/{F}/{x['Path']}",
                                     "id": x["ID"], "kind": "file", "reason": f"identical to {F}/{dst}"})
                        mapping.append((f"{F}/{x['Path']}", f"{F}/{dst}", "duplicate (kept copy)"))
                        continue
                    if ext in FONT:  # another version of the same font file: keep its name, park beside
                        dst = f"{canon}/{sub}/other-versions/{t}/{x['Name']}"
                    if dst.lower() in taken:
                        s, e = os.path.splitext(dst)
                        n = 2
                        while f"{s} ({n}){e}".lower() in taken:
                            n += 1
                        dst = f"{s} ({n}){e}"
                taken[dst.lower()] = (x.get("Hashes") or {}).get("md5")
                plan.append({"src": f"{F}/{x['Path']}", "dst": f"{F}/{dst}", "id": x["ID"], "kind": "file",
                             "reason": f"family {canon}"})
                mapping.append((f"{F}/{x['Path']}", f"{F}/{dst}", "moved"))
            if t != canon:
                empties.add(t)
    ids = {x["Path"]: x["ID"] for x in xs if x["IsDir"]}
    erows = [{"src": f"{F}/{t}", "dst": f"99-Review/Empty-or-Junk/{F}/{t}", "id": ids.get(t, ""), "kind": "folder-if-empty",
              "reason": "emptied after family merge"} for t in sorted(empties)]
    for name, rows in (("fonts-family-moves.csv", plan), ("fonts-family-empties.csv", erows)):
        w = csv.DictWriter(open(os.path.join(out, name), "w", newline="", encoding="utf-8"),
                           fieldnames=["src", "dst", "id", "kind", "reason"])
        w.writeheader()
        w.writerows(rows)
    w = csv.writer(open(os.path.join(out, "fonts-path-changes.csv"), "w", newline="", encoding="utf-8"))
    w.writerow(["old_path", "new_path", "note"])
    w.writerows(mapping)
    merged = {k: ts for k, ts in groups.items() if len(ts) > 1}
    print(f"top folders {len(tops)} | families {len(groups)} | collections left alone {len(collections_)} | "
          f"families merging >1 folder {len(merged)} ({sum(len(v) for v in merged.values())} folders) | "
          f"file moves {len(plan)} (dups {sum(1 for p in plan if p['dst'].startswith('99-Review'))}) | folders emptied {len(erows)}")
    for k, ts in list(merged.items())[:15]:
        print(f"   {names[k]:30s} <- {ts[:6]}")
    print("collections:", collections_[:10])


if __name__ == "__main__":
    main(*sys.argv[1:4])
