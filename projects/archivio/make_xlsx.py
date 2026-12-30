"""rows.json -> archivio_contenuti.xlsx (fogli: Reel, Caroselli, Storie). Uso: python3 projects/archivio/make_xlsx.py"""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
D = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(f"{D}/rows.json"))
COLS = [("Data", "data", 11), ("Tema", "tema", 15), ("Titolo / primo testo", "titolo", 60), ("Esito", "esito", 11),
        ("Views", "views", 9), ("Media visione (s)", "media_s", 10), ("Like", "like", 7), ("Commenti", "commenti", 9),
        ("Salvataggi", "salvataggi", 10), ("Condivisioni", "condivisioni", 11), ("Come riusarlo", "riuso", 30),
        ("Link", "link", 14), ("Nell'album", None, 10), ("Note", None, 30), ("Codice", "link", 14)]
FILL = {"Molto bene": "C6EFCE", "Bene": "E2F0D9", "Medio": "FFF2CC", "Male": "F8CBAD"}
wb = Workbook(); first = True
for nome, tipo in [("Reel", "Reel"), ("Caroselli", "Carosello"), ("Storie", "Storie (set)")]:
    ws = wb.active if first else wb.create_sheet(); first = False; ws.title = nome
    ws.append([c[0] for c in COLS])
    sel = [r for r in rows if r["tipo"] == tipo]
    for r in sel:
        ws.append([r.get(k) if k else None for _, k, _ in COLS])
        i = ws.max_row
        if r["link"].startswith("http"):
            c = ws.cell(i, 12); c.value = "Apri"; c.hyperlink = r["link"]; c.font = Font(color="0563C1", underline="single")
        else:
            ws.cell(i, 12).value = r["link"]
        e = ws.cell(i, 4)
        if r["esito"] in FILL: e.fill = PatternFill("solid", fgColor=FILL[r["esito"]])
        ws.cell(i, 3).alignment = Alignment(wrap_text=True, vertical="top")
    for j, (_, _, w) in enumerate(COLS, 1):
        ws.column_dimensions[ws.cell(1, j).column_letter].width = w
    ws.freeze_panes = "A2"
    t = Table(displayName=f"T{nome}", ref=f"A1:{ws.cell(1, len(COLS)).column_letter}{max(2, ws.max_row)}")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t)
wb.save(f"{D}/archivio_contenuti.xlsx"); print("ok")
