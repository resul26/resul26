---
name: velocity-seo-autopilot
description: Runs the velocity.forum SEO blog on autopilot. Daily, picks the next target keyword, scrapes page 1 of Google, writes an article in the Velocity brand voice with a CTA ladder, and publishes it through the Strapi CMS API. Every 30 days, refreshes each article using Search Console data. Use for "run the SEO job", "publish today's article", "refresh old articles", "add keywords", or "seo autopilot".
---

# Velocity SEO Autopilot

A blog that runs itself and writes toward revenue. Two modes: **publish** (daily) and **refresh** (monthly per article).

All state lives in the repo so every run is reproducible and auditable:

| File | Purpose |
|---|---|
| `seo/config.yaml` | Site URL, Strapi collection/fields, thresholds, CTA URLs |
| `seo/keywords.csv` | Target keyword queue (`keyword,intent,priority,status,article_id,published_at`) |
| `seo/state.json` | Log of published articles and last refresh dates |
| `seo/scripts/` | Deterministic helpers (pick keyword, publish, GSC pull). Use them, don't reimplement. |
| `references/brand-voice.md` | Voice rules. Read before writing. |
| `references/cta-ladder.md` | CTA placement by commitment level. Read before writing. |
| `references/benchmark-analysis.md` | Gold-standard breakdown (tone, structure, style). Calibration only, never copy. |
| `references/article-template.md` | The 16-beat macro template every article follows |
| `references/quality-rubric.md` | 100-point rubric: 60 auto-scored, 40 judged. Gate is 85+ |

## Mode 1: Publish (daily)

1. **Pick.** `python seo/scripts/pick_keyword.py` prints the next `queued` keyword (highest priority, then file order). Do not choose by gut. If the queue is empty, stop and say the queue needs keywords.
2. **Scrape page 1.** Search the keyword (WebSearch), then WebFetch the top 5–8 organic results. For each, capture: title, H2 outline, word count estimate, questions answered, entities and stats cited, format (listicle, guide, comparison). Save the notes to `seo/drafts/<slug>.research.md`. Skip result pages that can't be fetched; need at least 3.
3. **Find the gap.** List what every top result covers (table stakes) and what none cover well (the angle). Pick one angle that fits Velocity's product and audience. The article must beat page 1 on specificity, not length.
4. **Write.** Read `references/benchmark-analysis.md` first, then follow `references/article-template.md` and `references/brand-voice.md`. Place CTAs per `references/cta-ladder.md`. Only cite stats you saw in a fetched source, with the link. Never invent customer names, numbers or quotes.
5. **Quality gate.** Run `python seo/scripts/lint_article.py seo/drafts/<slug>.md`. It checks title/meta length, keyword placement, CTA count per tier, internal links, banned phrases. Fix failures and rerun until it passes.
   Then **score**: `python seo/scripts/score_article.py seo/drafts/<slug>.md`, and judge the other 40 points using `references/quality-rubric.md`. Write both scores with one-line evidence into `seo/drafts/<slug>.research.md`. Below 85 or any must-fix: revise once and rescore; still below 70: rewrite from the research notes. Do not publish under 85.
6. **Publish.** `python seo/scripts/publish_strapi.py seo/drafts/<slug>.md` (needs `STRAPI_URL`, `STRAPI_TOKEN`). Default `publish_mode` in config is `draft` until the user sets it to `published`; honor it. The script updates `keywords.csv` and `state.json`.
7. **Report** in 3 lines: keyword, angle chosen, URL (or draft ID).

## Mode 2: Refresh (every 30 days)

1. `python seo/scripts/gsc_refresh_candidates.py` lists articles whose `last_refreshed` (or `published_at`) is ≥ 30 days old, with 28-day Search Console clicks, impressions, CTR, avg position per article and top queries (needs `GSC_SERVICE_ACCOUNT_JSON`, `GSC_SITE_URL`).
2. For each candidate, fetch the live article from Strapi and classify:
   - **Striking distance** (position 8–20): add sections answering the top unanswered queries; tighten the title/H1 around the best query.
   - **Low CTR** (position ≤ 7, CTR below config threshold): rewrite title and meta description only.
   - **Declining** (clicks down ≥ 20% vs previous 28 days): re-scrape page 1, find what changed, rewrite weak sections.
   - **Healthy**: update the date and facts only, or skip.
3. Edit, lint, score, then `python seo/scripts/publish_strapi.py --update <documentId> seo/drafts/<slug>.md`. Record `last_refreshed` in `state.json`.
4. Rescore every refreshed article with the rubric. A refresh must not leave an article scoring below 85.
5. Report a table: article, class, change made, before metrics, score before/after.

## Guardrails

- One article per day max. Never overwrite an article without fetching the live version first.
- No fabricated experience, clients or metrics. Unverified claims get cut.
- Never scrape or copy page-1 text. Use it for structure and gap analysis; write original prose.
- If any step fails (fetch, lint, API), stop and report. Don't publish partial work.
- Secrets come from env vars only. Never write them to files.
