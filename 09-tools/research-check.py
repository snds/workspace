#!/usr/bin/env python3
"""research-check.py — the research network's L3 measurement (framework #19 §4, lead-research).

Checks the measurable shape of a research finding written in lead-research's report format:

  depth       a `**Depth.** D0–D4` line, with an `as of` date
  confidence  a `**Confidence.**` line naming a framework #04 tier
  sources     a `## Sources` list; every entry dated (a year) and identified (DOI, arXiv id,
              ISBN, URL or domain, or an archive reference) and saying how it was checked
  citations   every in-text `[n]` resolves to a numbered source; every source is cited
  quotes      no quotation over 15 words (code blocks, frontmatter and the Sources list excluded)
  retro       a `## Retro` section with at least one line

Whether each claim is *supported* by what it cites is judged, not measured: a reviewer reads the
passage (#19 §4 gate 7). This script never fetches anything.

Usage:
  python3 09-tools/research-check.py <finding.md> [...] [--json]
  python3 09-tools/research-check.py --self-test

Exit: 0 every file passes · 1 a check failed · 2 usage or unreadable file.
Stdlib only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MAX_QUOTE_WORDS = 15

TIER = re.compile(
    r"\bTier\s*[1-5]\b|\b(evidenced|industry-supported|single high-value|expert judgment|preference)\b",
    re.I,
)
DEPTH = re.compile(r"^\*\*Depth\.\*\*\s*D([0-4])\b(.*)$", re.M)
CONF = re.compile(r"^\*\*Confidence\.\*\*(.*)$", re.M)
AS_OF = re.compile(r"\bas of\s+\d{4}(-\d{2}){0,2}\b", re.I)
YEAR = re.compile(r"\b(1[5-9]\d{2}|20\d{2})\b")
IDENT = re.compile(
    r"doi:\s*10\.\d{4,}/\S+|10\.\d{4,}/\S+|arxiv:\s*\d{4}\.\d{4,5}|\bISBN[\s:-]*[\dX-]{10,17}"
    r"|https?://\S+|\b[a-z0-9-]+(\.[a-z0-9-]+)*\.(org|com|net|gov|edu|io|dev|ac\.uk|int)\b"
    r"|\b(box|folder|collection|repository)\b",
    re.I,
)
CHECKED = re.compile(r"checked by search|opened\s+\d{4}|accessed\s+\d{4}|from training knowledge", re.I)
CITE = re.compile(r"\[(\d+(?:\s*[,–-]\s*\d+)*)\]")
QUOTE = re.compile(r"[\"“]([^\"”\n]{3,})[\"”]")


def _sections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    name = ""
    buf: list[str] = []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            out[name] = "\n".join(buf)
            name, buf = m.group(1).strip().lower(), []
        else:
            buf.append(line)
    out[name] = "\n".join(buf)
    return out


def _strip(text: str) -> str:
    """The text with frontmatter and fenced code removed."""
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            text = text[end + 5 :]
    return re.sub(r"```.*?```", "", text, flags=re.S)


def _numbers(group: str) -> list[int]:
    nums: list[int] = []
    for part in re.split(r"\s*,\s*", group):
        if re.search(r"[–-]", part):
            a, b = re.split(r"\s*[–-]\s*", part)
            nums.extend(range(int(a), int(b) + 1))
        elif part.strip():
            nums.append(int(part))
    return nums


def check(text: str) -> list[str]:
    """The failures for one finding, each a short line naming the check."""
    fails: list[str] = []
    body = _strip(text)
    secs = _sections(body)

    d = DEPTH.search(body)
    if not d:
        fails.append("depth: no `**Depth.** D0–D4` line")
    elif not AS_OF.search(d.group(2)):
        fails.append("depth: the Depth line has no `as of YYYY-MM`")

    c = CONF.search(body)
    if not c:
        fails.append("confidence: no `**Confidence.**` line")
    elif not TIER.search(c.group(1)):
        fails.append("confidence: the Confidence line names no framework #04 tier")

    sources_text = secs.get("sources")
    numbered: dict[int, str] = {}
    if sources_text is None:
        fails.append("sources: no `## Sources` section")
    else:
        for line in sources_text.splitlines():
            m = re.match(r"^\s*(\d+)\.\s+(.*)$", line)
            if m:
                numbered[int(m.group(1))] = m.group(2)
            elif numbered and line.startswith("   ") and line.strip():
                last = max(numbered)
                numbered[last] += " " + line.strip()
        if not numbered:
            fails.append("sources: the Sources list has no numbered entries")
        for n, entry in sorted(numbered.items()):
            # The publication date, not the date it was checked.
            published = CHECKED.split(entry)[0]
            # An undated page says so ("n.d."); then the date it was checked is its as-of.
            undated_ok = "n.d." in published and YEAR.search(entry[len(published):])
            if not YEAR.search(published) and not undated_ok:
                fails.append(f"sources: [{n}] has no date")
            if not IDENT.search(entry):
                fails.append(f"sources: [{n}] has no identifier (DOI, arXiv id, ISBN, URL, archive)")
            if not CHECKED.search(entry):
                fails.append(f"sources: [{n}] doesn't say how it was checked")

    prose = "\n".join(v for k, v in secs.items() if k != "sources")
    cited: set[int] = set()
    for m in CITE.finditer(prose):
        for n in _numbers(m.group(1)):
            cited.add(n)
            if n not in numbered:
                fails.append(f"citations: [{n}] cites no source")
    for n in sorted(set(numbered) - cited):
        fails.append(f"citations: source [{n}] is never cited")

    for m in QUOTE.finditer(prose):
        words = len(m.group(1).split())
        if words > MAX_QUOTE_WORDS:
            fails.append(f"quotes: a quotation of {words} words (limit {MAX_QUOTE_WORDS}): “{' '.join(m.group(1).split()[:6])} …”")

    retro = secs.get("retro")
    if retro is None:
        fails.append("retro: no `## Retro` section")
    elif not retro.strip():
        fails.append("retro: the Retro section is empty")
    return fails


GOOD = """# Does dark mode reduce eye strain?

