"""Plan (read-only) folding 04-Creative/09-To-Audit into 02-Work/LinkedIn project groups and elsewhere.

Sean's answers (2026-10-17): groups as proposed; same project in both trees -> merge; dumps and loose files are
sorted file by file like earlier loose sorts: LinkedIn context first, then elsewhere in Drive, then obvious brand
material -> 03-Marketing, else an Unsorted folder (LinkedIn/09-Unsorted, or 04-Creative/09-Unsorted for
non-LinkedIn files). 09-To-Audit is last in 04-Creative, so emptying it leaves no gap.

Folder placement: a destination that doesn't exist yet gets a true folder move (IDs and links survive); an
existing destination is merged file by file (identical MD5 -> 99-Review/Duplicates, different -> " (2)").
A unit folder that has other units nested inside moves only its own direct files.

Writes assess/audit-exec-{1-li,2-units,3-loose,4-empty}.csv for bulk_move.py, and assess/audit-exec-report.md.

Usage:
    .venv/Scripts/python -I tools/audit_execute_plan.py
"""
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from audit_map import DUMP, unit_of  # noqa: E402
from docs_sort import RULES as DOC_RULES  # noqa: E402

C = "04-Creative"
T = f"{C}/09-To-Audit"
A = f"{T}/WORK-LI/"
L = f"{C}/02-Work/LinkedIn"
CU = f"{C}/09-Unsorted"
R = f"{C}/04-Resources"

LI_GROUP = {  # existing LinkedIn folders -> group (pairs merge into the first-named folder)
    "Art Deco 2.2": "01-Design-System", "Art Deco 2.3": "01-Design-System", "LI-DaVinci-Reference": "01-Design-System",
    "LI-DaVinci-Reference - Pre-refresh": "01-Design-System", "LinkedIn-Glyphs-Mobile": "01-Design-System",
    "Merlin": "02-Internal-Apps", "Nuage": "02-Internal-Apps", "Raptor": "02-Internal-Apps",
    "InfluencerBranding": "03-Marketing", "Newsdesk (Pulitzer)": "05-Newsdesk",
    "LI Responsive Hack": "06-Prototypes", "LI-Proto": "06-Prototypes", "InvisionApp": "06-Prototypes",
    "InvisionEmail": "06-Prototypes", "Tester": "06-Prototypes", "Offline": "06-Prototypes",
    "LI Notes": "08-Process-and-Resources", "Process and resources": "08-Process-and-Resources",
    "LI Freelance Package": "08-Process-and-Resources",
}
LI_MERGE = {"Internal Apps - Merlin": "Merlin", "Internal Apps - Nuage": "Nuage", "Internal Apps - Raptor": "Raptor",
            "Newsdesk": "Newsdesk (Pulitzer)", "Process_and_resources-2015-11-03": "Process and resources"}

