#!/usr/bin/env python3
"""Print the next queued keyword (highest priority, then file order)."""
from common import read_keywords

rows = [r for r in read_keywords() if r["status"].strip() == "queued"]
if not rows:
    raise SystemExit("No queued keywords. Add rows to seo/keywords.csv with status=queued.")
rows.sort(key=lambda r: -int(r["priority"] or 0))  # stable sort keeps file order on ties
r = rows[0]
print(f'{r["keyword"]}\t(intent={r["intent"]}, priority={r["priority"]})')
