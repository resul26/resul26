#!/usr/bin/env python3
"""Auto-scored half (60 pts) of references/quality-rubric.md.

  score_article.py seo/drafts/slug.md [--json]

Exit 0 always; the verdict is in the output. Thresholds are hand-set from the benchmark
(see references/benchmark-analysis.md section 6); re-tune after measuring the original text.
"""
import json, re, statistics, sys
from common import parse_draft

fm, body = parse_draft(sys.argv[1])
kw = fm.get("keyword", "").lower()
text = re.sub(r"```.*?```", "", body, flags=re.S)
plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
words = re.findall(r"[A-Za-z0-9$%'’\-.,]+", plain)
n = max(len(words), 1)
paras = [p.strip() for p in re.split(r"\n\s*\n", plain) if p.strip() and not p.lstrip().startswith(("#", "|", "- ", "* ", "```"))]
prose = " ".join(paras)
sents = [s for s in re.split(r"(?<=[.!?])\s+", prose) if s.strip()]
slen = [len(s.split()) for s in sents] or [0]
h2 = re.findall(r"^## (.+)$", body, re.M)
low = plain.lower()
res = {}


def scale(v, lo, hi, pts):
    return round(pts * max(0, min(1, (v - lo) / (hi - lo))), 1)


# Answer-first (10)
p1 = (paras[0] if paras else "")
first60 = " ".join(plain.split()[:90]).lower()
has_short = bool(re.search(r"\*\*short answer[:.]?\*\*|^short answer", body, re.I | re.M))
res["answer_first"] = (4 if has_short else 0) + (3 if kw and kw in first60 else 0) + (3 if len(p1.split()) <= 80 else 0)

# Specificity (12): digit tokens per 100 words
digits = len(re.findall(r"\b\d[\d,.%]*\b|\$\d", plain))
dens = digits / n * 100
res["specificity"] = scale(dens, 1.0, 2.5, 12)

# Sourcing (10)
ext = set(re.findall(r"\]\((https?://(?!velocity\.forum)[^)]+)\)", body))
dated = len(re.findall(r"\b(20[12]\d)\b|\b(January|February|March|April|May|June|July|August|September|October|November|December)\b", plain))
res["sourcing"] = min(5, len(ext) * 5 / 3) + min(3, dated * 1.5) + (2 if "TODO" not in body else 0)

# Rhythm (8)
avg_s = statistics.mean(slen)
sd = statistics.pstdev(slen) if len(slen) > 1 else 0
short = sum(1 for l in slen if l <= 6)
avg_p = statistics.mean([len(p.split()) for p in paras]) if paras else 0
res["rhythm"] = (2 if 14 <= avg_s <= 24 else 0) + (2 if sd >= 6 else 0) + (2 if 30 <= avg_p <= 80 else 0) + (2 if short >= 3 else 0)

# Structure (10)
q_head = any(h.strip().endswith("?") or re.match(r"(why|how|what|where|when|which|should)\b", h.strip(), re.I) for h in h2)
numbered = bool(re.search(r"^\s*(\d+[.:)]|\*\*\d+)", body, re.M)) or bool(re.search(r"^### \d", body, re.M))
res["structure"] = (3 if 5 <= len(h2) <= 10 else 0) + (3 if numbered else 0) + (2 if q_head else 0) + (2 if re.search(r"^### ", body, re.M) else 0)

# AEO extractability (10)
tldr = re.search(r"^## (tl;?dr|key takeaways|summary)\b.*?\n(.*?)(?=^## |\Z)", body, re.I | re.M | re.S)
tldr_ok = bool(tldr) and len(tldr.group(2).split()) <= 150
faq = re.search(r"^## faq\b.*?\n(.*?)(?=^## |\Z)", body, re.I | re.M | re.S)
faq_q = len(re.findall(r"^(###|\*\*).+\?", faq.group(1), re.M)) if faq else 0
defn = bool(kw) and bool(re.search(re.escape(kw) + r"\s+(is|are|means|refers to)\b", low))
res["aeo"] = (4 if tldr_ok else 0) + (4 if faq_q >= 3 else (2 if faq_q else 0)) + (2 if defn else 0)

total = round(sum(res.values()), 1)
# length penalty: up to -15 below 1500 words (thin content can't pass), -5 above 3000
n_ = len(words)
pen = min(15, round((1500 - n_) / 100)) if n_ < 1500 else (5 if n_ > 3000 else 0)
total = round(max(0, total - pen), 1)
if pen: res["length_penalty"] = -pen
fp = len(re.findall(r"\b(we|we've|we're|our|i|i've|i'm)\b", low)) / n * 1000
hedge = len(re.findall(r"\b(might|perhaps|arguably|somewhat|possibly|may be able)\b", low)) / n * 1000
kwd = (low.count(kw) * len(kw.split()) / n * 100) if kw else 0
warn = []
if fp < 8: warn.append(f"first-person markers {fp:.1f}/1000 (target >= 8): voice likely too impersonal")
if hedge > 3: warn.append(f"hedging {hedge:.1f}/1000 (target <= 3)")
if kwd > 1.5: warn.append(f"keyword density {kwd:.1f}% (> 1.5%): stuffing risk")
if not 1500 <= n <= 3000: warn.append(f"length {n} words (target 1500-3000)")
if not re.search(r"\b(for example|for context|case|client|customer|company that)\b", low): warn.append("no case-study markers: judge 'running case' dimension harshly")
out = {"auto_score": total, "auto_max": 60, "dimensions": res,
       "metrics": {"words": n, "digits_per_100w": round(dens, 2), "avg_sentence": round(avg_s, 1),
                   "avg_paragraph": round(avg_p, 1), "h2": len(h2), "ext_links": len(ext),
                   "faq_questions": faq_q, "first_person_per_1000": round(fp, 1)},
       "warnings": warn}
if "--json" in sys.argv:
    print(json.dumps(out, indent=2))
else:
    print(f"AUTO {total}/60  ->  aim for 50+ here; 85+ overall with the judge score")
    for k, v in res.items(): print(f"  {k:14s} {v}")
    for k, v in out["metrics"].items(): print(f"  [{k}] {v}")
    for w in warn: print("  WARN:", w)
