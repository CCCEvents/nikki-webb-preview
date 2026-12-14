#!/usr/bin/env python3
"""Builds Nikki Lee's site from the files in content/ into an output folder (default _site/).

    python3 tools/build_site.py            # writes _site/
    python3 tools/build_site.py --out dir  # writes somewhere else
    python3 tools/build_site.py --no-pdf   # skip regenerating the CV PDF

What it does
  1. Reads content/*.yml (the files Pages CMS edits) and writes the eight HTML pages.
  2. Copies the fixed files: style.css, site.js, fonts/, images/.
  3. Makes nikki-lee-cv.pdf from the finished cv.html with headless Chrome/Chromium (the page's own
     print layout). If no browser is found or it fails, the committed documents/nikki-lee-cv.pdf is
     used instead and a warning is printed.

Needs Python 3 and PyYAML. The output goes to GitHub Pages by .github/workflows/pages.yml.
"""
import argparse
import hashlib
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

import yaml

REPO = Path(__file__).resolve().parent.parent
CONTENT = REPO / "content"

# Filter buttons on the Artwork page. Keep in step with the Section choices in .pages.yml.
SECTIONS = ["Sculpture", "Textiles", "Installation", "Experimental"]


# ------------------------------------------------------------------ helpers
def load(name):
    path = CONTENT / name
    if not path.exists():
        sys.exit(f"Missing content file: content/{name}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        sys.exit(f"content/{name} should be a set of named values")
    return data


def s(d, key, default=""):
    """Text value from a content dict (missing or empty gives default)."""
    v = d.get(key)
    return default if v is None else str(v).strip()


def items(d, key):
    """List value from a content dict (missing or empty gives [])."""
    v = d.get(key)
    return [x for x in v if x is not None] if isinstance(v, list) else []


def e(text):
    """Escape text for use between tags."""
    return html.escape(str(text), quote=False)


def a(text):
    """Escape text for use inside a quoted attribute."""
    return html.escape(str(text), quote=True)


def path(p):
    """Image or file path from the CMS: site-relative, URL-safe."""
    p = str(p).strip().lstrip("/")
    return quote(p, safe="/%")


def paras(text, cls=""):
    """Text with blank lines between paragraphs -> <p> elements."""
    c = f' class="{cls}"' if cls else ""
    chunks = [c_.strip() for c_ in re.split(r"\n\s*\n", str(text or "").strip()) if c_.strip()]
    return "\n".join(f"<p{c}>{e(x)}</p>" for x in chunks)


def pic(src, alt, extra_class="", extras=None):
    """Image slot: shows the file if present, otherwise 'Photo coming soon'."""
    classes = ["ph"] + ([extra_class] if extra_class else [])
    extras_html = ""
    if extras:
        thumbs = "\n".join(
            f'      <img src="{path(x)}" alt="{a(alt)} — another view" loading="lazy" onerror="this.remove()">'
            for x in extras
        )
        extras_html = f'\n    <div class="extras">\n{thumbs}\n    </div>'
        classes.append("has-more")
    img = f'<img src="{path(src)}" alt="{a(alt)}" loading="lazy" onerror="this.remove()">\n        ' if src else ""
    return (
        f'<div class="{" ".join(classes)}">\n'
        f"        {img}"
        f'<span class="ph-label">Photo coming soon</span>\n'
        f"      </div>{extras_html}"
    )


def nav_pages():
    """Menu entries, read from the PAGES list in site.js so there is one list only."""
    js = (REPO / "site.js").read_text(encoding="utf-8")
    return re.findall(r'\{\s*file:\s*"([^"]+)",\s*label:\s*"([^"]+)"\s*\}', js)


# ------------------------------------------------------------------ page shell
class Site:
    def __init__(self, out, version):
        self.out = out
        self.ver = version
        self.cfg = load("site.yml")
        self.nav = nav_pages()
        self.written = []

    def page(self, fname, cls, title, body):
        noscript = "".join(f'<li><a href="{f}">{e(l)}</a></li>' for f, l in self.nav)
        footer_text = s(self.cfg, "footer_text")
        footer_note = s(self.cfg, "footer_note")
        badge = s(self.cfg, "draft_badge")
        foot_line1 = f'<span class="hand">Nikki Lee</span>' + (f" · {e(footer_text)}" if footer_text else "")
        foot = foot_line1 + (f"<br>\n  {e(footer_note)}" if footer_note else "")
        badge_html = f'<div class="draft-badge">{e(badge)}</div>\n' if badge else ""
        doc = f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light only">
<meta name="theme-color" content="#ffffff">
<meta name="robots" content="noindex, nofollow">
<title>{e(title)} — Nikki Lee</title>
<link rel="stylesheet" href="style.css?v={self.ver}">
</head>
<body class="page-{cls}">

<header class="site-head">
  <a class="logo" href="index.html">Nikki <span>Lee</span></a>
  <noscript><nav class="menu"><ul>{noscript}</ul></nav></noscript>
</header>

<main>
{body}
</main>

<footer class="site-foot">
  {foot}
</footer>

{badge_html}<script src="site.js?v={self.ver}" defer></script>
</body>
</html>
'''
        (self.out / fname).write_text(doc, encoding="utf-8")
        self.written.append(fname)


# ------------------------------------------------------------------ pages
def home(site):
    d = load("home.yml")
    cards = "\n".join(
        f'      <a class="card" href="artwork.html" style="text-decoration:none;color:inherit">'
        f'{pic(s(c, "image"), s(c, "title"))}<h3>{e(s(c, "title"))}</h3></a>'
        for c in items(d, "featured")
    )
    themes = "".join(f"<li>{e(t)}</li>" for t in items(d, "themes"))
    hero_img = s(d, "hero_image")
    hero_img_html = (
        f'<img src="{path(hero_img)}" alt="{a(s(d, "hero_image_description"))}" onerror="this.remove()">\n    ' if hero_img else ""
    )
    site.page("index.html", "home", "Home", f'''
<section class="hero-image">
  <div class="ph">
    {hero_img_html}<span class="ph-label">Photo coming soon</span>
  </div>
</section>

<section>
  <div class="wrap hero">
  <div>
    <p class="note">{e(s(d, "intro_note"))}</p>
    <h1>{e(s(d, "name"))}</h1>
    <p class="lead">{e(s(d, "lead"))}</p>
    <p>{e(s(d, "intro"))}</p>
    <ul class="themes">
      {themes}
    </ul>
    <a class="btn" href="artwork.html">{e(s(d, "button_label"))}</a>
  </div>
  </div>
</section>

<section class="band">
  <div class="wrap two-col">
    <div>
      <p class="note">{e(s(d, "statement_note"))}</p>
      <h2>{e(s(d, "statement_heading"))}</h2>
    </div>
    <div>
      {paras(s(d, "statement_text"))}
      <a href="about.html">{e(s(d, "statement_link_label"))}</a>
    </div>
  </div>
</section>

<section>
  <div class="wrap featured">
    <p class="note">{e(s(d, "featured_note"))}</p>
    <div class="cards">
{cards}
    </div>
  </div>
</section>
''')


def photo_cards(photos, cat):
    """Photos without a section: Recent work and Work in progress."""
    out = []
    for p in photos:
        title, cap = s(p, "title"), s(p, "caption")
        out.append(
            f'    <article class="work pic-group recent" data-cat="{cat}">\n'
            f'      {pic(s(p, "image"), s(p, "description"))}'
            + (f"\n      <h3>{e(title)}</h3>" if title else "")
            + (f"\n      <p>{e(cap)}</p>" if cap else "")
            + "\n    </article>"
        )
    return "\n".join(out)


def work(w):
    title, cat = s(w, "title"), s(w, "section")
    if cat not in SECTIONS:
        print(f'warning: artwork "{title}" has section "{cat}", which has no filter button', file=sys.stderr)
    src, video = s(w, "image"), s(w, "video")
    if video:
        img_attr = f' poster="{path(src)}"' if src else ""
        media = f'''<div class="ph work-video">
        <video src="{path(video)}"{img_attr} controls playsinline muted preload="metadata"></video>
        <span class="ph-label">Photo coming soon</span>
      </div>'''
    else:
        media = pic(src, title, "", [str(x) for x in items(w, "more_images")])
    cap, note = s(w, "caption"), s(w, "note")
    return (
        f'    <article class="work pic-group" data-cat="{a(cat)}">\n'
        f"      {media}\n"
        f"      <h3>{e(title)}</h3>\n"
        f'      <p class="meta">{e(cat)}</p>'
        + (f"\n      <p>{e(cap)}</p>" if cap else "")
        + (f'<p class="muted">{e(note)}</p>' if note else "")
        + "\n    </article>"
    )


def artwork(site):
    d = load("artwork.yml")
    groups = ""
    for g in items(d, "work_in_progress_groups"):
        groups += (
            f'\n    <h3 class="wip-subhead">{e(s(g, "heading"))}</h3>\n'
            f'    <div class="works recent-works wip-works wip-projections">\n'
            f'{photo_cards(items(g, "photos"), "wip")}\n    </div>\n'
        )
    buttons = '<button class="on" data-filter="all">All</button>\n' + "\n".join(
        f'      <button data-filter="{a(x)}">{e(x)}</button>' for x in SECTIONS
    )
    works = "\n".join(work(w) for w in items(d, "artworks"))
    site.page("artwork.html", "artwork", "Artwork", f'''
<section>
  <div class="wrap">
    <p class="note">{e(s(d, "page_note"))}</p>
    <h1>{e(s(d, "title"))}</h1>
    <p class="lead">{e(s(d, "lead"))}</p>

    <h2 class="recent-head">{e(s(d, "recent_work_heading"))}</h2>
    <div class="works recent-works">
{photo_cards(items(d, "recent_work"), "recent")}
    </div>

    <h2 class="recent-head">{e(s(d, "work_in_progress_heading"))}</h2>
    <div class="works recent-works wip-works">
{photo_cards(items(d, "work_in_progress"), "wip")}
    </div>
{groups}
    <div class="filters">
      {buttons}
    </div>

    <div class="works">
{works}
    </div>
  </div>
</section>
''')


def projects(site):
    d = load("projects.yml")
    cards = []
    for p in items(d, "projects"):
        title, status, text, note = s(p, "title"), s(p, "status"), s(p, "text"), s(p, "note")
        cards.append(
            f'''      <article class="card pic-group">
        {pic(s(p, "image"), title, "tall")}
        <h3>{e(title)}</h3>'''
            + (f'\n        <p class="meta">{e(status)}</p>' if status else "")
            + (f"\n        <p>{e(text)}</p>" if text else "")
            + (f'\n        <p class="muted">{e(note)}</p>' if note else "")
            + "\n      </article>"
        )
    site.page("projects.html", "projects", "Projects", f'''
<section>
  <div class="wrap">
    <p class="note">{e(s(d, "page_note"))}</p>
    <h1>{e(s(d, "title"))}</h1>
    <div class="cards" style="margin-top:2.5rem">

{chr(10).join(cards)}
    </div>
  </div>
</section>
''')


def workshops(site):
    d = load("workshops.yml")
    details = paras(s(d, "details")) or '<div class="soon">Workshop details to come</div>'
    site.page("workshops.html", "workshops", "Workshops", f'''
<section>
  <div class="wrap two-col">
    <div>
      <p class="note">{e(s(d, "page_note"))}</p>
      <h1>{e(s(d, "title"))}</h1>
      <p class="lead">{e(s(d, "lead"))}</p>
    </div>
    <div class="offset">
      {details}
      {pic(s(d, "image"), s(d, "image_description"), "wide")}
    </div>
  </div>
</section>
''')


def other_work(site):
    d = load("other-work.yml")
    making = paras(s(d, "making_text")) or '<div class="soon">Text about other practical creative skills to come</div>'
    site.page("other-work.html", "other", "Other creative work", f'''
<section>
  <div class="wrap two-col">
    <div>
      <p class="note">{e(s(d, "page_note"))}</p>
      <h1>{e(s(d, "title"))}</h1>
    </div>
    <div class="offset">
      <h2>{e(s(d, "gardening_heading"))}</h2>
      {paras(s(d, "gardening_text"))}
      {pic(s(d, "gardening_image"), s(d, "gardening_image_description"), "wide")}
      <h2 style="margin-top:2.5rem">{e(s(d, "making_heading"))}</h2>
      {making}
    </div>
  </div>
</section>
''')


def about(site):
    d = load("about.yml")
    site.page("about.html", "about", "About", f'''
<section>
  <div class="wrap two-col about-intro">
    <div>
      <p class="note">{e(s(d, "page_note"))}</p>
      <h1>{e(s(d, "title"))}</h1>
      {pic(s(d, "portrait"), s(d, "portrait_description"), "tall")}
    </div>
    <div class="offset about-text">
      <h2 class="about-name">{e(s(d, "name"))}</h2>
      <p class="about-role">{e(s(d, "role"))}</p>
      <p class="lead about-lead">{e(s(d, "lead"))}</p>
      {paras(s(d, "text"))}
    </div>
  </div>
</section>
''')


def contact(site):
    d = load("contact.yml")
    email, insta = s(d, "email"), s(d, "instagram")
    lines = []
    if email:
        lines.append(f'<p><a href="mailto:{a(email)}">{e(email)}</a></p>')
    if insta:
        url = insta if insta.startswith("http") else "https://www.instagram.com/" + insta.lstrip("@").strip("/") + "/"
        lines.append(f'<p><a href="{a(url)}" rel="noopener">Instagram</a></p>')
    if not lines:
        lines.append('<div class="soon" style="margin-top:1.5rem">Contact details coming soon</div>')
    loc = s(d, "location")
    site.page("contact.html", "contact", "Contact", f'''
<section>
  <div class="wrap two-col">
    <div>
      <p class="note">{e(s(d, "page_note"))}</p>
      <h1>{e(s(d, "title"))}</h1>
    </div>
    <div class="offset">
      {paras(s(d, "intro"))}
      {f'<p class="muted">{e(loc)}</p>' if loc else ""}
      {chr(10).join("      " + x if i else x for i, x in enumerate(lines))}
    </div>
  </div>
</section>
''')


def cv_entry(en):
    when, title, place, desc = (s(en, k) for k in ("when", "title", "place", "description"))
    bullets = items(en, "bullets")
    if title:
        dd = f'<span class="cv-item">{e(title)}</span>'
        if place:
            dd += f'<span class="cv-where">{e(place)}</span>'
    else:
        dd = e(place)
    if desc:
        dd += f"<p>{e(desc)}</p>"
    if bullets:
        dd += '<ul class="cv-plain cv-sub">' + "".join(f"<li>{e(b)}</li>" for b in bullets) + "</ul>"
    return f'          <div class="cv-row"><dt>{e(when)}</dt><dd>{dd}</dd></div>'


def cv_section(sec):
    body = ""
    if s(sec, "text"):
        body += paras(s(sec, "text")) + "\n"
    entries = items(sec, "entries")
    if entries:
        long = any(s(x, "description") or items(x, "bullets") for x in entries)
        cls = "cv-list cv-projects" if long else "cv-list"
        body += f'<dl class="{cls}">\n' + "\n".join(cv_entry(x) for x in entries) + "\n        </dl>\n"
    if items(sec, "bullets"):
        body += '<ul class="cv-plain">\n' + "\n".join(f"          <li>{e(b)}</li>" for b in items(sec, "bullets")) + "\n        </ul>\n"
    if items(sec, "skills"):
        body += '<ul class="cv-skills">\n' + "\n".join(f"          <li>{e(b)}</li>" for b in items(sec, "skills")) + "\n        </ul>\n"
    return f'''    <section class="cv-sec">
      <h2>{e(s(sec, "heading"))}</h2>
      <div class="cv-body">
        {body.rstrip()}
      </div>
    </section>'''


def cv(site):
    d = load("cv.yml")
    secs = "\n\n".join(cv_section(x) for x in items(d, "sections"))
    site.page("cv.html", "cv", "CV", f'''
<section class="cv">
  <div class="wrap">
    <header class="cv-top">
      <p class="note">{e(s(d, "page_note"))}</p>
      <h1>{e(s(d, "name"))}</h1>
      <p class="cv-role">{e(s(d, "role"))}</p>
      <p class="cv-disc">{e(s(d, "disciplines"))}</p>
<p class="cv-download"><a href="nikki-lee-cv.pdf" download>{e(s(d, "download_label"))}</a></p>
    </header>

{secs}
  </div>
</section>
''')


# ------------------------------------------------------------------ files and PDF
def find_browser():
    for cand in (os.environ.get("CHROME"), "google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if cand and shutil.which(cand):
            return shutil.which(cand)
    return None


def make_pdf(out):
    target = out / "nikki-lee-cv.pdf"
    fallback = REPO / "documents" / "nikki-lee-cv.pdf"
    browser = find_browser()
    if browser:
        cmd = [browser, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
               f"--print-to-pdf={target}", (out / "cv.html").as_uri()]
        try:
            subprocess.run(cmd, check=True, timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if target.exists() and target.read_bytes()[:4] == b"%PDF":
                print("CV PDF made from the CV page")
                return
        except (subprocess.SubprocessError, OSError) as err:
            print(f"warning: could not make the CV PDF ({err})", file=sys.stderr)
    else:
        print("warning: no Chrome/Chromium found", file=sys.stderr)
    if fallback.exists():
        shutil.copyfile(fallback, target)
        print("warning: used the saved PDF documents/nikki-lee-cv.pdf, so it may be out of date with the CV page", file=sys.stderr)
    else:
        sys.exit("No CV PDF could be made and there is no saved copy")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(REPO / "_site"))
    ap.add_argument("--no-pdf", action="store_true")
    args = ap.parse_args()
    out = Path(args.out).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    # Cache-busting number for style.css and site.js: changes by itself when either file changes.
    # CACHE_VERSION overrides it.
    h = hashlib.sha1()
    for f in ("style.css", "site.js"):
        h.update((REPO / f).read_bytes())
    ver = os.environ.get("CACHE_VERSION") or h.hexdigest()[:10]

    site = Site(out, ver)
    for fn in (home, artwork, projects, workshops, other_work, about, contact, cv):
        fn(site)

    for f in ("style.css", "site.js"):
        shutil.copyfile(REPO / f, out / f)
    for d in ("fonts", "images"):
        shutil.copytree(REPO / d, out / d)
    (out / ".nojekyll").write_text("")
    if not args.no_pdf:
        make_pdf(out)
    else:
        shutil.copyfile(REPO / "documents" / "nikki-lee-cv.pdf", out / "nikki-lee-cv.pdf")
    print(f"built {len(site.written)} pages into {out} (cache version {ver})")


if __name__ == "__main__":
    main()
