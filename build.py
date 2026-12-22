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
import re

ROOT = pathlib.Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "books.json"

YEAR = 2026

# "Why These Guides" — the three promises shown on the hub.
WHY = [
    (
        "Checked Against Real Rules",
        "Every rule, fee and deadline is checked against the official source and dated on the page. "
        "Where things change, the guide tells you exactly where to confirm.",
    ),
    (
        "Step-by-Step Paperwork",
        "Each book takes one part of life in Korea and walks through it in the order things actually happen: "
        "what to check, what to bring, what to do on the day, and what to do when it goes wrong.",
    ),
    (
        "One New Guide Weekly",
        "A new title joins the shelf every week — housing, residence card, banking, phone, health insurance — "
        "short, plain-spoken, and written for people arriving from abroad.",
    ),
]

APPENDIX_RE = re.compile(r"^Appendix\s+([A-Z])\.\s*(.+)$")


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
<meta name="theme-color" content="#143328">
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{rel}assets/fonts/source-serif-4-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{rel}assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{rel}assets/style.css">
{chr(10).join(og)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{rel}index.html">LarkNote <span class="brand-light">Guides</span></a>
    <nav class="site-nav" aria-label="Site">
      <a href="{rel}index.html#books">Books</a>
      <a href="{rel}index.html#coming-next"><span class="nav-long">Coming Next</span><span class="nav-short">Next</span></a>
      <a href="{rel}index.html#about">About</a>
    </nav>
  </div>
</header>
"""


def footer(site: dict, rel: str) -> str:
    return f"""<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <p class="footer-logo">LarkNote <span>Guides</span></p>
      <p class="footer-blurb">Practical English eBooks for living in Korea — written by LarkNote, a Korean magazine about everyday policy, money and life.</p>
    </div>
    <nav class="footer-col" aria-label="Footer">
      <p class="footer-head">Browse</p>
      <a href="{rel}index.html#books">Books</a>
      <a href="{rel}index.html#coming-next">Coming Next</a>
      <a href="{rel}index.html#about">About</a>
    </nav>
    <div class="footer-col">
      <p class="footer-head">Contact</p>
      <a href="mailto:{ea(site['email'])}">{e(site['email'])}</a>
      <a href="{ea(site['magazine_url'])}">Korean magazine · larknote.kr</a>
    </div>
  </div>
  <div class="wrap footer-base">
    <p>© {YEAR} {e(site['name'])}. Rules in each guide are checked and dated on its publication page.</p>
  </div>
</footer>
</body>
</html>
"""


def book_3d(book: dict, href: str, rel: str, *, extra_class: str = "") -> str:
    cls = f"book-3d {extra_class}".strip()
    return f"""<a class="{ea(cls)}" href="{ea(href)}" aria-label="View {ea(book['title'])}">
          <img src="{rel}{ea(book['cover'])}" alt="Cover of {ea(book['title'])} by {ea(book['author'])}" width="1000" height="1600">
        </a>"""


def render_coming_cards(upcoming: list[dict], start_number: int) -> str:
    cards = []
    for i, item in enumerate(upcoming[:3]):
        cards.append(f"""      <li class="shelf-card">
        <div class="shelf-card-top">
          <span class="shelf-num">{start_number + i:02d}</span>
          <span class="shelf-cat">{e(item.get('category', 'Guide'))}</span>
        </div>
        <h3>{e(item['title'])}</h3>
        <p>{e(item.get('line', ''))}</p>
        <p class="shelf-status">Coming soon</p>
      </li>""")
    return "\n".join(cards)


def render_book_row(book: dict, number: int) -> str:
    bid = book["id"]
    return f"""    <article class="book-row" id="{ea(bid)}">
      <a class="book-row-cover" href="books/{ea(bid)}/" aria-label="View {ea(book['title'])}">
        <img src="{ea(book['cover'])}" alt="Cover of {ea(book['title'])} by {ea(book['author'])}" width="1000" height="1600" loading="lazy">
      </a>
      <div class="book-row-info">
        <p class="meta-line"><span class="meta-accent">{e(book['category'])}</span><span class="sep">·</span>Book {number:02d}<span class="sep">·</span>{e(book['format'])}<span class="sep">·</span>{e(book['published'])}</p>
        <h3><a href="books/{ea(bid)}/">{e(book['title'])}</a></h3>
        <p class="book-row-sub">{e(book['cover_line'])}</p>
        <p class="book-row-summary">{e(book['card_summary'])}</p>
        <p class="book-row-price"><strong>{e(book['price'])}</strong> {e(book['format'])} · {e(book['pages'])} pages</p>
        <div class="book-row-actions">
          <a class="link-arrow" href="books/{ea(bid)}/">View Book →</a>
          <a class="btn btn-forest" href="{ea(book['amazon_url'])}" target="_blank" rel="noopener">Buy on Amazon</a>
        </div>
      </div>
    </article>"""


def render_hub(site: dict, books: list[dict], upcoming: list[dict]) -> str:
    count = len(books)
    note = "1 guide" if count == 1 else f"{count} guides"
    title = f"{site['title']} — {site['tagline']} | {site['name']}"
    first_cover = f"{site['url']}/{books[0]['cover']}" if books else None

    latest = books[-1]
    latest_num = count

    # Featured spotlight card (latest book on the shelf).
    quote = latest["about"][0] if latest.get("about") else latest["card_summary"]
    points = "\n".join(
        f'          <li>{e(x)}</li>' for x in latest.get("inside", [])[:3]
    )

    # Earlier books (only shown once the shelf holds more than the spotlight book).
    earlier = ""
    if count > 1:
        rows = "\n".join(render_book_row(b, i + 1) for i, b in enumerate(books[:-1]))
        earlier = f"""
  <section class="section section--paper" id="shelf" aria-labelledby="shelf-heading">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">The Shelf</p>
          <h2 id="shelf-heading">Earlier Guides</h2>
        </div>
        <span class="section-note">{note}</span>
      </div>
{rows}
    </div>
  </section>"""

    upcoming_cards = render_coming_cards(upcoming, count + 1)
    upcoming_block = ""
    if upcoming_cards:
        upcoming_block = f"""
  <section class="upcoming" id="coming-next" aria-labelledby="upcoming-heading">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Coming Next</p>
          <h2 id="upcoming-heading">Upcoming on the Shelf</h2>
        </div>
        <span class="section-note">Not yet published · one new guide each week</span>
      </div>
      <ol class="shelf-list">
{upcoming_cards}
      </ol>
    </div>
  </section>"""

    why_cards = "\n".join(
        f"""      <article class="why-card">
        <span class="why-num" aria-hidden="true">{i + 1:02d}</span>
        <h3>{e(heading)}</h3>
        <p>{e(body)}</p>
      </article>"""
        for i, (heading, body) in enumerate(WHY)
    )

    return head(
        site,
        title=title,
        description=site["description"],
        canonical=f"{site['url']}/",
        rel="",
        og_type="website",
        og_image=first_cover,
    ) + f"""<main id="main">
  <section class="hero" aria-labelledby="hero-heading">
    <div class="hero-shade" aria-hidden="true"></div>
    <div class="wrap hero-grid">
      <div class="hero-copy">
        <p class="hero-kicker"><span class="kicker-rule" aria-hidden="true"></span>Korea Living Guides</p>
        <h1 id="hero-heading">Practical English guides for living in Korea</h1>
        <p class="hero-lede">Short, plain-spoken eBooks for foreigners settling into Korea — housing, paperwork and the everyday systems that decide how smoothly your first months go. Written by LarkNote. A new guide is added every week.</p>
        <div class="hero-actions">
          <a class="btn btn-amber" href="#books">Browse Books</a>
          <a class="btn btn-ghost" href="books/{ea(latest['id'])}/">Read Book {latest_num:02d}</a>
        </div>
        <p class="hero-meta">Kindle eBooks <span>·</span> New guide every week <span>·</span> Checked December 2026</p>
      </div>
      <div class="hero-art">
        <div class="book-scene book-scene--hero">
          {book_3d(latest, f"books/{latest['id']}/", "")}
        </div>
        <p class="shelf-tag"><span>Book {latest_num:02d}</span>{e(latest['title'].split(':')[0])} — {e(latest['price'])}</p>
      </div>
    </div>
  </section>

  <section class="why" aria-labelledby="why-heading">
    <div class="wrap">
      <div class="section-head section-head--rule">
        <div>
          <p class="eyebrow">The LarkNote Approach</p>
          <h2 id="why-heading">Why These Guides</h2>
        </div>
        <span class="section-note">Three promises on every page</span>
      </div>
      <div class="why-grid">
{why_cards}
      </div>
    </div>
  </section>

  <section class="feature" id="books" aria-labelledby="feature-heading">
    <div class="wrap">
      <div class="section-head section-head--warm">
        <div>
          <p class="eyebrow">The Shelf</p>
          <h2 id="feature-heading">Featured Guide</h2>
        </div>
        <span class="section-note">{note} published · new every week</span>
      </div>
      <article class="feature-card">
        <div class="feature-cover">
          <p class="feature-flag">Featured Book <span>·</span> {latest_num:02d}</p>
          <div class="book-scene book-scene--feature">
            {book_3d(latest, f"books/{latest['id']}/", "")}
          </div>
          <p class="feature-cover-meta">{e(latest['format'])} <span>·</span> {e(latest['pages'])} pages <span>·</span> <span class="nowrap">{e(latest['published'])}</span></p>
        </div>
        <div class="feature-copy">
          <p class="eyebrow eyebrow--amber">{e(latest['category'])} <span>·</span> Book {latest_num:02d}</p>
          <h3><a href="books/{ea(latest['id'])}/">{e(latest['title'])}</a></h3>
          <p class="feature-sub">{e(latest['cover_line'])}</p>
          <blockquote class="pull-quote">
            <p>“{e(quote)}”</p>
          </blockquote>
          <ul class="feature-points">
{points}
          </ul>
          <div class="feature-buy">
            <p class="price"><strong>{e(latest['price'])}</strong> <span>{e(latest['format'])}</span></p>
            <div class="feature-actions">
              <a class="btn btn-forest" href="{ea(latest['amazon_url'])}" target="_blank" rel="noopener">Buy on Amazon</a>
              <a class="btn btn-outline" href="books/{ea(latest['id'])}/">View Book →</a>
            </div>
          </div>
        </div>
      </article>
    </div>
  </section>
{upcoming_block}
  <section class="about" id="about" aria-labelledby="about-heading">
    <div class="wrap about-grid">
      <div class="about-head">
        <p class="eyebrow">About the Series</p>
        <h2 id="about-heading">A new guide every week, checked against the rules</h2>
      </div>
      <div class="about-body">
        <p class="about-lead">LarkNote Guides is the English-language eBook shelf of LarkNote, a Korean magazine about everyday policy, money and life.</p>
        <p>One new guide joins the shelf each week. Each book takes a single part of life in Korea — housing, residence card, banking, phone, health insurance — and walks through it in the order things actually happen: what to check, what to bring, what to do on the day, and what to do when it goes wrong.</p>
        <p>Rules change, so every guide states the date its facts were checked and points you to the official office where you can confirm them: your community service center (주민센터), the immigration office, HiKorea, or a qualified professional.</p>
        <p>The series is written for people arriving in Korea from abroad — students, teachers, researchers and workers — who need the practical version, not the brochure. Questions, corrections or a topic you want covered next: <a class="contact" href="mailto:{ea(site['email'])}">{e(site['email'])}</a>.</p>
      </div>
    </div>
  </section>
{earlier}
</main>
""" + footer(site, "")


def render_book_page(site: dict, book: dict, number: int, upcoming: list[dict]) -> str:
    bid = book["id"]
    rel = "../../"
    canonical = f"{site['url']}/books/{bid}/"
    title = f"{book['title']} — {site['name']}"
    description = book["card_summary"]

    inside_cards = "\n".join(
        f"""        <li class="takeaway">
          <span class="takeaway-num" aria-hidden="true">{i + 1:02d}</span>
          <p>{e(x)}</p>
        </li>"""
        for i, x in enumerate(book["inside"])
    )

    chapters = [c for c in book["contents"] if not c.startswith("Appendix")]
    appendices = [c for c in book["contents"] if c.startswith("Appendix")]

    toc_rows = "\n".join(
        f"""          <li class="toc-row"><span class="toc-num">{i + 1:02d}</span><span class="toc-title">{e(c)}</span></li>"""
        for i, c in enumerate(chapters)
    )

    appendix_rows = []
    for i, c in enumerate(appendices):
        m = APPENDIX_RE.match(c)
        letter, label = (m.group(1), m.group(2)) if m else (chr(65 + i), c)
        appendix_rows.append(
            f"""          <li class="toc-row"><span class="toc-num">{e(letter)}</span><span class="toc-title">{e(label)}</span></li>"""
        )
    appendix_block = ""
    if appendix_rows:
        appendix_block = f"""
          <li class="toc-group-label" aria-hidden="true">Appendices</li>
{chr(10).join(appendix_rows)}"""

    n_ch = len(chapters)
    n_ap = len(appendices)
    toc_summary = f"{n_ch} Chapters" + (f" · {n_ap} Appendices" if n_ap else "")

    next_item = upcoming[0] if upcoming else None
    next_label = f"Coming Next · Book {number + 1:02d}"
    next_title = next_item["title"] if next_item else "The Next Guide in the Series"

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
  <section class="detail-hero" aria-labelledby="book-heading">
    <div class="detail-hero-left">
      <div class="detail-hero-inner">
        <a class="back-link back-link--light" href="{rel}index.html">← Back to All Guides</a>
        <div class="book-scene book-scene--detail">
          {book_3d(book, f"{rel}index.html#books", rel)}
        </div>
      </div>
    </div>
    <div class="detail-hero-right">
      <div class="detail-hero-inner">
        <p class="kicker"><span class="kicker-rule kicker-rule--dark" aria-hidden="true"></span>Korea Living Guides <span class="sep">·</span> Book {number:02d} <span class="sep">·</span> {e(book['category'])}</p>
        <h1 id="book-heading">{e(book['title'])}</h1>
        <p class="detail-sub">{e(book['subtitle'])}</p>
        <p class="byline">by <strong>{e(book['author'])}</strong> <span class="sep">·</span> Published {e(book['published'])}</p>

        <div class="buy-block" id="buy">
          <div class="buy-row">
            <p class="buy-price"><strong>{e(book['price'])}</strong><span>{e(book['format'])} <span class="sep">·</span> {e(book['pages'])} pages</span></p>
            <a class="btn btn-forest btn-lg" href="{ea(book['amazon_url'])}" target="_blank" rel="noopener">Buy on Amazon — {e(book['price'])}</a>
          </div>
          <p class="buy-note">Sold by {e(book['sold_by'])} <span class="sep">·</span> Read on the free Kindle app for iOS, Android, Mac and PC.</p>
        </div>

        <dl class="facts">
          <div><dt>Format</dt><dd>{e(book['format'])}</dd></div>
          <div><dt>Published</dt><dd>{e(book['published'])}</dd></div>
          <div><dt>Print length</dt><dd>{e(book['pages'])} pages</dd></div>
          <div><dt>Language</dt><dd>{e(book['language'])}</dd></div>
          <div><dt>File size</dt><dd>{e(book['file_size'])}</dd></div>
          <div><dt>ASIN</dt><dd><span class="mono">{e(book['asin'])}</span></dd></div>
        </dl>
      </div>
    </div>
  </section>

  <section class="book-about" aria-labelledby="about-book-heading">
    <div class="wrap editorial">
      <div class="editorial-label">
        <p class="eyebrow">About the Book</p>
        <p class="editorial-note">One decision, covered properly — renting your first home in Korea.</p>
      </div>
      <div class="editorial-body">
        <h2 id="about-book-heading" class="visually-hidden">About This Book</h2>
        <p class="lead">{e(book['about'][0])}</p>
{chr(10).join(f'        <p>{e(p)}</p>' for p in book['about'][1:])}
      </div>
    </div>
  </section>

  <section class="takeaways" aria-labelledby="takeaways-heading">
    <div class="wrap">
      <div class="section-head section-head--warm">
        <div>
          <p class="eyebrow">Look Inside</p>
          <h2 id="takeaways-heading">Key Takeaways</h2>
        </div>
        <span class="section-note">{len(book['inside'])} things this book settles</span>
      </div>
      <ol class="takeaway-grid">
{inside_cards}
      </ol>
    </div>
  </section>

  <section class="contents" aria-labelledby="contents-heading">
    <div class="wrap">
      <div class="section-head">
        <div>
          <p class="eyebrow">Contents</p>
          <h2 id="contents-heading">{e(toc_summary)}</h2>
        </div>
        <span class="section-note">{e(book['pages'])} pages <span class="sep">·</span> {e(book['format'])}</span>
      </div>
      <ol class="toc-grid">
{toc_rows}{appendix_block}
      </ol>
    </div>
  </section>

  <section class="audience" aria-labelledby="audience-heading">
    <div class="wrap editorial">
      <div class="editorial-label">
        <p class="eyebrow">Who It’s For</p>
      </div>
      <div class="editorial-body">
        <h2 id="audience-heading" class="visually-hidden">Who This Book Is For</h2>
        <p class="lead lead--sm">{e(book['audience'])}</p>
      </div>
    </div>
  </section>

  <section class="next-band" aria-labelledby="next-heading">
    <div class="wrap next-inner">
      <div>
        <p class="next-label">{e(next_label)}</p>
        <h2 id="next-heading">{e(next_title)}</h2>
        <p class="next-text">{e(book['next'])}</p>
      </div>
      <div class="next-actions">
        <a class="btn btn-amber" href="{rel}index.html#coming-next">See the Shelf →</a>
      </div>
    </div>
  </section>

  <div class="wrap bottom-nav">
    <a class="back-link" href="{rel}index.html">← Back to All Guides</a>
    <a class="back-link back-link--right" href="{rel}index.html#books">All Books on the Shelf</a>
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
    published_ids = {b["id"] for b in books}
    upcoming = [u for u in data.get("upcoming", []) if u.get("id") not in published_ids]

    (ROOT / "index.html").write_text(render_hub(site, books, upcoming), encoding="utf-8")
    for i, book in enumerate(books):
        out_dir = ROOT / "books" / book["id"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            render_book_page(site, book, i + 1, upcoming), encoding="utf-8"
        )
    (ROOT / "sitemap.xml").write_text(render_sitemap(site, books), encoding="utf-8")
    print(f"Built hub + {len(books)} book page(s).")


if __name__ == "__main__":
    main()
