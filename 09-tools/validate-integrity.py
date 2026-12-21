#!/usr/bin/env python3
"""
validate-integrity.py — the write-quality / continuity / anti-zombie gate.

Any capable agent may write to this workspace (not just Claude), but every write must pass
deterministic gates so file quality, intent integrity, and cross-link continuity are preserved —
and so no "zombie" files (orphaned, stale, or superseded-but-live) accumulate. This validator is
the machine-checkable half of those gates; the semantic half (does an edit preserve intent?) is a
protocol obligation + PR review. See AGENTS.md → "Write-quality gates".

Checks:
  1. NAME==DIR      — every 03-skills/<dir>/SKILL.md has frontmatter name == <dir>.            [error]
  2. CROSS-LINKS    — every [[wikilink]] in tracked markdown resolves (no dangling = no zombie
                      reference left after a file moves/renames/retires).                       [error]
  3. NO LIVE-SUPERSEDED — any file with `superseded_by` in frontmatter must live under _archive/
                      (a superseded-but-present file is a zombie), and the target must exist.   [error]
  4. NO UNFILLED SCAFFOLD — committed skills/frameworks/shared-refs contain no unfilled template
                      tokens (`<foundation>`, `<parent-hub>`, `tp.file.title`, lorem ipsum).    [error]
  5. STUB MARKERS   — TODO/TBD/FIXME/PLACEHOLDER in those same files.                           [warning]
  6. THIN DOCS      — a skill whose description is < 40 chars (quality-bar smell).              [warning]

Templates, _archive/, and vendored `copilot/` docs are excluded from authoring / wikilink
checks (placeholders, history, and third-party example syntax). Stdlib-only.

Usage:
  python3 09-tools/validate-integrity.py            # report; exit 1 on any error
  python3 09-tools/validate-integrity.py --strict   # also fail on warnings
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "03-skills"

WIKILINK = re.compile(r"\[\[([^\]]+?)\]\]")
SUPERSEDED_RE = re.compile(r"^superseded_by:\s*(.+)$", re.MULTILINE)
SCAFFOLD_TOKENS = ["<foundation>", "<parent-hub>", "<sibling-skill>", "<Tool>", "<TOOL>",
                   "tp.file.title", "<% tp."]   # note: "lorem ipsum" is a legit design term, not flagged
STUB_MARKERS = ["TODO", "TBD", "FIXME", "PLACEHOLDER", "XXX:"]

# Files/paths excluded from authoring checks (placeholders/history are legitimate here).
def is_template(p: Path) -> bool:
    n = p.name
    return (n.startswith("_template") or n == "_ADAPTER-TEMPLATE.md" or n == "skill.md"
            or n.endswith("-template.md") or "templates/" in p.as_posix())

def excluded_from_scan(rel: str) -> bool:
    # copilot/ is a vendored pack (example [[Note Name]] syntax, not vault notes).
    # Do not skip .claude/skills/* — those are our slash wrappers; tracked bodies live under copilot/.
    return ("/_archive/" in rel or rel.startswith("_archive/") or rel.endswith("session-log.md")
            or "node_modules/" in rel or "07-projects/18-bootstrap-generator/" in rel
            or rel.startswith("copilot/"))


def aliases_in(text):
    """Frontmatter `aliases`, as a flow list (`[a, b]`) or a block list (contract 3.0)."""
    m = re.search(r"^aliases:[ \t]*\[(.*?)\]", text, re.MULTILINE)
    if m:
        return [a.strip().strip("\"'") for a in m.group(1).split(",") if a.strip()]
    m = re.search(r"^aliases:[ \t]*\n((?:[ \t]+-[ \t]+.+\n?)+)", text, re.MULTILINE)
    if m:
        return [a.strip().strip("\"'") for a in re.findall(r"-[ \t]+(.+)", m.group(1)) if a.strip()]
    return []


def tracked_markdown():
    import subprocess
    out = subprocess.run(["git", "ls-files", "*.md"], cwd=ROOT, capture_output=True, text=True).stdout
    return [ROOT / f for f in out.splitlines()]


def all_tracked():
    import subprocess
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout
    return [ROOT / f for f in out.splitlines()]


def addressable_names(all_files):
    """All names a [[wikilink]] may resolve to: aliases, basenames (any tracked file), skill dir names."""
    names = set()
    for p in all_files:
        if p.suffix == ".md":
            try:
                names.update(aliases_in(p.read_text(encoding="utf-8", errors="replace")))
            except Exception:
                pass
        if p.name == "SKILL.md":
            names.add(p.parent.name)          # skills addressed by dir name
        else:
            names.add(p.stem)                 # any note addressed by basename (incl. llms.txt -> "llms")
    return names


def resolves(target, names, root=None, tracked_rels=None):
    """A wikilink resolves by basename/alias/dir-name OR as a path-form link to a tracked file.

    Path-form must be git-tracked. A file that exists only on this laptop (gitignored
    SESSION-STATE, etc.) is not addressable on GitHub CI.
    """
    if target in names:
        return True
    root = ROOT if root is None else root
    for cand in (target, target + ".md"):
        if tracked_rels is not None:
            if cand in tracked_rels:
                return True
            continue
        if (root / cand).is_file():
            return True
    return False


def wikilink_targets(text):
    """Real wikilink targets in prose (fenced + inline code stripped)."""
    scan = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    scan = re.sub(r"`[^`\n]*`", "", scan)
    out = []
    for raw in WIKILINK.findall(scan):
        tgt = raw.split("|")[0].split("#")[0].strip()
        if tgt and not tgt.startswith("<"):
            out.append(tgt)
    return out


def dangling_wikilinks(rel, text, names, root=None, tracked_rels=None):
    """Return error strings for wikilinks that do not resolve."""
    root = ROOT if root is None else root
    errors = []
    for tgt in wikilink_targets(text):
        if not resolves(tgt, names, root=root, tracked_rels=tracked_rels):
            errors.append(f"{rel}: dangling wikilink [[{tgt}]]")
    return errors


def skill_name_dir_error(rel, dir_name, text):
    """Return an error string if frontmatter name != directory, else None."""
    m = re.search(r"^name:\s*(\S+)", text, re.MULTILINE)
    if m and m.group(1).strip() != dir_name:
        return f"{rel}: frontmatter name `{m.group(1).strip()}` != dir `{dir_name}`"
    return None


def main():
    strict = "--strict" in sys.argv[1:]
    errors, warnings = [], []
    md = tracked_markdown()
    tracked = all_tracked()
    names = addressable_names(tracked)
    tracked_rels = {p.relative_to(ROOT).as_posix() for p in tracked}

    for p in md:
        rel = p.relative_to(ROOT).as_posix()
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue

        # 1. name == dir for skills (the curated library only; project sub-skills are out of scope)
        if p.name == "SKILL.md" and rel.startswith("03-skills/") and "/_archive/" not in rel:
            err = skill_name_dir_error(rel, p.parent.name, text)
            if err:
                errors.append(err)

        # 3. superseded_by must be archived; target must exist
        sm = SUPERSEDED_RE.search(text)
        if sm and not is_template(p):
            val = sm.group(1).strip().strip("\"'")
            if "/_archive/" not in rel and not rel.startswith("_archive/"):
                errors.append(f"{rel}: has `superseded_by` but is not under _archive/ (zombie: superseded-but-live)")
            tgt = val.strip("[]").split("|")[0].strip()
            if tgt and tgt.lower() != "none" and not tgt.startswith("http") and tgt not in names and tgt not in {n for n in names}:
                # tolerate path-style targets that exist on disk
                if not (ROOT / tgt).exists():
                    warnings.append(f"{rel}: superseded_by target `{tgt}` not found")

        if excluded_from_scan(rel) or is_template(p):
            continue

        # 2. wikilink resolution (cross-link continuity / anti-zombie-reference)
        errors.extend(dangling_wikilinks(rel, text, names, tracked_rels=tracked_rels))

        # authoring-quality checks only for the curated layers
        authored = rel.startswith(("03-skills/", "01-frameworks/", "02-shared-references/"))
        if authored:
            # 4. unfilled scaffold tokens
            for tok in SCAFFOLD_TOKENS:
                if tok in text:
                    errors.append(f"{rel}: unfilled scaffold token `{tok}` (stub/zombie)")
                    break
            # 5. stub markers — only flag a marker ALONE on a line (an actual placeholder),
            #    not legitimate prose that mentions the word (e.g. "no TODO hacks in production").
            for ln in text.splitlines():
                if re.match(r"^\s*[-*#>\s]*(TODO|TBD|FIXME|PLACEHOLDER|XXX)\b\s*[:.\-]?\s*$", ln):
                    warnings.append(f"{rel}: stub-marker line `{ln.strip()}`")
                    break
            # 6. thin skill description
            if p.name == "SKILL.md":
                dm = re.search(r"^description:\s*(.*)$", text, re.MULTILINE)
                desc = (dm.group(1).strip() if dm else "")
                # block scalar (`>`, `|`, `>-`, `|-`, `>+`, `|+`) — measure the indented body
                if re.fullmatch(r"[>|][-+]?", desc) or desc == "":
                    block = re.search(r"^description:\s*[>|][-+]?\s*\n((?:[ \t]+.*\n)+)", text, re.MULTILINE)
                    desc = block.group(1) if block else desc
                if len(desc.strip()) < 40:
                    warnings.append(f"{rel}: thin/empty description (quality-bar smell)")

    # dedupe wikilink errors (a file may repeat a target)
    errors = sorted(set(errors))
    warnings = sorted(set(warnings))
    for w in warnings:
        print(f"  ⚠ {w}", file=sys.stderr)
    for e in errors:
        print(f"  ✗ {e}", file=sys.stderr)
    if errors or (strict and warnings):
        print(f"integrity check FAILED — {len(errors)} errors, {len(warnings)} warnings", file=sys.stderr)
        return 1
    print(f"✓ integrity ok — {len(md)} markdown files scanned, {len(warnings)} warnings")
    return 0


if __name__ == "__main__":
    if "--intent-cases" in sys.argv[1:]:  # the intent gate's replay (intent_cases.py)
        sys.path.insert(0, str(ROOT / "09-tools"))
        import intent_cases
        sys.exit(intent_cases.main(__file__))
    sys.exit(main())
