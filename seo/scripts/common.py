import csv, json, pathlib, re
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
SEO = ROOT / "seo"
KW_FIELDS = ["keyword", "intent", "priority", "status", "article_id", "published_at"]


def config():
    return yaml.safe_load((SEO / "config.yaml").read_text())


def read_keywords():
    with open(SEO / "keywords.csv", newline="") as f:
        return list(csv.DictReader(f))


def write_keywords(rows):
    with open(SEO / "keywords.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=KW_FIELDS)
        w.writeheader()
        w.writerows(rows)


def read_state():
    return json.loads((SEO / "state.json").read_text())


def write_state(s):
    (SEO / "state.json").write_text(json.dumps(s, indent=2) + "\n")


def parse_draft(path):
    text = pathlib.Path(path).read_text()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise SystemExit("draft is missing YAML front matter")
    return yaml.safe_load(m.group(1)), m.group(2).strip()
