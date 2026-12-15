#!/usr/bin/env python3
"""
Regenerate the static Simon Kwan & Associates site from content/*.json.

Edit content/projects.json, content/slides.json or content/awards.json,
make sure the image files exist in img/ (originals) and that img/web/
contains the optimised versions, then run:

    python3 build.py

It rewrites: index.html, projects.html, 獎項.html, blog.html, 404.html,
js/data.js, robots.txt, sitemap.xml
"""
import json, os, html, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content")
WEBIMG = "/img/web/"

def webfile(orig_name: str) -> str:
    base = orig_name.split("~")[0].rsplit(".", 1)[0]
    return f"{WEBIMG}{base}.jpg"

def webthumb(orig_name: str) -> str:
    base = orig_name.split("~")[0].rsplit(".", 1)[0]
    return f"{WEBIMG}{base}-t.jpg"

def esc(s: str) -> str:
    return html.escape(s or "", quote=True)

def split_bilingual(text: str):
    text = (text or "").replace("\u200b", "").strip()
    if not text:
        return "", ""
    parts = [p.strip() for p in text.split("\n\n") if p.strip()]
    if len(parts) >= 2:
        return parts[0], " ".join(parts[1:])
    lines = text.split("\n")
    zh = [l for l in lines if any("\u4e00" <= c <= "\u9fff" for c in l)]
    en = [l for l in lines if not any("\u4e00" <= c <= "\u9fff" for c in l)]
    return " · ".join(x.strip() for x in zh if x.strip()), " ".join(x.strip() for x in en if x.strip())

CONTACT_LINES = [
    "SIMON KWAN &amp; ASSOCIATES LTD",
    "2101 Leighton Centre, 77 Leighton Road, Causeway Bay, Hong Kong",
    'T (852) 2882 2500&nbsp;&nbsp;F (852) 2882 4380&nbsp;&nbsp;<a href="mailto:office@simonkwan.com.hk">office@simonkwan.com.hk</a>',
]

def header(active: str, on_photo: bool = False) -> str:
    body_class = "" if on_photo else " page-inner"
    nav = ""
    for key, label, href in [
        ("home", "主頁&nbsp;HOME", "/"),
        ("projects", "項目&nbsp;PROJECTS", "/projects/"),
        ("awards", "獎項&nbsp;AWARDS", "/獎項/"),
    ]:
        cls = " class=\"active\"" if key == active else ""
        nav += f'<a href="{href}"{cls}>{label}</a>'
    return f'''<body class="{body_class}">
<a class="skip-link" href="#main">Skip to Main Content</a>
<header class="site-header">
  <a class="logo" href="/" aria-label="Simon Kwan &amp; Associates — Home"><img src="/img/logo.svg" alt="SKA — Simon Kwan &amp; Associates Ltd."></a>
  <nav class="main-nav" aria-label="Main">{nav}</nav>
</header>
<main id="main">'''

def footer(lightbox: bool = False) -> str:
    # On the Wix original the contact block is a pinned layer fixed to the
    # bottom-left of the viewport on every page; there is no footer logo.
    lines = "\n".join(f"  <p>{l}</p>" for l in CONTACT_LINES)
    lb = ''
    if lightbox:
        lb = '''<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-hidden="true">
  <button class="lb-close" aria-label="Close">×</button>
  <button class="lb-arrow prev" aria-label="Previous project">‹</button>
  <div class="lb-img-wrap"><img src="" alt=""></div>
  <div class="lb-meta">
    <div class="lb-title"></div>
    <div class="lb-desc"></div>
  </div>
  <button class="lb-arrow next" aria-label="Next project">›</button>
  <div class="lb-count"></div>
</div>
'''
    return f'''</main>
<div class="pinned-contact">
{lines}
</div>
{lb}<script src="/js/data.js"></script>
<script src="/js/main.js"></script>
</body>
</html>'''

