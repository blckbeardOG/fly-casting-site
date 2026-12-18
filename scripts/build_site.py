import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "_site"
START_MARKER = "<!-- RESOURCE_CARDS_START -->"
END_MARKER = "<!-- RESOURCE_CARDS_END -->"
VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")
BOOKING_CONFIG = ROOT / "data" / "booking.json"
PAGE_FILES = ("index.html", "library.html", "trout-spey.html", "saltwater-casting.html")
FORM_URL_PATTERN = re.compile(r"^https://(?:docs\.google\.com/forms/\S+|forms\.gle/\S+)$")
CALENDAR_ID_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+$")


def safe_href(value):
    value = str(value or "").strip()
    parsed = urlsplit(value)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return value
    if not parsed.scheme and not value.startswith(("//", "/")) and ".." not in Path(value).parts:
        return value
    return ""


def booking_placeholders():
    """Build the {{TOKEN}} values for booking links and the calendar embed."""
    config = json.loads(BOOKING_CONFIG.read_text(encoding="utf-8"))
    form_url = str(config.get("booking_form_url") or "").strip()
    calendar_id = str(config.get("google_calendar_id") or "").strip()
    time_zone = str(config.get("calendar_time_zone") or "America/New_York").strip()

    if not FORM_URL_PATTERN.fullmatch(form_url):
        raise ValueError(
            "Set booking_form_url in data/booking.json to the Google Form's share link "
            "(https://forms.gle/... or https://docs.google.com/forms/...)."
        )
    if not CALENDAR_ID_PATTERN.fullmatch(calendar_id):
        raise ValueError(
            "Set google_calendar_id in data/booking.json to the public Google Calendar ID "
            "(Calendar settings > Integrate calendar > Calendar ID)."
        )

    embed_query = urlencode({
        "src": calendar_id,
        "ctz": time_zone,
        "mode": "MONTH",
        "showPrint": "0",
        "showTitle": "0",
        "showCalendars": "0",
        "showTz": "0",
    })
    encoded_id = quote(calendar_id, safe="")
    values = {
        "BOOKING_FORM_URL": form_url,
        "CALENDAR_EMBED_URL": f"https://calendar.google.com/calendar/embed?{embed_query}",
        "CALENDAR_SUBSCRIBE_URL": f"https://calendar.google.com/calendar/render?{urlencode({'cid': calendar_id})}",
        "CALENDAR_ICAL_URL": f"https://calendar.google.com/calendar/ical/{encoded_id}/public/basic.ics",
    }
    return {key: html.escape(value, quote=True) for key, value in values.items()}


def fill_placeholders(content, values):
    for key, value in values.items():
        content = content.replace("{{" + key + "}}", value)
    leftover = re.search(r"\{\{[A-Z_]+\}\}", content)
    if leftover:
        raise ValueError(f"Unknown page placeholder: {leftover.group(0)}")
    return content


def render_card(lesson):
    title = str(lesson.get("title") or "").strip()
    if not title:
        raise ValueError("Every library item needs a title.")

    category = str(lesson.get("category") or "Casting").strip()
    source = str(lesson.get("source") or "Castaway's Coaching").strip()
    notes = str(lesson.get("coach_notes") or "").strip()
    search_text = " ".join(
        str(lesson.get(key) or "")
        for key in ("title", "category", "source", "coach_notes", "search_text")
    ).lower()
    attrs = (
        f'data-category="{html.escape(category, quote=True)}" '
        f'data-search="{html.escape(search_text, quote=True)}"'
    )

    video_id = str(lesson.get("youtube_id") or "")
    if VIDEO_ID_PATTERN.fullmatch(video_id):
        media = (
            '<div class="resource-video bg-black">'
            f'<iframe src="https://www.youtube-nocookie.com/embed/{video_id}" '
            f'title="{html.escape(title, quote=True)}" loading="lazy" '
            'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>'
            '</div>'
        )
    else:
        media_label = "Topic guide" if lesson.get("resource_type") == "topic" else "Field guide"
        media = (
            '<div class="resource-art">'
            f'<span>{html.escape(media_label)}</span>'
            '</div>'
        )

    credit_url = safe_href(lesson.get("credit_url"))
    if credit_url:
        source_markup = (
            f'<a href="{html.escape(credit_url, quote=True)}" target="_blank" '
            f'rel="noopener noreferrer">{html.escape(source)}</a>'
        )
    else:
        source_markup = html.escape(source)

    resource_url = safe_href(lesson.get("resource_url"))
    pdf_url = safe_href(lesson.get("pdf_url"))
    resource_link = ""
    if resource_url:
        resource_link = (
            f'<a href="{html.escape(resource_url, quote=True)}" target="_blank" '
            'rel="noopener noreferrer">Read original &rarr;</a>'
        )
    elif pdf_url:
        resource_link = f'<a href="{html.escape(pdf_url, quote=True)}">Download PDF &rarr;</a>'

    return (
        f'<article class="resource-card flex flex-col" {attrs}>'
        f'{media}'
        '<div class="resource-content">'
        f'<span class="resource-category">{html.escape(category)}</span>'
        f'<h2 class="resource-title">{html.escape(title)}</h2>'
        f'<p class="resource-notes">{html.escape(notes)}</p>'
        f'<div class="resource-footer"><span>Source: {source_markup}</span>{resource_link}</div>'
        '</div>'
        '</article>'
    )


def render_library(template, lessons):
    if START_MARKER not in template or END_MARKER not in template:
        raise ValueError("Library template is missing its resource-card markers.")
    if template.index(START_MARKER) >= template.index(END_MARKER):
        raise ValueError("Library resource-card markers are out of order.")

    start = template.index(START_MARKER)
    end = template.index(END_MARKER)
    cards = "\n".join(render_card(item) for item in lessons)
    return template[:start] + cards + "\n" + template[end + len(END_MARKER):]


def main():
    with (ROOT / "lessons.json").open(encoding="utf-8") as data_file:
        lessons = json.load(data_file)
    if not isinstance(lessons, list):
        raise ValueError("lessons.json must contain a list.")
    lessons.sort(
        key=lambda item: not VIDEO_ID_PATTERN.fullmatch(str(item.get("youtube_id") or ""))
    )

    stylesheet = ROOT / "styles.generated.css"
    if not stylesheet.is_file():
        raise FileNotFoundError("Run `npm run build:css` before building the site.")

    placeholders = booking_placeholders()

    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()

    for filename in ("robots.txt", "sitemap.xml", "CNAME"):
        source = ROOT / filename
        if source.is_file():
            shutil.copy2(source, OUTPUT / filename)

    for filename in PAGE_FILES:
        content = (ROOT / filename).read_text(encoding="utf-8")
        if filename == "library.html":
            content = render_library(content, lessons)
        (OUTPUT / filename).write_text(fill_placeholders(content, placeholders), encoding="utf-8")
    shutil.copy2(stylesheet, OUTPUT / "styles.css")
    shutil.copy2(ROOT / "lessons.json", OUTPUT / "lessons.json")
    shutil.copytree(ROOT / "assets", OUTPUT / "assets")
    shutil.copytree(ROOT / "data", OUTPUT / "data")

    output_scripts = OUTPUT / "scripts"
    output_scripts.mkdir()
    for script in (ROOT / "scripts").glob("*.js"):
        shutil.copy2(script, output_scripts / script.name)

    print(f"Built {len(lessons)} searchable resources in {OUTPUT}.")


if __name__ == "__main__":
    main()
