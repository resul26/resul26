#!/usr/bin/env python3
"""Quality gate for a draft. Exit 1 on failure."""
import re, sys
from common import config, parse_draft

BANNED = ["delve", "unlock", "leverage", "game-changer", "game changer", "revolutionize",
          "landscape", "tapestry", "it's important to note", "in conclusion",
          "in today's fast-paced"]

fm, body = parse_draft(sys.argv[1])
cfg = config()
kw = fm.get("keyword", "").lower()
errs = []
if len(fm.get("title", "")) > 60: errs.append("title > 60 chars")
if len(fm.get("meta_description", "")) > 155: errs.append("meta_description > 155 chars")
if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", fm.get("slug", "")): errs.append("slug not kebab-case")
if not kw: errs.append("missing keyword")
else:
    first100 = " ".join(body.split()[:120]).lower()
    h1 = next((l for l in body.splitlines() if l.startswith("# ")), "").lower()
    if kw not in fm["title"].lower(): errs.append("keyword not in title")
    if kw not in h1: errs.append("keyword not in H1")
    if kw not in first100: errs.append("keyword not in first 100 words")
    if kw not in fm.get("meta_description", "").lower(): errs.append("keyword not in meta_description")
    if sum(kw in l.lower() for l in body.splitlines() if l.startswith("## ")) < 2:
        errs.append("keyword in fewer than 2 H2s")
low = body.lower()
errs += [f"banned phrase: {b}" for b in BANNED if b in low]
if "## faq" not in low: errs.append("missing ## FAQ")
cta = cfg["cta"]
for tier in ("grab_it", "try_it", "talk_to_us"):
    if cta[tier] not in body: errs.append(f"missing CTA link for tier {tier}")
if "TODO" in body: errs.append("TODO left in body")
if errs:
    print("LINT FAILED:\n- " + "\n- ".join(errs)); sys.exit(1)
print(f"OK ({len(body.split())} words)")
