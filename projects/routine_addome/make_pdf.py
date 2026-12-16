"""Routine ADDOME (16/12): PDF gratis (base, 4 esercizi, solo serie x rip) e PDF completo a pagamento (8 esercizi,
2 sedute A/B, progressione di 4 settimane). Esercizi e carichi dalla scheda di Manuel ("Manuel 4") + leg raises 3 x max,
plank zavorrato 3 x 20-30", good morning e russian twist aggiunti. Foto = fotogrammi dei video, link ai video su Drive
(cartella 1v35UYwKGfgUFYo07FdaJdYZtvN8Acj0r, visibile con il link).
Uso: python3 make_pdf.py -> routine_addome_base.pdf, routine_addome_completa.pdf"""
import pathlib
import subprocess

D = pathlib.Path(__file__).parent
SRC = pathlib.Path("/home/user/Video-maker/src_addome")
V = lambda i: f"https://drive.google.com/file/d/{i}/view"
# chiave: nome, schema base, come, video id, file sorgente, secondo del fotogramma
EX = {
 "legraise": ("Leg raises alla sbarra", "3 x max", "Appeso alla sbarra, sali con le gambe tese senza dondolare e scendi lento. Le ripetizioni finiscono quando non riesci più a salire senza slancio.", "1U-DlWm9cQBMhBJktwzR1TqrbB0jouU51", "IMG_9790.mov", 3.0),
 "situp": ("Sit-up al GHD lenti con rotazione", "3 x max", "Piedi bloccati, scendi lento fino a busto parallelo al terreno, risali e ruota il busto verso un lato, alternando. Niente slanci.", "1iEjP6QJxZpFySp85bdpRS2iUuFR3iii3", "IMG_9865.MOV", 9.0),
 "pallof": ("Pallof press in ginocchio + rotazione", "3 x 12 per lato", "In ginocchio, elastico fissato di lato: spingi le mani in avanti senza farti tirare, poi ruota il busto lontano dall'elastico e torna. Io aggiungo un disco da 5 kg.", "15wrIPouG50-6p7TVAUKUu6PBB18MD42z", "IMG_9867.MOV", 26.0),
 "plank": ("Plank zavorrato", "3 x 20-30\"", "Avambracci a terra e disco sulla schiena: corpo in linea, glutei e addome contratti, respira senza perdere la posizione.", "1YGznFzDZUHD-De1cx1JmXY4xkZBEeJhe", "IMG_5524.MOV", 3.0),
 "russian": ("Russian twist landmine", "3 x 10 per lato", "Seduto a terra con il bilanciere fissato in un angolo: portalo da un fianco all'altro ruotando il busto, braccia quasi tese.", "1Z-RG91YBT_xfF7Z8MK77iIcgQ1bd2FJQ", "IMG_9956.MOV", 10.0),
 "landmine": ("Landmine twist in piedi", "3 x 8 per lato", "In piedi, bilanciere fissato a terra e braccia tese sopra la testa: portalo da un lato all'altro ruotando busto e piedi insieme.", "1IhBM4n1UFsdIviscS_eWlA-wyd036F3I", "IMG_9473.MOV", 30.0),
 "sidehyper": ("Side hyperextension", "3 x 12-15 per lato", "Di fianco sul GHD con i piedi bloccati: scendi di lato e risali fino a corpo allineato, lento e controllato.", "115nxRnizk_DpOqPMWVDMvTjIeAtTlkO_", "IMG_9958.MOV", 5.0),
 "ghd": ("GHD (estensioni della schiena)", "3 x 10-12", "Bacino in appoggio e piedi bloccati: scendi con il busto e risali fino a corpo allineato, senza iperestendere. Per caricarlo tieni un disco al petto.", "1U0mEyIx1SiIHXsn1PPW-uGcW1_3juIbP", "IMG_9469.MOV", 20.0),
 "sidebend": ("Side bend con rotazione", "2 x 10 per lato", "In piedi, manubrio in una mano: piegati di lato e risali ruotando il busto. Lento e controllato.", "1AHsCVz0FBPLBGrVnzEoQKj-ODZ691_9K", "IMG_9462.MOV", 5.0),
 "flesso": ("Flesso-estensione da seduto", "2 x 20", "Seduto, manubrio al petto: arrotola la schiena in avanti e torna dritto, una vertebra alla volta. Carico leggero.", "1HkuCidBXmesuK8hpptSqdyAJvf0EOg39", "IMG_9464.MOV", 30.0),
 "gm": ("Good morning", "3 x 8", "Bilanciere sulle spalle, scendi con il busto fino a parallelo al terreno senza inarcare la schiena. Risali spingendo il bacino in avanti.", "1aqfD1gKEWyE1UZ7tAIzU_pFP6gI3xXP3", "IMG_9454.MOV", 12.0),
 "jefferson": ("Jefferson curl", "2 x 8", "In piedi su un rialzo con un bilanciere leggero: scendi arrotolando la schiena una vertebra alla volta verso i piedi, poi risali srotolando. Lento, carico leggero.", "19Fb3n6UjwO0G-mKHsdndH3iJRpBsop5A", "IMG_9787.MOV", 24.0),
}
for k, e in EX.items():                                   # fotogrammi per le foto degli esercizi
    out = D / f"ph_{k}.jpg"
    if not out.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(e[5]), "-i", str(SRC / e[4]), "-frames:v", "1",
                        "-vf", "scale=480:-2", "-q:v", "3", str(out)], check=True)