def head(title: str, desc: str, canonical: str) -> str:
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<link rel="icon" type="image/svg+xml" href="/img/logo.svg">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="Simon Kwan &amp; Associates">
<meta property="og:locale" content="en_HK">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/main.css">
</head>
'''

SKIP_LINK = '<style>.skip-link{position:absolute;left:-9999px}.skip-link:focus{left:10px;top:10px;background:#fff;color:#132C4D;padding:8px;z-index:200}</style>'

BASE = "https://www.simonkwan.com.hk"

def build_index():
    slides = json.load(open(os.path.join(CONTENT, "slides.json")))
    # slides are injected by js/main.js from /js/data.js
    body = f'''<section class="slideshow" id="slideshow" aria-label="Selected projects">
<button class="slide-arrow prev" id="slide-prev" aria-label="Previous slide">‹</button>
<div class="slide-counter" id="slide-counter">1/{len(slides)}</div>
<button class="slide-arrow next" id="slide-next" aria-label="Next slide">›</button>
</section>'''
    doc = (head("主頁 HOME | Simon Kwan",
                "Simon Kwan & Associates Ltd (關善明建築師事務所有限公司) — architecture & building design practice in Causeway Bay, Hong Kong.",
                f"{BASE}/")
            + SKIP_LINK + "\n"
            + header("home", on_photo=True) + "\n" + body + "\n" + footer())
    open(os.path.join(ROOT, "index.html"), "w").write(doc)
    print("index.html")

def build_projects():
    projects = json.load(open(os.path.join(CONTENT, "projects.json")))
    rows_html = ""
    cells_for_js = []
    for cat in projects:
        zh, en = cat["zh"], cat["en"]
        rows_html += f'''<h2 class="cat-label" id="cat-{en.lower()}">{zh}<span class="bullet">•</span><span class="en">{en.upper()}</span></h2>\n'''
        for r_i, row in enumerate(cat["rows"]):
            # Auto-looping row (conveyor belt): JS clones the track for a
            # seamless marquee and sizes cells from native aspect ratios.
            # Each row gets a different speed/direction for variety.
            row_html = '<div class="grow" data-marquee>\n<div class="track">\n'
            for c_i, item in enumerate(row):
                t_zh, t_en = split_bilingual(item["title"])
                cap = (t_en or t_zh or "").strip()
                # first row loads eagerly; the rest lazy
                load = "" if r_i == 0 else ' loading="lazy"'
                row_html += (
                    f'<div class="cell" role="button" tabindex="0" '
                    f'data-file="{esc(webfile(item["file"]))}" '
                    f'data-w="{item.get("w", 0)}" data-h="{item.get("h", 0)}" '
                    f'data-title="{esc(item["title"])}" '
                    f'data-desc="{esc(item["description"])}">'
                    f'<img src="{webthumb(item["file"])}" alt="{esc(cap)}"{load} decoding="async">'
                    f'<span class="cap">{esc(cap)}</span></div>\n'
                )
            row_html += '</div>\n</div>\n'
            rows_html += row_html
            cells_for_js.extend([
                {"file": it["file"], "title": it["title"], "description": it["description"]}
                for it in row
            ])
    # attach data object to each cell (main.js reads cell._data)
    inject = f'''<script>document.querySelectorAll('.grow .cell').forEach(function(c){{
  c._data = {{file: c.dataset.file, title: c.dataset.title, description: c.dataset.desc}};
}});</script>'''
    body = f'<section class="projects">\n{rows_html}</section>\n{inject}'
    doc = (head("項目 PROJECTS | Simon Kwan",
                "Selected projects by Simon Kwan & Associates — healthcare, community, educational, residential and commercial architecture across Hong Kong and China.",
                f"{BASE}/projects")
            + SKIP_LINK + "\n"
            + header("projects") + "\n" + body + "\n" + footer(lightbox=True))
    os.makedirs(os.path.join(ROOT, "projects"), exist_ok=True)
    open(os.path.join(ROOT, "projects", "index.html"), "w").write(doc)
    print("projects/index.html")

def build_awards():
    awards = json.load(open(os.path.join(CONTENT, "awards.json")))
    out = '<section class="awards">\n'
    out += '<h1 class="page-title">獎 項<span class="bullet">•</span>A W A R D S</h1>\n'
    for year in awards:
        out += f'<h2 class="year">{esc(year["year"])}</h2>\n'
        for entry in year["entries"]:
            # entries: CJK lines then English lines
            zh = [l for l in entry if any("\u4e00" <= c <= "\u9fff" for c in l)]
            en = [l for l in entry if not any("\u4e00" <= c <= "\u9fff" for c in l)]
            out += '<div class="award-entry">\n'
            for l in zh:
                out += f'<p class="zh">{esc(l)}</p>\n'
            for l in en:
                out += f'<p class="en">{esc(l)}</p>\n'
            out += '</div>\n'
    out += '</section>\n'
    doc = (head("獎項 AWARDS | Simon Kwan",
                "Awards and recognitions — Simon Kwan & Associates: HKIS, Quality Building Awards, BEAM, Green Building Awards, ArchSD and international awards 1982–2021.",
                f"{BASE}/獎項")
            + SKIP_LINK + "\n"
            + header("awards") + "\n" + out + "\n" + footer())
    os.makedirs(os.path.join(ROOT, "獎項"), exist_ok=True)
    open(os.path.join(ROOT, "獎項", "index.html"), "w").write(doc)
    print("獎項/index.html")

def build_blog():
    body = '''<section class="news">
