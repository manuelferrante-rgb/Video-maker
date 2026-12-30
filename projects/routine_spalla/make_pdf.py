"""Routine ESTENSIONE SPALLA (30/12): PDF gratis per chi commenta SPALLA sotto il reel dip "Hai fastidio alla spalla?".
Esercizi e indicazioni presi SOLO dal video di Manuel (YouTube short "Mobilita' in estensione di spalla",
https://youtube.com/shorts/c1MCHXCPl-o; file in src_spalla/routine.mp4). Niente serie/ripetizioni inventate: Manuel
dice "in dinamica (qualche ripetizione) o in isometria". Stile = routine_addome/make_pdf.py.
Uso: python3 make_pdf.py -> routine_estensione_spalla.pdf"""
import pathlib
import subprocess

D = pathlib.Path(__file__).parent
YT = "https://youtube.com/shorts/c1MCHXCPl-o"
IG = "https://www.instagram.com/_manuelferrante"
EX = [  # nome, come farlo, modalita'
    ("Dislocazioni con l'elastico", "Elastico largo in mano e braccia tese: portalo da davanti fin dietro la schiena e torna. "
     "Servono a sciogliere la spalla prima di tutto il resto.", "In dinamica"),
    ("Bastone dietro la schiena", "Impugna il bastone dietro la schiena e fai movimenti indietro e avanti, piano, "
     "allontanandolo dal corpo un po' di più a ogni ripetizione.", "In dinamica"),
    ("Elastico al palo: apri e chiudi", "Aggancia l'elastico a un palo dietro di te e fatti tirare: apri e chiudi le braccia. "
     "Una sorta di stretching dinamico per pettorale e parte davanti della spalla.", "In dinamica"),
    ("Dip con i piedi in assistenza", "Mani sulla panca dietro di te e piedi a terra: scendi nel dip e resta in basso. "
     "I piedi ti tolgono peso, così lavori sulla profondità senza carico.", "Isometria (o qualche ripetizione)"),
    ("Allungamento a terra", "Sdraiati a terra con le mani appoggiate sulla panca dietro di te e lascia allungare bene "
     "le braccia indietro.", "Isometria (o qualche ripetizione)"),
    ("Elastico dall'alto", "Aggancia l'elastico in alto, prendilo con le braccia dietro e fatti tirare. Tieni la "
     "posizione oppure scendi e sali piano, andando ogni volta un po' più su.", "Isometria o dinamica"),
    ("Stretching del pettorale", "Mano appoggiata al palo, ruota il busto dalla parte opposta fino a sentire allungare "
     "il pettorale. Da tutti e due i lati.", "Isometria"),
]

F = "/usr/share/fonts/opentype/inter/"
CSS = f'''@font-face{{font-family:I;src:url(file://{F}Inter-Regular.otf);font-weight:400}}
@font-face{{font-family:I;src:url(file://{F}Inter-SemiBold.otf);font-weight:600}}
@font-face{{font-family:I;src:url(file://{F}Inter-Black.otf);font-weight:900}}
@font-face{{font-family:I;src:url(file://{F}Inter-BlackItalic.otf);font-weight:900;font-style:italic}}
@page{{size:A4;margin:0}} *{{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{margin:0;font-family:I;background:#121418;color:#f2f2f2}}
.page{{width:210mm;height:297mm;overflow:hidden;padding:12mm 14mm 10mm;page-break-after:always;background:#121418}}
.page:last-child{{page-break-after:auto}}
.head{{display:flex;justify-content:space-between;align-items:center}} .head img{{height:15mm}}
.tag{{font-weight:900;font-style:italic;font-size:9pt;letter-spacing:.5px;color:#9aa0a6}} .tag a{{color:#9aa0a6;text-decoration:none}}
h1{{font-weight:900;font-style:italic;font-size:58pt;margin:5mm 0 0;line-height:1}}
.hl{{display:inline-block;background:#e8662c;color:#fff;font-weight:900;font-style:italic;font-size:15pt;padding:2mm 4mm;margin-top:3mm}}
.hero{{display:flex;gap:5mm;margin:5mm 0 4mm}} .hero img{{width:56mm;height:75mm;object-fit:cover;border-radius:3mm}}
.intro{{font-size:10.8pt;line-height:1.5;color:#d6d6d6}} .intro b{{color:#fff}}
.rules{{border:1.5px solid #e8662c;border-radius:3mm;padding:3.5mm 5mm;margin-bottom:4mm}}
.rules h4{{margin:0 0 2mm;font-weight:900;font-style:italic;color:#e8662c;font-size:11pt}}
.rules li{{font-size:10pt;line-height:1.5;color:#e6e6e6}} .rules ul{{margin:0;padding-left:5mm}}
h2{{font-weight:900;font-style:italic;font-size:15pt;margin:4mm 0 3mm}} h2 span{{color:#e8662c}}
.card{{display:flex;gap:4mm;background:#1d2026;border-radius:3mm;padding:3.5mm;margin-bottom:3mm}}
.ph{{width:33mm;height:44mm;object-fit:cover;border-radius:2mm;flex:0 0 33mm}}
.num{{width:8mm;height:8mm;background:#e8662c;color:#fff;font-weight:900;font-style:italic;font-size:12pt;display:flex;align-items:center;justify-content:center;border-radius:1.5mm;flex:0 0 8mm}}
.body{{flex:1}} .top{{display:flex;gap:3mm;align-items:center}}
h3{{margin:0;font-weight:900;font-style:italic;font-size:12.5pt}} .sch{{font-weight:900;font-style:italic;font-size:12pt;color:#e8662c;margin:1.5mm 0 0}}
p{{font-size:9.6pt;line-height:1.42;color:#d6d6d6;margin:1.5mm 0 2.5mm}}
.btn{{display:inline-block;background:#fff;color:#121418;text-decoration:none;font-weight:900;font-style:italic;font-size:9pt;padding:1.8mm 3.5mm;border-radius:1.5mm}}
.big{{display:block;text-align:center;background:#fff;color:#121418;text-decoration:none;font-weight:900;font-style:italic;font-size:13pt;padding:3.5mm;border-radius:2mm;margin:2mm 0 4mm}}
.cta{{background:#e8662c;border-radius:3mm;padding:5mm;margin-top:4mm;color:#fff;font-size:10.5pt;line-height:1.45}}
.cta b{{font-weight:900;font-style:italic;font-size:14pt;display:block;margin-bottom:1mm}} .cta a{{color:#fff;font-weight:900}}
.note{{font-size:9pt;line-height:1.45;color:#9aa0a6;margin-top:3mm}}'''


