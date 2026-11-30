#!/usr/bin/env python3
"""A8 — the assess half of the Figma prove-gate, as a detector instead of a good intention.

`03-skills/figma/SKILL.md` step 7 says: capture (MCP inspect + native-zoom screenshot) →
assess (refuse `Color/*`; instances not rects; variant matrix) → correct and re-prove, and
"missing detector → mint it". This is that mint. It judges a capture; it does not take one.

**The split is deliberate.** Capturing needs MCP, which only the agent has. Judging needs
rules, which a script does better than a model grading its own work — same-model critique is
not a detector ([[agentic-error-correction-foundations]]). So:

    agent  →  get_variable_defs / get_metadata  →  capture.json  →  THIS  →  verdict

Run `--emit-template` to get the exact MCP calls and the capture skeleton, so the agent side
is mechanical rather than remembered.

Rules, all from [[figma-ds-surface-authoring]] and the `figma` hub hard gate:

  R1 primitive-binding (FAIL)  A node binding `Color/*` directly. Semantic tokens may RESOLVE
                               through a primitive — that is the correct pattern — but the
                               node must bind the semantic alias, not the primitive.
  R2 raw-value (FAIL)          Zeros and blanks are not exempt: pad/gap 0 -> `space-0`,
                               radius 0 -> `radius-none`, stroke 0 -> `border-width-0`,
                               transparent -> the `transparent` token, never an empty paint.
  R3 rect-not-instance (FAIL)  Chrome drawn as RECTANGLE/ELLIPSE where a component instance
                               belongs.
  R4 density-unaware (WARN)    Controls and their overlays should prefer
                               `control-height/*`, `control-radius/*`, `padding-*`, `gap/*`,
                               `type-size/*` over a Density-unaware Radii/Spacing alias
                               (standing rule, Sean 2026-08-06). A warning, not a failure:
                               general surface radius may legitimately use the Radii ladder.
  R5 hug-slot (FAIL)           Each auto-layout axis is HUG (pad + children), FIXED bound
                               to `control-height/*` or `Size.height`, or FILL. FIXED with
                               vertical padding and no height token is the unbound bar.
                               HUG plus a height lock is a stray lock. A COMPONENT with no
                               `layout` object was not checked.
  R6 section-aabb (FAIL)       Catalog sections must not overlap. A section at (0,0)
                               sized 496² is the default `$fig.section()` defect.
  R7 mode-cap (FAIL)           A variable collection with more than 20 modes is over the
                               Figma cap. 20 is the last legal mode, not a reason to drop
                               a host-facing value.
  R8 leftover-cleanup (FAIL)   After a write: no style-only physical set (Status/Shape/
                               Object/Size/Color/Tone with no State/anatomy axis).
                               Section hug is content AABB + 80 pad (16px slack).
                               Instance siblings of a component/set are `Docs ·` examples
                               or they are leftover variants. Hidden sections in a live
                               category are named `Deprecated · …`.

Sanctioned exceptions exist (SECTION chrome, deliberate negative overlaps) but doctrine says
they are *noted, not silently left* — so `allow` entries require a written reason, and an
allowance without one is itself a failure.

**An empty capture is not a pass.** Nothing to verify exits 2, never 0. `--self-test`
proves this script against fixtures. It is not a pass on the node you just wrote.

Usage:
  python3 09-tools/figma-bind-probe.py --emit-template
  python3 09-tools/figma-bind-probe.py --capture /tmp/cap.json
  python3 09-tools/figma-bind-probe.py --capture /tmp/cap.json --json
  python3 09-tools/figma-bind-probe.py --self-test

Exit: 0 clean · 1 a rule failed · 2 nothing verifiable (honest skip, never a pass).

Captures go in your scratchpad, not in this repo: they are large, one-off and file-specific,
and a fixture should be small, stable and legible. Wall 3 is NOT the reason — it forbids
pushing personal-workspace content into employer repos, not employer design data living here
(this vault tracks CDS work by design). The shipped fixtures are synthetic so they stay
readable and never drift with a live file.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree  # nosemgrep -- use-defused-xml: input with a DTD is refused before parsing (nodes_from_metadata)

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent

# Primitive namespaces a node must never bind directly. Doctrine names `Color/*`.
PRIMITIVE_NS = ("color/",)
# Density-aware families the standing rule prefers on controls and their overlays.
DENSITY_FAMILIES = ("control-height/", "control-radius/", "control-font-size/",
                    "padding-x/", "padding-y/", "gap/", "type-size/", "popover/")
# Density-unaware ladders — fine on general surfaces, suspect on a control.
GENERIC_LADDERS = ("radius/", "spacing/", "space/", "size/")
CONTROL_HINT = re.compile(
    r"button|input|field|select|combobox|toggle|switch|checkbox|radio|chip|tag|menu|"
    r"popover|tooltip|dropdown|tab|stepper|slider",
    re.I,
)
# Layer types that are chrome when they carry paint, and should be instances.
RAW_SHAPE_TYPES = {"RECTANGLE", "ELLIPSE", "VECTOR", "LINE", "POLYGON", "STAR"}

CAPTURE_TEMPLATE = {
    "system": "<target design system, e.g. CDS>",
    "file_key": "<from the /design/:fileKey/ URL>",
    "node_id": "<e.g. 1:234>",
    "variables": {
        "<name from get_variable_defs>": "<resolved value>",
    },
    "metadata_xml": "<verbatim get_metadata output, or omit>",
    "nodes": [
        {
            "id": "1:235",
            "name": "Button / Primary",
            "type": "INSTANCE",
            "bindings": {"fill": "surface/action/primary", "cornerRadius": "control-radius/sm"},
            "raw": {},
            "layout": {
                "sizingVertical": "FIXED",
                "paddingTop": 0,
                "paddingBottom": 0,
                "heightBound": "control-height/md",
            },
        }
    ],
    "sections": [
        {"name": "Inputs", "x": 0, "y": 80, "width": 1200, "height": 800}
    ],
    "collections": [
        {"name": "Example / Variant", "modes": 12}
    ],
    "cleanup": {
        "sets": [
            {"name": "Status Pill", "axes": ["State"], "variantCount": 3}
        ],
        "sections": [
            {
                "name": "Status Pill",
                "width": 816, "height": 276,
                "contentX": 80, "contentY": 80,
                "contentMaxX": 736, "contentMaxY": 196
            }
        ],
        "orphans": [
            {"name": "Docs · Extra", "set": "Filter Chip"}
        ],
        "hiddenInCatalog": [
            {"name": "Deprecated · Experimental Badge", "parent": "Overlays", "visible": False}
        ]
    },
    "allow": [
        {"pattern": "Section Chrome/*", "reason": "Figma SECTION chrome — sanctioned raw (rule 13)"}
    ],
}

EMIT_HELP = """# Figma bind probe — capture, then judge