**Answer.** The evidence is weak and mixed; no study measured strain directly [1][2].
**Depth.** D1 · not complete; one pass · as of 2026-10-22
**Confidence.** Tier 4 · expert judgment — two small studies, different measures — would change if a study measured strain directly

## Findings
Reading speed differed little between modes [1]. One study preferred light text on dark at night [2].
The authors call it "a modest effect" [1].

## Sources
1. Example, A. (2019). A study of reading. Journal of Examples 1(1). doi:10.1000/example.1. Checked by search 2026-10-22.
2. Sample, B. (2022). Night reading. example.org/night. From training knowledge; not re-checked.

## Retro
Search terms in this field use "polarity", not "dark mode"; added to research-scientific.
"""

PLANTED = {
    "no depth line": (GOOD.replace("**Depth.** D1", "**Scope.** D1"), "depth: no"),
    "depth without as-of": (GOOD.replace(" · as of 2026-10-22", ""), "as of"),
    "no confidence tier": (GOOD.replace("Tier 4 · expert judgment", "pretty sure"), "names no framework #04 tier"),
    "undated source": (GOOD.replace("Example, A. (2019).", "Example, A."), "[1] has no date"),
    "n.d. with no checked date": (
        GOOD.replace("Sample, B. (2022). Night reading. example.org/night. From training knowledge; not re-checked.",
                     "Sample, B. (n.d.). Night reading. example.org/night. From training knowledge."),
        "[2] has no date",
    ),
    "source without identifier": (GOOD.replace(" example.org/night.", ""), "[2] has no identifier"),
    "source without how-checked": (GOOD.replace(" Checked by search 2026-10-22.", ""), "[1] doesn't say how"),
    "citation to nothing": (GOOD.replace("at night [2]", "at night [3]"), "[3] cites no source"),
    "uncited source": (GOOD.replace("at night [2]", "at night").replace("directly [1][2]", "directly [1]"), "source [2] is never cited"),
    "long quote": (
        GOOD.replace(
            '"a modest effect"',
            '"a modest effect that we could not distinguish from noise across the two conditions in either sample at all"',
        ),
        "quotes: a quotation of",
    ),
    "no retro": (GOOD.split("## Retro")[0], "retro: no"),
}


def self_test() -> int:
    bad = 0
    g = check(GOOD)
    if g:
        print(f"FAIL  the good fixture fails: {g}")
        bad += 1
    else:
        print("ok    the good fixture passes")
    for name, (text, expect) in PLANTED.items():
        fails = check(text)
        if any(expect in f for f in fails):
            print(f"ok    caught: {name}")
        else:
            print(f"FAIL  missed: {name} (got {fails})")
            bad += 1
    nd = GOOD.replace("Example, A. (2019).", "Example, A. (n.d.).")
    if check(nd):
        print(f"FAIL  n.d. with a checked date refused: {check(nd)}")
        bad += 1
    else:
        print("ok    n.d. with a checked date passes")
        # Code blocks and frontmatter are not prose: a long "quote" there is not a quotation.
    fenced = GOOD.replace("## Retro", '```\nx = "' + "word " * 30 + '"\n```\n\n## Retro')
    if check(fenced):
        print(f"FAIL  false fire on a fenced block: {check(fenced)}")
        bad += 1
    else:
        print("ok    no false fire on fenced code")
    print(f"research-check self-test: {'OK' if not bad else f'{bad} failure(s)'} — {len(PLANTED)} planted defects")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    as_json = "--json" in argv
    files = [a for a in argv if not a.startswith("--")]
    if not files:
        print(__doc__.strip().splitlines()[0])
        print("usage: research-check.py <finding.md> [...] [--json] | --self-test")
        return 2
    report: dict[str, list[str]] = {}
    for f in files:
        try:
            report[f] = check(Path(f).read_text(encoding="utf-8"))
        except OSError as e:
            print(f"research-check: {f}: {e}", file=sys.stderr)
            return 2
    if as_json:
        print(json.dumps(report, indent=2))
    else:
        for f, fails in report.items():
            print(f"{'ok  ' if not fails else 'FAIL'}  {f}")
            for x in fails:
                print(f"      {x}")
    return 1 if any(report.values()) else 0


if __name__ == "__main__":
    if "--intent-cases" in sys.argv[1:]:  # the intent gate's replay (intent_cases.py)
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import intent_cases
        sys.exit(intent_cases.main(__file__))
    sys.exit(main(sys.argv[1:]))