cover = D / "ph_cover.jpg"                               # foto iniziale zoomata sull'addome (Manuel 16/12)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.0", "-i", str(SRC / "live.mov"), "-frames:v", "1",
                "-vf", "crop=440:592:560:820", "-q:v", "2", str(cover)], check=True)

# BASE (gratis): 2 sedute, solo serie x ripetizioni. PRO: 2 sedute da 6 esercizi + progressione di CARICO sugli
# esercizi zavorrabili (Manuel 16/12: progressione solo dove si puo' aumentare il peso)
BA = ["situp", "ghd", "legraise", "plank"]           # ordine di Manuel 16/12
BB = ["pallof", "russian", "sidehyper"]
A = ["gm", "situp", "ghd", "legraise", "plank", "landmine"]          # giorno 1 parte con il good morning
B = ["pallof", "russian", "sidehyper", "sidebend", "flesso", "jefferson"]  # Jefferson curl sempre ultimo
STEP = ["carico base", "+2,5 kg", "+5 kg", "+7,5 kg"]
PROG = {   # progressione di carico dove serve; leg raises, sit-up, flesso-estensione e Jefferson restano uguali (+ peso se riesci)
 "gm": ["3 x 12 @RPE 7", "3 x 12 @RPE 8", "3 x 12 @RPE 7", "3 x 12 @RPE 8"],     # come nella scheda di Manuel (12@7/12@8)
 "situp": ["3 x max", "3 x max", "3 x max (+ peso se riesci)", "3 x max (+ peso se riesci)"],
 "ghd": ["3 x 10-12 corpo libero", "3 x 10-12 +5 kg", "3 x 10-12 +7,5 kg", "3 x 10-12 +10 kg"],
 "legraise": ["3 x max", "3 x max", "3 x max", "3 x max"],
 "plank": ["3 x 20-30\" base", "3 x 20-30\" +2,5 kg", "3 x 20-30\" +5 kg", "3 x 20-30\" +7,5 kg"],
 "landmine": ["3 x 8/lato base", "3 x 8/lato +2,5 kg", "3 x 8/lato +5 kg", "3 x 8/lato +7,5 kg"],
 "pallof": ["3 x 12/lato elastico", "3 x 12/lato +2,5 kg", "3 x 12/lato +5 kg", "3 x 12/lato +7,5 kg"],
 "russian": ["3 x 10/lato base", "3 x 10/lato +2,5 kg", "3 x 10/lato +5 kg", "3 x 10/lato +7,5 kg"],
 "sidehyper": ["3 x 12-15/lato corpo libero", "3 x 12-15/lato +2,5 kg", "3 x 12-15/lato +5 kg", "3 x 12-15/lato +7,5 kg"],
 "sidebend": ["2 x 10/lato base", "2 x 10/lato +2,5 kg", "2 x 10/lato +5 kg", "2 x 10/lato +7,5 kg"],
 "flesso": ["2 x 20", "2 x 20", "2 x 20 (+ peso se riesci)", "2 x 20 (+ peso se riesci)"],
 "jefferson": ["2 x 8", "2 x 8", "2 x 8 (+ peso se riesci)", "2 x 8 (+ peso se riesci)"],
}