<p class="crumb">All Posts</p>
<h1>All Posts</h1>
<div class="soon">
  <p class="big">Check back soon</p>
  <p class="small">Once posts are published, you’ll see them here.</p>
</div>
</section>'''
    doc = (head("資訊 NEWS | Simon Kwan",
                "News and updates from Simon Kwan & Associates — check back soon.",
                f"{BASE}/blog")
            + SKIP_LINK + "\n"
            + header("blog") + "\n" + body + "\n" + footer())
    os.makedirs(os.path.join(ROOT, "blog"), exist_ok=True)
    open(os.path.join(ROOT, "blog", "index.html"), "w").write(doc)
    print("blog/index.html")

def build_404():
    body = '''<section class="news">
<h1 style="font-size:64px;letter-spacing:.2em">404</h1>
<div class="soon">
  <p class="big">Page not found</p>
  <p class="small"><a href="/">Return to Home</a></p>
</div>
</section>'''
    doc = (head("Page Not Found | Simon Kwan", "Page not found.", f"{BASE}/404.html")
            + SKIP_LINK + "\n"
            + header("404") + "\n" + body + "\n" + footer())
    open(os.path.join(ROOT, "404.html"), "w").write(doc)
    print("404.html")

def build_data_js():
    slides = json.load(open(os.path.join(CONTENT, "slides.json")))
    # full web-relative paths, ready for <img src>
    slides_names = [webfile(s) for s in slides]
    # map slide image -> project title (shown on hover, as on the Wix original)
    projects = json.load(open(os.path.join(CONTENT, "projects.json")))
    titles = {}
    for cat in projects:
        for row in cat["rows"]:
            for it in row:
                titles[webfile(it["file"])] = it["title"]
    data = {"slides": slides_names, "slideTitles": titles}
    js = "window.SKA_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n"
    open(os.path.join(ROOT, "js", "data.js"), "w").write(js)
    print("js/data.js")

def build_robots():
    txt = f"""User-agent: *
Allow: /

Sitemap: {BASE}/sitemap.xml
"""
    open(os.path.join(ROOT, "robots.txt"), "w").write(txt)
    print("robots.txt")

def build_sitemap():
    pages = ["/", "/projects", "/獎項", "/blog"]
    urls = "\n".join(
        f'  <url><loc>{BASE}{p}</loc><lastmod>2026-11-10</lastmod></url>' for p in pages
    )
    txt = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n'
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(txt)
    print("sitemap.xml")

if __name__ == "__main__":
    build_index()
    build_projects()
    build_awards()
    build_blog()
    build_404()
    build_data_js()
    build_robots()
    build_sitemap()
    print("done.")
