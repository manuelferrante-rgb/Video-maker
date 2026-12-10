"""Guida RINFORZO (PDF con link ai video su Drive). Uso: python3 make_pdf.py -> guida_rinforzo.pdf"""
import pathlib
import subprocess

D = pathlib.Path(__file__).parent
V = lambda i: f"https://drive.google.com/file/d/{i}/view"
ES = [  # nome, schema, carico, come, [video]
 ("Good morning", "3 x 8", "50 kg", "Bilanciere sulle spalle, scendi con il busto fino a parallelo al terreno senza inarcare troppo la schiena. Risali spingendo il bacino in avanti.", [V("1CTQhv6HiYfent9vhRS0iUmVVsYcwQ9R4")]),
 ("Side bend con rotazione", "2 x 10", "22,5 kg", "In piedi, manubrio in una mano: piegati di lato e risali ruotando il busto. Lento e controllato.", [V("1fnGSqedYSzs4cN7325xL0upGJbO0rHou"), V("1jmd7Bty9aPcSvbdbiBWmDqyN68LStMjo")]),
 ("Flesso-estensione da seduto", "2 x 20", "22,5 kg", "Seduto, manubrio al petto: arrotola la schiena in avanti e torna dritto, una vertebra alla volta.", [V("1xvSwCAURz5bHYXPIVAezf7N5bP2PaWkg")]),
 ("RDL con un manubrio e rotazione", "2 x 8", "22,5 kg", "Un solo manubrio: scendi piegando le anche a gambe semitese e ruota il busto, poi risali controllando.", [V("1_4HSqjTESUGVspsKnObpYcJR4I-tEFmd"), V("1UMo66jAxpX1lUqCy5Wo2MdgaQHSjTtg_")]),
 ("GHD (estensioni della schiena)", "3 x 20", "leggero", "Bacino in appoggio, scendi con il busto e risali fino a corpo allineato, senza iperestendere.", [V("1QBmkNvysCujCdODbSzaSVHPO-Wd8EF0w")]),
 ("Landmine twist", "3 x 15-20", "leggero", "Bilanciere fissato a terra, braccia tese sopra la testa: porta il bilanciere da un lato all'altro ruotando busto e piedi insieme.", [V("1MH6zoKW9vmqYB0Y1OVkBZG_2thrmtZ-H")]),
 ("Leg raises", "3 x max", "corpo libero", "Appeso alla sbarra, sali con le gambe tese senza dondolare e scendi lento.", [V("1R2qZD-2CpAFp-GyRwE4wQ8CSNdH3duOx")]),
]

def card(n, e):
    nome, sch, car, come, vids = e
    btn = "".join(f'<a class="btn" href="{u}">▶ GUARDA IL VIDEO{" " + str(k+1) if len(vids) > 1 else ""}</a>' for k, u in enumerate(vids))
    return f'''<div class="card"><div class="num">{n}</div><div class="body">
<div class="top"><h3>{nome}</h3><div class="sch">{sch}</div></div>
<div class="car">Il mio carico: <b>{car}</b></div><p>{come}</p><div class="btns">{btn}</div></div></div>'''

