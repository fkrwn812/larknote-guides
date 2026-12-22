# LarkNote Guides — guides.larknote.kr

Practical English eBooks for expats in Korea. A small, static [GitHub Pages](https://pages.github.com/) site — no WordPress, no build service, no hosting fee.

- **Live:** https://guides.larknote.kr (GitHub Pages URL: https://fkrwn812.github.io/larknote-guides/)
- **Repo:** https://github.com/fkrwn812/larknote-guides
- **Korean magazine (separate site, not touched by this repo):** https://larknote.kr

## How it works

| Path | What it is |
|---|---|
| `data/books.json` | **The only file you edit when a new book goes live.** All book facts and copy. |
| `build.py` | Reads `data/books.json` and writes `index.html`, `books/<id>/index.html`, `sitemap.xml`. |
| `assets/style.css` | One stylesheet for the whole site (forest green `#143328`, paper cream `#FAF7F0` / `#F2ECE0`, amber `#D8A12F`, charcoal `#1C1C1C`). |
| `assets/hero-seoul.jpg` | Hub hero photo (Seoul alley with a bookshop window, 1344 × 756 px). |
| `assets/cover-<id>.jpg` | Book covers (JPEG, 1000 × 1600 px, ~130 KB). |
| `index.html` | Hub page — generated. Do not edit by hand. |
| `books/<id>/index.html` | Book landing page — generated. Do not edit by hand. |
| `CNAME` | `guides.larknote.kr` — needed for the custom subdomain. Do not change. |
| `robots.txt`, `sitemap.xml` | Search-engine files. |

## Adding a book (every week, ~5 minutes)

1. **Save the cover** as `assets/cover-<id>.jpg` (1000 × 1600 px JPEG, e.g. `assets/cover-housing-contracts.jpg`). Keep `<id>` lowercase-with-hyphens; it becomes the page folder `books/<id>/`.

2. **Add one object to `books` in `data/books.json`** (copy the first book as a template and change the values):

   ```json
   {
     "id": "housing-contracts",
     "cover": "assets/cover-housing-contracts.jpg",
     "category": "Housing",
     "title": "Full title as listed on Amazon: Subtitle",
     "subtitle": "Full subtitle line from the Amazon listing",
     "cover_line": "Short line printed under the title on the cover",
     "author": "Larknote",
     "format": "Kindle Edition",
     "sold_by": "Amazon.com Services LLC",
     "price": "$4.99",
     "price_amount": "4.99",
     "currency": "USD",
     "published": "December 29, 2026",
     "published_iso": "2026-12-29",
     "pages": 42,
     "language": "English",
     "file_size": "182 KB",
     "asin": "B0XXXXXXXX",
     "amazon_url": "https://www.amazon.com/dp/B0XXXXXXXX",
     "card_summary": "2–3 sentences for the hub card.",
     "about": ["Opening line.", "Paragraph 2.", "Paragraph 3."],
     "inside": ["Bullet 1", "Bullet 2"],
     "contents": ["Chapter 1 title", "Chapter 2 title", "Appendix A. ..."],
     "audience": "Who this book is for (1–3 sentences).",
     "next": "One line teasing the following week's guide."
   }
   ```

   **Rule:** only put facts you actually verified on the live Amazon product page / KDP email (title, subtitle, price, publication date, page count, ASIN, description). Never estimate a price or page count.
   Items in `contents` that start with `Appendix` are printed as an unnumbered list under the chapters.

   **Coming Next cards:** the hub's “Upcoming on the Shelf” cards come from the top-level `upcoming` list in `data/books.json` (id, category, title, line). The build skips any upcoming item whose `id` is already published and numbers the rest automatically after the last book — so when a guide goes live, just add it to `books`; its roadmap card disappears on the next build.

3. **Build and publish:**

   ```bash
   python3 build.py
   git add -A
   git commit -m "Add guide: <id>"
   git push
   ```

   GitHub Pages redeploys `main` automatically within about a minute. The hub card, the book page (`/books/<id>/`) and `sitemap.xml` are all generated from the one JSON entry. `next` on the previous book can be updated in the same commit.

Preview locally: `python3 -m http.server 8000` then open http://localhost:8000/.

## Domain and DNS

- Google/GitHub Pages: repository **Settings → Pages** → Source *Deploy from a branch*, Branch `main` / `/ (root)`, Custom domain `guides.larknote.kr`, **Enforce HTTPS** on.
- DNS is managed at **hosting.kr (호스팅케이알)** for `larknote.kr` (nameservers `ns1–ns4.hosting.co.kr`).
  - Keep as is: `A @ → 112.175.247.137` and `A www → 112.175.247.137` (the WordPress site).
  - Required for this site: `CNAME guides → fkrwn812.github.io` (TTL 180).
- Never point `@` or `www` at GitHub Pages — those belong to the Korean magazine.

## Design notes

- Editorial bookshop feel: deep forest green `#143328` hero and sticky header, warm paper cream `#FAF7F0` with `#F2ECE0` bands, amber accent `#D8A12F` (text-safe `#946A12` on cream), charcoal `#1C1C1C` text.
- Serif display headings, sans body, hairline rules, generous whitespace. No bright gradients, rounded chips, emoji or highlighter marks.
- The hub spotlights the latest book (`Featured Guide`) with a CSS 3D cover mockup, a pull quote and three key takeaways; earlier books appear in an `Earlier Guides` list once there is more than one.
- One stylesheet, no external requests, no JavaScript required to read the pages.
- Fonts are self-hosted in `assets/fonts/` (SIL Open Font License): **Source Serif 4** for headings, **Inter** for body text. Korean words fall back to the reader's system Korean font.
