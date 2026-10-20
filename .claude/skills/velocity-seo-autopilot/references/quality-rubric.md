# Quality rubric (100 points)

Measures any AEO/SEO output against the benchmark in `benchmark-analysis.md`. Run on every draft before publish and every refresh.

**Gate:** 85+ publish. 70–84 revise once, then rescore. Below 70 rewrite from the research notes. A single `must-fix` always blocks.

Two parts: 60 points are scored by `python seo/scripts/score_article.py <draft>`. 40 points are scored by you (the judge) from the tables below. Write the judge scores and one-line evidence each into the draft's `.research.md`.

## Auto-scored (60)

| Dimension | Pts | Checked by script |
|---|---|---|
| Answer-first | 10 | Short-answer block present; keyword in first 60 words; first paragraph ≤ 80 words |
| Specificity | 12 | Digit tokens per 100 words ≥ 2.5 (scaled below) |
| Sourcing | 10 | ≥ 3 external links; ≥ 2 dated references; no TODOs |
| Rhythm | 8 | Avg sentence 14–24 words; sentence-length variety; avg paragraph 30–80 words; ≥ 3 short punch sentences (≤ 6 words) |
| Structure | 10 | 5–10 H2s; numbered steps; ≥ 1 question-shaped heading; ≥ 1 H3 archetype/step group |
| AEO extractability | 10 | TLDR ≤ 150 words; FAQ with ≥ 3 questions; definition sentence for the keyword |

## Judge-scored (40)

### Voice and stance (15)
| Score | Looks like |
|---|---|
| 13–15 | Takes a side in every section, with the reason; first-person plural evidence, "you" for action; contractions; one dry-humor beat; one concession to the other side; sounds like a named practitioner |
| 8–12 | Opinionated in places, generic in others; some corporate phrasing |
| 0–7 | Neutral survey tone, hedging, "there are many factors", marketing language |

### Running case study (10)
| Score | Looks like |
|---|---|
| 9–10 | One concrete case carries the steps; starting numbers, constraint, result; same numbers reappear in TLDR; clearly real or clearly labeled illustrative |
| 5–8 | Examples exist but are scattered or vague |
| 0–4 | No case, or fabricated detail |

### Reader self-diagnosis and branching (5)
| 5 | Archetypes the reader can self-sort into, each ranked or labeled; later section routes each archetype to what changes for them |
| 0–3 | Generic audience, no segmentation |

### Objection and landscape (5)
| 5 | Names who sells the alternative and why, with dated sources; quotes an outside voice with a partial concession; restates position |
| 0–3 | Ignores alternatives or strawmans them |

### CTA integration and credibility (5)
| 5 | Credibility paragraph explains how we work; high- and low-commitment CTAs tied to the preceding text; tier mix matches intent |
| 0–3 | Banner-style CTAs, only one tier, or none |

## Must-fix (any one blocks, regardless of score)
- Any stat, quote or customer not traceable to a fetched source or our own real data
- Copied or near-copied sentences from a page-1 result or from the benchmark
- Keyword stuffing (keyword in more than ~1.5% of words)
- Missing short answer, TLDR or FAQ
- Banned phrases (brand-voice.md)
- Claims about Velocity's product that aren't in the product docs

## Reporting format
```
SCORE 88/100  (auto 54, judge 34)  -> PUBLISH
Auto: answer-first 10, specificity 9/12, sourcing 10, rhythm 6/8, structure 10, aeo 9/10
Judge: voice 12 (...), case 8 (...), diagnosis 5, objection 4, cta 5
Must-fix: none
Top 3 fixes: ...
```
