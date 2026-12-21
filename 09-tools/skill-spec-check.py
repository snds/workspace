#!/usr/bin/env python3
"""
skill-spec-check.py — every 03-skills/*/SKILL.md passes the Agent Skills spec (skills-ref).

The rule is "skills-ref, plus the declared client keys": the top level may hold the six spec
keys and the keys in 02-shared-references/skill-client-keys.json, nothing else. Everything
else lives in metadata (contract 3.0; see migrate-skill-fields.py).

Two engines, same rules:
  skills-ref  the reference validator (pip install skills-ref==0.1.1; Apache-2.0). Parses with
              strictyaml, then runs its own validate_metadata on the frontmatter minus the
              declared client keys. Used whenever it is importable.
  builtin     a stdlib mirror of the same rules, so a machine without skills-ref is never
              blind. It refuses flow lists and flow maps, which strictyaml refuses.
The output names the engine that ran. --engine skills-ref fails (exit 2) when it is missing.

Usage:
  python3 09-tools/skill-spec-check.py                 # check every skill
  python3 09-tools/skill-spec-check.py --engine builtin
  python3 09-tools/skill-spec-check.py --self-test
"""

import json
import sys
import tempfile
import unicodedata
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
CONTRACT = ROOT / "02-shared-references" / "skill-client-keys.json"

# skills-ref 0.1.1 limits (skills_ref/validator.py)
MAX_NAME, MAX_DESCRIPTION, MAX_COMPATIBILITY = 64, 1024, 500


def contract(path=CONTRACT):
    c = json.loads(Path(path).read_text(encoding="utf-8"))
    return set(c["spec_keys"]), set(c["client_keys"])


# ---- builtin engine ------------------------------------------------------------

def _frontmatter(text):
    if not text.startswith("---"):
        return None
    lines = text.split("\n")
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i]
    return None


def _top(fm):
    """Ordered [(key, first-line value, continuation lines)]."""
    out = []
    for line in fm:
        if line and line[0] not in " \t" and ":" in line:
            k, _, v = line.partition(":")
            out.append((k.strip(), v.strip(), []))
        elif out:
            out[-1][2].append(line)
    return out


def _scalar(v, cont):
    """A top-level string value: plain, quoted, or a block scalar."""
    if v in (">", "|", ">-", "|-"):
        return " ".join(l.strip() for l in cont if l.strip())
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return " ".join([v] + [l.strip() for l in cont if l.strip()])


def builtin_errors(skill_dir, text, spec_keys, client_keys):
    fm = _frontmatter(text)
    if fm is None:
        return ["SKILL.md must start with YAML frontmatter (---) and close it"]
    errs = []
    top = _top(fm)
    keys = [k for k, _, _ in top]
    extra = sorted(set(keys) - spec_keys - client_keys)
    if extra:
        errs.append(f"Unexpected fields in frontmatter: {', '.join(extra)}")
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup:
        errs.append(f"Duplicate keys: {', '.join(dup)}")
    for k, v, cont in top:
        if v.startswith(("[", "{")):
            errs.append(f"`{k}` uses a flow list or map, which strictyaml refuses; use block style")
        if k == "metadata":
            for line in cont:
                s = line.strip()
                if not s:
                    continue
                if len(line) - len(line.lstrip()) > 2 or s.startswith("- "):
                    errs.append(f"metadata must be one level of `key: \"string\"` pairs: {s[:60]!r}")
                    break
                mv = s.partition(":")[2].strip()
                if mv.startswith(("[", "{")) or mv == "":
                    errs.append(f"metadata value is not a string: {s[:60]!r}")
                    break
    vals = {k: _scalar(v, c) for k, v, c in top}
    name = unicodedata.normalize("NFKC", (vals.get("name") or "").strip())
    if not name:
        errs.append("Missing required field in frontmatter: name")
    else:
        if len(name) > MAX_NAME:
            errs.append(f"Skill name '{name}' exceeds {MAX_NAME} characters")
        if name != name.lower() or name.startswith("-") or name.endswith("-") or "--" in name \
                or not all(c.isalnum() or c == "-" for c in name):
            errs.append(f"Skill name '{name}' must be lowercase letters, digits and single hyphens")
        if name != unicodedata.normalize("NFKC", skill_dir.name):
            errs.append(f"Directory name '{skill_dir.name}' must match skill name '{name}'")
    desc = (vals.get("description") or "").strip()
    if not desc:
        errs.append("Missing required field in frontmatter: description")
    elif len(desc) > MAX_DESCRIPTION:
        errs.append(f"Description exceeds {MAX_DESCRIPTION} characters ({len(desc)})")
    if len(vals.get("compatibility") or "") > MAX_COMPATIBILITY:
        errs.append(f"Compatibility exceeds {MAX_COMPATIBILITY} characters")
    return errs


