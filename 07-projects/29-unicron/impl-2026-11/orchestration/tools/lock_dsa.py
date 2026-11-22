#!/usr/bin/env python3
"""Re-insert the @snds/dsa entries into a pnpm-lock.yaml that was produced with dsa stripped.

This session cannot fetch snds/dsa (git dependency, 403), so installs run with the dsa
devDependency removed. This puts back exactly the blocks the original lockfile had, so the
committed lockfile still satisfies `pnpm install --frozen-lockfile` in CI.

usage: lock_dsa.py <orig-lock> <nodsa-baseline-lock> <target-lock>   (rewrites target in place)
"""
import sys, re

def parse(text):
    lines = text.split("\n")
    # section starts: lines matching ^[a-zA-Z]+:
    sections = []  # (name, start, end)
    idx = [i for i, l in enumerate(lines) if re.match(r"^[A-Za-z]+:", l)]
    for n, i in enumerate(idx):
        end = idx[n + 1] if n + 1 < len(idx) else len(lines)
        sections.append((lines[i].split(":")[0], i, end))
    return lines, sections

def blocks(lines, start, end):
    """entries of a 2-space keyed map: [(key, [lines...])], each including its trailing blank line"""
    out = []; cur = None
    for i in range(start + 1, end):
        l = lines[i]
        if re.match(r"^  \S.*:$", l) or re.match(r"^  \S.*: \{\}$", l):
            cur = [l]; out.append((l.strip()[:-1] if l.endswith(":") else l.strip(), cur))
        elif cur is not None:
            cur.append(l)
    return out

def norm(k):
    return k.strip("'\"")

def main(orig_p, base_p, target_p):
    orig = open(orig_p).read(); base = open(base_p).read(); target = open(target_p).read()
    ol, osec = parse(orig); bl, bsec = parse(base); tl, tsec = parse(target)
    patch = {}
    for name in ("packages", "snapshots"):
        os_ = next(s for s in osec if s[0] == name); bs_ = next(s for s in bsec if s[0] == name)
        ob = blocks(ol, os_[1], os_[2]); bb = {k for k, _ in blocks(bl, bs_[1], bs_[2])}
        patch[name] = [(k, b) for k, b in ob if k not in bb]
    # importer entries: put back every '@snds/dsa' 3-line entry in the importer and dep section it had
    out = target
    olines = orig.split("\n")
    for i, l in enumerate(olines):
        if l.strip() != "'@snds/dsa':" or not l.startswith("      "):
            continue
        entry = olines[i:i + 3]
        sec = next(olines[j] for j in range(i, -1, -1) if re.match(r"^    \S", olines[j]))
        imp = next(olines[j] for j in range(i, -1, -1) if re.match(r"^  \S", olines[j]))
        tl_ = out.split("\n")
        try:
            a = tl_.index(imp)
        except ValueError:
            continue
        b = next((j for j in range(a + 1, len(tl_)) if re.match(r"^  \S", tl_[j]) or re.match(r"^\S", tl_[j])), len(tl_))
        try:
            c = tl_.index(sec, a, b)
        except ValueError:
            # the dep section vanished (dsa was its only entry): re-create it before the importer's end
            end = b
            while end > a and tl_[end - 1] == "":
                end -= 1
            tl_[end:end] = [sec] + entry
            out = "\n".join(tl_)
            continue
        d = next((j for j in range(c + 1, b) if not tl_[j].startswith("      ")), b)
        if any(x.strip() == "'@snds/dsa':" for x in tl_[c:d]):
            continue
        pos = d
        for j in range(c + 1, d, 3):
            if norm(tl_[j].strip()[:-1]) > "@snds/dsa":
                pos = j; break
        tl_[pos:pos] = entry
        out = "\n".join(tl_)
    for name in ("packages", "snapshots"):
        lines, secs = parse(out)
        s = next(x for x in secs if x[0] == name)
        tb = blocks(lines, s[1], s[2])
        have = {k for k, _ in tb}
        merged = list(tb)
        for k, b in patch[name]:
            if k in have:
                continue
            pos = len(merged)
            for i, (tk, _) in enumerate(merged):
                if norm(tk) > norm(k):
                    pos = i; break
            merged.insert(pos, (k, b))
        body = []
        for _, b in merged:
            body.extend(b)
        # keep the blank line between the section header and first entry
        head = lines[: s[1] + 1]
        first_blank = [""] if lines[s[1] + 1] == "" else []
        tail = lines[s[2]:]
        # blocks() dropped the leading blank line; ensure every block ends with one blank line
        norm_body = []
        for _, b in merged:
            bb_ = list(b)
            while bb_ and bb_[-1] == "":
                bb_.pop()
            norm_body.extend(bb_ + [""])
        out = "\n".join(head + first_blank + norm_body + tail)
    open(target_p, "w").write(out)

if __name__ == "__main__":
    main(*sys.argv[1:4])
