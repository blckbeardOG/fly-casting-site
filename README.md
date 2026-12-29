# Castaway's Coaching

Static fly-casting coaching site, published with GitHub Pages.

## Project map

- `index.html` is the homepage, with coach profiles, lesson options, and monthly group casting.
- `library.html` is the searchable library template; the build inserts crawlable resource cards from the catalog.
- `trout-spey.html` is the focused Trout Spey coaching page.
- `src/styles.css` is the Tailwind and custom-style source. `styles.generated.css` is temporary build output.
- `data/sources.json`, `data/curious_fly_caster.json` and `data/pdf_catalog.json` (titles and notes for files in `assets/pdfs/`) are catalog inputs; `scripts/ingest.py` generates `lessons.json`. The deploy sets `LIBRARY_STRICT=1`, so a failed YouTube feed or uncatalogued PDF stops the deploy instead of shrinking the library.
- `data/booking.json` holds the Google Form share link that every booking button opens and the public Google Calendar ID embedded on the homepage. `scripts/build_site.py` fills the `{{BOOKING_FORM_URL}}` and `{{CALENDAR_...}}` placeholders in the pages from it and stops the build if either value is missing. To post casting dates, add events to that Google Calendar; the site updates on its own.
- `assets/social-preview.jpg` is the 1200×630 link-preview image used by every page.
- `scripts/build_site.py` creates the deployable `_site/` directory, and `scripts/validate_site.py` checks generated pages, links, and sitemap. Do not edit generated files.
- `AGENTS.md` is the short guide for future coding sessions. `ROADMAP.md` and `TODO.md` track completed work and the remaining user-dependent improvements.

## Build and preview locally

Install dependencies and build the static output:

```powershell
python -m pip install -r requirements.txt
npm ci
python scripts/ingest.py
npm run build:css
python scripts/build_site.py
python scripts/validate_site.py
python -m http.server 8765 --directory _site
```

Open `http://localhost:8765/`. The build reads the curated catalog and YouTube feeds, generates crawlable library cards into static HTML, and keeps search and topic filters client-side.

## Deployment and domain

The GitHub Actions workflow builds and deploys `_site/` to GitHub Pages whenever changes reach `main`. The site's address is `castinthegrass.com`. Because the site deploys from a workflow, GitHub ignores the `CNAME` file: the address is set by the custom domain in the repository's Pages settings and the DNS records at the registrar. When changing it, update those together with `CNAME`, `robots.txt`, `sitemap.xml`, `scripts/validate_site.py`, and the page metadata.
