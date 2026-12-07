"""YouTubeチャンネルのRSSから最新動画を取得して videos.json に書き出す。"""
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET

CHANNEL_ID = "UChAZzuEyA_AuVLSJZ-hvHpg"  # 天理教生駒大教会
MAX_VIDEOS = 12
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
NS = {
    "a": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}

req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0 (ikoma-site-updater)"})
with urllib.request.urlopen(req, timeout=30) as r:
    root = ET.fromstring(r.read())

videos = []
for e in root.findall("a:entry", NS):
    vid = e.findtext("yt:videoId", namespaces=NS)
    if not vid:
        continue
    link = e.find("a:link", NS)
    url = link.get("href") if link is not None else f"https://www.youtube.com/watch?v={vid}"
    videos.append({
        "id": vid,
        "title": (e.findtext("a:title", namespaces=NS) or "").strip(),
        "published": e.findtext("a:published", namespaces=NS),
        "url": url,
        "short": "/shorts/" in url,
    })

videos.sort(key=lambda v: v["published"] or "", reverse=True)
videos = videos[:MAX_VIDEOS]
if not videos:
    sys.exit("動画が取得できませんでした（videos.json は更新しません）")

data = {
    "channel": f"https://www.youtube.com/channel/{CHANNEL_ID}",
    "videos": videos,
}
with open("videos.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"{len(videos)} 件を書き出しました")
