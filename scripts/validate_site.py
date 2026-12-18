import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
PAGES = ("index.html", "library.html", "trout-spey.html", "saltwater-casting.html")


def validate_page(filename):
    page = SITE / filename
    content = page.read_text(encoding="utf-8")

    for requirement, pattern in (
        ("page title", r"<title>[^<]+</title>"),
        ("description", r'<meta name="description" content="[^"]+"'),
        ("canonical URL", r'<link rel="canonical" href="https://flycasting\.wbmitchell\.com/'),
        ("main landmark", r"<main>.*?</main>"),
    ):
        if not re.search(pattern, content, re.DOTALL):
            raise ValueError(f"{filename} is missing its {requirement}.")
    if len(re.findall(r"<h1\b", content)) != 1:
        raise ValueError(f"{filename} must contain exactly one h1 heading.")
    if re.search(r"\{\{[A-Z_]+\}\}", content):
        raise ValueError(f"{filename} still contains an unfilled {{{{PLACEHOLDER}}}}.")
    if "Book a lesson" in content and not re.search(
        r'href="https://(?:docs\.google\.com/forms/|forms\.gle/)[^"]+"[^>]*>\s*Book a lesson', content
    ):
        raise ValueError(f"{filename} has a Book a lesson button that does not open the booking form.")
    if filename == "index.html" and "https://calendar.google.com/calendar/embed?" not in content:
        raise ValueError("index.html is missing the Google Calendar embed.")
    if "cdn.tailwindcss.com" in content:
        raise ValueError(f"{filename} still loads the Tailwind CDN.")
    for structured_data in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>',
        content,
        re.DOTALL,
    ):
        json.loads(structured_data)

    for value in re.findall(r'\b(?:href|src)="([^"]+)"', content):
        parsed = urlsplit(value)
        if parsed.scheme or value.startswith("#"):
            continue
        local_path = SITE / parsed.path
        if parsed.path and not local_path.is_file():
            raise ValueError(f"{filename} links to missing local file: {parsed.path}")


def main():
    if not SITE.is_dir():
        raise FileNotFoundError("Run `python scripts/build_site.py` before validation.")

    for filename in PAGES:
        validate_page(filename)

    lessons = json.loads((SITE / "lessons.json").read_text(encoding="utf-8"))
    library = (SITE / "library.html").read_text(encoding="utf-8")
    if library.count('class="resource-card flex flex-col"') != len(lessons):
        raise ValueError("The generated library card count does not match lessons.json.")
    if "<!-- RESOURCE_CARDS_START -->" in library or "<!-- RESOURCE_CARDS_END -->" in library:
        raise ValueError("The library build markers were not removed.")
    cards = re.findall(
        r'<article class="resource-card flex flex-col"[^>]*>.*?</article>',
        library,
        re.DOTALL,
    )
    saw_nonvideo = False
    for card in cards:
        is_video = "youtube-nocookie.com/embed/" in card
        if not is_video:
            saw_nonvideo = True
        elif saw_nonvideo:
            raise ValueError("Video resources must appear before non-video resources.")

    sitemap = ET.parse(SITE / "sitemap.xml").getroot()
    sitemap_urls = {
        node.text
        for node in sitemap.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
    }
    expected_urls = {
        "https://flycasting.wbmitchell.com/" if filename == "index.html"
        else f"https://flycasting.wbmitchell.com/{filename}"
        for filename in PAGES
    }
    if sitemap_urls != expected_urls:
        raise ValueError("The sitemap does not list exactly the published HTML pages.")

    print(f"Validated {len(PAGES)} pages and {len(lessons)} static library cards.")


if __name__ == "__main__":
    main()
