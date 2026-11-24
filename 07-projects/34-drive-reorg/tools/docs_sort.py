"""Plan sorting the loose files at the top of 01-Documents (and loose GDoc Files) into categories. Read-only.

Classification: name rules first; if no rule matches, the first page of text (PDF/TXT/RTF/DOCX) is tested
with the same rules. Secrets go to 02-Security, adult text to 12-Adult, hardware manuals to 11-Tech.
Unmatched files are left in place and listed. Name clashes get " (2)". Writes a CSV for bulk_move.py.

Usage:
    .venv/Scripts/python -I tools/docs_sort.py <local-dir> assess/drive.json <prefix> assess/docs-plan.csv
"""
import csv
import json
import os
import re
import sys
from collections import Counter

D = "01-Documents"
RULES = [  # first match wins; tested against lower-cased name, then first-page text
    (r"password|\bpw\b|secret ?key|publickey|\.asc$|2fa|two-factor|wordlist|acct info|recovery code|backup code",
     "02-Security"),
    (r"cum holy|wincest", "12-Adult"),
    (r"medical|clinical|patient|aetna|dental|informed consent|asrs|prescription|pharmacy|diagnos|lab result|"
     r"health|insurance card|nutrition report|parent tips|dr nasatir", f"{D}/01-Medical"),
    (r"ford|focus|lemon|audi|mach-e|geico|dmv|interrogator|defendant|discovery request|representation agreement|"
     r"outcome letter|letter to client|car statement|auto ?loan", f"{D}/06-Vehicles-Legal"),
    (r"mortgage|escrow|closing|refinanc|refi\b|lease|rental|deed|apprais|hoa|hidden crossing|propert|net sheet|"
     r"seller|buyer|homeowner|water cert|payoff|fence|flooring|furnace|hardscape|room plan|roscoe|honore|bolero|"
     r"ashland|condo|design guidelines|wiring instructions|amortization|1098|loancare|pre-approval|form 1003|"
     r"disclosure|commission statement|list packet|tpm|tenant|warranty deed|sales ?ord|garage|man-cave|rack mount",
     f"{D}/03-Housing"),
    (r"resume|cover letter|\bnda\b|employment|i-9|benefit|zuora|proofpoint|intuit|linkedin|talent development|"
     r"\bpfl\b|leave ack|okr|case study|design leadership|org.design|mule design|saas metrics|recruit|ux designer|"
     r"self-test|ux365|website feedback|demo story|degree|wet-signed|w4|w-4|pfpt|unemployment|edd", f"{D}/04-Career"),
    (r"mom|dad\b|death|estate|power of attorney|\bpoa\b|marriage|birth|genealog|rankin|dale|chris-phone|ken ?sands|"
     r"russ-mack|tod implementation|voter registration|passport|ds82|jury service|ambdr|nafm|cbp.form|"
     r"address confirmation", f"{D}/05-Family"),
    (r"1099|1040|w-?2\b|w-?9|tax|irs|f3911|f4868|statement|receipt|invoice|order|amazon|newegg|return|label|"
     r"chase|capital one|etrade|schwab|acorns|raymond|tiaa|fidelity|bank|credit card|payment|billing|\bach\b|"
     r"direct deposit|paystub|unclaimed|sallie mae|student loan|navient|portfolio|quarterly report|pastbills|"
     r"opt ?out|redelivery|usps|fedex|ups-|quote|insurance|policy|confirmation|bose|registration-payment|"
     r"budget|probiller|loan details|loan auth|hourly|alienware", f"{D}/02-Financial"),
    (r"hotel|ferry|tickets?|butchart|ivy hotel|aloft|sheraton|redwings|trip|vancouver|lfg|lanfest|reception",
     f"{D}/07-Personal/Travel"),
    (r"recipe|chicken|crab cake|remoulade|braised", f"{D}/07-Personal/Recipes"),
    (r"dnd|d&d|loot|kassoon|borderlands|skyrim|prodeus|riskofrain|outriders|meleme|\.dck$|eldrazi|gerard|nameless|"
     r"\bnim\b|scarhoof|factorio|game list|control-readme|gogcollection|collection", "10-Gaming/Notes"),
    (r"artists|playlist|beatport|albums|lastfm|spotify|bandcamp", "09-Audio/Exports"),
    (r"manual|tech ?spec|tech specs|-ups\.pdf|ups\.pdf|devcon|displayport|gpu switcher|pdrcontroller|coreomg|"
     r"a4sfx|x-1_manual|sm-x10|buster", "11-Tech/Hardware-Drivers/Manuals"),
    (r"^scan|skmbt|scn_|scan0000|doc0\d+|fax|printfile|^\d{8,}|tempdoc|generated|^summary|^forms|^list",
     f"{D}/09-Scans"),
    (r"books to read|pipe-smoking|marvin gaye|raindrop|tampermonkey|mousefix|filebot|app-launcher|fontbase|"
     r"field day|brain ?storm|notes?\b|new text document|text document|minted|addressbook|waitlist|"
     r"emailactivity|top-recipients|top-clickers|report_\d|rssi|r\.doc|letter|to whom", f"{D}/07-Personal"),
]


def first_text(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".pdf":
            from pypdf import PdfReader
            return " ".join((PdfReader(path).pages[0].extract_text() or "").split())[:1500]
        if ext in (".txt", ".rtf", ".csv", ".md", ".json", ".ics", ".eml"):
            return open(path, encoding="utf-8", errors="replace").read(1500)
        if ext == ".docx":
            import zipfile
            x = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8", "replace")
            return re.sub(r"<[^>]+>", " ", x)[:1500]
    except Exception:  # noqa: BLE001
        pass
    return ""


def classify(name, text):
    for src, s in (("name", name.lower()), ("text", text.lower())):
        if not s:
            continue
        for rx, dest in RULES:
            if re.search(rx, s):
                return dest, src
    return None, ""


def main(local, listing, prefix, out):
    xs = json.load(open(listing, encoding="utf-8"))
    depth = prefix.count("/") + 1
    loose = [x for x in xs if not x["IsDir"] and x["Path"].startswith(prefix + "/") and x["Path"].count("/") == depth]
    taken = {x["Path"].lower() for x in xs}
    plan, left = [], []
    for x in loose:
        p = os.path.join(local, x["Name"])
        dest, how = classify(x["Name"], "")
        if not dest:
            dest, how = classify("", first_text(p))
        if not dest:
            left.append(x["Name"])
            continue
        dst = f"{dest}/{x['Name']}"
        s, e = os.path.splitext(dst)
        k = 2
        while dst.lower() in taken:
            dst, k = f"{s} ({k}){e}", k + 1
        taken.add(dst.lower())
        plan.append({"src": x["Path"], "dst": dst, "id": x["ID"], "reason": f"by {how}"})
    w = csv.DictWriter(open(out, "w", newline="", encoding="utf-8"), fieldnames=["src", "dst", "id", "reason"])
    w.writeheader()
    w.writerows(plan)
    open(out.replace(".csv", "-unmatched.txt"), "w", encoding="utf-8").write("\n".join(left) + "\n")
    print(f"{len(loose)} loose; planned {len(plan)}; unmatched {len(left)}")
    print(sorted(Counter(p["dst"].rsplit("/", 1)[0] for p in plan).items(), key=lambda t: -t[1]))
    print(Counter(p["reason"] for p in plan))


if __name__ == "__main__":
    main(*sys.argv[1:5])