1. Inspect the node you just wrote (read-only, no `use_figma` needed):

     get_variable_defs(fileKey=<key>, nodeId=<id>)   -> the name->value map for `variables`
     get_metadata(fileKey=<key>, nodeId=<id>)        -> XML for `metadata_xml`
     get_design_context(...)                         -> per-node bindings for `nodes` (optional
                                                        but this is what makes R2 checkable)

2. Write the capture to your SCRATCHPAD. It is a transient, file-specific artifact — not a
   fixture, and not something to commit.

3. On each component node set `layout`: sizingVertical (HUG, FIXED, or FILL),
   paddingTop, paddingBottom, and heightBound (the token, or null).
   When you placed catalog sections, set `sections` (name, x, y, width, height).
   When you touched a variable collection, set `collections` ({name, modes}).

4. python3 09-tools/figma-bind-probe.py --capture <scratchpad>/cap.json

Exit 2 means the capture had nothing to verify. That is not a pass — go back to step 1.
R5 fails a FIXED axis with padding and no height token, and a HUG axis that also locks height.
R6 fails overlapping sections and a 496² section at (0,0). R7 fails a collection with more than 20 modes.
R8 fails leftover style-only variant sets, section slack past pad 80, instance-siblings not named Docs ·, and hidden sections still in a live category without a Deprecated · prefix. When you add, remove, or uncombine variants — or resize a catalog section — set `cleanup`.

