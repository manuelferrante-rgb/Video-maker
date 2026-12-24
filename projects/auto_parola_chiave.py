#!/usr/bin/env python3
"""Risposta automatica a chi commenta una PAROLA CHIAVE sotto un reel (richiesta di Manuel 24/12, reel ADDOME).
Per ogni nuovo commento che contiene la parola: 1) risposta pubblica al commento, 2) risposta privata (DM) con la guida.
Instagram permette UNA sola risposta privata per commento, entro 7 giorni. Chi non segue Manuel la trova nelle richieste.
Uso: python3 projects/auto_parola_chiave.py ADDOME 2026-12-24 [--dry]  (reel piu' recente con la parola in caption,
pubblicato da quella data in poi)
Stato (commenti gia' gestiti): projects/auto_parola_chiave_stato.json"""
import json, os, sys, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from ig_api import get, G, IG
PAGE = "1266592886533986"
STATE = os.path.join(os.path.dirname(__file__), "auto_parola_chiave_stato.json")
MSG = {
 "ADDOME": {
  "pubblico": ["Controlla i direct, ti ho appena mandato la guida 📩", "Ti ho appena mandato la guida in direct 📩 controlla",
               "Guida mandata nei direct 📩 se non la vedi guarda nelle richieste"],
  "dm": ("Eccola 💪 Questa è la routine base: 2 sedute con serie e ripetizioni, e il video di ogni esercizio (tocca il pulsante bianco):\n"
         "https://drive.google.com/file/d/1RoUNpypD1WB3QQz2FHygAi9dpSPMeeIY/view\n\n"
         "Tu come alleni l'addome adesso?")}}


def post(path, data):
    req = urllib.request.Request(G + path, data=urllib.parse.urlencode(data).encode(), method="POST")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def main():
    kw = sys.argv[1].upper(); dry = "--dry" in sys.argv
    dal = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "2000-01-01"
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    done = set(st.get(kw, []))
    media = get(f"{IG}/media", fields="id,caption,media_product_type,timestamp,permalink", limit=15)["data"]
    reel = next((m for m in media if kw.lower() in (m.get("caption") or "").lower() and m["timestamp"][:10] >= dal), None)
    if not reel:
        print("Nessun reel con", kw, "in caption"); return
    print("Reel:", reel["permalink"], reel["timestamp"])
    comments, url = [], f"{reel['id']}/comments"
    d = get(url, fields="id,text,username,timestamp", limit=100)
    comments += d["data"]
    n = 0
    for c in comments:
        if c["id"] in done or c.get("username") == "_manuelferrante" or kw.lower() not in c["text"].lower():
            continue
        txt = MSG[kw]["pubblico"][n % len(MSG[kw]["pubblico"])]
        print(("[prova] " if dry else "") + f"@{c['username']}: '{c['text']}'")
        if not dry:
            try:
                post(f"{PAGE}/messages", {"recipient": json.dumps({"comment_id": c["id"]}),
                                          "message": json.dumps({"text": MSG[kw]["dm"]})})
                print("   DM ok")
            except Exception as e:
                print("   DM rifiutato:", getattr(e, "read", lambda: b"")()[:200])
            try:
                post(f"{c['id']}/replies", {"message": txt}); print("   risposta pubblica ok")
            except Exception as e:
                print("   risposta rifiutata:", getattr(e, "read", lambda: b"")()[:200])
            done.add(c["id"])
        n += 1
    if not dry:
        st[kw] = sorted(done); json.dump(st, open(STATE, "w"), indent=1)
    print(f"Gestiti ora: {n}, totale: {len(done)}")


main()
