# Article template and quality gates

Front matter (YAML) at top of every draft:

```yaml
---
title: "<=60 chars, keyword near the front>"
slug: kebab-case-keyword
meta_description: "<=155 chars, includes keyword, promises the outcome"
keyword: "exact target keyword"
intent: informational | commercial | transactional
---
```

Structure:
1. `# H1` (same idea as title, may differ in wording)
2. Intro, under 100 words: answer first, say who it's for
3. 4–7 `##` sections. Include the keyword (or close variant) in at least 2 headings. Cover the table stakes from the page-1 research, then the unique angle.
4. At least one concrete example, table, or step list
5. `## FAQ` with 3–5 questions taken from People Also Ask / page-1 research, 2–3 sentence answers
6. 2–4 internal links to existing articles (from `state.json`), 1–3 external links to primary sources

Length: as long as needed to beat page 1 on substance, typically 1,200–2,000 words. No padding.

Gates (enforced by `lint_article.py`): title ≤ 60, meta ≤ 155, keyword in title/H1/first 100 words/meta, ≥ 1 CTA link in tiers 2/3/5, no banned phrases, FAQ present.
