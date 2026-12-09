#!/usr/bin/env python3
"""Salva le metriche delle storie attive di @_manuelferrante (i dati spariscono dopo 24 ore): una riga JSON per storia
in projects/data/storie.jsonl (aggiorna se gia' presente). Solo numeri, niente contenuti dei messaggi.
Il token e' iniettato dal proxy per graph.facebook.com. Uso: python3 projects/ig_stories.py"""
import json, os, urllib.request, urllib.parse

G = "https://graph.facebook.com/v21.0/"
IG = "17841407217344768"
OUT = os.path.join(os.path.dirname(__file__), "data", "storie.jsonl")


def get(path, **p):
    with urllib.request.urlopen(G + path + "?" + urllib.parse.urlencode(p)) as r:
        return json.load(r)


def ins(sid, metric, **extra):
    try:
        return get(f"{sid}/insights", metric=metric, **extra)["data"]
    except Exception:
        return []


rows = {}
if os.path.exists(OUT):
    for l in open(OUT):
        r = json.loads(l)
        rows[r["id"]] = r
for s in get(f"{IG}/stories", fields="id,timestamp,media_type,permalink").get("data", []):
    r = dict(s)
    for d in ins(s["id"], "views,reach,replies,shares,total_interactions,follows,profile_visits"):
        r[d["name"]] = d["values"][0]["value"] if "values" in d else d.get("total_value", {}).get("value")
    for d in ins(s["id"], "navigation", breakdown="story_navigation_action_type"):
        for b in d.get("total_value", {}).get("breakdowns", [{}])[0].get("results", []):
            r[b["dimension_values"][0].lower()] = b["value"]
    rows[s["id"]] = r
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    for r in sorted(rows.values(), key=lambda x: x["timestamp"]):
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
for r in sorted(rows.values(), key=lambda x: x["timestamp"])[-6:]:
    print(r["timestamp"][:16], {k: v for k, v in r.items() if k not in ("id", "timestamp", "permalink", "media_type")})
