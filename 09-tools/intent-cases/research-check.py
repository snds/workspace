"""research-check.py's intent cases: what research.depth, research.confidence-stated,
research.dates, research.citations-resolve, research.quote-length and research.retro are meant to
catch in a finding written in lead-research's report format. The fixtures are this file's own, so
editing the tool's self-test can't move them."""

GOOD = """# Does dark mode reduce eye strain?

**Answer.** The evidence is weak and mixed; no study measured strain directly [1][2].
**Depth.** D1 · not complete; one pass · as of 2026-10-22
**Confidence.** Tier 4 · expert judgment — two small studies, different measures — would change if a study measured strain directly

## Findings
Reading speed differed little between modes [1]. One study preferred light text on dark at night [2].
The authors call it "a modest effect" [1].

```
"a quotation inside a code block may run on for as long as it likes without counting at all here"
```

## Sources
1. Example, A. (2019). A study of reading. Journal of Examples 1(1). doi:10.1000/example.1. Checked by search 2026-10-22.
2. Sample, B. (2022). Night reading. example.org/night. From training knowledge; not re-checked.

## Retro
Search terms in this field use "polarity", not "dark mode"; added to research-scientific.
"""


def case(cid, expect, text, exit_code, shows):
    return {"id": cid, "expect": expect, "files": {"finding.md": text}, "args": ["finding.md"],
            "exit": exit_code, "shows": shows}


def planted(cid, expect, old, new, shows):
    assert old in GOOD, cid
    return case(cid, expect, GOOD.replace(old, new), 1, ["FAIL  finding.md", shows])


LONG = '"a modest effect that we could not distinguish from noise across the two conditions in either sample at all"'

CASES = [
    case("clean", "a finding with depth, tier, dated identified sources, resolving citations, short quotes and a retro passes",
         GOOD, 0, ["ok    finding.md"]),
    planted("research.depth/missing", "no Depth line fails", "**Depth.** D1", "**Scope.** D1", "depth: no"),
    planted("research.depth/no-as-of", "a Depth line with no as-of date fails", " · as of 2026-10-22", "", "as of"),
    planted("research.confidence-stated", "a Confidence line naming no framework #04 tier fails",
            "Tier 4 · expert judgment", "pretty sure", "names no framework #04 tier"),
    planted("research.dates/undated", "a source with no year fails", "Example, A. (2019).", "Example, A.", "[1] has no date"),
    planted("research.dates/nd-unchecked", "n.d. with no checked date fails",
            "Sample, B. (2022). Night reading. example.org/night. From training knowledge; not re-checked.",
            "Sample, B. (n.d.). Night reading. example.org/night. From training knowledge.", "[2] has no date"),
    planted("research.dates/no-identifier", "a source with no DOI, URL, domain or archive reference fails",
            " example.org/night.", "", "[2] has no identifier"),
    planted("research.dates/no-how-checked", "a source that doesn't say how it was checked fails",
            " Checked by search 2026-10-22.", "", "[1] doesn't say how"),
    planted("research.citations-resolve/to-nothing", "a citation to no numbered source fails",
            "at night [2]", "at night [3]", "[3] cites no source"),
    case("research.citations-resolve/uncited", "a source nothing cites fails",
         GOOD.replace("at night [2]", "at night").replace("directly [1][2]", "directly [1]"), 1,
         ["source [2] is never cited"]),
    planted("research.quote-length", "a quotation over 15 words fails", '"a modest effect"', LONG, "quotes: a quotation of 19 words (limit 15)"),
    planted("research.retro", "no Retro section fails", "## Retro", "## Notes", "retro: no `## Retro` section"),
    case("unreadable", "a file that isn't there is a usage error, not a pass",
         GOOD, 2, ["research-check: missing.md"]) | {"args": ["missing.md"]},
]
