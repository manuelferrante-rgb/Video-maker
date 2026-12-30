"""Scarica TUTTI i contenuti del profilo (reel, caroselli, foto) con le metriche principali -> media.json.
Uso: python3 projects/archivio/fetch_media.py"""
import json, os, sys, urllib.request, urllib.parse
G = "https://graph.facebook.com/v21.0/"; IG = "17841407217344768"
def get(url):
    with urllib.request.urlopen(url) as r: return json.load(r)
url = G + f"{IG}/media?" + urllib.parse.urlencode({"fields": "id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count", "limit": 100})
items = []
while url:
    d = get(url); items += d["data"]; url = d.get("paging", {}).get("next")
for m in items:
    met = "views,reach,saved,shares,likes,comments,total_interactions" + (",ig_reels_avg_watch_time" if m.get("media_product_type") == "REELS" else "")
    try:
        m["ins"] = {x["name"]: x["values"][0]["value"] for x in get(G + f"{m['id']}/insights?metric={met}")["data"]}
    except Exception as e:
        try:
            m["ins"] = {x["name"]: x["values"][0]["value"] for x in get(G + f"{m['id']}/insights?metric=reach,saved,likes,comments,shares")["data"]}
        except Exception:
            m["ins"] = {}
json.dump(items, open(os.path.join(os.path.dirname(__file__), "media.json"), "w"), ensure_ascii=False, indent=1)
print(len(items))
