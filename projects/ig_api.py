#!/usr/bin/env python3
"""Lettura dati Instagram di @_manuelferrante via Graph API (solo lettura).
Il token della pagina e' salvato come network secret dell'ambiente per graph.facebook.com: il proxy lo inietta,
quindi qui NON c'e' nessun token. Uso: python3 projects/ig_api.py [n_reel]  -> tabella degli ultimi reel."""
import json, sys, urllib.request, urllib.parse

G = "https://graph.facebook.com/v21.0/"
IG = "17841407217344768"          # @_manuelferrante (pagina FB 1266592886533986)
REEL_METRICS = "views,reach,saved,shares,likes,comments,total_interactions,ig_reels_avg_watch_time"


def get(path, **params):
    url = G + path + ("?" + urllib.parse.urlencode(params) if params else "")
    with urllib.request.urlopen(url) as r:
        return json.load(r)


def reels(n=10):
    out = []
    for m in get(f"{IG}/media", fields="id,caption,media_product_type,timestamp,permalink", limit=n)["data"]:
        if m.get("media_product_type") != "REELS":
            continue
        ins = {x["name"]: x["values"][0]["value"] for x in get(f"{m['id']}/insights", metric=REEL_METRICS)["data"]}
        out.append({**m, **ins})
    return out


def competitor(username, n=12):
    f = f"business_discovery.username({username}){{followers_count,media_count,media.limit({n}){{caption,like_count,comments_count,timestamp,media_product_type,permalink}}}}"
    return get(IG, fields=f)["business_discovery"]


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    for r in reels(n):
        cap = (r.get("caption") or "").split("\n")[0][:45]
        print(f"{r['timestamp'][:10]}  views {r.get('views',0):>6}  reach {r.get('reach',0):>6}  media {r.get('ig_reels_avg_watch_time',0)/1000:4.1f}s"
              f"  like {r.get('likes',0):>3}  comm {r.get('comments',0):>2}  salv {r.get('saved',0):>3}  cond {r.get('shares',0):>2}  {cap}")
