"""Plan the 10-Gaming/ROMs/<System> library (read-only; writes assess/rom-library-plan.csv).

Sources -> systems:
  Roms.Nintendo.Gameboy.[SpaTorrent.com] (GoodGB, .gb and .gbc mixed) -> Game Boy
  Emulation/GB GBC/GB -> Game Boy ; Emulation/GB GBC/GBC -> Game Boy Color ; Emulation/GBA -> Game Boy Advance
  Emulation/NES/Roms, Nintendo -> NES ; Emulation/SNES/Roms, Super Nintendo for PC -> SNES
  Emulation/Genesis/Roms, Sega Genesis & 32x -> Genesis (".32x" or "(32X)" -> 32X) ; Emulation/Game Gear -> Game Gear
  Emulation/PS1 -> PS1 ; Emulation/Switch -> Switch ; Emulation/BIOS -> BIOS (Pocket cores -> Emulators)
  Emulator programs (GENS, Fusion364, nester) -> 10-Gaming/Emulators/<name>
Rules (Sean, 2026-10-17): non-US and modded ROMs (incl. unzipped ones the first pass missed) -> 99-Review/
ROMs-Removed; when one system has the same game twice, keep the [!] verified dump and stage the others to
99-Review/Duplicates (if none is [!], keep all and list them). Name clashes get " (2)".

Usage:
    python -I tools/rom_library_plan.py assess/drive.json
"""
import csv
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from roms_classify import classify  # noqa: E402

G = "10-Gaming"
SRC = [("Roms.Nintendo.Gameboy.[SpaTorrent.com]", "Game Boy"), ("Emulation/GB GBC/GB", "Game Boy"),
       ("Emulation/GB GBC/GBC", "Game Boy Color"), ("Emulation/GBA", "Game Boy Advance"),
       ("Emulation/NES/Roms", "NES"), ("Nintendo", "NES"), ("Emulation/SNES/Roms", "SNES"),
       ("Super Nintendo for PC (Every SNES Rom and Emu EVER)", "SNES/Collections"),
       ("Emulation/Genesis/Roms", "Genesis"), ("Sega Genesis & 32x", "Genesis"), ("Emulation/Game Gear", "Game Gear"),
       ("Emulation/PS1", "PS1"), ("Emulation/Switch", "Switch"), ("Emulation/BIOS", "BIOS")]
EMU = {"Emulation/Genesis/GENS": "GENS", "Emulation/Genesis/Fusion364": "Fusion364", "Emulation/NES/nester": "nester"}
CORE = re.compile(r"spiritualized_|agg23\.", re.I)
ROMX = (".zip", ".7z", ".gb", ".gbc", ".gba", ".nes", ".smc", ".sfc", ".gen", ".md", ".32x", ".gg", ".iso", ".bin",
        ".cue", ".xci", ".rar")


def rev(name):
    m = re.search(r"\((?:rev|v)\s*([0-9.]+)\)", name, re.I) or re.search(r"\(REV(\d+)\)", name, re.I)
    return tuple(int(x) for x in m.group(1).split(".") if x.isdigit()) if m else (0,)


def title_key(name):
    t = re.sub(r"\.[^.]+$", "", name)
    t = re.sub(r"[\(\[][^\)\]]*[\)\]]", "", t)
    t = re.sub(r"^(the|a)\s+|,\s*(the|a)\b", "", t.strip(), flags=re.I)
    return re.sub(r"[^a-z0-9]", "", t.lower())


def main(listing):
    xs = json.load(open(listing, encoding="utf-8"))
    taken = {x["Path"].lower() for x in xs}
    plan, by_title = [], defaultdict(list)

    def add(x, dst, why):
        s, e = os.path.splitext(dst)
        k = 2
        while dst.lower() in taken:
            dst, k = f"{s} ({k}){e}", k + 1
        taken.add(dst.lower())
        plan.append({"src": x["Path"], "dst": dst, "id": x["ID"], "kind": "folder" if x["IsDir"] else "file",
                     "reason": why})

    # emulator program folders move whole
    for x in xs:
        rel = x["Path"][len(G) + 1:] if x["Path"].startswith(G + "/") else None
        if x["IsDir"] and rel in EMU:
            add(x, f"{G}/Emulators/{EMU[rel]}", "emulator program")
    for x in xs:
        if x["IsDir"] or not x["Path"].startswith(G + "/"):
            continue
        rel = x["Path"][len(G) + 1:]
        src = next(((s, sysname) for s, sysname in SRC if rel.startswith(s + "/")), None)
        if not src:
            continue
        s, system = src
        sub = rel[len(s) + 1:]
        n = x["Name"]
        if CORE.search(n):
            add(x, f"{G}/Emulators/Analogue Pocket Cores/{n}", "Analogue Pocket core")
            continue
        if not n.lower().endswith(ROMX):
            add(x, f"{G}/ROMs/{system}/{sub}", "set file (readme/nfo) kept with its system")
            continue
        if system == "Genesis" and (n.lower().endswith(".32x") or "(32x)" in n.lower()):
            system = "32X"
        cls, _ = classify(n) if system not in ("BIOS", "SNES/Collections", "PS1", "Switch") else ("keep", "")
        if cls in ("non-US", "modded", "public-domain homebrew") or cls.startswith("bad dump"):
            folder = {"non-US": "Non-US", "modded": "Modded", "public-domain homebrew": "Homebrew"}.get(cls, "Bad-Dumps")
            add(x, f"99-Review/ROMs-Removed/{folder}/{x['Path']}", f"{cls} ROM (Sean 2026-10-17)")
            continue
        if system in ("BIOS", "SNES/Collections", "PS1", "Switch"):
            add(x, f"{G}/ROMs/{system}/{sub}", f"-> {system}")
            continue
        by_title[(system, title_key(n))].append((x, sub))
    dupes = []
    for (system, t), items in by_title.items():
        keep = items
        if len(items) > 1:
            verified = [i for i in items if "[!]" in i[0]["Name"]]
            verified.sort(key=lambda i: rev(i[0]["Name"]), reverse=True)  # newest revision first
            zips = [i for i in items if i[0]["Name"].lower().endswith(".zip")]
            sevens = [i for i in items if i[0]["Name"].lower().endswith(".7z")]
            if not verified and zips and sevens and len(zips) + len(sevens) == len(items) and len(zips) == 1:
                verified = zips  # same game as .zip and .7z: FPGA cores and most emulators read .zip, not .7z
            if verified:
                keep = [verified[0]]
                for i in items:
                    if i is not verified[0]:
                        add(i[0], f"99-Review/Duplicates/{i[0]['Path']}", f"same game as {verified[0][0]['Name']} ([!] kept)")
            else:
                dupes.append((system, [i[0]["Name"] for i in items]))
        for x, sub in keep:
            add(x, f"{G}/ROMs/{system}/{os.path.basename(sub)}", f"-> {system}")
    w = csv.DictWriter(open("assess/rom-library-plan.csv", "w", newline="", encoding="utf-8"),
                       fieldnames=["src", "dst", "id", "kind", "reason"])
    w.writeheader()
    w.writerows(plan)
    from collections import Counter
    c = Counter(p["dst"].split("/")[2] if p["dst"].startswith(G + "/ROMs/") else
                ("Emulators" if p["dst"].startswith(G + "/Emulators") else "/".join(p["dst"].split("/")[:3])) for p in plan)
    print(f"{len(plan)} moves:", sorted(c.items(), key=lambda t: -t[1]))
    print(f"same title twice, no [!] (kept all): {len(dupes)}", dupes[:6])


if __name__ == "__main__":
    main(*sys.argv[1:2])