# dump/no-signal folder units placed whole by name (judgment from names, 2026-10-17)
FOLDER_PLACE = {
    "!Work/!current": f"{L}/05-Newsdesk/Newsdesk (Pulitzer)",
    "!Work/SNDS.key": f"{C}/01-SNDS-Design/SNDS.key",
    "!Work/SOURCE_V2_hyr_layout.sketch": f"{L}/09-Unsorted/SOURCE_V2_hyr_layout.sketch",
    "!Work/ai-svg-export-master": f"{R}/Scripts/ai-svg-export-master",
    "!Work/linkedin_eval_project-14042014": f"{L}/01-Design-System/linkedin_eval_project-14042014",
    "Downloads Backup/01-For Product Review": f"{L}/03-Marketing/Company Pages - For Product Review",
    "Downloads Backup/Art Deco 1.9": f"{L}/01-Design-System/Art Deco 1.9",
    "Downloads Backup/FreeVector-Apple-Vector-Icon": f"{R}/FreeVector-Apple-Vector-Icon",
    "Downloads Backup/In": f"{L}/09-Unsorted/In",
    "Downloads Backup/InVision Logo Kit": f"{R}/InVision Logo Kit",
    "Downloads Backup/Orbitron-Light": f"{C}/05-Fonts/Orbitron/theleagueof-orbitron-13e6a52-source",
    "Downloads Backup/Uncompressed-GoldenEye-007": "09-Audio/Other/GoldenEye 007",
    "Downloads Backup/Vector_-_Tire_Tracks_by_DragonArt_(Vector_Only)": f"{R}/Vector - Tire Tracks by DragonArt",
    "Downloads Backup/WhatColourIsIt.saver": "11-Tech/Apps/Mac/WhatColourIsIt.saver",
    "Downloads Backup/df_osx": "10-Gaming/Games/Dwarf Fortress (macOS)",
    "Downloads Backup/filter-breakdown specs": f"{L}/09-Unsorted/filter-breakdown specs",
    "Downloads Backup/iStock_000048963372_Illustration": f"{R}/iStock_000048963372_Illustration",
    "Downloads Backup/select_all_slices.sketchplugin": f"{R}/Sketch Plugins/select_all_slices.sketchplugin",
    "Downloads Backup/tire_tracks": f"{R}/FreeVector-Tire-Tracks",
    "GDRIVE-Backup/Personal/00 - !dump/For Bam": f"{L}/09-Unsorted/For Bam",
    "GDRIVE-Backup/Personal/00 - !dump/IM_icons": f"{R}/IM_icons",
    "GDRIVE-Backup/Personal/00 - !dump/Influencers": f"{L}/03-Marketing/InfluencerBranding/Influencers",
    "GDRIVE-Backup/Personal/00 - !dump/Jobs-TF-Header-Revs-022012": f"{L}/03-Marketing/Jobs-TF-Header-Revs-022012",
    "GDRIVE-Backup/Personal/00 - !dump/Keyamoon-IcoMoon--limited--ca1296a": f"{R}/Keyamoon-IcoMoon--limited--ca1296a",
    "GDRIVE-Backup/Personal/00 - !dump/LinkedIn-Glyphs": f"{L}/01-Design-System/LinkedIn-Glyphs",
    "GDRIVE-Backup/Personal/00 - !dump/SubtlePatterns_volume_1": f"{R}/SubtlePatterns_volume_1",
    "GDRIVE-Backup/Personal/00 - !dump/SubtlePatterns_volume_2": f"{R}/SubtlePatterns_volume_2",
    "GDRIVE-Backup/Personal/00 - !dump/SubtlePatterns_volume_3": f"{R}/SubtlePatterns_volume_3",
    "GDRIVE-Backup/Personal/00 - !dump/diamond_upholstery": f"{R}/diamond_upholstery",
    "GDRIVE-Backup/Personal/00 - !dump/iStock_000020839611_Illustration": f"{R}/iStock_000020839611_Illustration",
    "GDRIVE-Backup/Personal/00 - !dump/social_icons": f"{R}/social_icons",
    "GDRIVE-Backup/Personal/00 - In Progress/DOS": "10-Gaming/DOS Games/Shareware Demos",
    "GDRIVE-Backup/Personal/00 - In Progress/DaVinci Reference": f"{L}/01-Design-System/DaVinci Reference",
    "GDRIVE-Backup/Personal/00 - In Progress/Talent Pipeline Site": f"{L}/03-Marketing/Talent Pipeline Site",
    "GDRIVE-Backup/Personal/00 - Misc Projects/Follow-on Fake Check": f"{C}/03-Personal/Follow-on Fake Check",
    "GDRIVE-Backup/Personal/01 - MarCom/00 - Misc": f"{L}/03-Marketing/MarCom - Misc",
    "GDRIVE-Backup/Personal/05 - Lu UI Project": f"{L}/06-Prototypes/Lu UI Project",
    "GDRIVE-Backup/Personal/06 - CAP-Recruiter": f"{L}/06-Prototypes/CAP-Recruiter",
    "GDRIVE-Backup/Personal/06 - CAP-Recruiter/Reference": f"{L}/06-Prototypes/CAP-Recruiter/Reference",
    "GDRIVE-Backup/Personal/08 - DeveloperNetwork": f"{L}/03-Marketing/DeveloperNetwork",
    "GDRIVE-Backup/Personal/09 - Cornerstone/Mocks": f"{L}/03-Marketing/Cornerstone/Mocks",
    "GDRIVE-Backup/Personal/09 - Cornerstone/Source": f"{L}/03-Marketing/Cornerstone/Source",
    "GDRIVE-Backup/Personal/09 - Cornerstone/Wires": f"{L}/03-Marketing/Cornerstone/Wires",
    "GDRIVE-Backup/Personal/11 - go-product": f"{L}/06-Prototypes/go-product",
    "GDRIVE-Backup/Personal/12 - InjectJS": f"{L}/06-Prototypes/InjectJS",
}
GENERIC_LEAF = re.compile(r"^(archive|source|mocks?|wires?|reference|assets?|misc|photos?|resources?|development|"
                          r"old|final|current|working|files|design|images?|exports?|backup)$", re.I)