def head(tag):
    if tag == "@_MANUELFERRANTE":
        tag = f'<a href="{IG}">@_MANUELFERRANTE</a>'
    return f'<div class="head"><img src="file://{D}/logo.png"><div class="tag">{tag}</div></div>'


def card(i):
    nome, come, mod = EX[i]
    return f'''<div class="card"><img class="ph" src="file://{D}/ph_{i + 1}.jpg"><div class="body">
<div class="top"><div class="num">{i + 1}</div><h3>{nome}</h3></div><div class="sch">{mod}</div><p>{come}</p>
<a class="btn" href="{YT}">▶ GUARDA IL VIDEO</a></div></div>'''


body = f'''<div class="page">{head("@_MANUELFERRANTE")}
<h1>SPALLA</h1><div class="hl">ROUTINE ESTENSIONE · DIP E PANCA</div>
<div class="hero"><img src="file://{D}/ph_cover.jpg"><div class="intro">Con le regole nuove nel dip si scende di più:
<b>la spalla deve passare sotto il gomito</b>. Scendere così porta la spalla in estensione e, a livello articolare,
può essere dannoso se non ci sei abituato.<br><br>La soluzione non è fermarsi prima: è arrivarci <b>con criterio</b>,
gestendo le progressioni e variando gli stimoli. Io ci ho lavorato tanto, e questa è la routine di mobilità in
estensione che uso.</div></div>
<div class="rules"><h4>COME CI SONO ARRIVATO</h4><ul>
<li><b>Fermi in buca</b>: resto fermo nella posizione più profonda.</li>
<li><b>Dip con l'elastico</b>: mi scarica una parte del peso, così gestisco fatica e carico.</li>
<li><b>Progressioni gestite</b>: il carico sale per gradi, senza forzare.</li>
<li><b>Mobilità in estensione</b>: la routine qui sotto.</li></ul></div>
<div class="rules"><h4>COME USARE LA ROUTINE</h4><ul>
<li>Utile prima di dip, panca e di tutti gli esercizi in cui la spalla va in estensione.</li>
<li>Ogni esercizio si può fare <b>in dinamica</b> (qualche ripetizione lenta, ogni volta un po' più in là) o
<b>in isometria</b> (tieni la posizione).</li>
<li>Lavora nel range che controlli, mai sul dolore.</li></ul></div>
<a class="big" href="{YT}">▶ GUARDA LA ROUTINE COMPLETA</a>
</div>
<div class="page">{head("ROUTINE ESTENSIONE SPALLA")}
<h2>GLI ESERCIZI <span>· 1-4</span></h2>
{"".join(card(i) for i in range(4))}
</div>
<div class="page">{head("ROUTINE ESTENSIONE SPALLA")}
<h2>GLI ESERCIZI <span>· 5-7</span></h2>
{"".join(card(i) for i in range(4, 7))}
<div class="cta"><b>VUOI CHE GUARDI IL TUO DIP?</b>Mandami un video di lato in DM su Instagram
(<a href="{IG}">@_manuelferrante</a>): ti dico se arrivi sotto il gomito e da dove partirei.</div>
<div class="note">Se hai dolore alla spalla, prima di tutto il via libera del tuo medico o fisioterapista.</div>
</div>'''

h = D / "routine_estensione_spalla.html"
h.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>')
subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                "--allow-file-access-from-files", f"--print-to-pdf={D / 'routine_estensione_spalla.pdf'}", f"file://{h}"],
               check=True, capture_output=True)
print("ok")
