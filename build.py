#!/usr/bin/env python3
"""Build the LarkNote Guides static site.

Reads data/books.json and writes:
  index.html
  books/<id>/index.html   (one landing page per book)
  sitemap.xml

Usage:
  python3 build.py
"""
from __future__ import annotations

import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "books.json"

YEAR = 2026


def e(text: object) -> str:
    """Escape text content."""
    return html.escape(str(text), quote=False)


def ea(text: object) -> str:
    """Escape an attribute value."""
    return html.escape(str(text), quote=True)


def head(site: dict, *, title: str, description: str, canonical: str, rel: str,
         og_type: str = "website", og_image: str | None = None) -> str:
    image = og_image
    og = [
        f'<meta property="og:site_name" content="{ea(site["name"])}">',
        f'<meta property="og:title" content="{ea(title)}">',
        f'<meta property="og:description" content="{ea(description)}">',
        f'<meta property="og:type" content="{ea(og_type)}">',
        f'<meta property="og:url" content="{ea(canonical)}">',
        f'<meta property="og:locale" content="en_US">',
    ]
    if image:
        og.append(f'<meta property="og:image" content="{ea(image)}">')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{ea(description)}">
<link rel="canonical" href="{ea(canonical)}">
<meta name="theme-color" content="#FAF8F4">
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}assets/style.css">
{chr(10).join(og)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="inner">
    <a class="brand" href="{rel}index.html">LarkNote <span class="brand-light">Guides</span></a>
    <nav class="site-nav" aria-label="Site">
      <a href="{rel}index.html#books">Books</a>
      <a href="{rel}index.html#about">About</a>
    </nav>
  </div>
</header>
"""


def footer(site: dict, rel: str) -> str:
    return f"""<footer class="site-footer">
  <div class="inner">
    <div>
      <p>Guides by LarkNote · <a href="mailto:{ea(site['email'])}">{e(site['email'])}</a></p>
      <p class="footer-sub">© {YEAR} {e(site['name'])}. Rules in each guide are checked and dated on its publication page.</p>
    </div>
    <p><a href="{ea(site['magazine_url'])}">Korean magazine: larknote.kr</a></p>
  </div>
</footer>
</body>
</html>
"""


def render_book_row(book: dict, number: int) -> str:
    bid = book["id"]
    return f"""    <article class="book-row" id="{ea(bid)}">
      <a class="book-cover-link" href="books/{ea(bid)}/" aria-label="View {ea(book['title'])}">
        <img src="{ea(book['cover'])}" alt="Cover of {ea(book['title'])} by {ea(book['author'])}" width="1000" height="1600" loading="lazy">
      </a>
      <div class="book-info">
        <p class="book-meta"><span class="cat">{e(book['category'])}</span><span class="sep">·</span>Book {number:02d}<span class="sep">·</span>{e(book['format'])}<span class="sep">·</span>{e(book['published'])}</p>
        <h3><a href="books/{ea(bid)}/">{e(book['title'])}</a></h3>
        <p class="book-sub">{e(book['cover_line'])}</p>
        <p class="book-summary">{e(book['card_summary'])}</p>
        <p class="book-price"><strong>{e(book['price'])}</strong> {e(book['format'])} · {e(book['pages'])} pages</p>
        <div class="book-actions">
          <a class="link-arrow" href="books/{ea(bid)}/">View Book →</a>
          <a class="btn" href="{ea(book['amazon_url'])}" target="_blank" rel="noopener">Buy on Amazon</a>
        </div>
      </div>
    </article>"""


def render_hub(site: dict, books: list[dict]) -> str:
    rows = "\n".join(render_book_row(b, i + 1) for i, b in enumerate(books))
    count = len(books)
    note = "1 guide" if count == 1 else f"{count} guides"
    title = f"{site['title']} — {site['tagline']} | {site['name']}"
    first_cover = f"{site['url']}/{books[0]['cover']}" if books else None
    return head(
        site,
        title=title,
        description=site["description"],
        canonical=f"{site['url']}/",
        rel="",
        og_type="website",
        og_image=first_cover,
    ) + f"""<main id="main">
  <section class="hero wrap">
    <p class="eyebrow">Korea Living Guides</p>
    <h1>Practical English guides for living in Korea</h1>
    <p class="lede">Short, plain-spoken eBooks for foreigners settling into Korea — housing, paperwork and the everyday systems that decide how smoothly your first months go. Written by LarkNote. A new guide is added every week.</p>
    <p class="hero-note">Kindle eBooks · New guide every week</p>
  </section>

  <section class="wrap section" id="books" aria-labelledby="books-heading">
    <div class="section-head">
      <h2 id="books-heading">Books</h2>
      <span class="section-note">{note}</span>
    </div>
{rows}
  </section>

  <section class="wrap" aria-labelledby="weekly-heading">
    <div class="band">
      <h2 id="weekly-heading">New Guide Every Week</h2>
      <div>
        <p>One new guide joins the shelf each week. Each book takes a single part of life in Korea — housing, residence card, banking, phone, health insurance — and walks through it in the order things actually happen: what to check, what to bring, what to do on the day, and what to do when it goes wrong.</p>
        <p>Rules change, so every guide states the date its facts were checked and points you to the official office where you can confirm them: your community service center (주민센터), the immigration office, HiKorea, or a qualified professional.</p>
      </div>
    </div>
  </section>

  <section class="wrap" id="about" aria-labelledby="about-heading">
    <div class="band">
      <h2 id="about-heading">About LarkNote Guides</h2>
      <div>
        <p>LarkNote Guides is the English-language eBook shelf of LarkNote, a Korean magazine about everyday policy, money and life. The series is written for people arriving in Korea from abroad — students, teachers, researchers and workers — who need the practical version, not the brochure.</p>
        <p>Questions, corrections or a topic you want covered next: <a class="contact" href="mailto:{ea(site['email'])}">{e(site['email'])}</a>.</p>
      </div>
    </div>
  </section>
</main>
""" + footer(site, "")


def render_book_page(site: dict, book: dict, number: int) -> str:
    bid = book["id"]
    rel = "../../"
    canonical = f"{site['url']}/books/{bid}/"
    title = f"{book['title']} — {site['name']}"
    description = book["card_summary"]

    inside = "\n".join(f"        <li>{e(x)}</li>" for x in book["inside"])
    chapters = [c for c in book["contents"] if not c.startswith("Appendix")]
    appendices = [c for c in book["contents"] if c.startswith("Appendix")]
    toc = "\n".join(f"        <li>{e(c)}</li>" for c in chapters)
    toc_appendix = ""
    if appendices:
        toc_appendix = '\n      <ul class="toc-plain">\n' + "\n".join(
            f"        <li>{e(c)}</li>" for c in appendices
        ) + "\n      </ul>"

    structured = {
        "@context": "https://schema.org",
        "@type": "Book",
        "name": book["title"],
        "author": {"@type": "Organization", "name": book["author"]},
        "bookFormat": "https://schema.org/EBook",
        "numberOfPages": book["pages"],
        "inLanguage": "en",
        "datePublished": book["published_iso"],
        "description": description,
        "image": f"{site['url']}/{book['cover']}",
        "offers": {
            "@type": "Offer",
            "price": book["price_amount"],
            "priceCurrency": book["currency"],
            "url": book["amazon_url"],
            "availability": "https://schema.org/InStock",
        },
    }

    return head(
        site,
        title=title,
        description=description,
        canonical=canonical,
        rel=rel,
        og_type="article",
        og_image=f"{site['url']}/{book['cover']}",
    ) + f"""<main id="main">
  <div class="wrap back-bar">
    <a class="back-link" href="{rel}index.html">← Back to All Guides</a>
  </div>

  <article>
    <div class="wrap detail-grid">
      <div class="detail-cover">
        <img src="{rel}{ea(book['cover'])}" alt="Cover of {ea(book['title'])} by {ea(book['author'])}" width="1000" height="1600">
      </div>
      <div class="detail-head">
        <p class="eyebrow">Korea Living Guides · Book {number:02d} · {e(book['category'])}</p>
        <h1>{e(book['title'])}</h1>
        <p class="detail-sub">{e(book['subtitle'])}</p>
        <p class="byline">by <strong>{e(book['author'])}</strong></p>

        <div class="buy-block">
          <a class="btn" href="{ea(book['amazon_url'])}" target="_blank" rel="noopener">Buy on Amazon — {e(book['price'])}</a>
          <p class="buy-note">{e(book['format'])} · Sold by {e(book['sold_by'])} · Read on the free Kindle app for iOS, Android, Mac and PC.</p>
        </div>

        <dl class="facts">
          <dt>Format</dt><dd>{e(book['format'])}</dd>
          <dt>Price</dt><dd>{e(book['price'])} ({e(book['currency'])})</dd>
          <dt>Published</dt><dd>{e(book['published'])}</dd>
          <dt>Print length</dt><dd>{e(book['pages'])} pages</dd>
          <dt>Language</dt><dd>{e(book['language'])}</dd>
          <dt>File size</dt><dd>{e(book['file_size'])}</dd>
          <dt>ASIN</dt><dd><span class="mono">{e(book['asin'])}</span></dd>
        </dl>
      </div>
    </div>

    <div class="wrap detail-body">
      <h2>About This Book</h2>
      <p class="lead">{e(book['about'][0])}</p>
{chr(10).join(f'      <p>{e(p)}</p>' for p in book['about'][1:])}

      <h2>What’s Inside</h2>
      <ul class="check-list">
{inside}
      </ul>

      <h2>Contents</h2>
      <ol class="toc">
{toc}
      </ol>{toc_appendix}

      <h2>Who This Book Is For</h2>
      <p>{e(book['audience'])}</p>

      <div class="next-block">
        <p class="next-label">Coming Next in the Series</p>
        <p>{e(book['next'])}</p>
      </div>
    </div>
  </article>

  <div class="wrap bottom-nav">
    <a class="back-link" href="{rel}index.html">← Back to All Guides</a>
  </div>
</main>
<script type="application/ld+json">
{json.dumps(structured, ensure_ascii=False, indent=2)}
</script>
""" + footer(site, rel)


def render_sitemap(site: dict, books: list[dict]) -> str:
    urls = [f"  <url>\n    <loc>{site['url']}/</loc>\n    <lastmod>{max(b['published_iso'] for b in books)}</lastmod>\n  </url>"]
    for b in books:
        urls.append(
            f"  <url>\n    <loc>{site['url']}/books/{b['id']}/</loc>\n    <lastmod>{b['published_iso']}</lastmod>\n  </url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


def main() -> None:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    site = data["site"]
    books = sorted(data["books"], key=lambda b: b.get("published_iso", ""))

    (ROOT / "index.html").write_text(render_hub(site, books), encoding="utf-8")
    for i, book in enumerate(books):
        out_dir = ROOT / "books" / book["id"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(render_book_page(site, book, i + 1), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(render_sitemap(site, books), encoding="utf-8")
    print(f"Built hub + {len(books)} book page(s).")


if __name__ == "__main__":
    main()
