#!/usr/bin/env python3
"""Build the Shorts section of thehowfar.com from content/shorts.json.

Writes or refreshes, inside site/:
  - shorts/index.html           list of every Short, newest first
  - shorts/<slug>/index.html    one page per Short (YouTube embed, summary, source)
  - the "Shorts" link in every page's main menu and footer
  - the latest three Shorts on the home page (inside the "Short videos" box)
  - sitemap.xml and rss.xml entries for the Shorts
  - a small CSS block at the end of styles.css

Safe to run any number of times: every generated piece sits between markers
and is replaced, never duplicated. Uses only the Python standard library.
"""
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = ROOT / "content" / "shorts.json"
BASE = "https://thehowfar.com"
TEMPLATE = SITE / "about" / "index.html"

NAV_LI = '<li><a href="/shorts/">Shorts</a></li>'
FOOT_LI = '<li><a href="/shorts/">Video Shorts</a></li>'
CSS_START, CSS_END = "/* shorts:start */", "/* shorts:end */"
HOME_START, HOME_END = "<!--shorts:home-start-->", "<!--shorts:home-end-->"

CSS = CSS_START + """
.short-video{position:relative;width:100%;max-width:360px;aspect-ratio:9/16;margin:18px 0;border-radius:var(--r);overflow:hidden;background:#000}
.short-video iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.short-meta{font-size:.86rem;color:var(--muted)}
.short-list{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:18px}
.short-list a{display:block;height:100%;background:var(--card);border:1px solid var(--line);border-top:4px solid var(--brand);border-radius:var(--r);padding:0 0 14px;text-decoration:none;color:var(--ink);overflow:hidden}
.short-list a:hover{box-shadow:0 6px 22px rgba(15,76,92,.14)}
.short-list img{display:block;width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;object-position:center 30%;background:var(--mist)}
.short-list h3{margin:.6em 14px .3em;font-size:1.05rem}.short-list p{margin:0 14px;font-size:.9rem;color:var(--muted)}
.home-shorts{list-style:none;padding:0;margin:0 0 14px}.home-shorts li{padding:6px 0;border-bottom:1px solid var(--line)}
.home-shorts a{font-weight:700;text-decoration:none;color:var(--night)}.home-shorts a:hover{text-decoration:underline}
.home-shorts time{font-size:.76rem;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin-right:8px}
""" + CSS_END

e = html.escape


def nice_date(iso):
    d = datetime.strptime(iso, "%Y-%m-%d")
    return f"{d.day} {d.strftime('%B %Y')}"


def rss_date(iso):
    d = datetime.strptime(iso, "%Y-%m-%d")
    return d.strftime("%a, %d %b %Y 00:00:00 GMT")


def thumb(s):
    return f"https://i.ytimg.com/vi/{s['youtube_id']}/hqdefault.jpg"


def page(template, path, title, desc, main, ldjson):
    """Return a full page built from the About page's header and footer."""
    url = f"{BASE}{path}"
    t = template
    full_title = f"{title} | How Far"
    t = re.sub(r"<title>.*?</title>", f"<title>{e(full_title)}</title>", t, count=1, flags=re.S)
    t = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', t, count=1)
    t = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', t, count=1)
    t = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(full_title)}">', t, count=1)
    t = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', t, count=1)
    t = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', t, count=1)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>',
               '<script type="application/ld+json">' + json.dumps(ldjson, ensure_ascii=False) + "</script>",
               t, count=1, flags=re.S)
    t = t.replace(' aria-current="page"', "")
    t = t.replace('<li><a href="/shorts/">Shorts</a></li>', '<li><a href="/shorts/" aria-current="page">Shorts</a></li>', 1)
    t = re.sub(r'<main id="main">.*?</main>', '<main id="main">' + main + "</main>", t, count=1, flags=re.S)
    return t


