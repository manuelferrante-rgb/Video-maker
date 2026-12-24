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
  "dm": ("Eccola 💪 Questa è la guida base: 2 sedute con serie e ripetizioni, e il video di ogni esercizio (tocca il pulsante bianco):\n"
         "https://drive.google.com/file/d/1RoUNpypD1WB3QQz2FHygAi9dpSPMeeIY/view\n\n"
         "Inizia con questa. Quando ti servono le progressioni scrivimi COMPLETA e ti mando quella completa, con 12 esercizi e 4 settimane di progressione.\n\n"
         "Tu come alleni l'addome adesso?"),
  # chi poi scrive COMPLETA in DM riceve la versione completa (Manuel 24/12)
  "completa": ("Eccola 🔥 Questa è la guida completa: 12 esercizi e la progressione di 4 settimane:\n"
               "https://drive.google.com/file/d/1E0Ua9SvskK87UUeGMQYOgYh6sugXXGyn/view\n\n"
               "Fammi sapere come ti trovi dopo la prima settimana 💪")}}


def completa(dal, dry):
    """DM: a chi scrive COMPLETA (dopo la data) e non ha ancora ricevuto il link completo, manda la guida completa.
    Stampa SOLO gli utenti che hanno scritto la parola (le altre chat sono private e non si toccano)."""
    link = "1E0Ua9SvskK87UUeGMQYOgYh6sugXXGyn"
    d = get(f"{PAGE}/conversations", platform="instagram", limit=40,
            fields="id,updated_time,messages.limit(15){message,from,created_time}")
    for c in d["data"]:
        if c["updated_time"][:10] < dal:
            continue
        msgs = c.get("messages", {}).get("data", [])          # dal piu' recente al piu' vecchio
        if any(link in (m.get("message") or "") for m in msgs):
            continue                                            # completa gia' mandata
        hit = next((m for m in msgs if m.get("from", {}).get("username") != "_manuelferrante"
                    and "completa" in (m.get("message") or "").lower() and m["created_time"][:10] >= dal), None)
        if not hit:
            continue
        u = hit["from"]
        print(("[prova] " if dry else "") + f"COMPLETA da @{u.get('username')}")
        if not dry:
            try:
                post(f"{PAGE}/messages", {"recipient": json.dumps({"id": u["id"]}),
                                          "message": json.dumps({"text": MSG["ADDOME"]["completa"]})}); print("   completa mandata")
            except Exception as e:
                print("   rifiutato:", getattr(e, "read", lambda: b"")()[:200])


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
        print("Nessun reel con", kw, "in caption")
        if kw == "ADDOME":
            completa(dal, dry)
        return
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
    if kw == "ADDOME":
        completa(dal, dry)


main()
