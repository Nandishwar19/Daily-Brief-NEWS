#!/usr/bin/env python3
"""
The Morning Brief — Daily RSS News Aggregator
Zero external dependencies (Python 3 standard library only).
Fetches fresh headlines across World, India, Karnataka, Current Affairs,
Business, Tech & AI, Science, Sports, and Culture, then writes data/news.json.
"""

import datetime
import html
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

USER_AGENT = "Mozilla/5.0 (compatible; TheMorningBriefBot/1.0; +https://github.com)"
TIMEOUT_SEC = 15

FEEDS = {
    "world": [
        ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
        ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml"),
    ],
    "india": [
        ("The Hindu — National", "https://www.thehindu.com/news/national/feeder/default.rss"),
        ("Indian Express — India", "https://indianexpress.com/section/india/feed/"),
    ],
    "karnataka": [
        ("The Hindu — Karnataka", "https://www.thehindu.com/news/national/karnataka/feeder/default.rss"),
        ("The Hindu — Bengaluru", "https://www.thehindu.com/news/cities/bangalore/feeder/default.rss"),
    ],
    "business": [
        ("The Hindu — Economy", "https://www.thehindu.com/business/Economy/feeder/default.rss"),
        ("Economic Times — Economy", "https://economictimes.indiatimes.com/news/economy/rssfeeds/1373380680.cms"),
    ],
    "tech": [
        ("The Hindu — Technology", "https://www.thehindu.com/sci-tech/technology/feeder/default.rss"),
        ("TechCrunch", "https://techcrunch.com/feed/"),
    ],
    "science": [
        ("The Hindu — Science", "https://www.thehindu.com/sci-tech/science/feeder/default.rss"),
        ("ScienceDaily", "https://www.sciencedaily.com/rss/all.xml"),
    ],
    "sports": [
        ("The Hindu — Sport", "https://www.thehindu.com/sport/feeder/default.rss"),
        ("BBC Sport", "https://feeds.bbci.co.uk/sport/rss.xml"),
    ],
    "culture": [
        ("The Hindu — Entertainment", "https://www.thehindu.com/entertainment/feeder/default.rss"),
        ("Indian Express — Entertainment", "https://indianexpress.com/section/entertainment/feed/"),
    ],
}

CA_KEYWORDS = (
    "supreme court", "high court", "parliament", "lok sabha", "rajya sabha",
    "rbi", "sebi", "gst", "budget", "scheme", "policy", "cabinet", "bill",
    "act", "commission", "kea", "karnataka", "bengaluru", "ministry",
    "isro", "constitution", "article", "election", "tax", "fdi", "gdp",
    "inflation", "energy", "solar", "railway", "metro", "governance"
)


def clean_text(raw: str, max_len: int = 260) -> str:
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_len:
        cut = text[:max_len].rsplit(" ", 1)[0]
        text = cut.rstrip(".,;:") + "..."
    return text


def format_pub_date(raw_date: str, fallback: str) -> str:
    if not raw_date:
        return fallback
    try:
        dt = parsedate_to_datetime(raw_date)
        return dt.strftime("%d %b %Y")
    except Exception:
        return fallback


def extract_image(item, raw_desc: str) -> str:
    # Check media:content, media:thumbnail, and enclosure tags
    for child in item:
        tag = child.tag.lower()
        if tag.endswith("content") or tag.endswith("thumbnail"):
            u = (child.attrib.get("url") or "").strip()
            if u.startswith("https://"):
                return u
        if tag.endswith("enclosure"):
            u = (child.attrib.get("url") or "").strip()
            t = (child.attrib.get("type") or "").lower()
            if u.startswith("https://") and ("image" in t or re.search(r"\.(jpg|jpeg|png|webp)(\?|$)", u, re.I)):
                return u
    # Fallback: <img src="https://..."> inside description HTML
    if raw_desc:
        m = re.search(r'<img[^>]+src=["\'](https://[^"\']+)["\']', raw_desc, re.I)
        if m:
            return m.group(1).strip()
    return ""


