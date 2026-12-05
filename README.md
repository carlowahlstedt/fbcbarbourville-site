# First Baptist Church Barbourville — website

Static website for [fbcbarbourville.com](https://www.fbcbarbourville.com), moved off Squarespace.
It is plain HTML and CSS with a small Python build script (standard library only, nothing to install).
It's hosted for free on GitHub Pages.

## What the site does (and doesn't do)

The site only displays information. It doesn't store anything and has no forms, store or logins of its own.
Everything interactive is handled by outside services the site links to or embeds:

| Feature | Handled by |
|---|---|
| Giving | Church Center (Planning Center) — `fbcbarbourville.churchcenter.com/giving` |
| Contact, Plan Your Visit, Baptism forms | Church Center forms |
| Groups | Church Center groups |
| Calendar | Church Center calendar embed (events are managed in Planning Center) |
| Sermons / livestream | YouTube, Facebook, Spotify, Apple Podcasts |
| Upward registration | registration.upward.org |
| Map | Google Maps embed |

## Editing content

- Page content lives in `src/pages/*.html`. Each file starts with a `---` block holding the page title and description.
- The header, menu and footer appear on every page and live in **one** file: `src/layout.html`.
- Styles: `assets/css/site.css`. Images: `assets/img/`. Videos: `assets/video/`.
- Internal links are written as `/about-us`, `/watch`, and so on.

Commit to `main` and GitHub Actions rebuilds and publishes the site in about a minute.

## Previewing locally

```sh
python3 build.py --preview       # writes dist/ with links that work from disk
python3 -m http.server -d dist 8000
# open http://localhost:8000
```

`python3 build.py` (no flag) is the production build, with clean URLs like `/about-us`.
The deploy workflow passes `BASE_PATH` from GitHub Pages, so links work both at
`carlowahlstedt.github.io/fbcbarbourville-site/` and, once it's set, at the custom domain (where the base path is empty).

## Old Squarespace addresses

`build.py` writes redirect pages so old links keep working:
`/home`, `/whoweare`, `/upward`, `/upward-sports-2024`, `/upward-sports-2024-1`, `/blog`, `/news`.
(`/blog` and `/news` were unused Squarespace template filler.)

## One-time setup / going live

1. In the GitHub repo: **Settings → Pages → Source: GitHub Actions**.
2. Check the site at the `*.github.io` address GitHub shows.
3. **Settings → Pages → Custom domain**: enter `www.fbcbarbourville.com`.
4. At the domain's DNS provider:
   - `www` → CNAME → `<github-username>.github.io`
   - apex `fbcbarbourville.com` → A records `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - **Leave any MX / email records alone.**
5. Once DNS resolves, tick **Enforce HTTPS**.
6. Only after the new site is confirmed working: cancel the Squarespace website plan.
   If the domain is registered *through* Squarespace, transfer it (or keep paying for the domain only) before cancelling.
