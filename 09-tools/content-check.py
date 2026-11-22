#!/usr/bin/env python3
"""content-check.py — the content network's L3 measurement (framework #20 §4, lead-content-designer).

Checks the measurable half of "can a reader parse this on the first read?". The judged half is
the cold read (#20 §5): a reader with no context says what it means, what they'd do next, and
which phrases made them stop. This script cannot do that part.

Profiles set the budget and which rules apply:

  ui      interface strings: labels, buttons, errors, helper text, empty states
  prose   articles, essays, reports, long-form
  docs    help articles, READMEs, technical docs
  comms   email, status updates, memos, release notes, PR descriptions
  chat    chatbot / assistant / agent replies

Rules (severity depends on profile; `error` fails the run, `warn` is reported):

  vague-error      "Something went wrong", "An error occurred", "Invalid input" with no cause
  maker-why        design or engineering rationale in UI ("because we", "under the hood", ...)
  link-text        "click here", "here", "learn more" as the whole link text
  placeholder      lorem ipsum, TODO, TBD, xxx left in the copy
  spelled-number   "1.4 billion", "two thousand" (write 1.4b, 2k), and "49 mores"
  isnt-its         "This isn't X, it's Y" framing
  opener           filler openers ("Great question", "Certainly", "I hope this finds you")
  filler           "in order to", "please note", "basically", "simply", "obviously", ...
  hedge            "you may want to consider", "it might be worth", ...
  jargon-id        ticket IDs (ABC-123) the reader can't resolve
  acronym          an all-caps acronym with no expansion in the text and not on the allow list
  ableist          "sanity check", "crazy", "whitelist", ... with a plain alternative
  sentence-length  sentences over the profile's word budget
  label-length     JSON keys that look like labels/buttons with more than 5 words
  dash-semicolon   semicolons and stacked dashes in one sentence (comms, chat)
  first-para       comms: the first paragraph is too long to carry the point
  passive-share    prose/docs: more than a quarter of sentences look passive
  grade            Flesch-Kincaid grade above the profile's target
  banned-term      a term from CONTENT.md's "Banned terms" table (--contract)

Usage:
  python3 09-tools/content-check.py <file> [...] [--profile ui|prose|docs|comms|chat]
                                    [--contract CONTENT.md] [--allow API,SDK] [--strict] [--json]
  python3 09-tools/content-check.py --text "Something went wrong." --profile ui
  python3 09-tools/content-check.py --self-test

Files: .md .mdx .txt (prose by line/paragraph), .json (every string value is one UI string).
Markdown frontmatter, fenced code, inline code and link targets are skipped.

Exit: 0 no errors (and no warnings under --strict) · 1 a check failed · 2 usage or unreadable file.
Stdlib only.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

PROFILES = ("ui", "prose", "docs", "comms", "chat")

# (warn above, error above) words per sentence
SENTENCE_BUDGET = {"ui": (20, 30), "prose": (25, 40), "docs": (25, 40), "comms": (25, 35), "chat": (25, 35)}
GRADE_TARGET = {"ui": 8.0, "prose": 11.0, "docs": 10.0, "comms": 9.0, "chat": 8.0}

# rule -> profile -> severity ("error" | "warn" | None)
SEVERITY: dict[str, dict[str, str | None]] = {
    "vague-error": dict.fromkeys(PROFILES, "error"),
    "maker-why": {"ui": "error", "prose": None, "docs": None, "comms": None, "chat": "warn"},
    "link-text": dict.fromkeys(PROFILES, "error"),
    "placeholder": dict.fromkeys(PROFILES, "error"),
    "spelled-number": dict.fromkeys(PROFILES, "error"),
    "isnt-its": dict.fromkeys(PROFILES, "warn"),
    "opener": {"ui": "warn", "prose": "warn", "docs": "warn", "comms": "error", "chat": "error"},
    "filler": dict.fromkeys(PROFILES, "warn"),
    "hedge": {"ui": "warn", "prose": None, "docs": "warn", "comms": "warn", "chat": "warn"},
    "jargon-id": {"ui": "error", "prose": "warn", "docs": "warn", "comms": "warn", "chat": "error"},
    "acronym": {"ui": "error", "prose": "warn", "docs": "warn", "comms": "warn", "chat": "warn"},
    "ableist": dict.fromkeys(PROFILES, "warn"),
    "sentence-length": dict.fromkeys(PROFILES, "warn"),  # raised to error past the hard budget
    "label-length": {"ui": "warn", "prose": None, "docs": None, "comms": None, "chat": None},
    "dash-semicolon": {"ui": "warn", "prose": None, "docs": None, "comms": "warn", "chat": "warn"},
    "first-para": {"ui": None, "prose": None, "docs": None, "comms": "warn", "chat": "warn"},
    "passive-share": {"ui": None, "prose": "warn", "docs": "warn", "comms": None, "chat": None},
    "grade": {"ui": "warn", "prose": "warn", "docs": "warn", "comms": "warn", "chat": "warn"},
    "banned-term": dict.fromkeys(PROFILES, "error"),
}

I = re.I

PHRASES: dict[str, list[tuple[re.Pattern[str], str]]] = {
    "vague-error": [
        (re.compile(r"\bsomething went wrong\b", I), "say what failed and what to do next"),
        (re.compile(r"\ban? (unexpected |unknown )?error (has )?occurred\b", I), "say what failed and what to do next"),
        (re.compile(r"\bunknown error\b", I), "say what failed and what to do next"),
        (re.compile(r"\binvalid (input|value|entry|data|format)\b", I), "say what's expected, e.g. 'Enter a date after today'"),
        (re.compile(r"^\s*(error|failed|failure)[.!]?\s*$", I), "say what failed and what to do next"),
    ],
    "maker-why": [
        (re.compile(r"\bbecause we\b", I), "the reason behind a decision belongs in help or design notes"),
        (re.compile(r"\bwe(?:'?ve| have)? (chose|chosen|decided|opted|built|designed|moved to|switched to|migrated)\b", I), "maker's why: move to help or design notes"),
        (re.compile(r"\bunder the hood\b|\bbehind the scenes\b", I), "maker's why: describe the result, not the mechanism"),
        (re.compile(r"\b(this|which) (ensures|guarantees|allows us)\b", I), "maker's why: say what the reader gets or must do"),
        (re.compile(r"\bso that we can\b|\bthis is so (that )?\b", I), "maker's why: move to help or design notes"),
        (re.compile(r"\bour (engine|pipeline|backend|servers?|algorithm|architecture|job queue|infrastructure)\b", I), "implementation detail: describe the result"),
        (re.compile(r"\b(is|was) designed to\b", I), "maker's why: state what it does"),
        (re.compile(r"\bdeprecated\b", I), "say what changed for the reader, not the internal status"),
    ],
    "placeholder": [
        (re.compile(r"\blorem ipsum\b|\bTODO\b|\bTBD\b|\bxxx+\b|\bFIXME\b|\{\{\s*\w+\s*\}\}(?!\w)", I), "unfinished copy"),
    ],
    "spelled-number": [
        (re.compile(r"\b\d+(?:\.\d+)?\s+(thousand|million|billion|trillion)\b", I), "use a compact suffix: 1.5k, 427k, 5.8m, 1.4b"),
        (re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|a) (hundred )?(thousand|million|billion)\b", I), "write digits with a compact suffix"),
        (re.compile(r"\b\d+ mores\b", I), "count words agree: 'and 49 more'"),
    ],
    "isnt-its": [
        (re.compile(r"\b(is ?n[o']t|are ?n[o']t|not)\b[^.?!\n]{1,60}?[,;:—–-]\s*(it'?s|it is|they'?re|but)\b", I), "state what it is directly"),
    ],
    "opener": [
        (re.compile(r"^\W*(great|excellent|good) (question|point)\b", I), "start with the answer"),
        (re.compile(r"^\W*(certainly|absolutely|sure thing|of course)[!,.]", I), "start with the answer"),
        (re.compile(r"^\W*i'?d be (happy|glad) to\b", I), "start with the answer"),
        (re.compile(r"^\W*i hope (this|you|everyone)\b|^\W*hope (you|everyone|all)\b", I), "start with the point"),
        (re.compile(r"\bas an ai\b", I), "drop it; answer the question"),
        (re.compile(r"^\W*just (wanted|a quick)\b", I), "start with the point"),
    ],
    "filler": [
        (re.compile(r"\bin order to\b", I), "'to'"),
        (re.compile(r"\bplease note( that)?\b|\bit is (important|worth) (to note|noting)\b|\bnote that\b", I), "cut; just say it"),
        (re.compile(r"\b(basically|essentially|actually|obviously|clearly)\b", I), "cut"),
        (re.compile(r"\b(simply|just) (click|select|enter|run|add|go|open|type|choose)\b", I), "cut 'simply/just'; it can read as blame when the step is hard"),
        (re.compile(r"\b(utili[sz]e|leverage)\b", I), "'use'"),
        (re.compile(r"\bat this point in time\b|\bdue to the fact that\b|\bin the event that\b", I), "'now' / 'because' / 'if'"),
    ],
    "hedge": [
        (re.compile(r"\byou (may|might) want to (consider|think about)\b", I), "say what to do"),
        (re.compile(r"\bit (might|may|could) be worth\b", I), "commit, or say what would decide it"),
        (re.compile(r"\bi think maybe\b|\bperhaps possibly\b", I), "commit, or say what would decide it"),
    ],
    "ableist": [
        (re.compile(r"\bsanity[- ]check\b", I), "'quick check'"),
        (re.compile(r"\b(crazy|insane)\b", I), "'unexpected', 'wild', 'surprising'"),
        (re.compile(r"\blame\b", I), "'weak', 'disappointing'"),
        (re.compile(r"\bcrippl(e|ed|ing)\b", I), "'slowed', 'broke', 'blocked'"),
        (re.compile(r"\bblind to\b", I), "'unaware of'"),
        (re.compile(r"\b(white|black)list(ed|ing|s)?\b", I), "'allowlist' / 'blocklist'"),
        (re.compile(r"\bmaster/slave\b|\bslave (node|db|database)\b", I), "'primary/replica'"),
    ],
}

LINK = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")
BAD_LINK_TEXT = re.compile(r"^\s*(click here|here|learn more|read more|more|this|link)\s*$", I)
BARE_CLICK_HERE = re.compile(r"\bclick here\b", I)
TICKET = re.compile(r"\b[A-Z][A-Z0-9]{1,9}-\d{1,6}\b")
ACRONYM = re.compile(r"\b([A-Z][A-Z0-9]{1,5})s?\b")
ALLOW_ACRONYMS = {
    "OK", "PDF", "CSV", "FAQ", "USB", "TV", "ID", "AM", "PM", "UTC", "GMT", "US", "USA", "UK", "EU",
    "USD", "EUR", "GBP", "PIN", "AI", "PS", "CEO", "ASAP", "FYI", "Q1", "Q2", "Q3", "Q4", "I", "A",
    "PNG", "JPG", "JPEG", "GIF", "MB", "GB", "KB", "TB", "HD", "PC", "DM", "TL", "DR", "README",
}
QUOTED = re.compile(r"\"[^\"\n]{2,}\"|“[^”\n]{2,}”|'[^'\n]{4,}'(?!\w)")
MARK_OFF = re.compile(r"<!--\s*content-check:\s*off\s*-->", I)
MARK_ON = re.compile(r"<!--\s*content-check:\s*on\s*-->", I)
PASSIVE = re.compile(r"\b(is|are|was|were|be|been|being)\s+(\w+ed|\w+en)\b(?!\s+(by|to)\b)", I)
LABEL_KEY = re.compile(r"(button|btn|cta|action|label|tab|menu|title|heading)", I)
SENT_SPLIT = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]?[A-Z0-9])")
WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*|\d+(?:[.,]\d+)*")


@dataclass
class Finding:
    path: str
    line: int
    severity: str
    rule: str
    text: str
    hint: str


@dataclass
class Unit:
    line: int
    text: str
    kind: str = "para"  # para | heading | item | string
    key: str = ""


# ---------------------------------------------------------------- input → units

def _strip_inline(s: str) -> str:
    s = re.sub(r"`[^`]*`", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"https?://\S+", "", s)
    return s


def md_units(text: str) -> list[Unit]:
    lines = text.splitlines()
    i = 0
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                i = j + 1
                break
    units: list[Unit] = []
    para: list[str] = []
    para_start = 0
    fence = False
    off = False

    def flush() -> None:
        nonlocal para
        if para:
            units.append(Unit(para_start, " ".join(para).strip(), "para"))
            para = []

    for n in range(i, len(lines)):
        raw = lines[n]
        s = raw.strip()
        if MARK_OFF.search(s):
            flush()
            off = True
            continue
        if MARK_ON.search(s):
            off = False
            continue
        if off:
            continue
        if s.startswith("```") or s.startswith("~~~"):
            flush()
            fence = not fence
            continue
        if fence:
            continue
        if not s:
            flush()
            continue
        if s.startswith("#"):
            flush()
            units.append(Unit(n + 1, s.lstrip("#").strip(), "heading"))
            continue
        if s.startswith("|"):
            flush()
            if re.fullmatch(r"\|?[\s:|-]+\|?", s):
                continue
            for cell in s.strip("|").split("|"):
                if cell.strip():
                    units.append(Unit(n + 1, cell.strip(), "item"))
            continue
        m = re.match(r"^([-*+]|\d+[.)])\s+(.*)$", s)
        if m:
            flush()
            units.append(Unit(n + 1, m.group(2), "item"))
            continue
        # an indented line straight after a list item continues that item
        if (not para and raw[:1] in " \t" and units and units[-1].kind == "item"
                and n > 0 and lines[n - 1].strip()):
            units[-1].text += " " + s
            continue
        if s.startswith(">"):
            s = s.lstrip("> ").strip()
            if not s:
                flush()
                continue
        if not para:
            para_start = n + 1
        para.append(s)
    flush()
    return units


def json_units(text: str) -> list[Unit]:
    data = json.loads(text)
    out: list[Unit] = []

    def walk(node: object, path: str) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}" if path else str(k))
        elif isinstance(node, list):
            for idx, v in enumerate(node):
                walk(v, f"{path}[{idx}]")
        elif isinstance(node, str) and node.strip():
            needle = json.dumps(node)[1:-1]
            pos = text.find(needle)
            line = text.count("\n", 0, pos) + 1 if pos >= 0 else 0
            out.append(Unit(line, node, "string", path))

    walk(data, "")
    return out


def line_units(text: str) -> list[Unit]:
    return [Unit(n + 1, s.strip(), "string") for n, s in enumerate(text.splitlines()) if s.strip()]


# ---------------------------------------------------------------- measures

def sentences(s: str) -> list[str]:
    return [p.strip() for p in SENT_SPLIT.split(s) if p.strip()]


def words(s: str) -> list[str]:
    return WORD.findall(s)


def syllables(word: str) -> int:
    w = word.lower().strip("'’-")
    if not w or w[0].isdigit():
        return 1
    w = re.sub(r"(?:es|ed|e)$", "", w) if len(w) > 3 else w
    groups = re.findall(r"[aeiouy]+", w)
    return max(1, len(groups))


def fk_grade(texts: list[str]) -> float | None:
    sents = [x for t in texts for x in sentences(t) if len(words(x)) >= 3]
    ws = [w for s in sents for w in words(s)]
    if len(sents) < 3 or len(ws) < 40:
        return None
    syl = sum(syllables(w) for w in ws)
    return 0.39 * (len(ws) / len(sents)) + 11.8 * (syl / len(ws)) - 15.59


# ---------------------------------------------------------------- contract

def load_contract(path: Path) -> tuple[list[tuple[str, str]], set[str]]:
    """Return (banned [(term, instead)], glossary terms) from a CONTENT.md."""
    banned: list[tuple[str, str]] = []
    glossary: set[str] = set()
    section = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        h = re.match(r"^##\s+(.+?)\s*$", line)
        if h:
            section = h.group(1).lower()
            continue
        if not line.strip().startswith("|") or re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or cells[0].lower() in {"term", "use"}:
            continue
        if section.startswith("banned"):
            banned.append((cells[0], cells[1] if len(cells) > 1 else ""))
        elif section.startswith("glossary"):
            glossary.add(cells[0])
    return banned, glossary


# ---------------------------------------------------------------- checks

def check_units(path: str, units: list[Unit], profile: str, banned: list[tuple[str, str]],
                allow: set[str]) -> list[Finding]:
    out: list[Finding] = []

    def add(rule: str, unit: Unit, text: str, hint: str, sev: str | None = None) -> None:
        sev = sev or SEVERITY[rule][profile]
        if sev:
            out.append(Finding(path, unit.line, sev, rule, text[:100], hint))

    full_text = "\n".join(u.text for u in units)
    defined = {m.group(1) for m in re.finditer(r"\(([A-Z][A-Z0-9]{1,5})s?\)", full_text)}
    defined |= {m.group(1) for m in re.finditer(r"\b([A-Z][A-Z0-9]{1,5})s? \(", full_text)}
    seen_acr: set[str] = set()
    warn_at, err_at = SENTENCE_BUDGET[profile]
    sent_total = passive_total = 0

    for u in units:
        # link text first, on the raw unit (before link targets are stripped)
        for m in LINK.finditer(u.text):
            if BAD_LINK_TEXT.match(m.group(1)):
                add("link-text", u, m.group(0), "name the link by what it opens: 'Download the 2026 price list'")
        text = _strip_inline(LINK.sub(lambda m: m.group(1), u.text))
        # Outside UI strings, quoted text is usually an example being discussed, not the copy.
        scan = text if profile == "ui" else QUOTED.sub(" ", text)
        if BARE_CLICK_HERE.search(scan) and not LINK.search(u.text):
            add("link-text", u, text, "name the action or destination instead of 'click here'")

        for rule, pats in PHRASES.items():
            if not SEVERITY[rule][profile]:
                continue
            for pat, hint in pats:
                m = pat.search(scan)
                if m:
                    add(rule, u, m.group(0), hint)

        for term, instead in banned:
            if term and re.search(rf"\b{re.escape(term)}\b", scan, I):
                add("banned-term", u, term, f"use '{instead}'" if instead else "banned in CONTENT.md")

        for m in TICKET.finditer(scan):
            add("jargon-id", u, m.group(0), "say what it is in words; keep IDs for internal surfaces")

        for m in ACRONYM.finditer(scan):
            a = m.group(1)
            if a in ALLOW_ACRONYMS or a in allow or a in defined or a in seen_acr or a.isdigit():
                continue
            if not any(c.isalpha() for c in a) or TICKET.search(scan[m.start():m.end() + 8]):
                continue
            seen_acr.add(a)
            add("acronym", u, a, "expand it the first time, e.g. 'single sign-on (SSO)', or use plain words")

        if profile == "ui" and u.key and LABEL_KEY.search(u.key.split(".")[-1]) and len(words(text)) > 5:
            add("label-length", u, text, "labels and buttons: 1-4 words, verb + object")

        for s in sentences(text):
            n = len(words(s))
            if u.kind in {"para", "string", "item"} and n >= 3:
                sent_total += 1
                if PASSIVE.search(s):
                    passive_total += 1
            if n > err_at:
                add("sentence-length", u, s, f"{n} words; split it (budget {warn_at})", "error")
            elif n > warn_at:
                add("sentence-length", u, s, f"{n} words; split it (budget {warn_at})")
            if SEVERITY["dash-semicolon"][profile] and (";" in s or s.count("—") + s.count(" – ") >= 2):
                add("dash-semicolon", u, s, "use full stops: one idea per sentence")

    paras = [u for u in units if u.kind == "para"]
    if SEVERITY["first-para"][profile] and paras:
        first = paras[0]
        body = first.text
        if re.match(r"^(hi|hello|hey|dear)\b[^.!?\n]{0,40}[,!]?\s*$", body, I) and len(paras) > 1:
            first, body = paras[1], paras[1].text
        n_s, n_w = len(sentences(body)), len(words(body))
        if n_s > 3 or n_w > 60:
            add("first-para", first, body, f"{n_s} sentences / {n_w} words; lead with the point in 1-2 sentences")

    if SEVERITY["passive-share"][profile] and sent_total >= 8 and passive_total / sent_total > 0.25:
        out.append(Finding(path, 0, SEVERITY["passive-share"][profile], "passive-share",
                           f"{passive_total}/{sent_total} sentences",
                           "name who does what where the actor matters"))

    grade = fk_grade([u.text for u in units if u.kind in {"para", "string", "item"}])
    if grade is not None and grade > GRADE_TARGET[profile] and SEVERITY["grade"][profile]:
        out.append(Finding(path, 0, SEVERITY["grade"][profile], "grade", f"grade {grade:.1f}",
                           f"target {GRADE_TARGET[profile]:.0f} or lower: shorter sentences, common words"))
    return out


def check_file(path: Path, profile: str, banned: list[tuple[str, str]], allow: set[str]) -> list[Finding]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        units = json_units(text)
    elif profile == "ui" and path.suffix.lower() == ".txt":
        units = line_units(text)
    else:
        units = md_units(text)
    return check_units(str(path), units, profile, banned, allow)


# ---------------------------------------------------------------- self-test

def self_test() -> int:
    fails: list[str] = []

    def rules(text: str, profile: str, kind: str = "md") -> set[str]:
        units = line_units(text) if kind == "lines" else md_units(text)
        return {f.rule for f in check_units("<t>", units, profile, [], set())}

    def errors(text: str, profile: str, kind: str = "md") -> set[str]:
        units = line_units(text) if kind == "lines" else md_units(text)
        return {f.rule for f in check_units("<t>", units, profile, [], set()) if f.severity == "error"}

    bad_ui = (
        "Something went wrong.\n"
        "We use passkeys because we care about security and our backend is designed to protect you.\n"
        "Over 1.4 billion files synced. [Click here](https://x.y) to see SSO options.\n"
        "Fixed in PLAT-1234.\n"
    )
    got = errors(bad_ui, "ui", "lines")
    for r in ("vague-error", "maker-why", "spelled-number", "link-text", "jargon-id", "acronym"):
        if r not in got:
            fails.append(f"bad UI fixture did not raise {r} (got {sorted(got)})")

    good_ui = (
        "Your card was declined. Try another card.\n"
        "Sign in with a passkey\n"
        "Use your fingerprint, face or device PIN.\n"
        "Saved 2 minutes ago\n"
        "[How passkeys work](https://x.y)\n"
        "1.4b files synced\n"
    )
    got = errors(good_ui, "ui", "lines")
    if got:
        fails.append(f"good UI fixture raised errors: {sorted(got)}")

    bad_comms = (
        "Hi all,\n\n"
        "Hope everyone had a great weekend. Wanted to give a quick update on the migration. There have "
        "been some challenges with legacy fields. We've been working through them. In order to finish we "
        "might need a decision; it isn't a blocker, but it matters.\n"
    )
    got = rules(bad_comms, "comms")
    for r in ("opener", "first-para", "filler", "dash-semicolon"):
        if r not in got:
            fails.append(f"bad comms fixture did not raise {r} (got {sorted(got)})")

    good_comms = (
        "**The migration is at risk.** We can hit 24 Nov if we drop pre-2019 archives.\n\n"
        "**Needs from you, Priya:** keep or drop the archives? I recommend dropping them. Answer by Wed.\n"
    )
    got = errors(good_comms, "comms")
    if got:
        fails.append(f"good comms fixture raised errors: {sorted(got)}")

    if "isnt-its" not in rules("This isn't a bug, it's a feature.", "prose"):
        fails.append("isnt-its not raised")
    if "opener" not in errors("Great question! Yes, you can.", "chat"):
        fails.append("chat opener not raised as error")
    if "acronym" in rules("Use single sign-on (SSO). SSO is on.", "ui", "lines"):
        fails.append("defined acronym was flagged")
    if "maker-why" in rules("We chose this layout because we tested it.", "prose"):
        fails.append("maker-why fired outside ui/chat")
    md = "---\ntitle: x\n---\n```\nSomething went wrong\n```\nAll good here.\n"
    if rules(md, "docs"):
        fails.append(f"frontmatter/code not skipped: {sorted(rules(md, 'docs'))}")
    long_s = " ".join(["word"] * 45) + "."
    if "sentence-length" not in errors(long_s, "prose"):
        fails.append("45-word sentence not an error in prose")
    if "ableist" not in rules("Run a sanity check on the whitelist.", "docs"):
        fails.append("ableist not raised")
    js = '{"save_button": "Click this button to save all of your changes now", "msg": "Saved"}'
    got_js = {f.rule for f in check_units("<t>", json_units(js), "ui", [], set())}
    if "label-length" not in got_js:
        fails.append("label-length not raised for long button")

    import tempfile
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "CONTENT.md"
        tmp.write_text("## Banned terms\n| Term | Use instead |\n|---|---|\n| utilize | use |\n| workspace | project |\n",
                       encoding="utf-8")
        banned, _ = load_contract(tmp)
    got_b = {f.rule for f in check_units("<t>", line_units("Open your workspace"), "ui", banned, set())}
    if "banned-term" not in got_b:
        fails.append(f"contract banned term not raised (banned={banned})")

    if "maker-why" not in errors("We've moved to passkeys for security.", "ui", "lines"):
        fails.append("'We've moved to' not caught as maker-why")
    if "vague-error" in rules('Never write "Something went wrong" in an error.', "docs"):
        fails.append("quoted example flagged outside ui")
    if "vague-error" not in errors('Error: "Something went wrong"', "ui", "lines"):
        fails.append("quoted UI string not checked in ui profile")
    off = "<!-- content-check: off -->\nSomething went wrong.\n<!-- content-check: on -->\nAll fine.\n"
    if rules(off, "docs"):
        fails.append("off/on markers not honoured")

    wrapped = '- Link text: "Download the\n  pricing PDF", never "click here".\n'
    if rules(wrapped, "docs"):
        fails.append(f"wrapped list item split: {sorted(rules(wrapped, 'docs'))}")

    if fails:
        print("content-check self-test: FAIL")
        for f in fails:
            print("  -", f)
        return 1
    print("content-check self-test: OK (19 cases)")
    return 0


# ---------------------------------------------------------------- cli

def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    profile = "prose"
    contract: Path | None = None
    allow: set[str] = set()
    text: str | None = None
    as_json = strict = False
    files: list[Path] = []
    it = iter(argv)
    for a in it:
        if a == "--profile":
            profile = next(it, "")
        elif a == "--contract":
            contract = Path(next(it, ""))
        elif a == "--allow":
            allow |= {x.strip() for x in next(it, "").split(",") if x.strip()}
        elif a == "--text":
            text = next(it, "")
        elif a == "--json":
            as_json = True
        elif a == "--strict":
            strict = True
        elif a in {"-h", "--help"}:
            print(__doc__)
            return 0
        elif a.startswith("--"):
            print(f"unknown option {a}", file=sys.stderr)
            return 2
        else:
            files.append(Path(a))
    if profile not in PROFILES:
        print(f"--profile must be one of {', '.join(PROFILES)}", file=sys.stderr)
        return 2
    if not files and text is None:
        print(__doc__, file=sys.stderr)
        return 2

    banned: list[tuple[str, str]] = []
    if contract:
        try:
            banned, glossary = load_contract(contract)
            allow |= {g for g in glossary if g.isupper()}
        except OSError as e:
            print(f"cannot read contract {contract}: {e}", file=sys.stderr)
            return 2

    findings: list[Finding] = []
    if text is not None:
        units = line_units(text) if profile == "ui" else md_units(text)
        findings += check_units("<text>", units, profile, banned, allow)
    for f in files:
        try:
            findings += check_file(f, profile, banned, allow)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
            print(f"cannot read {f}: {e}", file=sys.stderr)
            return 2

    n_err = sum(1 for f in findings if f.severity == "error")
    n_warn = len(findings) - n_err
    if as_json:
        print(json.dumps({"profile": profile, "errors": n_err, "warnings": n_warn,
                          "findings": [asdict(f) for f in findings]}, indent=2))
    else:
        for f in sorted(findings, key=lambda x: (x.path, x.severity != "error", x.line)):
            loc = f"{f.path}:{f.line}" if f.line else f.path
            print(f"{loc}: {f.severity} {f.rule}: \"{f.text}\" → {f.hint}")
        print(f"content-check [{profile}]: {n_err} error(s), {n_warn} warning(s). "
              "Judged half not run: do the cold read (#20 §5).")
    return 1 if n_err or (strict and n_warn) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
