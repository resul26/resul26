# Benchmark analysis: "Where to Begin With AI Transformation"

The gold-standard reference for tone, structure and style. Use it to calibrate quality, never to copy. Do not reuse its sentences, stats, examples or named anecdotes. Reuse the mechanics.

Source: long-form operator essay by the CEO of an AI services firm, ~2,700 words, 3 numbered parts, a 7-step process, a running case study, a TLDR at the end.

## 1. Macro anatomy (16 beats, in order)

| # | Beat | What it does | Approx. share |
|---|---|---|---|
| 1 | **Question title** | Plain-language query-intent title ("Where to begin with X") | - |
| 2 | **Hook: question + blunt short answer** | Asks the reader's question, answers in 3 words ("it depends"), then kills the silver-bullet myth | 3% |
| 3 | **Earned stake** | "I have a strong opinion because we've seen it work at every company we've been inside" gives credentials as evidence, not bio | 3% |
| 4 | **Villain anecdote** | Named big player failed a client (fired after 3 months); concrete, slightly provocative | 4% |
| 5 | **Contrarian caveat** | Attacks a popular belief ("no such thing as a department-specific agent") with a reason | 5% |
| 6 | **Stakes + upside** | "Invasive procedure" downside, then a quantified upside (150 people operate like 300) | 3% |
| 7 | **Promise + identity** | "Here's how to do it properly." Who the author is comes after the reader is hooked | 3% |
| 8 | **Diagnosis: 3 archetypes** | Reader self-sorts: each archetype has a label, a rank ("worst one"), a quoted symptom, a cause, a named-source stat, worked math | 17% |
| 9 | **Core principle** | One non-obvious rule (start with a department, not a workflow), with the mechanism behind it and a selection rubric (3 criteria, ranked, with the firm's own data) | 10% |
| 10 | **Process: 7 steps on one running case** | Every step is shown through the same client with hard numbers (20 days to 8, 700 exceptions to under 50, $31 vs the assumed $5) | 30% |
| 11 | **Branching** | "What changes depending on where you start" maps back to each archetype | 5% |
| 12 | **Objection: why doesn't everyone do this?** | Names the landscape (consultants, vendors, labs) with dated, sourced facts; quotes an outside voice, concedes "he's half right", then restates the position | 8% |
| 13 | **Social proof embeds** | Quoted posts that support the thesis | 2% |
| 14 | **Credibility close + 2-tier CTA** | "Why do I feel so confident?" explains how the firm works, then book a call (high commitment) or subscribe (low commitment) | 3% |
| 15 | **TLDR** | 3 short paragraphs: situation, action, quantified result. Self-contained and quotable | 3% |
| 16 | **Voice constant throughout** | See section 2 | - |

## 2. Voice fingerprint

- **Person:** first-person singular for opinion ("I have a strong opinion"), first-person plural for evidence ("we've seen", "we worked with"). Direct address to "you" for diagnosis and action.
- **Stance:** takes sides on every section. States a position, then the reason. Explicit about uncertainty only once ("it depends") and then commits.
- **Register:** operator talking to a peer exec. Plain words, contractions, parentheticals for asides and examples, colons for setups. Light dry humor ("we love to point and laugh at the big consulting shops").
- **Credibility moves:** numbers from real work; named third-party sources with year; admitting the firm's own sector does the same wrong thing ("applied AI companies do the exact same thing"); conceding the other side partly right.
- **Persuasion moves:** villain and contrast (copilot vs agents, delete vs automate), worked arithmetic the reader can check (12,000 people x 15% x a third of the day = 24 minutes), ranked options ("this is the worst one"), explicit "why" after every claim.
- **Emotion:** one fear beat (competitors will crush you), one relief beat ("you're likely in a better position than you think").

## 3. Sentence and paragraph mechanics

- Mixed rhythm: a long, clause-heavy sentence followed by a short one. Short punches land the point ("It does work.").
- Paragraphs are 2–5 sentences in prose sections; single-sentence paragraphs for emphasis. Lists only for steps and scenarios, never for arguments.
- Numbers are written as digits almost everywhere. Roughly every paragraph in the body has at least one concrete figure, named entity or date.
- Headings are plain and functional ("Figure out where you're at right now", "Start with a department"), numbered where they are steps. The H2s read as a table of contents of the argument.
- Each section ends with the implication, not a recap.

## 4. What makes it work for AEO/SEO

- Query-shaped title and H1; the answer appears in the first two sentences.
- Self-contained "answer blocks": the 3 archetypes, the 3 selection criteria, the 7 steps and the TLDR each stand alone and are easy for an AI engine to lift.
- Entity-rich: named companies, surveys, dates, dollar amounts. These make claims verifiable and citable.
- Original data: the firm's own project-mix stat (40% CFO, 25% sales ops) is something no other page has. Information gain is the moat.
- Internal consistency: the case study numbers reappear in the TLDR.

## 5. Where we deliberately differ (AEO upgrades)

| Benchmark | Velocity standard |
|---|---|
| No FAQ block | Add `## FAQ` with 3–5 People-Also-Ask questions, 2–3 sentence answers |
| TLDR only at the end | Add a 2–3 sentence **Short answer** under the H1 and keep the TLDR at the end |
| Some stats unsourced | Every stat has an inline source link. If we can't link it, we cut it |
| Founder's personal brand | Write as "we" (Velocity) only for things Velocity actually did. Never invent clients, numbers or quotes |
| Negative-parallelism reframes ("not X, but Y") appear occasionally | Use sparingly; max 1 per article |
| Slang ("alpha") | Plain words |
| Embedded social posts | Optional; only quote what we have verbatim and linked |

## 6. Approximate measured fingerprint (hand-estimated from the benchmark, used to set scorer thresholds)

| Metric | Benchmark | Target band |
|---|---|---|
| Length (auto-scored with a penalty outside the band) | ~2,700 words | 1,500–3,000 |
| Digit tokens per 100 words | ~3–4 | ≥ 2.5 |
| Named external sources linked | 5 | ≥ 3 |
| Dated references (year or month) | 6+ | ≥ 2 |
| First-person markers per 1,000 words | ~12+ | ≥ 8 |
| Avg paragraph length | ~55 words | 30–80 |
| Avg sentence length | ~20 words | 14–24 |
| H2 count | ~9 | 5–10 |
| Hedges ("might", "perhaps", "arguably", "somewhat") per 1,000 words | < 2 | ≤ 3 |

These were estimated by reading, not machine-measured. If you drop the original text into `seo/benchmark/` run `python seo/scripts/score_article.py seo/benchmark/<file>.md` and re-tune the bands in that script.