def card(n, k, sch=None):
    nome, s, come, vid = EX[k][:4]
    return f'''<div class="card"><img class="ph" src="file://{D}/ph_{k}.jpg"><div class="body">
<div class="top"><div class="num">{n}</div><h3>{nome}</h3></div><div class="sch">{sch or s}</div><p>{come}</p>
<a class="btn" href="{V(vid)}">▶ GUARDA IL VIDEO</a></div></div>'''


F = "/usr/share/fonts/opentype/inter/"
CSS = f'''@font-face{{font-family:I;src:url(file://{F}Inter-Regular.otf);font-weight:400}}
@font-face{{font-family:I;src:url(file://{F}Inter-SemiBold.otf);font-weight:600}}
@font-face{{font-family:I;src:url(file://{F}Inter-Black.otf);font-weight:900}}
@font-face{{font-family:I;src:url(file://{F}Inter-BlackItalic.otf);font-weight:900;font-style:italic}}
@page{{size:A4;margin:0}} *{{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{margin:0;font-family:I;background:#121418;color:#f2f2f2}}
.page{{width:210mm;height:297mm;overflow:hidden;padding:12mm 14mm 10mm;page-break-after:always;background:#121418;position:relative}}
.page:last-child{{page-break-after:auto}}
.head{{display:flex;justify-content:space-between;align-items:center}} .head img{{height:15mm}}
.tag{{font-weight:900;font-style:italic;font-size:9pt;letter-spacing:.5px;color:#9aa0a6}}
h1{{font-weight:900;font-style:italic;font-size:58pt;margin:5mm 0 0;line-height:1}}
.hl{{display:inline-block;background:#e8662c;color:#fff;font-weight:900;font-style:italic;font-size:15pt;padding:2mm 4mm;margin-top:3mm}}
.hero{{display:flex;gap:5mm;margin:5mm 0 4mm;align-items:stretch}} .hero img{{width:52mm;height:70mm;object-fit:cover;border-radius:3mm}}
.intro{{font-size:11pt;line-height:1.5;color:#d6d6d6}}
.rules{{border:1.5px solid #e8662c;border-radius:3mm;padding:3.5mm 5mm;margin-bottom:4mm}}
.rules h4{{margin:0 0 2mm;font-weight:900;font-style:italic;color:#e8662c;font-size:11pt}}
.rules li{{font-size:10pt;line-height:1.55;color:#e6e6e6}} .rules ul{{margin:0;padding-left:5mm}}
h2{{font-weight:900;font-style:italic;font-size:15pt;margin:4mm 0 3mm}} h2 span{{color:#e8662c}}
.card{{display:flex;gap:4mm;background:#1d2026;border-radius:3mm;padding:3.5mm;margin-bottom:3mm;break-inside:avoid}}
.ph{{width:30mm;height:40mm;object-fit:cover;border-radius:2mm;flex:0 0 30mm}}
.num{{width:8mm;height:8mm;background:#e8662c;color:#fff;font-weight:900;font-style:italic;font-size:12pt;display:flex;align-items:center;justify-content:center;border-radius:1.5mm;flex:0 0 8mm}}
.body{{flex:1}} .top{{display:flex;gap:3mm;align-items:center}}
h3{{margin:0;font-weight:900;font-style:italic;font-size:12.5pt}} .sch{{font-weight:900;font-style:italic;font-size:14pt;color:#e8662c;margin:1.5mm 0 0}}
p{{font-size:9.5pt;line-height:1.42;color:#d6d6d6;margin:1.5mm 0 2.5mm}}
.btn{{display:inline-block;background:#fff;color:#121418;text-decoration:none;font-weight:900;font-style:italic;font-size:9pt;padding:1.8mm 3.5mm;border-radius:1.5mm}}
.cta{{background:#e8662c;border-radius:3mm;padding:5mm;margin-top:5mm;color:#fff;font-size:10.5pt;line-height:1.45}}
.cta b{{font-weight:900;font-style:italic;font-size:14pt;display:block;margin-bottom:1mm}}
table{{width:100%;border-collapse:collapse;font-size:9.5pt;margin-bottom:4mm}}
th{{background:#e8662c;color:#fff;font-weight:900;font-style:italic;padding:2mm;text-align:left}}
td{{padding:2mm;border-bottom:1px solid #2c3038;color:#e6e6e6}} td:first-child{{font-weight:600;color:#fff}}
.note{{font-size:9.5pt;line-height:1.5;color:#bdbdbd}}'''


