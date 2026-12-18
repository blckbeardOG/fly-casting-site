import glob
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from pypdf import PdfReader

# In CI (LIBRARY_STRICT=1) a missing feed or uncatalogued PDF fails the build,
# so a bad fetch never replaces the live library with a smaller one.
STRICT = os.environ.get("LIBRARY_STRICT") == "1"
PDF_CATALOG_PATH = "data/pdf_catalog.json"


def load_pdf_catalog(path=PDF_CATALOG_PATH):
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f).get("items", {})

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
}

def fetch_youtube_rss(feed_cfg):
    items = []
    req = urllib.request.Request(feed_cfg["url"], headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml_data = resp.read()

    root = ET.fromstring(xml_data)
    entries = root.findall("atom:entry", NS)[: feed_cfg.get("limit", 5)]

    for entry in entries:
        video_id = entry.find("yt:videoId", NS).text
        title = entry.find("atom:title", NS).text
        items.append({
            "title": title,
            "youtube_id": video_id,
            "category": feed_cfg["category"],
            "source": feed_cfg["source"],
            "coach_notes": "Focus on smooth acceleration, a crisp stop, and keeping the rod tip on a straight-line path.",
            "pdf_url": "",
            "search_text": ""
        })
    return items

def infer_category(text):
    lower = text.lower()
    if any(k in lower for k in ["saltwater", "salt water", "salt-water"]):
        return "Saltwater"
    if any(k in lower for k in ["spey", "skagit", "scandi", "two-hand", "anchor"]):
        return "Spey"
    if any(k in lower for k in ["haul", "distance", "wind", "shoot"]):
        return "Distance & Wind"
    if any(k in lower for k in ["tailing", "fault", "fix", "troubleshoot", "knot"]):
        return "Troubleshooting"
    return "Beginner"

def parse_local_pdfs(pdf_dir="assets/pdfs", existing_urls=None, catalog=None, problems=None):
    existing_urls = existing_urls or set()
    catalog = catalog if catalog is not None else load_pdf_catalog()
    problems = problems if problems is not None else []
    pdf_items = []

    for filepath in sorted(glob.glob(os.path.join(pdf_dir, "*.pdf"))):
        rel_path = filepath.replace("\\", "/")
        if rel_path in existing_urls:
            continue

        filename = os.path.splitext(os.path.basename(filepath))[0]
        fallback_title = re.sub(r"[-_]+", " ", filename).title()
        title = fallback_title
        snippet = "Downloadable field guide and casting drill reference sheet."
        searchable_excerpt = ""

        try:
            reader = PdfReader(filepath)
            if reader.metadata and reader.metadata.title:
                meta_title = reader.metadata.title.strip()
                if len(meta_title) > 3 and not meta_title.lower().endswith(".pdf"):
                    title = meta_title

            raw_text = ""
            for page in reader.pages[:5]:
                raw_text += " " + (page.extract_text() or "")
            clean_text = re.sub(r"\s+", " ", raw_text).strip()
            if clean_text:
                snippet = clean_text[:220].rsplit(" ", 1)[0] + "..."
                searchable_excerpt = clean_text[:2500]
        except Exception as e:
            print(f"Warning: Could not parse {filepath}: {e}")

        category = infer_category(f"{filename} {title}")
        source = "PDF Reference Guide"
        entry = catalog.get(os.path.basename(filepath))
        if entry:
            title = entry.get("title") or title
            snippet = entry.get("note") or snippet
            category = entry.get("category") or category
            source = entry.get("source") or source
        else:
            problems.append(f"{os.path.basename(filepath)} has no entry in {PDF_CATALOG_PATH}")

        pdf_items.append({
            "title": title,
            "youtube_id": "",
            "category": category,
            "source": source,
            "coach_notes": snippet,
            "pdf_url": rel_path,
            "search_text": f"{title} {snippet} {searchable_excerpt}".strip()
        })

    return pdf_items

def main():
    with open("data/sources.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    lessons = list(config.get("custom_items", []))
    with open("data/curious_fly_caster.json", "r", encoding="utf-8") as f:
        catalog = json.load(f)

    for item in catalog["items"]:
        item["source"] = catalog["source"]
        item["credit_url"] = catalog["credit_url"]
        lessons.append(item)

    existing_pdfs = {item.get("pdf_url") for item in lessons if item.get("pdf_url")}

    problems = []
    lessons.extend(parse_local_pdfs("assets/pdfs", existing_pdfs, problems=problems))

    for feed in config.get("rss_feeds", []):
        try:
            videos = fetch_youtube_rss(feed)
        except Exception as e:
            problems.append(f"Could not fetch {feed['source']}: {e}")
            continue
        if not videos:
            problems.append(f"{feed['source']} feed returned no videos")
        lessons.extend(videos)

    for problem in problems:
        print(f"{'Error' if STRICT else 'Warning'}: {problem}")
    if STRICT and problems:
        raise SystemExit("Library ingest failed in strict mode; the live site was left unchanged.")

    with open("lessons.json", "w", encoding="utf-8") as out:
        json.dump(lessons, out, indent=2)
    print(f"Successfully generated lessons.json with {len(lessons)} items.")

if __name__ == "__main__":
    main()
