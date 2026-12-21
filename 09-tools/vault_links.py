#!/usr/bin/env python3
"""vault_links.py — the one place that reads and resolves the workspace's [[wikilinks]].

The workspace keeps short [[links]] (Sean, 2026-12-21: "Synapse engine, Warpcore UI"; Obsidian is
an optional viewer). Before this module each checker parsed links its own way, so a link could
pass one check and fail another. They now share these rules, the same ones Obsidian follows:

  parse    `[[target#heading|alias]]`, `[[target#^block]]`, `![[embed]]`, and `\\|` (the pipe
           escaped inside a Markdown table). Links inside code are not links.
  resolve  in order: a path to a tracked file (with or without `.md`), then a name. A name is
           a tracked file's base name, a SKILL.md's folder name, or a front matter alias. Notes
           (Markdown outside dot-folders) win over other files with that name. One match
           resolves; two or more is ambiguous (Obsidian would pick by folder closeness,
           which no other viewer reproduces, so the report names them); none is broken.
  anchor   `#heading` must match a heading in the target (case and spacing ignored, as in
           Obsidian); `#^id` must match a `^id` block mark.

Stdlib only. Synapse's sy-index is the full engine (index, backlinks, moves); this module is the
workspace's own check, so the harness works with nothing else installed.

Usage:
    python3 09-tools/vault_links.py report [--json] [--all]   # broken, ambiguous, bad anchors
    python3 09-tools/vault_links.py --self-test

`report` skips _archive/, templates and session logs unless --all. It is read-only and always
exits 0: validate-integrity.py is the gate for broken links.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"(!?)\[\[([^\]\n]+?)\]\]")
FENCE = re.compile(r"```.*?```", re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")
HEADING = re.compile(r"^#{1,6}[ \t]+(.+?)[ \t#]*$", re.M)
BLOCK_ID = re.compile(r"(?:^|\s)\^([A-Za-z0-9-]+)[ \t]*$", re.M)


def strip_code(text: str) -> str:
    """Blank out fenced and inline code, keeping line numbers."""
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    return INLINE_CODE.sub(blank, FENCE.sub(blank, text))


def parse(text: str) -> List[dict]:
    """Every link in prose: target, heading, block, alias, embed, line (1-based)."""
    scan = strip_code(text)
    out = []
    for m in LINK.finditer(scan):
        inner = m.group(2).replace("\\|", "|")
        body, _, alias = inner.partition("|")
        target, _, anchor = body.partition("#")
        target, anchor = target.strip().rstrip("\\"), anchor.strip()
        if target.startswith("<"):
            continue
        heading = block = None
        if anchor.startswith("^"):
            block = anchor[1:]
        elif anchor:
            heading = anchor.split("#")[-1]  # [[note#A#B]] points at sub-heading B
        out.append({"target": target, "heading": heading, "block": block, "alias": alias.strip() or None,
                    "embed": m.group(1) == "!", "line": scan.count("\n", 0, m.start()) + 1})
    return out


def targets(text: str) -> List[str]:
    """Just the non-empty targets (what most checks need)."""
    return [l["target"] for l in parse(text) if l["target"]]


def aliases_in(text: str) -> List[str]:
    """Front matter `aliases`, as a flow list (`[a, b]`) or a block list (contract 3.0).
    Only the front matter counts: an `aliases:` example in the body is not an alias."""
    fm = re.match(r"---[ \t]*\n(.*?\n)---[ \t]*(?:\n|$)", text, re.S)
    if not fm:
        return []
    text = fm.group(1)
    m = re.search(r"^aliases:[ \t]*\[(.*?)\]", text, re.MULTILINE)
    if m:
        return [a.strip().strip("\"'") for a in m.group(1).split(",") if a.strip()]
    m = re.search(r"^aliases:[ \t]*\n((?:[ \t]+-[ \t]+.+\n?)+)", text, re.MULTILINE)
    if m:
        return [a.strip().strip("\"'") for a in re.findall(r"-[ \t]+(.+)", m.group(1)) if a.strip()]
    return []


def names_of(rel: str, text: Optional[str]) -> Set[str]:
    """The names one tracked file answers to."""
    p = Path(rel)
    names = {p.parent.name} if p.name == "SKILL.md" else {p.stem}
    if text is not None and p.suffix == ".md":
        names.update(aliases_in(text))
    return names


def heading_key(h: str) -> str:
    return " ".join(h.replace("[[", "").replace("]]", "").split()).lower()


def tracked(root: Path) -> List[str]:
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True)
    return [p for p in r.stdout.decode("utf-8", "replace").split("\0") if p]


class Index:
    """Names → tracked files, built once per run."""

    def __init__(self, root: Path = ROOT, files: Optional[Iterable[str]] = None):
        self.root = Path(root)
        self.files = set(tracked(self.root) if files is None else files)
        self.by_name: Dict[str, Set[str]] = {}
        self._text: Dict[str, str] = {}
        for rel in sorted(self.files):
            text = self.text(rel) if rel.endswith(".md") else None
            for n in names_of(rel, text):
                self.by_name.setdefault(n, set()).add(rel)

    def text(self, rel: str) -> str:
        if rel not in self._text:
            try:
                self._text[rel] = (self.root / rel).read_text(encoding="utf-8", errors="replace")
            except OSError:
                self._text[rel] = ""
        return self._text[rel]

    def resolve(self, target: str, source: Optional[str] = None) -> List[str]:
        """Matching tracked files: one = resolved, several = ambiguous, none = broken."""
        for cand in (target, target + ".md"):
            if cand in self.files:
                return [cand]
        hits = sorted(self.by_name.get(target, ()))
        # Prefer live notes: Markdown outside dot-folders (.claude/, .agents/ and .cursor/ hold
        # generated copies) and outside _archive/. Other files still resolve when nothing better does.
        notes = [h for h in hits if h.endswith(".md") and not skipped(h)
                 and not any(s.startswith(".") for s in h.split("/")[:-1])]
        hits = notes or hits
        if source and len(hits) > 1:  # a note beside the linking note wins, as in Obsidian
            here = [h for h in hits if Path(h).parent == Path(source).parent]
            hits = here if len(here) == 1 else hits
        return hits

    def has_heading(self, rel: str, heading: str) -> bool:
        want = heading_key(heading)
        return any(heading_key(h) == want for h in HEADING.findall(strip_code(self.text(rel))))

    def has_block(self, rel: str, block: str) -> bool:
        return block in BLOCK_ID.findall(self.text(rel))


def skipped(rel: str) -> bool:
    n = Path(rel).name
    return (rel.startswith("_archive/") or "/_archive/" in rel or rel.endswith("session-log.md")
            or "templates/" in rel or n.startswith("_template") or n.endswith("-template.md")
            or "node_modules/" in rel)


def report(root: Path = ROOT, everything: bool = False) -> dict:
    idx = Index(root)
    found: Dict[str, list] = {"broken": [], "ambiguous": [], "missing_heading": [], "missing_block": []}
    total = 0
    for rel in sorted(f for f in idx.files if f.endswith(".md")):
        if not everything and skipped(rel):
            continue
        for l in parse(idx.text(rel)):
            if not l["target"]:
                continue  # [[#heading]] inside the same note
            total += 1
            hits = idx.resolve(l["target"], rel)
            where = f"{rel}:{l['line']}"
            if not hits:
                found["broken"].append({"at": where, "target": l["target"]})
            elif len(hits) > 1:
                found["ambiguous"].append({"at": where, "target": l["target"], "matches": hits})
            elif l["heading"] and not idx.has_heading(hits[0], l["heading"]):
                found["missing_heading"].append({"at": where, "target": l["target"], "heading": l["heading"]})
            elif l["block"] and not idx.has_block(hits[0], l["block"]):
                found["missing_block"].append({"at": where, "target": l["target"], "block": l["block"]})
    return {"links": total, **{k: v for k, v in found.items()}}


def print_report(rep: dict) -> None:
    print(f"links: {rep['links']} · broken {len(rep['broken'])} · ambiguous {len(rep['ambiguous'])} · "
          f"missing heading {len(rep['missing_heading'])} · missing block {len(rep['missing_block'])}")
    for kind in ("broken", "ambiguous", "missing_heading", "missing_block"):
        rows = rep[kind]
        if not rows:
            continue
        print(f"\n{kind.replace('_', ' ')} (top targets):")
        for tgt, n in Counter(r["target"] for r in rows).most_common(15):
            first = next(r for r in rows if r["target"] == tgt)
            extra = f" → {', '.join(first['matches'])}" if kind == "ambiguous" else ""
            extra += f" #{first.get('heading') or ''}" if kind == "missing_heading" else ""
            print(f"  {n:>3}× [[{tgt}]] first at {first['at']}{extra}")


def self_test() -> int:
    fails = 0

    def ok(name, cond, detail=""):
        nonlocal fails
        print(f"  {'ok  ' if cond else 'FAIL'} {name}" + (f" — {detail}" if detail and not cond else ""))
        fails += 0 if cond else 1

    p = parse("a [[x#H 1|X]] b ![[img.png]] `[[code]]`\n```\n[[fenced]]\n```\n| [[t/README\\|t]] |\n[[n#^b1]]")
    ok("target, heading, alias", p[0] == {"target": "x", "heading": "H 1", "block": None, "alias": "X",
                                          "embed": False, "line": 1}, str(p[0]))
    ok("embed flagged", p[1]["embed"] and p[1]["target"] == "img.png")
    ok("code is not a link", [l["target"] for l in p] == ["x", "img.png", "t/README", "n"], str(p))
    ok("table pipe \\| splits the alias", p[2]["target"] == "t/README" and p[2]["alias"] == "t")
    ok("block anchor", p[3]["block"] == "b1" and p[3]["line"] == 6, str(p[3]))
    with tempfile.TemporaryDirectory(prefix="vault-links-test-") as tmp:
        root = Path(tmp)
        files = {".claude/skills/ds/SKILL.md": "copy\n", "09-tools/ds.py": "",
                 "spec.md": "# Spec\n```yaml\naliases:\n  - ds\n```\n",
                 "03-skills/ds/SKILL.md": "---\nname: ds\naliases: [design-system]\n---\n# DS\n## Tokens Tier\nx ^tok\n",
                 "a/note.md": "# N\n", "b/note.md": "# N\n",
                 "page.md": "[[ds]] [[design-system#tokens  tier]] [[ds#^tok]] [[note]] [[gone]] "
                            "[[ds#Nope]] [[ds#^nope]] [[a/note]] [[page.md]]\n"}
        for rel, text in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
        idx = Index(root)
        ok("skill folder name resolves", idx.resolve("ds") == ["03-skills/ds/SKILL.md"])
        ok("alias resolves", idx.resolve("design-system") == ["03-skills/ds/SKILL.md"])
        ok("path form resolves", idx.resolve("a/note") == ["a/note.md"] and idx.resolve("page.md") == ["page.md"])
        ok("shared base name is ambiguous", idx.resolve("note") == ["a/note.md", "b/note.md"])
        rep = report(root)
        ok("report counts", (rep["links"], len(rep["broken"]), len(rep["ambiguous"]), len(rep["missing_heading"]),
                             len(rep["missing_block"])) == (9, 1, 1, 1, 1), json.dumps(rep))
        ok("heading match ignores case and spacing", not any(r["heading"] == "tokens  tier"
                                                             for r in rep["missing_heading"]))
    print("vault_links self-test: " + ("PASS" if not fails else f"FAIL ({fails})"))
    return 1 if fails else 0


def main(argv: Optional[List[str]] = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--self-test" in argv:
        return self_test()
    if not argv or argv[0] != "report":
        print(__doc__.strip().split("Usage:")[1].strip())
        return 2
    rep = report(ROOT, everything="--all" in argv)
    if "--json" in argv:
        print(json.dumps(rep, indent=1))
    else:
        print_report(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
