#!/usr/bin/env python3
"""
migrate-skill-fields.py — move skill graph keys into Agent Skills `metadata` (contract 3.0).

A SKILL.md top level keeps the six Agent Skills keys (name, description, license,
compatibility, metadata, allowed-tools) plus the declared client keys in
02-shared-references/skill-client-keys.json. Every other key moves into `metadata` as
`synapse.<key>`, its value one string; a list becomes one comma-separated string.

Mechanical and lossless: name, description and the body are copied byte for byte. Before a
file is written, the moved file is read back through build-registry.parse_frontmatter and must
give the same values for every graph key as the original. Any mismatch, or a list item that
holds a comma, refuses that file and writes nothing for it.

Usage:
  python3 09-tools/migrate-skill-fields.py               # dry run: what would move, per skill
  python3 09-tools/migrate-skill-fields.py --apply       # write every skill
  python3 09-tools/migrate-skill-fields.py --apply --only ds,fw-react   # pilot a few
  python3 09-tools/migrate-skill-fields.py --check       # CI: exit 1 if any skill is unmigrated
  python3 09-tools/migrate-skill-fields.py --self-test

Stdlib only. Idempotent: a migrated file is left untouched.
"""

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
CONTRACT = ROOT / "02-shared-references" / "skill-client-keys.json"
MIGRATION_VERSION = "3.0"
# Keys whose value is prose that steers the agent. Agents read the body, not unknown
# frontmatter, so these move into the body (after the H1) instead of into metadata.
BODY_KEYS = {"migration_note": "Migration note"}


def _registry_module():
    spec = importlib.util.spec_from_file_location("build_registry", SCRIPT_DIR / "build-registry.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BR = _registry_module()


def load_contract(path=CONTRACT):
    c = json.loads(Path(path).read_text(encoding="utf-8"))
    return set(c["spec_keys"]), dict(c["client_keys"]), c["metadata_prefix"]


SPEC_KEYS, CLIENT_KEYS, PREFIX = load_contract()


# ---- raw frontmatter blocks ---------------------------------------------------

def split(text):
    """(frontmatter lines, rest of file after the closing ---), or None without frontmatter."""
    if not text.startswith("---\n"):
        return None
    lines = text.split("\n")
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], "\n".join(lines[i:])
    return None


def blocks(fm_lines):
    """Ordered [(key, [raw lines])]: a top-level key line plus its indented continuation."""
    out = []
    for line in fm_lines:
        if line and line[0] not in " \t" and ":" in line:
            out.append((line.split(":", 1)[0].strip(), [line]))
        elif out:
            out[-1][1].append(line)
        elif line.strip():
            raise ValueError(f"frontmatter starts with a non-key line: {line!r}")
    return out


def _q(value):
    """A YAML double-quoted scalar. JSON strings are valid YAML double-quoted strings."""
    return json.dumps(value, ensure_ascii=False)


def _as_string(key, value):
    if isinstance(value, list):
        bad = [v for v in value if "," in v]
        if bad:
            raise ValueError(f"{key}: item {bad[0]!r} holds a comma, so it can't join a "
                             f"comma-separated string")
        return ", ".join(value)
    return value


def _fold(raw_lines):
    """A block scalar (`key: >` / `|`) folded to one line."""
    return " ".join(l.strip() for l in raw_lines[1:] if l.strip())


def graph_view(fm):
    """The values a reader sees, without the keys whose shape the migration changes."""
    return {k: v for k, v in fm.items() if k not in ("metadata", "spec_version")}


