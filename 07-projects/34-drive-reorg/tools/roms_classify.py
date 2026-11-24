"""Classify ROM archives under 10-Gaming by GoodTools / No-Intro / TOSEC naming tags. Read-only.

Region (parenthesised codes): keep if any tag marks a US or worldwide release; "non-US" if the name
carries region codes and none of them is US/World. Mods (bracketed flags / words): hacks [h], trainers
[t], fan translations [T+]/[T-], fixes [f], pirate [p], or "hack" in the title. Bad dumps [b] and public
domain (PD) homebrew are reported separately because they are neither clearly non-US nor modded.

Usage:
    python -I tools/roms_classify.py icloud/verify/gdrive-flatten.json roms-classified.csv
"""
import csv
import json
import re
import sys
from collections import Counter

ROM_EXT = (".zip", ".7z")
NOT_ROMS = re.compile(r"^10-Gaming/(Games|Mods-Patches|COD4|Game Saves|Launchbox|STO Keybinds|Twitch|X56|Quakecon|"
                      r"Minecraft|MTG|Doom-Files|DOS Games|STTNG|Handheld PCs|Emulation/BIOS)|^10-Gaming/[^/]+$", re.I)
US = {"u", "usa", "ue", "uj", "ju", "jue", "jeu", "ujb", "w", "world", "4", "us"}
NON_US = {"eu", "j", "e", "f", "g", "s", "i", "k", "c", "a", "b", "nl", "sw", "fn", "gr", "hk", "uk", "1", "ch", "fc",
          "japan", "europe", "france", "germany", "spain", "italy", "korea", "china", "australia", "asia",
          "netherlands", "sweden", "brazil", "taiwan", "russia", "polish", "chinese", "german", "french",
          "spanish", "italian", "russian"}
MOD_BRACKET = re.compile(r"\[(h\d*\w*|hi|t[+-][^\]]*|t\d+|f\d*|p\d*)\]", re.I)  # [m] is not a mod flag


def classify(name):
    paren = [t.strip().lower() for t in re.findall(r"\(([^)]*)\)", name)]
    tokens = set()
    for t in paren:
        parts = [x.strip() for x in t.split(",") if x.strip()]
        # a bracket counts as region/flags only if every comma part is a single known code, e.g. (J), (UE),
        # (USA, Europe), (PD); phrases like "(Disc 1)" or "(super mario land hack)" are not region tags
        if parts and all(x in US | NON_US | {"pd", "unl", "beta", "proto", "demo"} for x in parts):
            tokens.update(parts)
    region_tags = tokens & (US | NON_US)
    mod = bool(MOD_BRACKET.search(name)) or bool(re.search(r"\bhack\b", name, re.I))
    if mod:
        return "modded", ",".join(sorted(region_tags))
    if "pd" in tokens:
        return "public-domain homebrew", ""
    if region_tags and not (region_tags & US):
        return "non-US", ",".join(sorted(region_tags))
    if re.search(r"\[b\d*\w?\]", name, re.I) and not (region_tags & US):
        return "bad dump (no US tag)", ""
    if re.search(r"\[b\d*\w?\]", name, re.I):
        return "bad dump (US)", ",".join(sorted(region_tags))
    if region_tags & US:
        return "keep: US/World", ",".join(sorted(region_tags))
    return "keep: no region tag", ""


def main(listing, out):
    xs = json.load(open(listing, encoding="utf-8"))
    roms = [x for x in xs if not x["IsDir"] and x["Path"].startswith("10-Gaming/")
            and x["Name"].lower().endswith(ROM_EXT) and not NOT_ROMS.search(x["Path"])]
    rows = []
    for x in roms:
        c, tags = classify(x["Name"])
        rows.append({"path": x["Path"], "id": x["ID"], "size": x["Size"], "class": c, "region_tags": tags})
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"ROM archives: {len(rows)}")
    for c, n in Counter(r["class"] for r in rows).most_common():
        print(f"  {n:5d}  {c}")
    print("by set:")
    sets = Counter(("/".join(r["path"].split("/")[1:3]) if r["path"].count("/") > 2 else r["path"].split("/")[1], r["class"])
                   for r in rows)
    for (s, c), n in sorted(sets.items()):
        print(f"     {n:5d}  {c:28s} {s}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
