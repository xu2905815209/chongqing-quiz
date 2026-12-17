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
seen_ids = set()
CHAPTERS = {
    "mech-structure": "机构组成与自由度", "linkage": "平面连杆机构", "cam": "凸轮机构",
    "gear-geometry": "齿轮啮合原理与几何", "gear-train": "轮系",
    "intermittent": "其他常用机构（间歇/螺旋等）", "dynamics-balance": "机械运转、调速与平衡",
    "design-basics": "机械设计总论（强度/摩擦磨损润滑/材料）", "threaded-joint": "螺纹连接",
    "key-pin-joint": "键、花键与销连接", "belt-drive": "带传动", "chain-drive": "链传动",
    "gear-design": "齿轮传动设计与强度", "worm-drive": "蜗杆传动", "shaft": "轴",
    "rolling-bearing": "滚动轴承", "sliding-bearing": "滑动轴承",
    "coupling-spring": "联轴器、离合器与弹簧",
}
chapter_counts = Counter()
for i, q in enumerate(data):
    tag = f"#{i} {q.get('year')}-{q.get('number')}"
    for f in ("id", "year", "number", "module", "chapter_id", "chapter", "stem", "options", "answer", "source"):
        if f not in q:
            errors.append(f"{tag}: missing field {f}")
    if errors and len(errors) > 50:
        break
    key = (q.get("year"), q.get("number"))
    if key in seen:
        errors.append(f"{tag}: duplicate year+number")
    seen.add(key)
    qid = q.get("id")
    if qid in seen_ids:
        errors.append(f"{tag}: duplicate id {qid}")
    seen_ids.add(qid)
    if q.get("module") not in ("mechanism", "design"):
        errors.append(f"{tag}: module must be mechanism/design, got {q.get('module')}")
    if q.get("year") in (2024, 2025):
        want = "mechanism" if q.get("number", 99) <= 10 else "design"
        if q.get("module") != want:
            errors.append(f"{tag}: module {q.get('module')} != template module {want}")
    cid = q.get("chapter_id")
    if cid not in CHAPTERS:
        errors.append(f"{tag}: unknown chapter_id {cid}")
    elif q.get("chapter") != CHAPTERS[cid]:
        errors.append(f"{tag}: chapter name {q.get('chapter')} != {CHAPTERS[cid]}")
    else:
        chapter_counts[cid] += 1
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
print("by chapter:", dict(chapter_counts))
print(f"chapter coverage: {sum(chapter_counts.values())}/{len(data)}")
for w in warnings[:20]:
    print("WARN:", w)
if errors:
    print(f"\n{len(errors)} ERROR(s):")
    for e in errors[:50]:
        print(" -", e)
    sys.exit(1)
print("OK: all checks passed")