LI_KW = [  # LinkedIn context from a file name, first match wins
    ("05-Newsdesk", r"newsdesk|pulitzer"),
    ("07-Brand-and-Swag", r"shirt|jacket|swag|sticker|embroider|hoodie"),
    ("04-Premium", r"premium|pricing|sales order"),
    ("02-Internal-Apps", r"nuage|merlin|raptor|lynx|xlnt|inspector|plato|dataman|spectrometer|\bglass\b|\bued\b|ued-|"
                         r"int-apps|office ?hours|\biad\b|iad[ ._(-]|\bump\b|hued|jobvite|voltron"),
    ("03-Marketing", r"talent|\btp-|jobs|recruit|adwords|campaign|landing|katyperry|influencer|microsite|smb|marcom|"
                     r"compan|cp-|cp only|300x250|newsletter|email|sparkle|rotator|seo|wechat|skype|privacy|"
                     r"safety.center|linkedin-frame|branson|core ?roundup"),
    ("01-Design-System", r"davinci|art ?deco|shift|glyph|icons?\b|icons?[-_]|\bnav|global.?nav|topcard|\bnus\b|nus-|"
                         r"updates?_|shares?_|hovercard|tabs|density|pattern|spec|data ?viz|forms|grid|swatch|"
                         r"colou?r|palette|style|component|browser.mock|layout|badge|insight|connect.flow"),
    ("06-Prototypes", r"proto|invision|hack|tester|flow"),
    ("08-Process-and-Resources", r"process|file structure|framework|template|stock-photo|istock|dreamstime|"
                                 r"^\d{8,}\.jpe?g$|^\d{6,}_\d+\.jpg$"),
]
ELSEWHERE = [  # (regex on lower-cased name, destination folder)
    (r"strengthfinder|gallup|csod\.com|scorm|lynda addendum", "01-Documents/04-Career"),
    (r"\.ics$", "01-Documents/07-Personal"),
    (r"house layout|garage|fence|larkspur|_fp\.", "01-Documents/03-Housing"),
    (r"svlan", f"{C}/03-Personal/Silicon Valley LAN"),
    (r"tap-ui|pps-admin|^ntx\.", f"{C}/02-Work/Proofpoint"),
    (r"lcars", f"{C}/06-Reference/Star Trek/LCARS"),
    (r"^legion\.", "05-Projects/old-legion"),
    (r"\d{3,4}x\d{3,4}\.(jpe?g|png)$|wallpaper", "07-Images/Wallpapers"),
    (r"\.(mp3|ogg|wav|flac|m4a)$", "09-Audio/Other"),
    (r"chocolatedoom|diablo|\.pin$", "10-Gaming/Mods-Patches"),
    (r"\.jsx$", f"{R}/Scripts"),
    (r"clarity-|^material\.|stickersheet|whiteframes|baseline-grid|^shadows\.|^examples\.|devcheatsheet",
     f"{R}/UI Kits"),
]
BRAND = r"linkedin|\bli[-_ ]|^li\w*-|logo|brand|in-?bug"
GENERIC_NAME = re.compile(r"^(untitled.*|image\d*|screen ?shot.*|\d{1,3}|copy.*|unknown|preview.*|metadata|data|version|"
                          r"readme.*|license.*|index|style|demo.*|icon.*|logo|_ds_store|\.ds_store)$", re.I)
