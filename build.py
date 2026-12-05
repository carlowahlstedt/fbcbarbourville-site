#!/usr/bin/env python3
"""Build the static site into ./dist using only the Python standard library.

Each file in src/pages/ starts with a small header block:

    ---
    title: Page title shown in the browser tab
    description: Text for search engines and link previews
    nav: about-us            (optional: which nav item to highlight)
    ---
    <section>...page HTML...</section>

That HTML is placed inside src/layout.html (the shared header, navigation and
footer), so the header and footer only ever need to be edited in one place.

Usage:
    python3 build.py              # production build (clean URLs like /about-us)
    python3 build.py --preview    # links point at about-us.html, so the dist
                                  # folder works when opened from disk
"""
import html
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
DIST = os.path.join(ROOT, "dist")
SITE_URL = "https://www.fbcbarbourville.com"
PREVIEW = "--preview" in sys.argv
# Set by the deploy workflow from GitHub Pages: "/fbcbarbourville-site" while the
# site lives at <user>.github.io/fbcbarbourville-site, empty once the custom domain is on.
BASE = os.environ.get("BASE_PATH", "").rstrip("/")

# Old Squarespace addresses that should keep working after the move.
REDIRECTS = {
    "home": "/",
    "whoweare": "/about-us",
    "upward": "/upward-sports",
    "upward-sports-2024": "/upward-sports",
    "upward-sports-2024-1": "/upward-sports",
    # Squarespace template filler pages (never linked from the menu).
    "blog": "/",
    "news": "/",
}


def href(path):
    """Turn a site path like '/about-us' into the link used in the output."""
    if not path.startswith("/") or path.startswith("//"):
        return path
    if not PREVIEW:
        return BASE + path
    page, _, frag = path[1:].partition("#")
    if "." in page.rsplit("/", 1)[-1]:  # a file such as /assets/css/site.css
        return path[1:]
    page = page or "index"
    return page + ".html" + ("#" + frag if frag else "")


def parse(text):
    meta = {}
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise ValueError("page is missing its --- header block")
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, text[m.end():]


def rewrite_links(body):
    # Internal links/assets are written as href="/x" or src="/x" in the source.
    return re.sub(
        r'(href|src|poster)="(/[^"]*)"',
        lambda m: f'{m.group(1)}="{href(m.group(2))}"',
        body,
    )


def build():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(DIST, "assets"))
    shutil.copy(os.path.join(ROOT, "favicon.ico"), DIST)
    layout = open(os.path.join(SRC, "layout.html"), encoding="utf-8").read()

    sitemap = []
    for name in sorted(os.listdir(os.path.join(SRC, "pages"))):
        if not name.endswith(".html"):
            continue
        slug = name[:-5]
        meta, body = parse(open(os.path.join(SRC, "pages", name), encoding="utf-8").read())
        path = "/" if slug == "index" else "/" + slug
        out = layout
        replacements = {
            "{{title}}": html.escape(meta.get("title", "FBCBarbourville")),
            "{{description}}": html.escape(meta.get("description", "")),
            "{{canonical}}": SITE_URL + path,
            "{{content}}": body,
        }
        for k, v in replacements.items():
            out = out.replace(k, v)
        nav = meta.get("nav", slug)
        out = out.replace(f'data-nav="{nav}"', f'data-nav="{nav}" aria-current="page"')
        out = rewrite_links(out)
        with open(os.path.join(DIST, name), "w", encoding="utf-8") as f:
            f.write(out)
        if slug != "404":
            sitemap.append(SITE_URL + path)

    for old, new in REDIRECTS.items():
        target = href(new)
        with open(os.path.join(DIST, old + ".html"), "w", encoding="utf-8") as f:
            f.write(
                "<!doctype html><meta charset=utf-8><title>Redirecting…</title>"
                f'<link rel=canonical href="{SITE_URL}{new}">'
                f'<meta http-equiv=refresh content="0; url={target}">'
                f'<p><a href="{target}">This page has moved.</a></p>'
            )

    with open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for url in sitemap:
            f.write(f"  <url><loc>{url}</loc></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(DIST, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    # Tell GitHub Pages not to run Jekyll over the output.
    open(os.path.join(DIST, ".nojekyll"), "w").close()
    print(f"Built {len(sitemap)} pages and {len(REDIRECTS)} redirects into dist/"
          + (" (preview links)" if PREVIEW else f" (base path '{BASE}')" if BASE else ""))


if __name__ == "__main__":
    build()
