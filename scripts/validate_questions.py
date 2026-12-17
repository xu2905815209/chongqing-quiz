#!/usr/bin/env python3
"""Validate data/questions.json against docs/DATA_STANDARD.md. Exit 1 on errors."""
import json, re, sys
from collections import Counter

path = sys.argv[1] if len(sys.argv) > 1 else "data/questions.json"
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as e:
    print(f"ERROR: cannot read {path}: {e}"); sys.exit(1)
if not isinstance(data, list) or not data:
    print("ERROR: top level must be a non-empty JSON array"); sys.exit(1)

errors, warnings = [], []
seen = set()
for i, q in enumerate(data):
    tag = f"#{i} {q.get('year')}-{q.get('number')}"
    for f in ("year", "number", "stem", "options", "answer", "source"):
        if f not in q:
            errors.append(f"{tag}: missing field {f}")
    if errors and len(errors) > 50:
        break
    key = (q.get("year"), q.get("number"))
    if key in seen:
        errors.append(f"{tag}: duplicate year+number")
    seen.add(key)
    opts = q.get("options") or {}
    if not isinstance(opts, dict) or len(opts) < 2:
        errors.append(f"{tag}: options must be an object with >=2 entries")
        continue
    ans = str(q.get("answer") or "").upper()
    if not ans:
        warnings.append(f"{tag}: answer empty (uncertain?)")
        continue
    for a in ans:
        if a not in opts:
            errors.append(f"{tag}: answer {a} not in options {sorted(opts)}")
    m = re.search(r"[（(【\[]\s*([A-Za-z]{1,4})\s*[）)】\]]", q.get("stem") or "")
    if not m:
        errors.append(f"{tag}: stem has no answer letter in brackets")
    elif m.group(1).upper() != ans:
        errors.append(f"{tag}: stem bracket {m.group(1)} != answer {ans}")
    import os
    base = os.path.dirname(os.path.abspath(path))
    for img in [q.get("image")] + list((q.get("option_images") or {}).values()):
        if img and not os.path.isfile(os.path.join(base, img.replace("images/", "images/", 1))):
            # image paths are relative to data/ dir, e.g. images/2022-3.png
            if not os.path.isfile(os.path.join(base, os.path.basename(img))) and not os.path.isfile(os.path.join(os.path.dirname(base), "data", img)):
                warnings.append(f"{tag}: image file not found locally: {img}")
    for k, v in opts.items():
        if not str(v).strip():
            errors.append(f"{tag}: option {k} is empty")

years = Counter(q.get("year") for q in data)
print(f"total: {len(data)} questions")
print("by year:", dict(sorted((str(k), v) for k, v in years.items())))
for w in warnings[:20]:
    print("WARN:", w)
if errors:
    print(f"\n{len(errors)} ERROR(s):")
    for e in errors[:50]:
        print(" -", e)
    sys.exit(1)
print("OK: all checks passed")