Skeleton:
"""


# ------------------------------------------------------------------------- rules

def _is_primitive(name: str) -> bool:
    return name.lower().startswith(PRIMITIVE_NS)


def _allowed(name: str, allows: list[dict]) -> bool:
    for entry in allows:
        pattern = (entry.get("pattern") or "").rstrip("*")
        if pattern and name.lower().startswith(pattern.lower()):
            return True
    return False


def check_allowlist(capture: dict) -> list[str]:
    """Doctrine: sanctioned exceptions are NOTED, not silently left."""
    fails = []
    for i, entry in enumerate(capture.get("allow") or []):
        if not (entry.get("pattern") or "").strip():
            fails.append(f"R0 allow[{i}]: no pattern")
        if not (entry.get("reason") or "").strip():
            fails.append(
                f"R0 allow[{i}] ('{entry.get('pattern', '?')}'): no reason. A sanctioned "
                f"exception is noted, not silently left."
            )
    return fails


def check_primitives(capture: dict) -> list[str]:
    """R1 — the hard gate. A bound `Color/*` is the violation the whole gate exists for."""
    allows = capture.get("allow") or []
    fails = []
    for name in sorted(capture.get("variables") or {}):
        if _is_primitive(name) and not _allowed(name, allows):
            fails.append(
                f"R1 primitive binding: `{name}` — bind the target system's semantic + "
                f"theme/mode alias instead. Missing? Create the alias, then bind."
            )
    for node in capture.get("nodes") or []:
        for prop, token in (node.get("bindings") or {}).items():
            if _is_primitive(str(token)) and not _allowed(str(token), allows):
                fails.append(
                    f"R1 primitive binding: {node.get('name', node.get('id', '?'))}.{prop} "
                    f"-> `{token}`"
                )
    return fails


# get_variable_defs returns a MIXED map, learned from live output (2026-09-15):
#   "foreground/default": "#ffffff"   a bound Figma variable — a token path has "/"
#   "var(--icon-size)": "20"          a bound CSS variable reference
#   "height": "36"                    a BARE key: the resolved literal of an unbound property
# The third kind is the R2 signal, and it is only visible here — get_metadata carries no
# paint or spacing detail at all. The synthetic fixture missed this entirely.
VAR_REF_RE = re.compile(r"^var\(--.+\)$")

# Unbound values surface under a FIGMA/CSS PROPERTY NAME. Token names do not, so this is an
# allowlist of properties, not a heuristic about token shape — a closed, stable set, whereas
# token names are unbounded and system-specific.
#
# Getting that backwards is exactly how the first two versions failed (2026-09-15):
#   "no slash"     flagged doctrine's own `space-0` / `radius-none` / `border-width-0`
#   "no separator" flagged a real single-word semantic token, `foreground`
# The tell in live output: a node full of bound fills produced NO colour-valued bare key,
# while every bare key was a property name. So judge the key, not its punctuation.
FIGMA_PROPERTY_NAMES = frozenset({
    # typography
    "fontsize", "lineheight", "letterspacing", "paragraphspacing", "paragraphindent",
    "textcase", "textdecoration", "fontname", "fontstyle", "fontweight",
    # variable-font axes
    "wght", "wdth", "slnt", "opsz", "ital", "grad",
    # layout + spacing
    "gap", "itemspacing", "counteraxisspacing", "padding", "paddingx", "paddingy",
    "paddingleft", "paddingright", "paddingtop", "paddingbottom",
    "width", "height", "minwidth", "maxwidth", "minheight", "maxheight",
    # geometry + stroke
    "radius", "cornerradius", "radiusring", "strokeweight", "borderwidth", "bordreradius",
    "topleftradius", "toprightradius", "bottomleftradius", "bottomrightradius",
    # paint
    "opacity", "fillopacity", "strokeopacity", "blendmode",
})


def unbound_keys(variables: dict) -> list[str]:
    """Keys that name a Figma/CSS PROPERTY rather than a token — i.e. unbound literals."""
    return [k for k in variables
            if not VAR_REF_RE.match(k.strip())
            and k.strip().replace("-", "").replace("_", "").lower() in FIGMA_PROPERTY_NAMES]


def check_raw_values(capture: dict) -> list[str]:
    """R2 — zeros and blanks are not exempt; an unbound value is an unbound value."""
    fails = []
    allows = capture.get("allow") or []
    variables = capture.get("variables") or {}
    for key in sorted(unbound_keys(variables)):
        if _allowed(key, allows):
            continue
        fails.append(
            f"R2 unbound property: `{key}` = {variables[key]!r} resolves to a literal with no "
            f"token behind it. Bind it (zeros are not exempt: pad/gap 0 -> `space-0`, "
            f"radius 0 -> `radius-none`, stroke 0 -> `border-width-0`)."
        )
    for node in capture.get("nodes") or []:
        who = node.get("name", node.get("id", "?"))
        for prop, value in (node.get("raw") or {}).items():
            key = str(prop).replace("-", "").replace("_", "").lower()
            try:
                num = float(value)
            except (TypeError, ValueError):
                num = None
            if num is not None and num < 0 and key in {"itemspacing", "gap", "counteraxisspacing"}:
                note = str(node.get("description") or "").strip()
                if note or _allowed(who, allows) or _allowed(str(prop), allows):
                    continue
                fails.append(
                    f"R2 negative overlap: {who}.{prop} = {value!r} may stay a literal only when "
                    f"the node description says why (avatar stack, trailing cluster). Do not invent "
                    f"a negative space token."
                )
                continue
            fails.append(
                f"R2 raw value: {who}.{prop} = {value!r} is not bound. Zeros are not exempt "
                f"(pad/gap 0 -> `space-0`, radius 0 -> `radius-none`, stroke 0 -> "
                f"`border-width-0`, transparent -> the `transparent` token)."
            )
    return fails


def check_instances(capture: dict) -> list[str]:
    """R3 — instances, not rects. Painted raw shapes are chrome that should be a component."""
    allows = capture.get("allow") or []
    fails = []
    for node in capture.get("nodes") or []:
        kind = str(node.get("type", "")).upper()
        who = node.get("name", node.get("id", "?"))
        if kind not in RAW_SHAPE_TYPES or _allowed(who, allows):
            continue
        if node.get("from_metadata"):
            # No paint data exists at this level, so judge by position: a raw shape inside
            # an instance is that component's own internals (icon vectors are fine); one
            # sitting at the top level is chrome that should have been a component.
            if not node.get("inside_instance"):
                fails.append(
                    f"R3 rect not instance: {who} is a top-level {kind} — chrome should be "
                    f"built from the real component, not drawn as a shape."
                )
        elif node.get("bindings") or node.get("raw"):
            fails.append(
                f"R3 rect not instance: {who} is a {kind} carrying paint/geometry — "
                f"build from the real component, not a shape."
            )
    return fails


def check_density(capture: dict) -> list[str]:
    """R4 — warning. Controls should prefer the Density families; surfaces may not need to."""
    warns = []
    for node in capture.get("nodes") or []:
        who = str(node.get("name", node.get("id", "")))
        if not CONTROL_HINT.search(who):
            continue
        for prop, token in (node.get("bindings") or {}).items():
            low = str(token).lower()
            if low.startswith(GENERIC_LADDERS) and not low.startswith(DENSITY_FAMILIES):
                warns.append(
                    f"R4 density-unaware: {who}.{prop} -> `{token}` on a control. Prefer a "
                    f"Density family ({', '.join(DENSITY_FAMILIES[:5])}…) so Compact/Normal/"
                    f"Spacious works without pinning Radii."
                )
    return warns


# Systems name their fixed sizes differently: `control-height/*`, `…/height`, or a size family
# (Unicron: size/control, size/check, size/icon). Accept the system's own name, never rename it.
HEIGHT_TOKEN = re.compile(r"(control-height(/|$))|([/.]height$)|(^size/)", re.I)
MODE_CAP = 20


def _pad_sum(layout: dict) -> float:
    try:
        return float(layout.get("paddingTop") or 0) + float(layout.get("paddingBottom") or 0)
    except (TypeError, ValueError):
        return 0.0


def _height_ok(bound: str) -> bool:
    return bool(HEIGHT_TOKEN.search(bound.strip()))


def check_hug_slot(capture: dict) -> tuple[list[str], bool]:
    """R5 — hug composes; a slot binds height; fill belongs to the parent."""
    fails = []
    saw = False
    for node in capture.get("nodes") or []:
        who = node.get("name", node.get("id", "?"))
        kind = str(node.get("type", "")).upper()
        layout = node.get("layout")
        if not isinstance(layout, dict):
            if kind in {"COMPONENT", "COMPONENT_SET"}:
                saw = True
                fails.append(
                    f"R5 axis not captured: {who} is a {kind} with no layout. Record "
                    f"sizingVertical, padding, and heightBound before calling this a pass."
                )
            continue
        saw = True
        sizing = str(layout.get("sizingVertical") or "").upper()
        bound = str(layout.get("heightBound") or "").strip()
        if sizing == "HUG":
            if bound or layout.get("heightLiteral"):
                fails.append(
                    f"R5 stray height lock: {who} hugs content and also locks height"
                    f"{(' -> `' + bound + '`') if bound else ''}. Compose from padding and "
                    f"children; do not add a height token on the parent."
                )
        elif sizing == "FIXED":
            if not bound:
                if _pad_sum(layout) > 0:
                    fails.append(
                        f"R5 unbound slot: {who} is FIXED with vertical padding and no height "
                        f"token. Padding is inset, not the row height. Bind `control-height/*` "
                        f"or Component / Size.height, or hug."
                    )
                else:
                    fails.append(
                        f"R5 unbound slot: {who} is FIXED with no height token. A literal "
                        f"height is not on the control grid."
                    )
            elif not _height_ok(bound):
                fails.append(
                    f"R5 height token: {who} height -> `{bound}`. Slot height binds "
                    f"`control-height/*` or Component / Size.height."
                )
        elif sizing == "FILL":
            pass
        else:
            fails.append(
                f"R5 unknown sizing: {who} sizingVertical={sizing or '(missing)'} "
                f"(HUG, FIXED, or FILL)."
            )
    return fails, saw


def _box(section: dict) -> tuple[float, float, float, float] | None:
    try:
        x, y = float(section["x"]), float(section["y"])
        w, h = float(section["width"]), float(section["height"])
    except (KeyError, TypeError, ValueError):
        return None
    return x, y, w, h


def check_sections(capture: dict) -> tuple[list[str], bool]:
    """R6 — catalog sections do not overlap, and the default 496² section is a defect."""
    sections = capture.get("sections")
    if not sections:
        return [], False
    fails = []
    boxes = []
    for section in sections:
        name = section.get("name", "?")
        box = _box(section)
        if box is None:
            fails.append(f"R6 section: `{name}` is missing x, y, width, or height.")
            continue
        x, y, w, h = box
        if x == 0 and y == 0 and w == 496 and h == 496:
            fails.append(
                f"R6 default section: `{name}` is at (0,0) sized 496². Place it in the "
                f"owning category and restack siblings."
            )
        boxes.append((name, box))
    for i, (an, a) in enumerate(boxes):
        ax, ay, aw, ah = a
        for bn, b in boxes[i + 1:]:
            bx, by, bw, bh = b
            if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                fails.append(
                    f"R6 overlap: `{an}` and `{bn}` intersect. Grow or restack the "
                    f"category sections; touching edges are fine."
                )
    return fails, True


def check_mode_cap(capture: dict) -> tuple[list[str], bool]:
    """R7 — 20 modes is the cap. The 21st mode means a value was about to be dropped or overflowed."""
    collections = capture.get("collections")
    if not collections:
        return [], False
    fails = []
    for col in collections:
        name = col.get("name", "?")
        try:
            count = int(col.get("modes"))
        except (TypeError, ValueError):
            fails.append(f"R7 mode cap: `{name}` has no numeric mode count.")
            continue
        if count > MODE_CAP:
            fails.append(
                f"R7 mode cap: `{name}` has {count} modes (cap {MODE_CAP}). Remap a "
                f"redundant alias or add a recipe instance. Do not drop a host-facing value."
            )
    return fails, True


STYLE_AXES = {"status", "shape", "object", "size", "color", "tone"}
STRUCT_AXES = {"state", "preferred", "orientation", "layout", "side", "position",
               "checked", "pressed", "required"}
LIVE_CATEGORIES = {"primitives", "inputs", "layout", "navigation", "overlays", "feedback"}
SECTION_PAD = 80
SECTION_SLACK = 16


def _axis_names(axes) -> list[str]:
    if isinstance(axes, dict):
        return [str(k) for k in axes.keys()]
    if isinstance(axes, (list, tuple)):
        return [str(a) for a in axes]
    return []


def _is_docs_name(name: str) -> bool:
    low = (name or "").strip().lower()
    return low.startswith("docs ") or low.startswith("docs·") or low.startswith("docs/")


def _is_deprecated_name(name: str) -> bool:
    return (name or "").strip().lower().startswith("deprecated")


def _style_only_set(name: str, axes, variant_count) -> str | None:
    names = [a.lower() for a in _axis_names(axes)]
    if not names:
        return None
    style = [a for a in names if a in STYLE_AXES]
    struct = [a for a in names if a in STRUCT_AXES]
    try:
        n = int(variant_count or 0)
    except (TypeError, ValueError):
        n = 0
    if style and not struct and n > 1:
        return (
            f"R8 leftover variants: `{name}` is a {n}-set on {', '.join(style)} with no "
            f"structure axis. Collapse to modes + TEXT; physical variants are for "
            f"State/anatomy only."
        )
    return None


def check_cleanup(capture: dict) -> tuple[list[str], bool]:
    """R8 — leftover style-only sets, section slack, orphan stickers, hidden-in-catalog."""
    fails: list[str] = []
    saw = False

    for node in capture.get("nodes") or []:
        kind = str(node.get("type", "")).upper()
        if kind != "COMPONENT_SET":
            continue
        axes = node.get("variantAxes") or node.get("variantGroupProperties")
        if not axes:
            continue
        saw = True
        msg = _style_only_set(
            str(node.get("name", node.get("id", "?"))),
            axes,
            node.get("variantCount"),
        )
        if msg:
            fails.append(msg)

    cleanup = capture.get("cleanup")
    if not cleanup:
        return fails, saw
    saw = True

    for s in cleanup.get("sets") or []:
        msg = _style_only_set(str(s.get("name", "?")), s.get("axes"), s.get("variantCount"))
        if msg:
            fails.append(msg)

    for sec in cleanup.get("sections") or []:
        name = sec.get("name", "?")
        try:
            w, h = float(sec["width"]), float(sec["height"])
            cx, cy = float(sec["contentX"]), float(sec["contentY"])
            mx, my = float(sec["contentMaxX"]), float(sec["contentMaxY"])
        except (KeyError, TypeError, ValueError):
            fails.append(
                f"R8 section slack: `{name}` needs width, height, contentX, contentY, "
                f"contentMaxX, contentMaxY."
            )
            continue
        if abs(cx - SECTION_PAD) > SECTION_SLACK or abs(cy - SECTION_PAD) > SECTION_SLACK:
            fails.append(
                f"R8 section origin: `{name}` content starts at ({cx:.0f},{cy:.0f}); "
                f"expected pad {SECTION_PAD}."
            )
        extra_w = w - (mx + SECTION_PAD)
        extra_h = h - (my + SECTION_PAD)
        if extra_w > SECTION_SLACK or extra_h > SECTION_SLACK:
            fails.append(
                f"R8 section slack: `{name}` is {w:.0f}×{h:.0f} with content to "
                f"({mx:.0f},{my:.0f}). Hug to content + {SECTION_PAD} pad."
            )

    for orphan in cleanup.get("orphans") or []:
        name = str(orphan.get("name", "?"))
        if _is_docs_name(name) or _is_deprecated_name(name):
            continue
        host = orphan.get("set") or orphan.get("component") or "the main"
        fails.append(
            f"R8 orphan sticker: `{name}` sits next to `{host}` and is not a Docs · "
            f"example. Delete it, prefix Docs ·, or fold the axis into a mode."
        )

    for hidden in cleanup.get("hiddenInCatalog") or []:
        parent = str(hidden.get("parent", "")).strip().lower()
        visible = hidden.get("visible")
        name = str(hidden.get("name", "?"))
        if visible is False and parent in LIVE_CATEGORIES and not _is_deprecated_name(name):
            fails.append(
                f"R8 hidden in live catalog: `{name}` is hidden inside `{hidden.get('parent')}`. "
                f"Rename Deprecated · … and keep it out of the live row (or move it next "
                f"to the other Deprecated sections)."
            )

    return fails, saw


# Real get_metadata output (2026-09-15) is <frame id name x y width height> with <symbol>
# children: the TAG is the layer type and there is no paint attribute whatsoever. So a shape
# here is judged by existence and position in the tree, never by "is it painted" — the
# earlier version tested a `type="RECTANGLE" fill="#fff"` shape Figma does not emit.
INSTANCE_TAGS = {"SYMBOL", "INSTANCE", "COMPONENT", "COMPONENT_SET"}


def nodes_from_metadata(xml_text: str) -> list[dict]:
    """Flatten get_metadata XML, tracking whether each node sits inside an instance."""
    # Figma never emits a DTD; one here is hostile or broken. Refuse it before parsing so no
    # entity is ever expanded (an empty result exits 2: nothing verified, never a pass).
    if "<!doctype" in xml_text.lower() or "<!entity" in xml_text.lower():
        return []
    try:
        root = ElementTree.fromstring(xml_text)
    except ElementTree.ParseError:
        return []
    out: list[dict] = []

    def walk(el, inside_instance: bool):
        kind = (el.attrib.get("type") or el.tag or "").upper()
        out.append({
            "id": el.attrib.get("id", ""),
            "name": el.attrib.get("name", ""),
            "type": kind,
            "inside_instance": inside_instance,
            "from_metadata": True,
            "bindings": {},
            "raw": {},
        })
        deeper = inside_instance or kind in INSTANCE_TAGS
        for child in el:
            walk(child, deeper)

    walk(root, False)
    return out


def evaluate(capture: dict) -> dict:
    """Returns {failures, warnings, verified} — `verified` lists which rules actually ran."""
    cap = dict(capture)
    if not cap.get("nodes") and cap.get("metadata_xml"):
        cap["nodes"] = nodes_from_metadata(cap["metadata_xml"])

    has_vars = bool(cap.get("variables"))
    has_nodes = bool(cap.get("nodes"))
    verified = []
    failures = check_allowlist(cap)

    if has_vars or has_nodes:
        verified.append("R1 primitive-binding")
        failures += check_primitives(cap)
    if has_vars or (has_nodes and any("raw" in n or "bindings" in n for n in cap["nodes"])):
        verified.append("R2 raw-value")
        failures += check_raw_values(cap)
    if has_nodes:
        verified.append("R3 rect-not-instance")
        failures += check_instances(cap)

    warnings = check_density(cap) if has_nodes else []
    for checker, label in (
        (check_hug_slot, "R5 hug-slot"),
        (check_sections, "R6 section-aabb"),
        (check_mode_cap, "R7 mode-cap"),
        (check_cleanup, "R8 leftover-cleanup"),
    ):
        found, ran = checker(cap)
        if ran:
            verified.append(label)
            failures += found
    return {"failures": failures, "warnings": warnings, "verified": verified,
            "counted": {"variables": len(cap.get("variables") or {}),
                        "nodes": len(cap.get("nodes") or [])}}


# --------------------------------------------------------------------- self-test

def self_test() -> int:
    """Every rule must be able to fail on a planted defect, and pass on a clean capture."""
    failures = []

    def expect(name, cond):
        if not cond:
            failures.append(name)

    clean = {
        "system": "CDS",
        "variables": {"surface/action/primary": "#1d4ed8", "control-radius/sm": "4"},
        "nodes": [{"id": "1:2", "name": "Button / Primary", "type": "INSTANCE",
                   "bindings": {"fill": "surface/action/primary",
                                "cornerRadius": "control-radius/sm"},
                   "raw": {}}],
    }
    res = evaluate(clean)
    expect("clean capture passes", not res["failures"])
    expect("clean capture has no warnings", not res["warnings"])
    # Audit 2026-11-29 (F8): metadata is outside input; a DTD can define entities (XML bombs).
    bomb = '<?xml version="1.0"?><!DOCTYPE f [<!ENTITY a "aaaa">]><frame id="1" name="&a;"/>'
    expect("metadata carrying a DTD is refused, not parsed", nodes_from_metadata(bomb) == [])
    expect("plain metadata still parses", len(nodes_from_metadata('<frame id="1" name="x"/>')) == 1)
    expect("clean capture reports which rules ran", len(res["verified"]) == 3)

    prim_var = json.loads(json.dumps(clean))
    prim_var["variables"]["Color/Gray/100"] = "#f5f5f5"
    expect("R1 catches a primitive in the variable map",
           any("R1" in f and "Color/Gray/100" in f for f in evaluate(prim_var)["failures"]))

    prim_bind = json.loads(json.dumps(clean))
    prim_bind["nodes"][0]["bindings"]["stroke"] = "Color/Base/White"
    expect("R1 catches a primitive bound on a node",
           any("R1" in f and "Color/Base/White" in f for f in evaluate(prim_bind)["failures"]))

    raw = json.loads(json.dumps(clean))
    raw["nodes"][0]["raw"] = {"itemSpacing": 0}
    expect("R2 catches a raw zero (zeros are not exempt)",
           any("R2" in f for f in evaluate(raw)["failures"]))

    # Live output (2026-09-15) mixes token paths, var() refs and bare property names.
    mixed = {"variables": {"foreground/default": "#fff", "border-width-0": "0",
                           "radius-none": "0", "var(--icon-size)": "20",
                           # `foreground` and `foreground-muted` are REAL single-word
                           # semantic tokens in a live system — the false positive that a
                           # separator-based rule produced (2026-09-15, node 2).
                           "foreground": "#1c2024", "foreground-muted": "#1c2024",
                           "surface/popover": "#fff", "chrome/border/subtle": "#00002d17",
                           "fontSize": "14", "gap": "6", "wght": "400"}}
    flagged = evaluate(mixed)["failures"]
    expect("R2 flags bare property names", len(flagged) == 3)
    # Match the FLAGGED KEY, not the message body — the R2 text quotes `space-0` /
    # `radius-none` / `border-width-0` as guidance, so a loose substring test passes
    # for the wrong reason.
    flagged_keys = {f.split("`")[1] for f in flagged}
    for token in ("foreground/default", "border-width-0", "radius-none", "var(--icon-size)",
                  "foreground", "foreground-muted", "surface/popover", "chrome/border/subtle"):
        expect(f"R2 leaves `{token}` alone", token not in flagged_keys)
    for bare in ("fontSize", "gap", "wght"):
        expect(f"R2 catches bare `{bare}`", bare in flagged_keys)

    rect = json.loads(json.dumps(clean))
    rect["nodes"][0]["type"] = "RECTANGLE"
    expect("R3 catches a painted rectangle",
           any("R3" in f for f in evaluate(rect)["failures"]))
    bare = json.loads(json.dumps(rect))
    bare["nodes"][0]["bindings"] = {}
    bare["nodes"][0]["raw"] = {}
    expect("R3 ignores an unpainted shape", not evaluate(bare)["failures"])

    dens = json.loads(json.dumps(clean))
    dens["nodes"][0]["bindings"]["cornerRadius"] = "radius/md"
    dres = evaluate(dens)
    expect("R4 warns on a density-unaware control", dres["warnings"])
    expect("R4 is a warning, not a failure", not dres["failures"])
    surface = json.loads(json.dumps(dens))
    surface["nodes"][0]["name"] = "Card / Elevated"
    expect("R4 leaves a general surface alone", not evaluate(surface)["warnings"])

    allowed = json.loads(json.dumps(prim_var))
    allowed["allow"] = [{"pattern": "Color/Gray/*", "reason": "SECTION chrome, rule 13"}]
    expect("a reasoned allowance suppresses R1", not evaluate(allowed)["failures"])
    unreasoned = json.loads(json.dumps(allowed))
    unreasoned["allow"] = [{"pattern": "Color/Gray/*"}]
    expect("an allowance without a reason is itself a failure",
           any("R0" in f for f in evaluate(unreasoned)["failures"]))

    empty = evaluate({"system": "CDS"})
    expect("an empty capture verifies nothing", not empty["verified"])

    # The real get_metadata shape: tags ARE the types, and there is no paint attribute.
    # The earlier fixture used type="RECTANGLE" fill="#fff", which Figma never emits —
    # caught by feeding the probe live output (2026-09-15).
    real_meta = (
        '<frame id="7:1" name="Button" x="0" y="0" width="775" height="112">'
        '<symbol id="7:2" name="State=Default" x="40" y="40" width="91" height="36">'
        '<vector id="7:3" name="icon path" x="0" y="0" width="16" height="16"/>'
        "</symbol>"
        '<rectangle id="7:4" name="Loose Chrome" x="0" y="0" width="10" height="10"/>'
        "</frame>"
    )
    # Live tag vocabulary (node 2): symbol / instance / slot / frame / text, no raw shapes.
    nested = evaluate({"metadata_xml":
        '<symbol id="1" name="Command">'
        '<instance id="2" name="Popover">'
        '<slot id="3" name="content">'
        '<frame id="4" name="Frame"><text id="5" name="label"/>'
        '<vector id="6" name="icon glyph"/></frame>'
        "</slot></instance></symbol>"})
    expect("R3 accepts a properly composed instance tree", not nested["failures"])
    expect("a slot inside an instance does not reset instance context",
           not any("icon glyph" in f for f in nested["failures"]))

    meta = evaluate({"metadata_xml": real_meta})
    expect("R3 flags a top-level raw shape from real metadata",
           any("R3" in f and "Loose Chrome" in f for f in meta["failures"]))
    expect("R3 leaves a vector INSIDE an instance alone (icon internals)",
           not any("icon path" in f for f in meta["failures"]))
    expect("metadata-only capture still verifies something", meta["verified"])
    expect("malformed XML degrades to nothing verified",
           not evaluate({"metadata_xml": "<not xml"})["verified"])

    footer = {"nodes": [{"name": "Action Bar", "type": "COMPONENT",
                         "layout": {"sizingVertical": "FIXED", "paddingTop": 6,
                                    "paddingBottom": 6, "heightBound": None}}]}
    expect("R5 fails FIXED padding with no height token",
           any("R5 unbound slot" in f and "Action Bar" in f for f in evaluate(footer)["failures"]))

    slot = {"nodes": [{"name": "Text Field", "type": "COMPONENT",
                       "layout": {"sizingVertical": "FIXED", "paddingTop": 0, "paddingBottom": 0,
                                  "heightBound": "control-height/md"}}]}
    expect("R5 passes a slot bound to control-height", not evaluate(slot)["failures"])
    expect("R5 ran on a layout capture", "R5 hug-slot" in evaluate(slot)["verified"])
    sized = {"nodes": [{"name": "Icon/information", "type": "COMPONENT",
                        "layout": {"sizingVertical": "FIXED", "paddingTop": 0, "paddingBottom": 0,
                                   "heightBound": "size/icon"}}]}
    expect("R5 passes a slot bound to the system's size/* token", not evaluate(sized)["failures"])

    hug = {"nodes": [{"name": "Cluster", "type": "COMPONENT",
                      "layout": {"sizingVertical": "HUG", "paddingTop": 8, "paddingBottom": 8,
                                 "heightBound": ""}}]}
    expect("R5 passes a hug with no height lock", not evaluate(hug)["failures"])

    stray = {"nodes": [{"name": "Cluster", "type": "COMPONENT",
                        "layout": {"sizingVertical": "HUG", "heightLiteral": True}}]}
    expect("R5 fails a hug that also locks height",
           any("R5 stray height lock" in f for f in evaluate(stray)["failures"]))

    missing = {"nodes": [{"name": "Bare", "type": "COMPONENT"}]}
    expect("R5 fails a component with no layout object",
           any("R5 axis not captured" in f for f in evaluate(missing)["failures"]))

    overlap = {"sections": [
        {"name": "Inputs", "x": 0, "y": 0, "width": 400, "height": 200},
        {"name": "Layout", "x": 100, "y": 50, "width": 400, "height": 200},
    ]}
    expect("R6 fails intersecting sections",
           any("R6 overlap" in f for f in evaluate(overlap)["failures"]))
    stacked = {"sections": [
        {"name": "Primitives", "x": 0, "y": 80, "width": 800, "height": 400},
        {"name": "Inputs", "x": 0, "y": 560, "width": 800, "height": 400},
    ]}
    expect("R6 allows a gap between sections", not evaluate(stacked)["failures"])
    expect("R6 ran when sections were captured", "R6 section-aabb" in evaluate(stacked)["verified"])
    default_section = {"sections": [{"name": "New", "x": 0, "y": 0, "width": 496, "height": 496}]}
    expect("R6 fails the default 496 section",
           any("R6 default section" in f for f in evaluate(default_section)["failures"]))

    over = {"collections": [{"name": "Example / Variant", "modes": 21}]}
    expect("R7 fails 21 modes", any("R7 mode cap" in f and "21" in f for f in evaluate(over)["failures"]))
    at_cap = {"collections": [{"name": "Example / Variant", "modes": 20}]}
    expect("R7 allows 20 modes", not evaluate(at_cap)["failures"])

    leftover = {"nodes": [{"name": "Status Pill", "type": "COMPONENT_SET",
                           "variantAxes": ["Status", "Shape"], "variantCount": 12,
                           "layout": {"sizingVertical": "HUG"}}]}
    expect("R8 fails a style-only Status×Shape set",
           any("R8 leftover variants" in f and "Status Pill" in f
               for f in evaluate(leftover)["failures"]))
    state_set = {"nodes": [{"name": "Object Chip", "type": "COMPONENT_SET",
                            "variantAxes": ["Preferred", "State"], "variantCount": 4,
                            "layout": {"sizingVertical": "HUG"}}]}
    expect("R8 allows a structure axis", not evaluate(state_set)["failures"])

    slack = {"cleanup": {"sections": [{
        "name": "Type Tag", "width": 330, "height": 222,
        "contentX": 100, "contentY": 100, "contentMaxX": 231, "contentMaxY": 120,
    }]}}
    slack_fails = evaluate(slack)["failures"]
    expect("R8 fails a padded-wrong origin",
           any("R8 section origin" in f and "Type Tag" in f for f in slack_fails))
    expect("R8 fails leftover section slack",
           any("R8 section slack" in f and "Type Tag" in f for f in slack_fails))
    hugged = {"cleanup": {"sections": [{
        "name": "Type Tag", "width": 246, "height": 180,
        "contentX": 80, "contentY": 80, "contentMaxX": 166, "contentMaxY": 100,
    }]}}
    expect("R8 allows content + 80 pad", not evaluate(hugged)["failures"])

    orphan = {"cleanup": {"orphans": [{"name": "Field", "set": "Object Chip"}]}}
    expect("R8 fails a Field sticker next to the set",
           any("R8 orphan sticker" in f and "Field" in f for f in evaluate(orphan)["failures"]))
    docs = {"cleanup": {"orphans": [{"name": "Docs · Extra", "set": "Filter Chip"}]}}
    expect("R8 allows a Docs · sticker", not evaluate(docs)["failures"])

    hidden_live = {"cleanup": {"hiddenInCatalog": [
        {"name": "Experimental Badge", "parent": "Primitives", "visible": False},
    ]}}
    expect("R8 fails a hidden recipe left in Primitives",
           any("R8 hidden in live catalog" in f for f in evaluate(hidden_live)["failures"]))
    hidden_ok = {"cleanup": {"hiddenInCatalog": [
        {"name": "Deprecated · Experimental Badge", "parent": "Overlays", "visible": False},
    ]}}
    expect("R8 allows Deprecated · in Overlays", not evaluate(hidden_ok)["failures"])
    expect("R8 ran when cleanup was captured",
           "R8 leftover-cleanup" in evaluate(hugged)["verified"])

    neg = {"nodes": [{"name": "Avatar Stack", "type": "FRAME", "raw": {"itemSpacing": -8}}]}
    expect("R2 rejects an unnoted negative gap",
           any("R2 negative overlap" in f for f in evaluate(neg)["failures"]))
    noted = {"nodes": [{"name": "Avatar Stack", "type": "FRAME", "raw": {"itemSpacing": -8},
                        "description": "Trailing cluster overlaps by design."}]}
    expect("R2 allows a described negative gap",
           not any("negative overlap" in f for f in evaluate(noted)["failures"]))

    for name in failures:
        print(f"  ✗ {name}")
    if failures:
        print(f"FAIL figma-bind-probe self-test — {len(failures)} assertion(s)")
        return 1
    print("OK figma-bind-probe self-test")
    return 0


# -------------------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--capture", help="path to the capture JSON assembled from MCP output")
    ap.add_argument("--emit-template", action="store_true",
                    help="print the MCP calls and the capture skeleton")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if args.emit_template:
        print(EMIT_HELP)
        print(json.dumps(CAPTURE_TEMPLATE, indent=2))
        return 0
    if not args.capture:
        ap.print_usage()
        print("\nNo capture. Run --emit-template for the MCP calls that produce one.")
        return 2

    path = Path(args.capture)
    if not path.exists():
        print(f"figma-bind-probe: no such capture: {path}", file=sys.stderr)
        return 2
    try:
        capture = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"figma-bind-probe: capture is not valid JSON ({exc})", file=sys.stderr)
        return 2

    result = evaluate(capture)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for f in result["failures"]:
            print(f"  ✗ {f}")
        for w in result["warnings"]:
            print(f"  ⚠ {w}")
        counted = result["counted"]
        ran = ", ".join(result["verified"]) or "nothing"
        print(f"\nverified: {ran}  ({counted['variables']} variable(s), "
              f"{counted['nodes']} node(s))")

    if not result["verified"]:
        print("SKIP figma-bind-probe — the capture had nothing to verify. This is NOT a pass; "
              "re-capture with get_variable_defs / get_metadata.", file=sys.stderr)
        return 2
    if result["failures"]:
        print(f"FAIL figma-bind-probe — {len(result['failures'])} violation(s) of the "
              f"construction gate.")
        return 1
    print(f"OK figma-bind-probe — {len(result['warnings'])} warning(s), no violations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
