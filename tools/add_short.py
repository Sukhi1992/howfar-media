#!/usr/bin/env python3
"""Add sent YouTube Shorts to content/shorts.json from Buffer post data.

Usage:
    python3 tools/add_short.py POSTS.json [POSTS.json ...]

Each file holds one Buffer post object, or a list of them, as Buffer's
get_post returns it (fields used: id, text, sentAt, externalLink,
metadata.title or assets[0].video.title, channelService).

Only YouTube posts that are sent and have an externalLink are added.
A post already in shorts.json (same Buffer id or same YouTube id) is skipped,
so running it twice is safe. Run tools/build_shorts.py afterwards.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "content" / "shorts.json"

FOLLOW_RE = re.compile(r"^If you'd like to learn more", re.I)
SOURCE_RE = re.compile(r"\s*(Sources?:\s.+)$", re.S)
PAPER_RE = re.compile(r"^The paper:\s*(\S+)", re.I)


def youtube_id(url):
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([A-Za-z0-9_-]{6,})", url or "")
    return m.group(1) if m else None


def slugify(s, words=9):
    s = s.lower().replace("'", "").replace(",", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return "-".join(s.split("-")[:words])


def parse(post):
    text = post["text"].replace("\r", "")
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    hook = paras[0]
    doi = None
    body = []
    source = None
    for p in paras[1:]:
        if p.startswith("#") or FOLLOW_RE.match(p):
            continue
        m = PAPER_RE.match(p)
        if m:
            doi = m.group(1)
            continue
        if re.match(r"^Sources?:", p):
            source = p
            continue
        if p.startswith("Support:"):
            body.append(p)
            continue
        m = SOURCE_RE.search(p)
        if m:  # source line run into the body paragraph
            source = m.group(1).strip()
            p = p[: m.start()].strip()
        body.append(p)
    title = (post.get("metadata") or {}).get("title")
    if not title and post.get("assets"):
        title = ((post["assets"][0] or {}).get("video") or {}).get("title")
    title = title or hook
    subtitle = title[len(hook):].strip() if title.startswith(hook) else title
    return {
        "buffer_post_id": post["id"],
        "youtube_id": youtube_id(post.get("externalLink")),
        "youtube_url": post.get("externalLink"),
        "published": post["sentAt"][:10],
        "hook": hook,
        "title": title,
        "subtitle": subtitle,
        "body": body,
        "source": source,
        "paper_url": doi,
        "slug": slugify(title),
    }


def main(paths):
    data = json.loads(DATA.read_text()) if DATA.exists() else []
    seen_buf = {d["buffer_post_id"] for d in data}
    seen_yt = {d["youtube_id"] for d in data}
    slugs = {d["slug"] for d in data}
    added = 0
    for path in paths:
        raw = json.loads(Path(path).read_text())
        posts = raw if isinstance(raw, list) else [raw]
        for post in posts:
            if post.get("channelService", "youtube") != "youtube":
                continue
            if post.get("status", "sent") != "sent" or not post.get("externalLink"):
                continue
            entry = parse(post)
            if not entry["youtube_id"]:
                print("skip (no YouTube id):", entry["hook"])
                continue
            if entry["buffer_post_id"] in seen_buf or entry["youtube_id"] in seen_yt:
                continue
            base, n = entry["slug"], 2
            while entry["slug"] in slugs:
                entry["slug"] = f"{base}-{n}"
                n += 1
            data.append(entry)
            seen_buf.add(entry["buffer_post_id"])
            seen_yt.add(entry["youtube_id"])
            slugs.add(entry["slug"])
            added += 1
            print("added:", entry["slug"])
    data.sort(key=lambda d: d["published"])
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print(f"{added} added, {len(data)} Shorts in total")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
