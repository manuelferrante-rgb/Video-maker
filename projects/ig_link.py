#!/usr/bin/env python3
"""Apre un post/reel di un ALTRO profilo Instagram dal link (Graph API, business_discovery).
Uso: python3 projects/ig_link.py <username> <link> [cartella]
Funziona solo con profili business/creator. Cerca il post tra gli ultimi 100 del profilo, stampa testo e numeri
e scarica le immagini (o la copertina/il video) nella cartella (default src_ref/<shortcode>)."""
import os, re, sys, json, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from ig_api import get, IG

user, link = sys.argv[1].lstrip("@"), sys.argv[2]
code = re.search(r"/(?:p|reel|tv)/([^/?]+)", link).group(1)
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(__file__), "..", "src_ref", code)
F = "permalink,media_type,like_count,comments_count,caption,timestamp,media_url,thumbnail_url,children{media_url,media_type,thumbnail_url}"
after, found = None, None
for _ in range(5):
    lim = f"media.limit(25){'.after(' + after + ')' if after else ''}"
    d = get(IG, fields=f"business_discovery.username({user}){{followers_count,{lim}{{{F}}}}}")["business_discovery"]
    for m in d["media"]["data"]:
        if code in m["permalink"]:
            found = m; break
    after = d["media"].get("paging", {}).get("cursors", {}).get("after")
    if found or not after:
        break
if not found:
    sys.exit(f"Post {code} non trovato tra gli ultimi post di @{user}")
os.makedirs(out, exist_ok=True)
print(f"@{user} ({d['followers_count']} follower) {found['media_type']} {found['timestamp'][:10]}  like {found.get('like_count')}  commenti {found.get('comments_count')}")
print(found.get("caption", ""))
items = found.get("children", {}).get("data") or [found]
for i, c in enumerate(items, 1):
    url = c.get("media_url") or c.get("thumbnail_url")
    if not url:
        continue
    ext = ".mp4" if c.get("media_type") == "VIDEO" and c.get("media_url") else ".jpg"
    p = os.path.join(out, f"{i:02d}{ext}")
    urllib.request.urlretrieve(url, p)
    print("scaricato", p)