def migrate_text(text):
    """(new text, list of moved keys). new text is None when the file is already migrated."""
    parts = split(text)
    if parts is None:
        raise ValueError("no frontmatter")
    fm_lines, rest = parts
    bl = blocks(fm_lines)
    keys = [k for k, _ in bl]
    if len(set(keys)) != len(keys):
        raise ValueError(f"duplicate top-level key: {sorted(k for k in keys if keys.count(k) > 1)}")
    old = BR.parse_frontmatter(text)
    to_body = [k for k in keys if k in BODY_KEYS]
    movers = [k for k in keys if k not in SPEC_KEYS and k not in CLIENT_KEYS and k not in BODY_KEYS]
    flow_aliases = any(k == "aliases" and l[0].split(":", 1)[1].strip().startswith("[") for k, l in bl)
    meta_raw = next((l for k, l in bl if k == "metadata"), None)
    meta_needs_flatten = meta_raw is not None and any(
        l.strip() and not l.strip().split(":", 1)[1].strip().startswith('"') for l in meta_raw[1:]
        if ":" in l and l[:1] in " \t" and not l.strip().startswith("-"))
    if not movers and not to_body and not flow_aliases and not meta_needs_flatten:
        return None, []

    out = []
    for k, raw in bl:
        if k in SPEC_KEYS and k != "metadata":
            out.extend(raw)
    for k, raw in bl:
        if k in CLIENT_KEYS:
            if k == "aliases":
                out.append("aliases:")
                out.extend(f"  - {_q(a) if any(c in a for c in ':#[]{},') else a}"
                           for a in old.get("aliases", []))
            else:
                out.extend(raw)
    meta = dict(old.get("metadata") or {})
    for k in movers:
        raw = next(l for kk, l in bl if kk == k)
        first = raw[0].split(":", 1)[1].strip()
        if k == "spec_version":
            value = MIGRATION_VERSION
        elif first in (">", "|", ">-", "|-"):
            value = _fold(raw)
        elif k in old:
            value = _as_string(k, old[k])
        else:
            value = BR._strip_scalar(first)
        meta[PREFIX + k] = value
    if PREFIX + "spec_version" not in meta:
        meta[PREFIX + "spec_version"] = MIGRATION_VERSION
    out.append("metadata:")
    out.extend(f"  {mk}: {_q(str(mv))}" for mk, mv in meta.items())
    new_rest = rest
    for k in to_body:
        raw = next(l for kk, l in bl if kk == k)
        first = raw[0].split(":", 1)[1].strip()
        note = _fold(raw) if first in (">", "|", ">-", "|-") else BR._strip_scalar(first)
        new_rest = _insert_after_h1(new_rest, f"> **{BODY_KEYS[k]}.** {note}\n")
    new_text = "---\n" + "\n".join(out) + "\n" + new_rest

    new = BR.parse_frontmatter(new_text)
    for k in to_body:
        old.pop(k, None)
    if graph_view(new) != graph_view(old):
        diff = sorted(k for k in set(graph_view(new)) | set(graph_view(old))
                      if graph_view(new).get(k) != graph_view(old).get(k))
        raise ValueError(f"read-back differs on {diff}")
    if not to_body and split(new_text)[1] != rest:
        raise ValueError("body changed")
    return new_text, movers


def _insert_after_h1(rest, block):
    """Put a body block after the first H1 (or at the top), with a blank line each side."""
    lines = rest.split("\n")
    at = next((i + 1 for i, l in enumerate(lines) if l.startswith("# ")), 1)
    return "\n".join(lines[:at] + ["", block.rstrip("\n")] + lines[at:])


def unmigrated(text):
    """Why a file is not on contract 3.0, or [] when it is."""
    parts = split(text)
    if parts is None:
        return ["no frontmatter"]
    why = []
    bl = blocks(parts[0])
    for k, raw in bl:
        if k not in SPEC_KEYS and k not in CLIENT_KEYS:
            why.append(f"top-level `{k}` belongs in the body" if k in BODY_KEYS else
                       f"top-level `{k}` belongs in metadata as {PREFIX}{k}")
        if k == "aliases" and raw[0].split(":", 1)[1].strip():
            why.append("aliases must be a block list")
    meta = BR.parse_frontmatter(text).get("metadata") or {}
    for mk in meta:
        if mk.startswith(PREFIX) and mk[len(PREFIX):] in {k for k, _ in bl}:
            why.append(f"`{mk[len(PREFIX):]}` is both top-level and {mk}")
    return why


def skill_files(root=ROOT, only=None):
    files = sorted((root / "03-skills").glob("*/SKILL.md"))
    if only:
        files = [f for f in files if f.parent.name in only]
        missing = set(only) - {f.parent.name for f in files}
        if missing:
            raise SystemExit(f"no such skill: {', '.join(sorted(missing))}")
    return files


