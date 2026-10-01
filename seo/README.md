# velocity.forum SEO autopilot

Skill: `.claude/skills/velocity-seo-autopilot`. Workflows: `.github/workflows/seo-*.yml`.

## Setup checklist
1. Add keywords to `seo/keywords.csv` (`status=queued`, higher `priority` first).
2. Edit `seo/config.yaml`: Strapi collection/field names, CTA URLs. Fill in `references/brand-voice.md` with real samples.
3. Repo secrets: `ANTHROPIC_API_KEY`, `STRAPI_URL`, `STRAPI_TOKEN` (API token with create/update on the collection), `GSC_SERVICE_ACCOUNT_JSON`, `GSC_SITE_URL` (service account added as a user on the Search Console property).
4. Run `seo-daily-publish` manually once. Review the draft in Strapi. When happy, set `publish_mode: published`.

Manual run locally: ask Claude Code to "run the velocity-seo-autopilot skill".
