"""Refresh notebook project cards and recent field notes from journal data."""
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def e(value):
    return escape(str(value), quote=True)

def projects(data):
    return [
        dict(id="stingray", name="Stingray", type="Underwater robotics", stage="Mechanical prototyping", summary="A modular underwater robot for exploring marine environments. Printed wing sections and assembly are in development; electronics integration and water trials are still ahead.", logs=data["logs"], code="01", fallback="UNDERWATER VEHICLE / ROV"),
        dict(id="albatross", name="Albatross", type="Autonomous sailing", stage=data["albatross"]["status"], summary=data["albatross"]["summary"], logs=data["albatross"]["logs"], code="02", fallback="AUTONOMOUS SURFACE VESSEL / V1"),
    ]

def ordered(logs):
    return sorted(logs, key=lambda x: x["date"], reverse=True)

def status(log):
    extra = " nb-status--failed" if log["status"] == "Failed" else ""
    return f'<span class="nb-status{extra}">{e(log["status"])}</span>'

def project_card(p):
    logs = ordered(p["logs"])
    latest = logs[0]
    photo = next((ph for log in logs for ph in log.get("photos", []) if (ROOT / "blog" / "assets" / ph["file"]).is_file()), None)
    if photo:
        media = f'<figure class="nb-build-cover"><img src="/blog/assets/{e(photo["file"])}" alt="{e(photo["alt"])}" loading="lazy" decoding="async"><figcaption>Build evidence / {e(p["name"])}</figcaption></figure>'
    else:
        media = f'<div class="nb-build-cover nb-concept"><span class="nb-mono">{e(p["fallback"])}</span><strong aria-hidden="true">{e(p["name"][0])} / {e(p["code"])}</strong><span class="nb-mono">PROJECT FILE · {e(p["stage"])}</span></div>'
    url = f'/blog/{p["id"]}/'
    return f'''<article class="nb-build" data-project="{e(p["id"])}">
{media}
<div class="nb-build-body"><div class="nb-card-meta"><span>{e(p["code"])} / {e(p["type"])}</span><span class="nb-stage">{e(p["stage"])}</span></div>
<h3><a href="{url}">{e(p["name"])}</a></h3><p>{e(p["summary"])}</p>
<div class="nb-build-latest"><span class="nb-mono">Latest recorded activity · <time datetime="{e(latest["date"])}">{e(latest["date"])}</time></span><a href="{url}{e(latest["slug"])}/">{e(latest["title"])} <span aria-hidden="true">↗</span></a>{status(latest)}</div>
<a class="nb-text-link nb-build-link" href="{url}">Project notebook <span aria-hidden="true">↗</span></a></div></article>'''

def log_row(log, p):
    url = f'/blog/{p["id"]}/{e(log["slug"])}/'
    return f'<a class="nb-log-row" href="{url}"><time datetime="{e(log["date"])}" class="nb-log-date">{e(log["date"])}</time><div><span class="nb-mono">{e(p["name"])} / {e(log["category"])}</span><h3>{e(log["title"])}</h3><p>{e(log["summary"])}</p></div>{status(log)}<span class="nb-log-arrow" aria-hidden="true">↗</span></a>'

def replace_region(path, name, body):
    start, end = f"<!-- NOTEBOOK_{name}_START -->", f"<!-- NOTEBOOK_{name}_END -->"
    source = path.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if len(pattern.findall(source)) != 1:
        raise ValueError(f"Expected exactly one {name} region in {path}")
    updated = pattern.sub(lambda _: f"{start}\n{body}\n{end}", source)
    if updated != source:
        path.write_text(updated, encoding="utf-8")

def refresh(data):
    items = projects(data)
    grid = '<div class="nb-build-grid">' + "\n".join(project_card(p) for p in items) + "</div>"
    for path in [ROOT / "index.html", ROOT / "work" / "index.html"]:
        replace_region(path, "PROJECTS", grid)
    entries = [(log, p) for p in items for log in p["logs"]]
    entries.sort(key=lambda pair: pair[0]["date"], reverse=True)
    rows = '<div class="nb-timeline">' + "\n".join(log_row(log, p) for log, p in entries[:4]) + "</div>"
    replace_region(ROOT / "index.html", "RECENT", rows)
