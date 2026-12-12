import json
import urllib.request
import xml.etree.ElementTree as ET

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
            "pdf_url": ""
        })
    return items

def main():
    with open("data/sources.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    lessons = list(config.get("custom_items", []))
    for feed in config.get("rss_feeds", []):
        try:
            lessons.extend(fetch_youtube_rss(feed))
        except Exception as e:
            print(f"Warning: Could not fetch {feed['source']}: {e}")

    with open("lessons.json", "w", encoding="utf-8") as out:
        json.dump(lessons, out, indent=2)
    print(f"Successfully generated lessons.json with {len(lessons)} items.")

if __name__ == "__main__":
    main()
