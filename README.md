# Castaway's Coaching

Static fly-casting coaching site, published with GitHub Pages.

## Site structure

- `index.html` is the homepage, with a rotating featured casting video, coach profiles, lesson options, and group casting details.
- `library.html` contains the searchable, filterable resource catalog, with videos shown before articles and guides.
- `styles.css` provides the shared visual styles for both pages.

## Deploy

The `Deploy site to GitHub Pages` workflow builds the site and publishes it whenever changes are pushed to `main`. It generates `lessons.json` from `data/sources.json`, the curated resource catalog in `data/curious_fly_caster.json`, and any PDFs in `assets/pdfs/` before deployment. External-resource cards link to their original pages and credit The Curious Fly Caster.

To enable the first deployment:

1. Push this repository to GitHub.
2. In the repository, open **Settings → Pages** and set **Build and deployment → Source** to **GitHub Actions**.
3. Push to `main`, or run **Actions → Deploy site to GitHub Pages → Run workflow**.
4. Once the workflow succeeds, the Pages settings page shows the temporary `https://blckbeardog.github.io/fly-casting-site/` URL.

## Use a subdomain temporarily

When you choose the subdomain (for example, `casting.yourdomain.com`), configure it with your domain registrar:

1. Add a DNS `CNAME` record for the subdomain, pointing to `blckbeardog.github.io` (do not include a path).
2. Add a file named `CNAME` at the site root containing only the full subdomain, such as `casting.yourdomain.com`.
3. In **Settings → Pages → Custom domain**, enter the same subdomain and save. Enable **Enforce HTTPS** after DNS verification completes.

The workflow stages both HTML pages, the shared stylesheet, and lesson data, and includes the `CNAME` file when present. When you later move to a new domain, update the DNS record, the `CNAME` file, and the Pages custom-domain setting to match.

## Local preview

Run `python scripts/ingest.py`, then serve the repository root with a local web server (for example, `python -m http.server`). The site fetches the generated `lessons.json` file at runtime.