def fetch_rss(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
        xml_bytes = resp.read()
    root = ET.fromstring(xml_bytes)
    items = []
    # Standard RSS 2.0
    for item in root.findall(".//item"):
        title = clean_text(item.findtext("title") or "", max_len=160)
        raw_desc = item.findtext("description") or ""
        desc = clean_text(raw_desc, max_len=280)
        link = (item.findtext("link") or "").strip()
        pub = (item.findtext("pubDate") or "").strip()
        image = extract_image(item, raw_desc)
        if title and link:
            items.append((title, desc, link, pub, image))
    return items


def main():
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    now_ist = datetime.datetime.now(ist)
    today_short = now_ist.strftime("%d %b %Y")
    edition_date = now_ist.strftime("%A, %d %B %Y")
    updated_at_ist = now_ist.strftime("%d %b %Y, %I:%M %p IST")

    hour_ist = now_ist.hour
    if hour_ist < 7:
        edition_slot = "6:00 AM IST · Morning + Overnight Edition"
        per_sector_limit = 8  # Extra stories to capture 12 AM–5 AM overnight news
    elif hour_ist < 12:
        edition_slot = f"{now_ist.strftime('%I:00 %p').lstrip('0')} IST Morning Edition"
        per_sector_limit = 6
    elif hour_ist < 17:
        edition_slot = f"{now_ist.strftime('%I:00 %p').lstrip('0')} IST Afternoon Edition"
        per_sector_limit = 6
    elif hour_ist < 21:
        edition_slot = f"{now_ist.strftime('%I:00 %p').lstrip('0')} IST Evening Edition"
        per_sector_limit = 6
    else:
        edition_slot = f"{now_ist.strftime('%I:00 %p').lstrip('0')} IST Night Edition"
        per_sector_limit = 6

    seen_titles = set()
    articles = []
    counter = 1

    for sector, sources in FEEDS.items():
        sector_items = []
        for source_name, feed_url in sources:
            try:
                raw_items = fetch_rss(feed_url)
            except Exception as exc:
                print(f"[warn] Failed {source_name} ({feed_url}): {exc}")
                continue
            for title, desc, link, pub, image in raw_items:
                norm = re.sub(r"[^a-z0-9]+", "", title.lower())
                if norm in seen_titles or len(norm) < 12:
                    continue
                seen_titles.add(norm)
                summary = desc if len(desc) >= 40 else f"Latest report from {source_name}: {title}."
                sector_items.append({
                    "id": f"{sector}_{counter}",
                    "sector": sector,
                    "title": title,
                    "summary": summary,
                    "source": source_name,
                    "publishedAt": format_pub_date(pub, today_short),
                    "readTime": "2 min read",
                    "url": link,
                    "image": image,
                })
                counter += 1
                if len(sector_items) >= per_sector_limit:
                    break
            if len(sector_items) >= per_sector_limit:
                break
        articles.extend(sector_items)

    # Curate Current Affairs (India & Karnataka) from India, Karnataka, and Business items
    ca_candidates = [
        a for a in articles
        if a["sector"] in ("india", "karnataka", "business")
    ]
    ca_picked = []
    for item in ca_candidates:
        hay = f"{item['title']} {item['summary']}".lower()
        if any(kw in hay for kw in CA_KEYWORDS):
            ca_picked.append({
                "id": f"ca_{len(ca_picked) + 1}",
                "sector": "current_affairs",
                "isCurrentAffairs": True,
                "title": item["title"],
                "summary": item["summary"],
                "keyFact": f"Source desk: {item['source']} ({item['publishedAt']}). Review policy, governance, or state implications.",
                "source": f"{item['source']} · Current Affairs",
                "publishedAt": item["publishedAt"],
                "readTime": "2 min read",
                "url": item["url"],
                "image": item.get("image", ""),
            })
        if len(ca_picked) >= 6:
            break
    articles.extend(ca_picked)

    # Mark lead story & 5-item Morning Pulse across distinct sectors
    if articles:
        articles[0]["isLead"] = True
        pulse_sectors = ["world", "india", "karnataka", "business", "tech"]
        for psec in pulse_sectors:
            for a in articles:
                if a["sector"] == psec and not a.get("isPulse"):
                    a["isPulse"] = True
                    break

    if not articles:
        print("[warn] No articles fetched; keeping existing data/news.json untouched.")
        return

    os.makedirs("data", exist_ok=True)
    payload = {
        "updated_at_ist": updated_at_ist,
        "edition_slot": edition_slot,
        "edition_date": edition_date,
        "articles": articles,
    }
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"[ok] Saved {len(articles)} articles to data/news.json ({updated_at_ist})")


if __name__ == "__main__":
    main()
