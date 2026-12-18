#!/usr/bin/env python3
"""Contatti da parola chiave: commenti dei reel + DM, con lo stato della conversazione.
Uso: python3 projects/lead_tracker.py [n_media=30]  -> stampa la tabella e la salva in projects/lead_tracker.md.
Legge solo (Graph API, token iniettato dal proxy). Stato DM: chi ha scritto per ultimo, se Manuel ha mandato
domande/guida/link, se il contatto ha risposto. Le richieste di messaggio non accettate risultano senza risposta."""
import sys, re, datetime
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import ig_api as A

KEYS = ["RINFORZO", "SCHIENA", "TRAZIONI", "SCHEDA", "ANALISI", "GARA", "STREET", "PANCA", "GOMITO", "ADDOME", "STACCO", "SQUAT", "SCALA"]
ME = "_manuelferrante"
PAGE = "1266592886533986"
kw = lambda t: next((k for k in KEYS if re.search(rf"\b{k}\b", (t or "").upper())), None)


def comment_leads(n):
    out = {}
    for m in A.get(f"{A.IG}/media", fields="id,caption,timestamp,comments_count", limit=n)["data"]:
        if not m.get("comments_count"):
            continue
        reel = (m.get("caption") or "").split("\n")[0][:38]
        for c in A.get(f"{m['id']}/comments", fields="username,text,timestamp,replies{username,text}", limit=100)["data"]:
            k = kw(c["text"])
            if c.get("username") == ME or not k:
                continue
            rep = any(r.get("username") == ME for r in c.get("replies", {}).get("data", []))
            out.setdefault(c["username"], dict(key=k, src=f"commento: {reel} ({m['timestamp'][5:10]})",
                                               when=c["timestamp"][:16], reply_comm=rep))
    return out


def conversations(pages=5):
    conv, url = {}, (f"{PAGE}/conversations", dict(platform="instagram", limit=20,
                     fields="participants,updated_time,messages.limit(15){message,from,created_time}"))
    r = A.get(*url[:1], **url[1])
    for _ in range(pages):
        for c in r["data"]:
            u = next((p.get("username") for p in c["participants"]["data"] if p.get("username") != ME), None)
            conv[u] = list(reversed(c["messages"]["data"]))
        nxt = r.get("paging", {}).get("cursors", {}).get("after")
        if not nxt or not r.get("paging", {}).get("next"):
            break
        r = A.get(url[0], after=nxt, **url[1])
    return conv


def status(msgs):
    if msgs is None:
        return "nessun DM visibile (da scrivere o richiesta non partita)"
    mine = [m for m in msgs if m["from"].get("username") == ME]
    theirs = [m for m in msgs if m["from"].get("username") != ME]
    txt = " ".join((m.get("message") or "") for m in mine).lower()
    sent = []
    if "dimmi" in txt or "come ti alleni" in txt:
        sent.append("domande")
    if "drive.google" in txt or "guida" in txt:
        sent.append("guida")
    if "whatsapp" in txt or "wha" in txt:
        sent.append("WhatsApp")
    last = msgs[-1]["from"].get("username") if msgs else None
    s = f"Manuel: {', '.join(sent) or 'messaggio'}; "
    s += f"risposte del contatto: {len(theirs)}" if theirs else "il contatto NON ha mai risposto (richiesta da accettare?)"
    s += "; ultimo a scrivere: " + ("Manuel" if last == ME else "il contatto -> RISPONDERE")
    return s


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    leads = comment_leads(n)
    conv = conversations()
    for u, msgs in conv.items():  # parola chiave scritta direttamente in DM
        for m in msgs:
            k = kw(m.get("message"))
            recente = m["created_time"][:10] >= (datetime.date.today() - datetime.timedelta(days=14)).isoformat()
            if k and recente and m["from"].get("username") == u and u not in leads:
                leads[u] = dict(key=k, src="DM diretto", when=m["created_time"][:16], reply_comm=None)
    rows = sorted(leads.items(), key=lambda x: x[1]["when"], reverse=True)
    oggi = datetime.date.today().isoformat()
    md = [f"# Contatti da parola chiave (aggiornato {oggi}, `python3 projects/lead_tracker.py`)", "",
          "| contatto | parola | da dove | quando | risposta al commento | stato DM |", "|---|---|---|---|---|---|"]
    for u, d in rows:
        rc = "-" if d["reply_comm"] is None else ("si'" if d["reply_comm"] else "NO")
        md.append(f"| {u} | {d['key']} | {d['src']} | {d['when'].replace('T', ' ')} | {rc} | {status(conv.get(u))} |")
    out = "\n".join(md) + "\n"
    open(__file__.rsplit("/", 1)[0] + "/lead_tracker.md", "w").write(out)
    print(out)
