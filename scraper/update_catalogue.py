#!/usr/bin/env python3
"""Import permitted movie metadata from configured RSS/Atom feeds."""
import json
import os
import re
import hashlib
from pathlib import Path
from urllib.parse import urlparse
import feedparser
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources.json"
CATALOGUE = ROOT / "data" / "movies.json"
HEADERS = {"User-Agent": "CineVaultMetadataBot/1.0 (+catalogue metadata importer)"}
TIMEOUT = 15

def clean(value):
    return re.sub(r"\s+", " ", value or "").strip()

def page_metadata(url):
    """Read only public page metadata; never inspect player/network stream URLs."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
        soup = BeautifulSoup(response.text[:1_500_000], "html.parser")
        def meta(*keys):
            for key in keys:
                tag = soup.find("meta", attrs={"property": key}) or soup.find("meta", attrs={"name": key})
                if tag and tag.get("content"):
                    return clean(tag["content"])
            return ""
        title = meta("og:title", "twitter:title") or (soup.title.get_text(" ", strip=True) if soup.title else "")
        description = meta("og:description", "description", "twitter:description")
        poster = meta("og:image", "twitter:image")
        return title, description, poster
    except requests.RequestException as exc:
        print(f"Skipping {url}: {exc}")
        return "", "", ""

def main():
    config = json.loads(SOURCES.read_text(encoding="utf-8"))
    current = json.loads(CATALOGUE.read_text(encoding="utf-8")) if CATALOGUE.exists() else []
    by_source = {m.get("sourceUrl"): m for m in current if m.get("sourceUrl")}
    for feed_url in config.get("feeds", []):
        host = urlparse(feed_url).hostname or ""
        if not host:
            continue
        feed = feedparser.parse(feed_url)
        for entry in feed.entries:
            link = clean(entry.get("link"))
            if not link.startswith(("https://", "http://")):
                continue
            title, description, poster = page_metadata(link)
            title = title or clean(entry.get("title"))
            description = description or clean(entry.get("summary"))
            if not title:
                continue
            categories = [clean(t.get("term")) for t in entry.get("tags", []) if clean(t.get("term"))]
            digest = hashlib.sha1(link.encode("utf-8")).hexdigest()[:12]
            record = {
                "id": "feed-" + digest,
                "title": title,
                "year": None,
                "genres": categories[:5],
                "description": BeautifulSoup(description, "html.parser").get_text(" ", strip=True)[:700],
                "poster": poster,
                "sourceUrl": link,
                "sourceName": host,
                "rating": None
            }
            by_source[link] = record
    # Keep curated entries and refresh imported entries by canonical source URL.
    merged = [m for m in current if not m.get("sourceUrl")] + list(by_source.values())
    CATALOGUE.parent.mkdir(parents=True, exist_ok=True)
    CATALOGUE.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Catalogue contains {len(merged)} entries.")

if __name__ == "__main__":
    main()
