# thehowfar.com source

`site/` is the whole live website (static HTML). Netlify publishes it as is (see `netlify.toml`).
It started as a copy of the production deploy of 2 Nov 2026, mirrored on 11 Dec 2026.

## Shorts section

- `content/shorts.json`: one entry per How Far Short that has gone live on YouTube (from Buffer).
- `tools/add_short.py POSTS.json`: adds sent YouTube posts, as Buffer's `get_post` returns them. Skips ones already there.
- `tools/build_shorts.py`: rebuilds `site/shorts/`, the Shorts link in the menus, the latest three on the home page, `sitemap.xml` and `rss.xml`. Safe to run again and again.

To add new Shorts by hand:

```
python3 tools/add_short.py /path/to/buffer_posts.json
python3 tools/build_shorts.py
git add content site && git commit -m "Add new Shorts" && git push
```

Only Shorts posted from 21 Nov 2026 on (the current animated series) are listed. The older October and
early November videos are left out on purpose.

The text on each page is the approved YouTube caption, word for word, minus the follow line and hashtags.
