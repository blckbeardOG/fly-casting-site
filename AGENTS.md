# Project guide

- This is a static GitHub Pages site; do not add a framework or runtime service.
- `index.html` is the homepage, `library.html` is the library template, and the service landing pages are `trout-spey.html` and `saltwater-casting.html`.
- Edit `src/styles.css` for source styles. `npm run build:css` generates the ignored `styles.generated.css`.
- `data/sources.json`, `data/curious_fly_caster.json` and `data/pdf_catalog.json` are catalog inputs. `scripts/ingest.py` generates ignored `lessons.json`; `scripts/build_site.py` creates the deployable `_site/` output and crawlable library markup.
- Browser code belongs in `scripts/home.js` or `scripts/library.js`; avoid inline JavaScript and duplicated catalog content.
- Booking buttons and the calendar embed use `{{BOOKING_FORM_URL}}` and `{{CALENDAR_*}}` placeholders, filled by `scripts/build_site.py` from `data/booking.json`. Use the placeholder for any new booking link; don't hard-code the form URL.
- Task-specific workflows live in `.github/skills/`; follow the matching `SKILL.md` when adding library resources.
- Local build: install Python requirements and npm dependencies, run `python scripts/ingest.py`, `npm run build:css`, then `python scripts/build_site.py`. Validate with `python scripts/validate_site.py`; preview with `python -m http.server 8765 --directory _site`.
- Before finishing, check `git diff --check`, build and validate the site, and verify generated pages, sitemap, assets, and links. Keep contact details, service areas, and structured business claims factual.
