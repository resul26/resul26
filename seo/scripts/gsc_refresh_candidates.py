#!/usr/bin/env python3
"""List articles due for refresh with Search Console metrics.
Env: GSC_SERVICE_ACCOUNT_JSON (service account JSON string; add it as a user on the property), GSC_SITE_URL
(e.g. sc-domain:velocity.forum or https://velocity.forum/).
"""
import datetime, json, os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from common import config, read_state

cfg = config()
due_days = cfg["refresh_after_days"]
today = datetime.date.today()
due = []
for art in read_state()["articles"]:
    last = art.get("last_refreshed") or art["published_at"]
    age = (today - datetime.date.fromisoformat(last)).days
    if age >= due_days:
        due.append(art)
if not due:
    print("No articles due for refresh."); raise SystemExit

creds = service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GSC_SERVICE_ACCOUNT_JSON"]),
    scopes=["https://www.googleapis.com/auth/webmasters.readonly"])
gsc = build("searchconsole", "v1", credentials=creds, cache_discovery=False)
site = os.environ["GSC_SITE_URL"]
end = today - datetime.timedelta(days=3)  # GSC data lags


def query(page, start, end_, dims):
    body = {"startDate": start.isoformat(), "endDate": end_.isoformat(), "dimensions": dims,
            "dimensionFilterGroups": [{"filters": [{"dimension": "page", "operator": "equals",
                                                    "expression": page}]}], "rowLimit": 15}
    return gsc.searchanalytics().query(siteUrl=site, body=body).execute().get("rows", [])


def totals(page, start, end_):
    rows = query(page, start, end_, ["page"])
    return rows[0] if rows else {"clicks": 0, "impressions": 0, "ctr": 0, "position": 0}


for art in due:
    cur = totals(art["url"], end - datetime.timedelta(days=27), end)
    prev = totals(art["url"], end - datetime.timedelta(days=55), end - datetime.timedelta(days=28))
    top = query(art["url"], end - datetime.timedelta(days=27), end, ["query"])
    print(json.dumps({"documentId": art["documentId"], "slug": art["slug"], "keyword": art["keyword"],
                      "current": cur, "previous": prev,
                      "top_queries": [{"q": r["keys"][0], "clicks": r["clicks"], "impr": r["impressions"],
                                       "pos": round(r["position"], 1)} for r in top]}, indent=2))
