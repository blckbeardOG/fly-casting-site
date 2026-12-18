---
name: add-library-resource
description: Add or update PDFs, videos, and articles in the searchable fly-casting library.
---

# Add a library resource

Use this workflow when asked to add, update, categorize, or troubleshoot a library item.

## Source and attribution

- Treat library files and links as public: GitHub Pages serves them without access control.
- Before hosting a PDF or copying excerpts, confirm the user has rights or permission when that is unclear.
- Use the supplied title, source, credit URL, and resource URL. Do not invent attribution, content, or categories.

## Add the source

- **PDF:** Place the supplied file in `assets/pdfs/` and add an entry for its file name to `data/pdf_catalog.json` with a clear `title`, `category`, `note` and, when known, the publishing `source`. The ingestion script discovers PDFs, uses the catalog entry for the card, and adds text from up to the first five pages to search. Without an entry it falls back to PDF metadata, and the deploy build fails in strict mode. Do not edit generated `lessons.json`.
- **Video or curated item:** Add or update the entry in `data/sources.json`. Keep its existing field conventions, including a real YouTube ID or resource URL, category, source, notes, and search terms.
- **External article:** Add or update the entry in `data/curious_fly_caster.json` when it belongs to that catalog; otherwise use the curated items in `data/sources.json`. Preserve the authoritative source and credit links.
- Assign an accurate category. Library filter buttons are generated from the categories on resource cards. For PDF categories, update `infer_category` in `scripts/ingest.py` when a new category needs automatic matching.

## Build and verify

For content-only changes, run:

```powershell
python scripts/ingest.py
python scripts/build_site.py
python scripts/validate_site.py
```

If styles changed, also run `npm run build:css` before building the site. Locally, ingest only warns when the YouTube feeds can't be reached; the deploy workflow sets `LIBRARY_STRICT=1`, so a failed feed or uncatalogued PDF stops the deploy and leaves the live site unchanged. Check the generated library cards for the correct title, category, attribution, destination link, and useful search text. Confirm a requested category appears as a filter and returns the intended resources. Never edit generated `_site/` output directly.

Follow the user's requested delivery path. Do not claim a change is live until the GitHub Pages deployment succeeds.
