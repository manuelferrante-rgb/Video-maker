#!/usr/bin/env python3
"""Commenti senza risposta di Manuel sui post recenti (richiesta di Manuel 26/12).
Uso: python3 projects/commenti_da_rispondere.py [N post, default 3]
Per ogni conversazione sotto un post: se l'ultimo messaggio NON e' di _manuelferrante, la stampa con l'id del
commento a cui rispondere (risposta: POST /{id}/replies, sempre sul commento principale, con @username davanti).
Stile di Manuel (26/12): complimento breve + domanda personale (peso corporeo, da quanto ti alleni, come le alleni),
1-2 emoji tra 🔥🙌💪🏻❤️🤝. L'API NON permette di mettere like ai commenti ne' di seguire persone: quelli li fa Manuel.
Si risponde SOLO dopo l'ok di Manuel, commento per commento."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from ig_api import get, IG

ME = "_manuelferrante"
n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
for m in get(f"{IG}/media", fields="id,caption,timestamp,permalink", limit=n)["data"]:
    print(f"\n=== {m['permalink']}  ({(m.get('caption') or '')[:45]!r})")
    url, comm = f"{m['id']}/comments", []
    d = get(url, fields="id,text,username,timestamp,replies{id,text,username,timestamp}", limit=100)
    comm += d["data"]
    for c in comm:
        if c["username"] == ME:
            continue
        thread = [c] + sorted(c.get("replies", {}).get("data", []), key=lambda r: r["timestamp"])
        if thread[-1]["username"] == ME:
            continue
        print(f"- [{c['id']}] @{c['username']}: {c['text']}")
        for r in thread[1:]:
            print(f"    -> @{r['username']}: {r['text']}")