def short_page(template, s, prev_s, next_s):
    path = f"/shorts/{s['slug']}/"
    body = "".join(f"<p>{e(p)}</p>" for p in s["body"])
    src = f"<p class=\"short-meta\">{e(s['source'])}</p>" if s.get("source") else ""
    paper = (f'<p><a class="btn small-btn" href="{e(s["paper_url"])}" target="_blank" rel="noopener noreferrer">'
             f'Read the paper<span class="sr-only"> (opens in a new tab)</span></a> '
             f'<a class="btn ghost small-btn" href="{e(s["youtube_url"])}" target="_blank" rel="noopener noreferrer">'
             f'Watch on YouTube<span class="sr-only"> (opens in a new tab)</span></a></p>') if s.get("paper_url") else ""
    nav = []
    if next_s:
        nav.append(f'<a href="/shorts/{next_s["slug"]}/">Newer: {e(next_s["hook"])}</a>')
    if prev_s:
        nav.append(f'<a href="/shorts/{prev_s["slug"]}/">Older: {e(prev_s["hook"])}</a>')
    pn = f'<p class="short-meta">{" · ".join(nav)}</p>' if nav else ""
    main = (
        '<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li>'
        f'<li><a href="/shorts/">Shorts</a></li><li><span aria-current="page">{e(s["hook"])}</span></li></ol></nav>'
        f'<h1>{e(s["hook"])}</h1><p class="lede">{e(s["subtitle"])}</p>'
        f'<p class="short-meta">Video Short · <time datetime="{s["published"]}">{nice_date(s["published"])}</time></p>'
        f'<div class="short-video"><iframe src="https://www.youtube-nocookie.com/embed/{e(s["youtube_id"])}" '
        f'title="{e(s["title"])}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; web-share" '
        'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>'
        f'<h2>What the study found</h2>{body}{src}{paper}'
        '<p class="small">General information only, not medical advice. This summary was written with AI help from the published paper '
        'and has not been clinically reviewed. See <a href="/editorial-standards/">our standards</a>.</p>'
        f'{pn}<p><a href="/shorts/">All Shorts</a> · <a href="/about/#follow">Follow How Far</a></p></div>'
    )
    desc = (s["body"][0] if s["body"] else s["title"])
    desc = desc if len(desc) <= 155 else desc[:152].rsplit(" ", 1)[0] + "..."
    ld = {"@context": "https://schema.org", "@type": "VideoObject", "name": s["title"], "description": " ".join(s["body"]),
          "thumbnailUrl": thumb(s), "uploadDate": s["published"], "embedUrl": f"https://www.youtube.com/embed/{s['youtube_id']}",
          "url": f"{BASE}{path}", "inLanguage": "en-GB",
          "publisher": {"@type": "Organization", "name": "How Far", "url": BASE, "logo": f"{BASE}/favicon.svg"}}
    return page(template, path, s["title"], desc, main, ld)


def list_page(template, shorts):
    items = "".join(
        f'<li><a href="/shorts/{s["slug"]}/"><img src="https://i.ytimg.com/vi/{s["youtube_id"]}/oar2.jpg" '
        f'onerror="this.onerror=null;this.src=\'{thumb(s)}\'" alt="" loading="lazy" width="1080" height="1920">'
        f'<h3>{e(s["hook"])}</h3><p>{e(s["subtitle"])}</p>'
        f'<p><time datetime="{s["published"]}">{nice_date(s["published"])}</time></p></a></li>'
        for s in shorts)
    main = (
        '<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li>'
        '<li><span aria-current="page">Shorts</span></li></ol></nav><h1>Video Shorts</h1>'
        '<p class="lede">Under-a-minute explainers on new AI-in-medicine research. Each one links to the paper it is based on.</p>'
        f'<ul class="short-list">{items}</ul>'
        '<p class="small">General information only, not medical advice.</p></div>'
    )
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "How Far video Shorts",
          "url": f"{BASE}/shorts/", "inLanguage": "en-GB"}
    return page(template, "/shorts/", "Video Shorts",
                "Short videos explaining new AI-in-medicine research, each linked to its source paper.", main, ld)


def add_menu_links():
    for f in SITE.rglob("*.html"):
        s = f.read_text()
        o = s
        if NAV_LI not in s and 'href="/shorts/" aria-current' not in s:
            s = re.sub(r'(<li><a href="/tracker/"[^>]*>Tracker</a></li>)', r"\1" + NAV_LI, s, count=1)
        if FOOT_LI not in s:
            s = s.replace('<li><a href="/tracker/">Breakthrough tracker</a></li>',
                          '<li><a href="/tracker/">Breakthrough tracker</a></li>' + FOOT_LI, 1)
        if s != o:
            f.write_text(s)