# ---- skills-ref engine ---------------------------------------------------------

def skills_ref_errors(skill_dir, text, client_keys):
    from skills_ref.errors import ParseError
    from skills_ref.parser import parse_frontmatter
    from skills_ref.validator import validate_metadata
    try:
        meta, _ = parse_frontmatter(text)
    except ParseError as e:
        return [str(e).splitlines()[0]]
    for k in client_keys:
        meta.pop(k, None)
    return validate_metadata(meta, skill_dir)


def have_skills_ref():
    try:
        import skills_ref.validator  # noqa: F401
        return True
    except ImportError:
        return False


def check(root, engine):
    spec_keys, client_keys = contract(root / "02-shared-references" / "skill-client-keys.json")
    files = sorted((root / "03-skills").glob("*/SKILL.md"))
    bad = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        if engine == "skills-ref":
            errs = skills_ref_errors(f.parent, text, client_keys)
        else:
            errs = builtin_errors(f.parent, text, spec_keys, client_keys)
        if errs:
            bad += 1
            for e in errs:
                print(f"✗ {f.relative_to(root)}: {e}", file=sys.stderr)
    if bad:
        print(f"✗ skill-spec-check ({engine}): {bad} of {len(files)} skills fail the Agent Skills "
              f"spec — python3 09-tools/migrate-skill-fields.py --apply moves graph keys",
              file=sys.stderr)
        return 1
    print(f"✓ skill-spec-check ({engine}): {len(files)} skills pass the Agent Skills spec "
          f"plus {len(client_keys)} declared client keys")
    return 0


def self_test():
    fails = []
    good = ("---\nname: demo\ndescription: >-\n  Use when testing.\naliases:\n  - demo\n"
            "user-invocable: true\nmetadata:\n  synapse.tier: \"spoke\"\n"
            "  synapse.triggers: \"a, b\"\n---\n\n# Demo\n")
    cases = [
        ("good", good, 0),
        ("graph key at top level", good.replace("aliases:", "tier: spoke\naliases:"), 1),
        ("flow list", good.replace("aliases:\n  - demo\n", "aliases: [demo]\n"), 1),
        ("nested metadata", good.replace("  synapse.tier: \"spoke\"\n", "  synapse:\n    tier: spoke\n"), 1),
        ("name must match dir", good.replace("name: demo", "name: other"), 1),
        ("long description", good.replace("Use when testing.", "x" * 1100), 1),
    ]
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "02-shared-references").mkdir()
        (root / "02-shared-references" / "skill-client-keys.json").write_text(
            CONTRACT.read_text(encoding="utf-8"), encoding="utf-8")
        engines = ["builtin"] + (["skills-ref"] if have_skills_ref() else [])
        for label, text, want in cases:
            sk = root / "03-skills" / "demo"
            sk.mkdir(parents=True, exist_ok=True)
            (sk / "SKILL.md").write_text(text, encoding="utf-8")
            for engine in engines:
                if engine == "skills-ref" and label in ("nested metadata",):
                    continue   # skills-ref stringifies a nested map rather than refusing it
                got = check(root, engine)
                if got != want:
                    fails.append(f"{label} [{engine}]: exit {got}, want {want}")
    for f in fails:
        print(f"✗ {f}", file=sys.stderr)
    print(f"skill-spec-check self-test: {'FAIL' if fails else 'ok'} ({len(fails)} failures)")
    return 1 if fails else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    engine = argv[argv.index("--engine") + 1] if "--engine" in argv else None
    if engine == "skills-ref" and not have_skills_ref():
        print("✗ skills-ref is not installed — python3 -m pip install skills-ref==0.1.1",
              file=sys.stderr)
        return 2
    if engine is None:
        engine = "skills-ref" if have_skills_ref() else "builtin"
    return check(ROOT, engine)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