IG = "https://www.instagram.com/_manuelferrante"


def head(tag):
    if tag == "@_MANUELFERRANTE":
        tag = f'<a href="{IG}" style="color:#9aa0a6;text-decoration:none">@_MANUELFERRANTE</a>'
    return f'<div class="head"><img src="file://{D}/logo.png"><div class="tag">{tag}</div></div>'


def render(name, body):
    h = D / f"{name}.html"
    h.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>')
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    "--allow-file-access-from-files", f"--print-to-pdf={D / (name + '.pdf')}", f"file://{h}"],
                   check=True, capture_output=True)


INTRO = ("La routine che mi ha permesso di ottenere questo risultato: non solo estetica, ma anche rinforzo. "
         "Un core forte regge la schiena sotto i carichi pesanti e ti fa spingere meglio in ogni alzata.")

# ---------- BASE (gratis): 4 esercizi, solo serie x ripetizioni
base = f'''<div class="page">{head("@_MANUELFERRANTE")}
<h1>ADDOME</h1><div class="hl">LA ROUTINE BASE</div>
<div class="hero"><img src="file://{cover}"><div class="intro">{INTRO}<br><br>Qui trovi le 2 sedute da cui partire, con
serie e ripetizioni. Tocca il pulsante bianco per guardare il video di ognuno.</div></div>
<div class="rules"><h4>COME FARLA</h4><ul>
<li>2 sedute a settimana a fine allenamento: seduta A in un giorno, seduta B almeno 2 giorni dopo.</li>
<li>Recupero 1'30" tra le serie.</li>
<li>Ogni ripetizione lenta e controllata: niente slanci.</li></ul></div>
<div class="cta"><b>VUOI LA VERSIONE COMPLETA?</b>12 esercizi, 2 sedute e una progressione di 4 settimane.
Scrivimi COMPLETA in DM su Instagram (<a href="{IG}" style="color:#fff;font-weight:900;text-decoration:underline">@_manuelferrante</a>).</div></div>
<div class="page">{head("ROUTINE ADDOME BASE")}
<h2>SEDUTA A <span>· FLESSIONE, ESTENSIONE E ISOMETRIA</span></h2>
{"".join(card(i + 1, k) for i, k in enumerate(BA))}
</div>
<div class="page">{head("ROUTINE ADDOME BASE")}
<h2>SEDUTA B <span>· ROTAZIONE E FIANCHI</span></h2>
{"".join(card(i + 5, k) for i, k in enumerate(BB))}
</div>'''
render("routine_addome_base", base)