def home_block(shorts):
    f = SITE / "index.html"
    s = f.read_text()
    s = re.sub(re.escape(HOME_START) + ".*?" + re.escape(HOME_END), "", s, flags=re.S)
    latest = list(reversed(shorts))[:3]
    lis = "".join(f'<li><time datetime="{x["published"]}">{nice_date(x["published"])}</time>'
                  f'<a href="/shorts/{x["slug"]}/">{e(x["title"])}</a></li>' for x in latest)
    block = (f'{HOME_START}<ul class="home-shorts">{lis}</ul>'
             f'<p><a href="/shorts/">Watch all {len(shorts)} Shorts on How Far</a></p>{HOME_END}')
    anchor = re.search(r'(<section class="follow-cta"[^>]*>.*?</h2><p>.*?</p>)', s, flags=re.S)
    if not anchor:
        raise SystemExit("home page: could not find the follow-cta box")
    s = s[: anchor.end()] + block + s[anchor.end():]
    f.write_text(s)


def sitemap(shorts):
    f = SITE / "sitemap.xml"
    s = f.read_text()
    s = re.sub(r"<url><loc>https://thehowfar\.com/shorts/[^<]*</loc>.*?</url>\n?", "", s)
    newest = max(x["published"] for x in shorts)
    urls = f"<url><loc>{BASE}/shorts/</loc><lastmod>{newest}</lastmod></url>\n" + "".join(
        f"<url><loc>{BASE}/shorts/{x['slug']}/</loc><lastmod>{x['published']}</lastmod></url>\n" for x in shorts)
    s = s.replace("</urlset>", urls + "</urlset>")
    s = re.sub(r"(<url><loc>https://thehowfar\.com/</loc><lastmod>)[^<]*", r"\g<1>" + newest, s, count=1)
    f.write_text(s)


def rss(shorts):
    f = SITE / "rss.xml"
    s = f.read_text()
    s = re.sub(r"<item><title>[^<]*</title><link>https://thehowfar\.com/shorts/.*?</item>\n?", "", s, flags=re.S)
    items = "".join(
        f"<item><title>{e(x['title'])} (video)</title><link>{BASE}/shorts/{x['slug']}/</link>"
        f"<guid>{BASE}/shorts/{x['slug']}/</guid><pubDate>{rss_date(x['published'])}</pubDate>"
        f"<description>{e(' '.join(x['body']))}</description></item>\n"
        for x in reversed(shorts))
    i = s.find("<item>")
    s = s[:i] + items + s[i:] if i >= 0 else s.replace("</channel>", items + "</channel>")
    f.write_text(s)


def css():
    f = SITE / "styles.css"
    s = f.read_text()
    s = re.sub(re.escape(CSS_START) + ".*?" + re.escape(CSS_END), "", s, flags=re.S).rstrip("\n")
    f.write_text(s + "\n" + CSS + "\n")


def main():
    shorts = sorted(json.loads(DATA.read_text()), key=lambda x: x["published"])
    if not shorts:
        raise SystemExit("no Shorts in content/shorts.json")
    add_menu_links()
    template = TEMPLATE.read_text()
    out = SITE / "shorts"
    keep = {x["slug"] for x in shorts}
    if out.exists():  # drop pages for Shorts no longer in the data
        for d in out.iterdir():
            if d.is_dir() and d.name not in keep:
                for p in d.iterdir():
                    p.unlink()
                d.rmdir()
    for i, x in enumerate(shorts):
        d = out / x["slug"]
        d.mkdir(parents=True, exist_ok=True)
        prev_s = shorts[i - 1] if i > 0 else None
        next_s = shorts[i + 1] if i + 1 < len(shorts) else None
        (d / "index.html").write_text(short_page(template, x, prev_s, next_s))
    (out / "index.html").write_text(list_page(template, list(reversed(shorts))))
    home_block(shorts)
    sitemap(shorts)
    rss(shorts)
    css()
    print(f"built {len(shorts)} Short pages, newest {shorts[-1]['published']} ({shorts[-1]['slug']})")


if __name__ == "__main__":
    main()