F = "/usr/share/fonts/opentype/inter/"
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:I;src:url(file://{F}Inter-Regular.otf);font-weight:400}}
@font-face{{font-family:I;src:url(file://{F}Inter-SemiBold.otf);font-weight:600}}
@font-face{{font-family:I;src:url(file://{F}Inter-Black.otf);font-weight:900}}
@font-face{{font-family:I;src:url(file://{F}Inter-BlackItalic.otf);font-weight:900;font-style:italic}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{margin:0;font-family:I;background:#121418;color:#f2f2f2}}
.page{{width:210mm;height:297mm;overflow:hidden;padding:12mm 14mm 10mm;page-break-after:always;background:#121418}}
.page:last-child{{page-break-after:auto}}
.head{{display:flex;justify-content:space-between;align-items:center}}
.head img{{height:15mm}} .tag{{font-weight:900;font-style:italic;font-size:9pt;letter-spacing:.5px;color:#9aa0a6}}
h1{{font-weight:900;font-style:italic;font-size:54pt;margin:6mm 0 0;line-height:1}}
.hl{{display:inline-block;background:#e8662c;color:#fff;font-weight:900;font-style:italic;font-size:15pt;padding:2mm 4mm;margin-top:3mm}}
.intro{{font-size:11pt;line-height:1.5;color:#d6d6d6;margin:5mm 0 4mm}}
.rules{{border:1.5px solid #e8662c;border-radius:3mm;padding:3.5mm 5mm;margin-bottom:4mm}}
.rules h4{{margin:0 0 2mm;font-weight:900;font-style:italic;color:#e8662c;font-size:11pt}}
.rules li{{font-size:10pt;line-height:1.55;color:#e6e6e6}} .rules ul{{margin:0;padding-left:5mm}}
h2{{font-weight:900;font-style:italic;font-size:15pt;margin:4mm 0 3mm}} h2 span{{color:#e8662c}}
.card{{display:flex;gap:4mm;background:#1d2026;border-radius:3mm;padding:4mm;margin-bottom:3.5mm;break-inside:avoid}}
.num{{flex:0 0 10mm;height:10mm;background:#e8662c;color:#fff;font-weight:900;font-style:italic;font-size:15pt;display:flex;align-items:center;justify-content:center;border-radius:1.5mm}}
.body{{flex:1}} .top{{display:flex;justify-content:space-between;align-items:baseline;gap:3mm}}
h3{{margin:0;font-weight:900;font-style:italic;font-size:13pt}} .sch{{font-weight:900;font-style:italic;font-size:15pt;color:#e8662c;white-space:nowrap}}
.car{{font-size:9pt;color:#9aa0a6;margin-top:1mm}} .car b{{color:#f2f2f2;font-weight:600}}
p{{font-size:10pt;line-height:1.45;color:#d6d6d6;margin:2mm 0 3mm}}
.btns{{display:flex;gap:3mm}} .btn{{display:inline-block;background:#fff;color:#121418;text-decoration:none;font-weight:900;font-style:italic;font-size:9.5pt;padding:2mm 4mm;border-radius:1.5mm}}
.warn{{font-size:9.5pt;line-height:1.5;color:#bdbdbd;border-top:1px solid #333;padding-top:4mm;margin-top:5mm}}
.cta{{background:#e8662c;border-radius:3mm;padding:5mm;margin-top:6mm;color:#fff}}
.cta b{{font-weight:900;font-style:italic;font-size:14pt;display:block;margin-bottom:1mm}} .cta{{font-size:10.5pt;line-height:1.45}}
</style></head><body>
<div class="page"><div class="head"><img src="file://{D}/logo.png"><div class="tag">@_MANUELFERRANTE</div></div>
<h1>RINFORZO</h1><div class="hl">LA ROUTINE PER LA SCHIENA DOPO L'INFORTUNIO</div>
<div class="intro">Sotto 180 kg la mia schiena si è bloccata. Non mi sono fermato: ho cambiato cosa allenare.
Questi sono gli esercizi che ho fatto con il mio fisioterapista e che oggi restano nella mia programmazione.
Per ognuno trovi serie, ripetizioni, il carico che uso io e il video: tocca il pulsante bianco per guardarlo.</div>
<div class="rules"><h4>3 REGOLE PRIMA DI INIZIARE</h4><ul>
<li>Carico leggero: la schiena deve lavorare, non fare male. I miei carichi sono un riferimento, non un obiettivo.</li>
<li>Ogni ripetizione lenta e controllata, sempre uguale. Niente slanci.</li>
<li>Dolore acuto, o che scende verso la gamba: ti fermi e lo fai vedere al fisioterapista.</li></ul></div>
<h2>I 3 ESERCIZI <span>DEL VIDEO</span></h2>
{"".join(card(i+1, e) for i, e in enumerate(ES[:3]))}
</div>
<div class="page"><div class="head"><img src="file://{D}/logo.png"><div class="tag">GUIDA RINFORZO</div></div>
<h2>DA AGGIUNGERE <span>ALLA ROUTINE</span></h2>
{"".join(card(i+4, e) for i, e in enumerate(ES[3:]))}
<div class="warn">Ogni schiena è diversa: questa è la routine che ho usato io, non una terapia. Falla sempre con il via libera del tuo fisioterapista.</div>
<div class="cta"><b>VUOI UNA PROGRAMMAZIONE COSTRUITA SU DI TE?</b>Scrivimi ANALISI in DM su Instagram (@_manuelferrante): guardo come ti muovi e ti dico da dove partirei.</div>
</div></body></html>'''
(D / "guida.html").write_text(html)
subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
    "--allow-file-access-from-files", f"--print-to-pdf={D / 'guida_rinforzo.pdf'}", f"file://{D}/guida.html"],
    check=True, capture_output=True)
print("ok")