# ---------- COMPLETA (a pagamento): 8 esercizi, sedute A/B, progressione 4 settimane
rows = lambda ks: "".join(f"<tr><td>{EX[k][0]}</td>" + "".join(f"<td>{x}</td>" for x in PROG[k]) + "</tr>" for k in ks)
full = f'''<div class="page">{head("@_MANUELFERRANTE")}
<h1>ADDOME</h1><div class="hl">IL PROGRAMMA COMPLETO · 4 SETTIMANE</div>
<div class="hero"><img src="file://{cover}"><div class="intro">{INTRO}<br><br>Questo è il programma completo: 12 esercizi divisi
in 2 sedute e una progressione di 4 settimane sul carico, per lavorare su tutti i lati del core: flessione,
anti-estensione, rotazione, fianchi e schiena.</div></div>
<div class="rules"><h4>COME USARLO</h4><ul>
<li>2 sedute a settimana a fine allenamento: seduta A in un giorno, seduta B almeno 2 giorni dopo.</li>
<li>Recupero 1'30" tra le serie. Ogni ripetizione lenta e controllata.</li>
<li>Le serie restano sempre uguali: dove indicato aumenti il carico ogni settimana (tabella in fondo).
Aumenti solo se la settimana prima hai chiuso tutte le serie pulite, altrimenti la ripeti.</li></ul></div>
</div>
<div class="page">{head("PROGRAMMA ADDOME · SEDUTA A")}
<h2>SEDUTA A <span>· FLESSIONE, ESTENSIONE E ISOMETRIA</span></h2>
{"".join(card(i + 1, k, "Settimana 1: " + PROG[k][0]) for i, k in enumerate(A[:4]))}
</div>
<div class="page">{head("PROGRAMMA ADDOME · SEDUTA A")}
{"".join(card(i + 5, k, "Settimana 1: " + PROG[k][0]) for i, k in enumerate(A[4:]))}
</div>
<div class="page">{head("PROGRAMMA ADDOME · SEDUTA B")}
<h2>SEDUTA B <span>· ROTAZIONE E FIANCHI</span></h2>
{"".join(card(i + 7, k, "Settimana 1: " + PROG[k][0]) for i, k in enumerate(B[:4]))}
</div>
<div class="page">{head("PROGRAMMA ADDOME · SEDUTA B")}
{"".join(card(i + 11, k, "Settimana 1: " + PROG[k][0]) for i, k in enumerate(B[4:]))}
</div>
<div class="page">{head("PROGRAMMA ADDOME · PROGRESSIONE")}
<h2>LA PROGRESSIONE <span>DI 4 SETTIMANE</span></h2>
<div class="note" style="margin-bottom:3mm">Le serie restano sempre uguali. Dove indicato aumenta il carico (rispetto alla
settimana 1). Leg raises, sit-up, flesso-estensione e Jefferson curl restano uguali: se riesci, alza un po' il peso. RPE 7 = ti restano 3 ripetizioni, RPE 8 = te ne restano 2.</div>
<table><tr><th>SEDUTA A</th><th>SETT. 1</th><th>SETT. 2</th><th>SETT. 3</th><th>SETT. 4</th></tr>{rows(A)}</table>
<table><tr><th>SEDUTA B</th><th>SETT. 1</th><th>SETT. 2</th><th>SETT. 3</th><th>SETT. 4</th></tr>{rows(B)}</table>
<div class="note">Il carico base lo scegli tu: deve permetterti di chiudere tutte le serie in buona posizione.
Ogni ripetizione pulita, senza slancio. "max" = fino a quando riesci a fare ripetizioni pulite.</div>
<div class="cta"><b>VUOI UNA PROGRAMMAZIONE COSTRUITA SU DI TE?</b>Compila il form su <a href=\"https://manuelferrante.it\" style=\"color:#fff;font-weight:900;text-decoration:underline\">manuelferrante.it</a>: analizzo le tue
alzate e ti dico da dove partirei.</div>
</div>'''
render("routine_addome_completa", full)
print("ok")
