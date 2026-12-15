"""Compare result files. Run: python summarise.py results-*.json"""
import json, sys
from collections import defaultdict
from make_reports import FIELDS
for path in sys.argv[1:]:
    rows = json.load(open(path)); n = len(rows)
    allok = sum(all(r["hits"].values()) for r in rows)
    print(f"\n{path}: {n} reports, all 8 fields right: {allok/n:.1%}, "
          f"tokens in/out {sum(r['in'] for r in rows)}/{sum(r['out'] for r in rows)}, "
          f"avg {sum(r['secs'] for r in rows)/n:.2f}s")
    for f in FIELDS:
        print(f"  {f:18s} {sum(r['hits'][f] for r in rows)/n:.1%}")
    by = defaultdict(lambda: [0, 0])
    for r in rows:
        for t in r["traps"]: by[t][0] += all(r["hits"].values()); by[t][1] += 1
    for t, (g, c) in sorted(by.items()): print(f"  trap {t:16s} {g}/{c} fully right")
