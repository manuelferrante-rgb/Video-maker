"""Confronta rows.json con il Foglio Google dell'archivio e prepara SOLO cio' che serve scrivere.
Non tocca mai le colonne di Manuel: M (Nell'album) e N (Note).
Uso: python3 projects/archivio/sync_sheet.py <codici.json>
codici.json = {"Reel": [...], "Caroselli": [...], "Storie": [...]}: colonna O (Codice) di ogni foglio, dalla riga 2, in ordine.
Stampa per ogni foglio: "nuove" (righe A:O da accodare con append_values) e "numeri" (blocco D2:J da riscrivere con
update_values, nello stesso ordine del foglio; null = cella da non toccare). Il link e' una formula HYPERLINK;
la data ha l'apostrofo davanti perche' resti testo come le altre righe (altrimenti l'ordinamento si rompe)."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(f"{D}/rows.json")); cod = json.load(open(sys.argv[1]))
NUM = ["esito", "views", "media_s", "like", "commenti", "salvataggi", "condivisioni"]
out = {}
for foglio, tipo in [("Reel", "Reel"), ("Caroselli", "Carosello"), ("Storie", "Storie (set)")]:
    per = {r["link"]: r for r in rows if r["tipo"] == tipo}
    if foglio not in cod or (per and not cod[foglio]):
        sys.exit(f"Codici mancanti per il foglio {foglio}: rileggere la colonna O (altrimenti si duplicano le righe)")
    visti = set(cod[foglio])
    nuove = sorted((r for k, r in per.items() if k not in visti), key=lambda r: r["data"])
    riga = lambda r: ["'" + r["data"] if r["data"] else "", r["tema"], r["titolo"]] + [r[k] if r[k] is not None else "" for k in NUM] + [
        r["riuso"], f'=HYPERLINK("{r["link"]}";"Apri")' if r["link"].startswith("http") else r["link"], "", "", r["link"]]
    out[foglio] = {"nuove": [riga(r) for r in nuove],
                   "numeri": [[per[c][k] if c in per else None for k in NUM] for c in cod[foglio]] if tipo != "Storie (set)" else []}
print(json.dumps(out, ensure_ascii=False))
