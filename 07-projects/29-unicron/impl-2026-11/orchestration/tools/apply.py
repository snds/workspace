import json, sys
path, pairs_file = sys.argv[1], sys.argv[2]
text = open(path, encoding="utf-8").read()
pairs = json.load(open(pairs_file, encoding="utf-8"))
bad = []
for i, (old, new) in enumerate(pairs):
    n = text.count(old)
    if n != 1:
        bad.append((i, n, old[:90]))
        continue
    text = text.replace(old, new)
if bad:
    for b in bad: print("FAIL", b)
    sys.exit(1)
open(path, "w", encoding="utf-8").write(text)
print("applied", len(pairs))
