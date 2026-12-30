"""Da media.json (+ is_shared_to_feed) alle righe dell'archivio contenuti: reel, caroselli e set di storie (dal repo).
Uso: python3 projects/archivio/build_rows.py -> rows.json + archivio_contenuti.xlsx"""
import glob, json, os, re, ast, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
media = json.load(open(f"{D}/media.json"))
for m in media:
    if "feed" not in m:
        try:
            m["feed"] = json.load(urllib.request.urlopen(f"https://graph.facebook.com/v21.0/{m['id']}?fields=is_shared_to_feed")).get("is_shared_to_feed")
        except Exception:
            m["feed"] = None
json.dump(media, open(f"{D}/media.json", "w"), ensure_ascii=False, indent=1)
TEMI = [("GoodLift", r"goodlift|valida|no rep"), ("Muscle up", r"muscle ?up"), ("Trazioni", r"trazion|pull ?up|chin"),
        ("Dip", r"\bdip"), ("Squat", r"squat"), ("Panca", r"panca|bench"), ("Stacco", r"stacco|deadlift"),
        ("Addome", r"addom|core"), ("Infortunio/dolore", r"infortun|dolor|schiena|spalla|fastidio"),
        ("Programmazione", r"programm|scheda|split|volume|scarico"), ("Gara", r"gara|totale|record")]
def tema(c):
    c = c.lower()
    for n, p in TEMI:
        if re.search(p, c): return n
    return "Altro"
def esito(v, tipo):
    if v is None: return "n.d."
    if tipo == "Carosello": return "Bene" if v >= 1000 else ("Medio" if v >= 500 else "Male")
    return "Molto bene" if v >= 3000 else "Bene" if v >= 1500 else "Medio" if v >= 700 else "Male"
rows = []
for m in media:
    i = m.get("ins", {}); cap = (m.get("caption") or "").strip()
    tipo = "Carosello" if m["media_type"] == "CAROUSEL_ALBUM" else "Reel"
    v = i.get("views") or (i.get("reach") if i else None)
    avg = i.get("ig_reels_avg_watch_time")
    stato = ""  # is_shared_to_feed non e' affidabile per i reel vecchi e per i trial spostati nel feed
    if tipo == "Carosello": stato = "Feed"
    e = esito(v, tipo)
    riuso = {"Male": "Storie / rifare con gancio nuovo", "Medio": "Storie o ads (se tecnico)", "Bene": "Feed / ads", "Molto bene": "Fissato / ads / format da ripetere"}.get(e, "")
    rows.append({"data": m["timestamp"][:10], "tipo": tipo, "stato": stato, "tema": tema(cap),
                 "titolo": cap.split("\n")[0][:110] or "(senza caption)", "views": v, "reach": i.get("reach"),
                 "media_s": round(avg / 1000, 1) if avg else None, "like": i.get("likes", m.get("like_count")),
                 "commenti": i.get("comments", m.get("comments_count")), "salvataggi": i.get("saved"),
                 "condivisioni": i.get("shares"), "esito": e, "riuso": riuso, "link": m["permalink"]})
# storie: un set per script del repo
for p in sorted(glob.glob(f"{R}/stories_*.py")):
    try:
        doc = ast.get_docstring(ast.parse(open(p).read())) or ""
    except Exception:
        doc = ""
    first = doc.split("\n")[0][:140] if doc else os.path.basename(p)
    dm = re.search(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", doc)
    data = f"2026-{int(dm.group(2)):02d}-{int(dm.group(1)):02d}" if dm else ""
    rows.append({"data": data, "tipo": "Storie (set)", "stato": "Pubblicate", "tema": tema(doc), "titolo": first,
                 "views": None, "reach": None, "media_s": None, "like": None, "commenti": None, "salvataggi": None,
                 "condivisioni": None, "esito": "n.d.", "riuso": "Ripubblicabili per i nuovi follower",
                 "link": f"projects/{os.path.basename(p)}"})
rows.sort(key=lambda r: r["data"], reverse=True)
json.dump(rows, open(f"{D}/rows.json", "w"), ensure_ascii=False, indent=1)
print(len(rows), sum(r["tipo"] == "Reel" for r in rows), sum(r["tipo"] == "Carosello" for r in rows), sum(r["tipo"] == "Storie (set)" for r in rows))
