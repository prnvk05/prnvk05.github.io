"""Build the static engineering journal from content.json; no dependencies."""
from html import escape
from pathlib import Path
import json
from notebook_refresh import refresh

ROOT = Path(__file__).resolve().parent
CONTENT = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
ARTICLES = CONTENT["articles"]
LOGS = sorted(CONTENT["logs"], key=lambda item: item["date"], reverse=True)
BASE = "/blog/"
STINGRAY = BASE + "stingray/"

def e(value):
    return escape(str(value), quote=True)

def article_url(item):
    return BASE + "articles/" + item["slug"] + "/"

def log_url(item):
    return STINGRAY + item["slug"] + "/"

def layout(title, description, content, canonical, current="blog"):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} — Pranav Kanuparthi</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="https://pranavkanuparthi.com{e(canonical)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&amp;family=Syne:wght@400;600;700;800&amp;family=DM+Sans:wght@400;500;600&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="/blog/assets/journal.css">
<link rel="stylesheet" href="/assets/notebook.css">
</head>
<body class="nb-page nb-journal">
<a class="nb-skip" href="#main-content">Skip to content</a>
<header class="nb-masthead"><div class="nb-shell nb-header-inner">
<a class="nb-brand" href="/" aria-label="Pranav Kanuparthi home"><span class="nb-brand-mark">PK_</span><span class="nb-brand-text">Pranav Kanuparthi</span></a>
<nav class="nb-nav" aria-label="Main navigation"><a href="/">Home</a><a href="/about/">About</a><a href="/work/">Projects</a><a href="/blog/" aria-current="page">Journal</a><a href="/research/">Research</a><a href="/contact/">Contact</a></nav>
<a class="nb-resume" href="https://drive.google.com/file/d/1uS7PuvZ6ZcvtGFDEi8jyIaxUTA9T_DV6/view" target="_blank" rel="noopener noreferrer">Résumé ↗</a>
</div></header>
<main id="main-content">{content}</main>
<footer class="nb-footer"><div class="nb-shell nb-footer-inner"><div><a class="nb-brand-mark" href="/">PK_</a><p>Pranav Kanuparthi · Engineering notebook</p><p class="nb-footer-note">Pittsburgh, PA · © 2026</p></div><div class="nb-footer-links"><a href="/blog/">Journal</a><a href="/contact/">Contact</a><a href="https://github.com/prnvk05" target="_blank" rel="noopener noreferrer">GitHub ↗</a><a href="https://www.linkedin.com/in/pranavkanuparthi/" target="_blank" rel="noopener noreferrer">LinkedIn ↗</a></div></div></footer>
</body>
</html>
"""

def hero(kicker, title, summary, extra=""):
    return f'<header class="hero"><div class="wrap"><p class="kicker">{e(kicker)}</p><h1>{e(title)}</h1><p class="intro">{e(summary)}</p>{extra}</div></header>'

def article_card(item):
    return f'<a class="card" href="{article_url(item)}"><div class="meta">{e(item["category"])}</div><h3>{e(item["title"])}</h3><p>{e(item["summary"])}</p><span class="link">Read article ↗</span></a>'

def log_row(item):
    kind = item["status"]
    css = "tag failed" if kind == "Failed" else "tag"
    return f'<a class="log-row" href="{log_url(item)}"><time class="log-date" datetime="{e(item["date"])}">{e(item["date"])}</time><div><div class="meta">{e(item["category"])}</div><h3>{e(item["title"])}</h3><p>{e(item["summary"])}</p></div><span class="{css}">{e(kind)}</span></a>'

def write(url, content):
    dest = ROOT / url.removeprefix(BASE) / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")

def post(item, is_log=False):
    url = log_url(item) if is_log else article_url(item)
    crumbs = '<div class="crumbs"><a href="/blog/">Blog</a> / '
    crumbs += '<a href="/blog/stingray/">Stingray</a> / ' if is_log else ''
    crumbs += 'Entry</div>'
    kicker = (item["date"] + " · " + item["status"] + " · " if is_log else "Technical article · ") + item["category"]
    body = "".join(f"<h2>{e(heading)}</h2><p>{e(paragraph)}</p>" for heading, paragraph in item["sections"])
    if item.get("photos"):
        pictures = []
        for photo in item["photos"]:
            src = BASE + "assets/" + photo["file"]
            pictures.append(f'<figure><a href="{e(src)}"><img src="{e(src)}" loading="lazy" width="900" height="1200" alt="{e(photo["alt"])}"></a><figcaption>{e(photo["caption"])}</figcaption></figure>')
        body += '<h2>Photographic evidence</h2><div class="photos">' + "".join(pictures) + "</div>"
    return_link = STINGRAY if is_log else BASE
    return_text = "All development logs" if is_log else "All articles"
    content = hero(kicker, item["title"], item["summary"]) + f'<div class="wrap"><article class="article">{crumbs}{body}<div class="article-nav"><a class="link" href="{return_link}">← {return_text}</a></div></article></div>'
    write(url, layout(item["title"], item["summary"], content, url, "stingray" if is_log else "blog"))


ALBATROSS = BASE + "albatross/"
A = CONTENT["albatross"]

def albatross_url(item):
    return ALBATROSS + item["slug"] + "/"

def albatross_card():
    return f'<a class="project-card" href="{ALBATROSS}"><div class="meta"><span class="tag">{e(A["status"])}</span> Autonomous sailing</div><h2>Albatross</h2><p>{e(A["summary"])}</p><span class="link">Explore the journal ↗</span></a>'

def albatross_log_row(item):
    return log_row(item).replace(log_url(item), albatross_url(item), 1)

def albatross_note_card(item):
    return article_card(item).replace(article_url(item), albatross_url(item), 1)

def build_albatross():
    logs = sorted(A["logs"], key=lambda item: item["date"], reverse=True)
    notes = A["notes"]
    stats = f'<div class="stats"><div><strong>{len(logs):02d}</strong><span class="mono">Activity logs</span></div><div><strong>V1</strong><span class="mono">Prototype</span></div><div><strong>R&amp;D</strong><span class="mono">Current stage</span></div></div>'
    journal = hero("Project journal / 02 · Autonomous sailing", "Albatross.", A["summary"], stats) + f'<div class="wrap"><section class="section"><div class="heading-row"><h2>Development timeline</h2><span class="mono">Newest first</span></div><div class="note">Hull fabrication is progressing. Three fabrication failure records and a printer repair are documented. Following flat and curved specimen trials, two pointed bow halves and an additional reinforced shell section appear complete. Localized print defects, dimensional fit, joint strength, watertightness and self-righting remain under evaluation.</div><div class="archive">{"".join(albatross_log_row(item) for item in logs)}</div></section><section class="section"><div class="heading-row"><h2>Design and technical notes</h2></div><div class="grid">{"".join(albatross_note_card(item) for item in notes)}</div></section></div>'
    write(ALBATROSS, layout("Albatross development journal", A["summary"], journal, ALBATROSS))
    for item, is_log in [(i, True) for i in logs] + [(i, False) for i in notes]:
        url = albatross_url(item)
        kicker = (item["date"] + " · " + item["status"] + " · " if is_log else "Technical note · ") + item["category"]
        body = "".join(f"<h2>{e(heading)}</h2><p>{e(paragraph)}</p>" for heading, paragraph in item["sections"])
        if item.get("photos"):
            pictures = []
            for photo in item["photos"]:
                src = BASE + "assets/" + photo["file"]
                pictures.append(f'<figure><a href="{e(src)}"><img src="{e(src)}" loading="lazy" alt="{e(photo["alt"])}"></a><figcaption>{e(photo["caption"])}</figcaption></figure>')
            body += '<h2>Photographic evidence</h2><div class="photos">' + "".join(pictures) + "</div>"
        content = hero(kicker, item["title"], item["summary"]) + f'<div class="wrap"><article class="article"><div class="crumbs"><a href="/blog/">Journal</a> / <a href="{ALBATROSS}">Albatross</a> / Entry</div>{body}<div class="article-nav"><a class="link" href="{ALBATROSS}">← Albatross journal</a></div></article></div>'
        write(url, layout(item["title"], item["summary"], content, url))

def main():
    cards = "".join(article_card(item) for item in ARTICLES)
    combined = [(item, log_row) for item in LOGS] + [(item, albatross_log_row) for item in A["logs"]]
    latest = "".join(render(item) for item, render in sorted(combined, key=lambda entry: entry[0]["date"], reverse=True)[:3])
    home = hero("Engineering notes", "Engineering journal", "Notes on ML systems, hardware prototypes, and the decisions behind them. I record experiments, results, problems, and next steps.") + f'<div class="wrap"><section class="section"><div class="heading-row"><h2>Project notebooks</h2><span class="mono">02 independent builds</span></div><div class="journal-project-grid"><a class="project-card" href="{STINGRAY}"><div class="meta"><span class="tag">Active prototype</span> Underwater robotics</div><h2>Stingray</h2><p>An early-stage underwater robot prototype. The journal covers mechanical design, print trials, planned electronics, and testing as the work progresses.</p><span class="link">Explore the journal ↗</span></a>{albatross_card()}</div></section><section class="section"><div class="heading-row"><h2>Technical articles</h2></div><div class="grid">{cards}</div></section><section class="section"><div class="heading-row"><h2>Recent project updates</h2></div><div class="archive">{latest}</div></section></div>'
    write(BASE, layout("Engineering journal", "Project notes, technical articles, and engineering logs.", home, BASE))
    stats = f'<div class="stats"><div><strong>{len(LOGS):02d}</strong><span class="mono">Activity logs</span></div><div><strong>01</strong><span class="mono">Active prototype</span></div><div><strong>R&amp;D</strong><span class="mono">Current stage</span></div></div>'
    journal = hero("Project journal / 01 · Underwater robotics", "Stingray.", "I'm building a modular, stingray-inspired ROV. The current focus is mechanical prototyping; electronics integration and underwater trials are later steps. This journal records the work as it develops.", stats) + f'<div class="wrap"><section class="section"><div class="heading-row"><h2>Development timeline</h2><span class="mono">Newest first</span></div><div class="note">Mechanical prototyping is underway. Photos show manufacturing progress, not underwater performance. Retrospective notes are identified, and observations are separated from possible explanations.</div><div class="archive">{"".join(log_row(item) for item in LOGS)}</div></section><section class="section"><div class="heading-row"><h2>Design and technical notes</h2><a class="link" href="{BASE}">All articles ↗</a></div><div class="grid">{cards}</div></section></div>'
    write(STINGRAY, layout("Stingray development journal", "Dated engineering logs for the Stingray underwater robot prototype.", journal, STINGRAY, "stingray"))
    for item in ARTICLES:
        post(item)
    for item in LOGS:
        post(item, True)
    build_albatross()
    refresh(CONTENT)
    print(f"Built {len(ARTICLES)} technical articles and {len(LOGS)} development logs.")

if __name__ == "__main__":
    main()