def run(root, apply, only, quiet=False):
    moved = refused = done = 0
    for f in skill_files(root, only):
        text = f.read_text(encoding="utf-8")
        try:
            new_text, keys = migrate_text(text)
        except ValueError as e:
            refused += 1
            print(f"✗ {f.parent.name}: {e}", file=sys.stderr)
            continue
        if new_text is None:
            done += 1
            continue
        moved += 1
        if not quiet:
            print(f"{'moved' if apply else 'would move'} {f.parent.name}: {', '.join(keys) or '(shape only)'}")
        if apply:
            f.write_text(new_text, encoding="utf-8")
    verb = "migrated" if apply else "to migrate"
    print(f"{moved} {verb}, {done} already on {MIGRATION_VERSION}, {refused} refused")
    return 1 if refused else 0


def check(root):
    bad = 0
    for f in skill_files(root):
        why = unmigrated(f.read_text(encoding="utf-8"))
        if why:
            bad += 1
            print(f"✗ {f.relative_to(root)}: {'; '.join(why)}", file=sys.stderr)
    if bad:
        print(f"✗ {bad} skill(s) not on frontmatter contract {MIGRATION_VERSION} — run: "
              f"python3 09-tools/migrate-skill-fields.py --apply", file=sys.stderr)
        return 1
    print(f"✓ every skill is on frontmatter contract {MIGRATION_VERSION}")
    return 0


def self_test():
    fails = []

    def ok(cond, msg):
        if not cond:
            fails.append(msg)

    src = ("---\nname: demo\ndescription: >-\n  Use when testing.\n  Two lines.\n"
           "user-invocable: true\naliases: [demo, demo-alias]\ntier: spoke\nhub: demo-hub\n"
           "triggers: [design token, role=\"button\", a: b]\nprerequisites: [demo-hub]\n"
           "surfaces: [\"*\"]\nspec_version: \"2.2\"\nmetadata:\n  family: x\n  poc: false\n"
           "  triggers: [one, two,\n    three]\n---\n\n# Demo\n\nBody --- stays.\n")
    new, keys = migrate_text(src)
    ok(new is not None and "tier" in keys and "triggers" in keys, f"moves graph keys: {keys}")
    ok(new.endswith("\n# Demo\n\nBody --- stays.\n"), "body is untouched")
    ok("description: >-\n  Use when testing.\n  Two lines.\n" in new, "description copied byte for byte")
    ok("aliases:\n  - demo\n  - demo-alias\n" in new, "aliases become a block list")
    ok("user-invocable: true\n" in new, "client keys stay top level")
    ok('  synapse.triggers: "design token, role=\\"button\\", a: b"\n' in new, f"list -> one string:\n{new}")
    ok('  triggers: "one, two, three"\n' in new, "a legacy nested flow list flattens under its own key")
    ok('  synapse.spec_version: "3.0"\n' in new, "spec_version stamped 3.0")
    fm = BR.parse_frontmatter(new)
    ok(fm["triggers"] == ["design token", 'role="button"', "a: b"] and fm["hub"] == "demo-hub"
       and fm["surfaces"] == ["*"], f"readers see the same values: {fm}")
    ok(migrate_text(new) == (None, []), "idempotent")
    ok(unmigrated(new) == [] and unmigrated(src), "check tells migrated from not")
    note, _ = migrate_text("---\nname: n\ndescription: d\nmigration_note: >\n  Read it as a\n"
                           "  migration.\n---\n\n# N\n\nBody.\n")
    ok(note.endswith("\n# N\n\n> **Migration note.** Read it as a migration.\n\nBody.\n")
       and "migration_note" not in note, f"agent-steering prose moves into the body:\n{note}")
    try:
        migrate_text("---\nname: c\ndescription: d\ntriggers:\n  - a, b\n---\n")
        ok(False, "a comma inside an item is refused")
    except ValueError:
        pass
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "03-skills" / "demo").mkdir(parents=True)
        (root / "03-skills" / "demo" / "SKILL.md").write_text(src, encoding="utf-8")
        ok(check(root) == 1, "check fails before")
        ok(run(root, True, None, quiet=True) == 0 and check(root) == 0, "apply then check passes")
    for f in fails:
        print(f"✗ {f}", file=sys.stderr)
    print(f"migrate-skill-fields self-test: {'FAIL' if fails else 'ok'} ({len(fails)} failures)")
    return 1 if fails else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--check" in argv:
        return check(ROOT)
    only = None
    if "--only" in argv:
        only = set(argv[argv.index("--only") + 1].split(","))
    return run(ROOT, "--apply" in argv, only)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