DOCS = (".pdf", ".doc", ".docx", ".txt", ".rtf", ".xls", ".xlsx", ".csv", ".pages", ".numbers", ".odt")
JUNK = {".ds_store", "_ds_store", "thumbs.db", "desktop.ini"}


def main():
    au = json.load(open("assess/li-09-To-Audit.json", encoding="utf-8"))
    li = json.load(open("assess/li-02-Work_LinkedIn.json", encoding="utf-8"))
    drive = json.load(open("assess/drive.json", encoding="utf-8"))
    rows_map = {r["unit"]: r for r in csv.DictReader(open("assess/audit-map.csv", encoding="utf-8"))}
    md5 = lambda x: (x.get("Hashes") or {}).get("md5")  # noqa: E731
    # virtual tree of the destination side: path(lower) -> md5 ('' for dirs)
    vt = {}
    for x in drive:
        if not x["Path"].startswith((T + "/", L + "/", "99-Review/")):
            vt[x["Path"].lower()] = "" if x["IsDir"] else (md5(x) or "?")
    elsewhere_md5 = {md5(x): x["Path"] for x in drive if not x["IsDir"] and md5(x)
                     and not x["Path"].startswith((T + "/", "99-Review/"))}
    name_dirs = defaultdict(set)
    for x in drive:
        if not x["IsDir"] and not x["Path"].startswith((T + "/", L + "/", "99-Review/")):
            name_dirs[x["Name"].casefold()].add(os.path.dirname(x["Path"]))
    plans = {k: [] for k in ("1-li", "2-units", "3-loose")}
    report = Counter()

    def vt_add(path, is_dir, h=""):
        parts = path.split("/")
        for i in range(1, len(parts)):
            vt.setdefault("/".join(parts[:i]).lower(), "")
        vt[path.lower()] = "" if is_dir else h

    def free(dst, h):
        """Destination for a file: '' if identical exists (duplicate), else dst or 'name (n).ext'."""
        if dst.lower() not in vt:
            return dst
        if vt[dst.lower()] and vt[dst.lower()] == h:
            return ""
        s, e = os.path.splitext(dst)
        n = 2
        while f"{s} ({n}){e}".lower() in vt:
            n += 1
        return f"{s} ({n}){e}"

    def move_file(step, x, dst, why):
        h = md5(x) or "?"
        if x["Name"].lower() in JUNK:
            plans[step].append(row(x, f"99-Review/Empty-or-Junk/{x['Path']}", "file", "macOS/Windows junk file"))
            return
        d = free(dst, h)
        if not d:
            plans[step].append(row(x, f"99-Review/Duplicates/{x['Path']}", "file", f"identical to {dst}"))
            report["duplicate (identical at destination)"] += 1
            return
        vt_add(d, False, h)
        plans[step].append(row(x, d, "file", why))

    def row(x, dst, kind, why):
        return {"src": x["Path"], "dst": dst, "id": x["ID"], "kind": kind, "reason": why}

    kids = defaultdict(list)
    for x in au + li:
        kids[os.path.dirname(x["Path"])].append(x)
    byp = {x["Path"]: x for x in au + li}

    def place_tree(step, src, dst, why, nested_units=()):
        """Move folder src to dst: whole-folder move if dst is free, else merge children."""
        own_files_only = any(n.startswith(src + "/") for n in nested_units)
        if not own_files_only and dst.lower() not in vt and src in byp:
            plans[step].append(row(byp[src], dst, "folder", why))
            for x in au + li:
                if x["Path"].startswith(src + "/"):
                    vt_add(dst + x["Path"][len(src):], x["IsDir"], md5(x) or "")
            vt_add(dst, True)
            return
        for c in kids[src]:
            if c["IsDir"]:
                if own_files_only:
                    continue  # nested units are placed on their own
                place_tree(step, c["Path"], f"{dst}/{c['Name']}", why)
            else:
                move_file(step, c, f"{dst}/{c['Name']}", why + " (merged)")

    # 1. existing LinkedIn folders into groups (pairs merge)
    for name, g in LI_GROUP.items():
        place_tree("1-li", f"{L}/{name}", f"{L}/{g}/{name}", f"LinkedIn project -> {g}")
    for src, into in LI_MERGE.items():
        place_tree("1-li", f"{L}/{src}", f"{L}/{LI_GROUP[into]}/{into}", f"same project as {into} (merge)")
    li_projects = {}  # project folder name (casefold) -> its new path, for file-name context
    for name, g in LI_GROUP.items():
        li_projects[name.casefold()] = f"{L}/{g}/{name}"
    li_file_home = defaultdict(set)
    for x in li:
        if not x["IsDir"] and x["Path"].count("/") > L.count("/") + 1:
            top = x["Path"][len(L) + 1:].split("/")[0]
            home = li_projects.get(LI_MERGE.get(top, top).casefold())
            if home:
                li_file_home[x["Name"].casefold()].add(home)

    # 2. audit units
    units = defaultdict(list)
    for x in au:
        if not x["IsDir"] and x["Path"].startswith(A):
            units[unit_of(x["Path"])].append(x)
    unit_dirs = {u: A + u for u in units}
    loose_sets = []  # (files, provenance, linkedin_context)
    for u, fs in sorted(units.items()):
        r = rows_map.get(u, {})
        g = r.get("proposed_group", "09-Unsorted")
        nested = [d for v, d in unit_dirs.items() if v != u and d.startswith(unit_dirs[u] + "/")]
        if u in FOLDER_PLACE:
            place_tree("2-units", unit_dirs[u], FOLDER_PLACE[u], "placed by name (dump/no-signal unit)", nested)
            report["folder units placed by name"] += 1
            continue
        if g.startswith("09-Unsorted") or re.search(DUMP, u.lower()) or u == "!Work" or unit_dirs[u] not in byp:
            # loose files of a dump/no-signal unit (or a unit made of files at a backup's root)
            direct = [x for x in fs if os.path.dirname(x["Path"]) == unit_dirs[u]] if unit_dirs[u] in byp else fs
            deeper = [x for x in fs if x not in direct]
            loose_sets.append((direct, u, True))
            for x in deeper:  # sub-folders of a dump without their own unit: keep their shape under Unsorted
                move_file("2-units", x, f"{L}/09-Unsorted/{x['Path'][len(A):]}", "dump sub-folder, no context")
            continue
        leaf = u.split("/")[-1]
        leaf = re.sub(r"^\d+\s*[-_]\s*", "", leaf)
        if GENERIC_LEAF.match(leaf):
            parent = re.sub(r"^\d+\s*[-_]\s*", "", u.split("/")[-2])
            leaf = f"{parent} - {leaf}"
        home = li_projects.get(leaf.casefold())  # same project already in LinkedIn -> merge into it
        dst = home or f"{L}/{g}/{leaf}"
        place_tree("2-units", unit_dirs[u], dst, f"{g} ({r.get('confidence', '?')} confidence)"
                   + (" - merged with existing LinkedIn project" if home else ""), nested)
        report[f"units -> {g}"] += 1
    # loose files at the LinkedIn root and the non-WORK-LI folders of 09-To-Audit
    loose_sets.append(([x for x in li if not x["IsDir"] and os.path.dirname(x["Path"]) == L], "LinkedIn root", True))
    for sub in sorted({x["Path"].split("/")[2] for x in au if not x["Path"].startswith(A) and x["Path"].count("/") >= 3}):
        loose_sets.append(([x for x in au if not x["IsDir"] and x["Path"].startswith(f"{T}/{sub}/")], sub, False))

    # 3. loose-file sort
    for fs, prov, li_ctx in loose_sets:
        for x in fs:
            n = x["Name"].lower()
            h = md5(x)
            if n in JUNK:
                move_file("3-loose", x, "", "")
                continue
            if h and h in elsewhere_md5 and not elsewhere_md5[h].startswith(A):
                plans["3-loose"].append(row(x, f"99-Review/Duplicates/{x['Path']}", "file", f"identical to {elsewhere_md5[h]}"))
                report["loose: duplicate of a file elsewhere"] += 1
                continue
            dst, why = None, None
            if li_ctx:
                homes = li_file_home.get(n.casefold(), set())
                if len(homes) == 1:
                    dst, why = next(iter(homes)), "same file name in this LinkedIn project"
                else:
                    g = next((g for g, rx in LI_KW if re.search(rx, n)), None)
                    if g:
                        dst, why = f"{L}/{g}/Loose Files", f"LinkedIn context ({g}) from file name"
            if not dst:
                dirs = name_dirs.get(n.casefold(), set())
                if len(dirs) == 1 and len(os.path.splitext(n)[0]) >= 10 and not GENERIC_NAME.match(os.path.splitext(n)[0]):
                    dst, why = next(iter(dirs)), "same file name lives here"
                else:
                    hit = next((d for rx, d in ELSEWHERE if re.search(rx, n)), None) or \
                        (next((d for rx, d in DOC_RULES if re.search(rx, n)), None) if n.endswith(DOCS) else None)
                    if hit and not (li_ctx and hit == "01-Documents/04-Career" and "linkedin" in n and "lynda" not in n):
                        dst, why = hit, "context from file name (elsewhere in Drive)"
                    elif re.search(r"\.(ttf|otf)$", n):
                        dst, why = f"{C}/05-Fonts/{os.path.splitext(x['Name'])[0]}/desktop", "font -> font library"
            if not dst and li_ctx and re.search(BRAND, n):
                dst, why = f"{L}/03-Marketing/Loose Files", "obvious LinkedIn brand material"
            if not dst:
                if li_ctx:
                    rel = x["Path"][len(A):] if x["Path"].startswith(A) else x["Path"][len(L) + 1:]
                    dst, why = f"{L}/09-Unsorted/{os.path.dirname(rel)}".rstrip("/"), "no context found"
                else:
                    dst, why = f"{CU}/{prov}", "no context found (not LinkedIn)"
            report[f"loose: {why.split(' (')[0]}"] += 1
            move_file("3-loose", x, f"{dst}/{x['Name']}", why)

    for k, rows in plans.items():
        with open(f"assess/audit-exec-{k}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["src", "dst", "id", "kind", "reason"])
            w.writeheader()
            w.writerows(rows)
    empties = [{"src": T, "dst": f"99-Review/Empty-or-Junk/{T}", "id": "", "kind": "folder-if-empty",
                "reason": "emptied after the audit fold-in"}]
    for src in LI_MERGE:
        empties.append({"src": f"{L}/{src}", "dst": f"99-Review/Empty-or-Junk/{L}/{src}", "id": "",
                        "kind": "folder-if-empty", "reason": "merged into its project"})
    with open("assess/audit-exec-4-empty.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["src", "dst", "id", "kind", "reason"])
        w.writeheader()
        w.writerows(empties)
    for k, rows in plans.items():
        print(k, len(rows), Counter(r["kind"] for r in rows))
    for k, v in sorted(report.items()):
        print(f"  {v:5d}  {k}")


if __name__ == "__main__":
    main()
