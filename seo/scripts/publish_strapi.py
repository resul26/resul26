#!/usr/bin/env python3
"""Publish or update a draft in Strapi (v5 REST). Env: STRAPI_URL, STRAPI_TOKEN.

  publish_strapi.py seo/drafts/slug.md
  publish_strapi.py --update <documentId> seo/drafts/slug.md
"""
import argparse, datetime, os, sys
import requests
from common import config, parse_draft, read_keywords, write_keywords, read_state, write_state

ap = argparse.ArgumentParser()
ap.add_argument("draft")
ap.add_argument("--update", metavar="DOCUMENT_ID")
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

cfg = config()
fm, body = parse_draft(a.draft)
f = cfg["strapi"]["fields"]
data = {f["title"]: fm["title"], f["slug"]: fm["slug"], f["body"]: body,
        f["meta_description"]: fm["meta_description"], f["keyword"]: fm["keyword"]}
status = "published" if cfg["publish_mode"] == "published" else "draft"
base = os.environ.get("STRAPI_URL", "").rstrip("/")
url = f'{base}/api/{cfg["strapi"]["collection"]}' + (f"/{a.update}" if a.update else "")
if a.dry_run:
    print(a.update and "PUT" or "POST", url, f"status={status}", list(data)); sys.exit(0)
if not base or not os.environ.get("STRAPI_TOKEN"):
    sys.exit("Set STRAPI_URL and STRAPI_TOKEN")

r = requests.request("PUT" if a.update else "POST", url, params={"status": status},
                     json={"data": data}, timeout=60,
                     headers={"Authorization": f'Bearer {os.environ["STRAPI_TOKEN"]}'})
if not r.ok:
    sys.exit(f"Strapi error {r.status_code}: {r.text[:500]}")
doc = r.json()["data"]
doc_id = doc.get("documentId") or doc.get("id")
today = datetime.date.today().isoformat()

state = read_state()
if a.update:
    for art in state["articles"]:
        if art["documentId"] == a.update:
            art["last_refreshed"] = today
else:
    state["articles"].append({"documentId": doc_id, "slug": fm["slug"], "title": fm["title"],
                              "keyword": fm["keyword"], "published_at": today,
                              "last_refreshed": None, "status": status,
                              "url": f'{cfg["site_url"]}{cfg["blog_path"]}/{fm["slug"]}'})
    rows = read_keywords()
    for row in rows:
        if row["keyword"].strip().lower() == fm["keyword"].lower():
            row.update(status=status, article_id=doc_id, published_at=today)
    write_keywords(rows)
write_state(state)
print(f"{status}: {doc_id}")
