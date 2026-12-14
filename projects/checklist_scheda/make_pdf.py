"""Checklist SCHEDA (regalo del reel "Non ti serve una scheda nuova"): 5 domande, la risposta la da' Manuel in DM."""
import pathlib, subprocess
D = pathlib.Path(__file__).parent
F = "/usr/share/fonts/opentype/inter/"
Q = ["L'hai seguita per un blocco intero, almeno 4-8 settimane?",
     "Nelle ultime 4 settimane i carichi o le ripetizioni sono saliti?",
     "Riesci a fare quasi tutte le sedute come sono scritte?",
     "Recuperi bene tra una seduta e l'altra? (sonno, fatica, dolori)",
     "Ha un obiettivo preciso e un test finale?"]
cards = "".join(f'<div class="q"><div class="n">{i}</div><div class="t">{q}</div><div class="yn"><span>SÌ</span><span>NO</span></div></div>' for i, q in enumerate(Q, 1))
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:I;src:url(file://{F}Inter-Regular.otf);font-weight:400}}
@font-face{{font-family:I;src:url(file://{F}Inter-SemiBold.otf);font-weight:600}}
@font-face{{font-family:I;src:url(file://{F}Inter-BlackItalic.otf);font-weight:900;font-style:italic}}
@page{{size:A4;margin:0}} *{{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{margin:0;font-family:I;background:#121418;color:#f2f2f2}}
.page{{width:210mm;height:297mm;overflow:hidden;padding:12mm 14mm 10mm;background:#121418}}
.head{{display:flex;justify-content:space-between;align-items:center}} .head img{{height:15mm}}
.tag{{font-weight:900;font-style:italic;font-size:9pt;color:#9aa0a6}}
h1{{font-weight:900;font-style:italic;font-size:48pt;margin:7mm 0 0;line-height:1}}
.hl{{display:inline-block;background:#e8662c;color:#fff;font-weight:900;font-style:italic;font-size:14pt;padding:2mm 4mm;margin-top:3mm}}
.intro{{font-size:11pt;line-height:1.5;color:#d6d6d6;margin:6mm 0 5mm}}
.q{{display:flex;align-items:center;gap:4mm;background:#1d2026;border-radius:3mm;padding:5mm;margin-bottom:3.5mm}}
.n{{flex:0 0 11mm;height:11mm;background:#e8662c;color:#fff;font-weight:900;font-style:italic;font-size:16pt;display:flex;align-items:center;justify-content:center;border-radius:1.5mm}}
.t{{flex:1;font-weight:600;font-size:12.5pt;line-height:1.35}}
.yn{{display:flex;gap:2.5mm}} .yn span{{border:1.5px solid #9aa0a6;border-radius:1.5mm;padding:1.5mm 3mm;font-weight:900;font-style:italic;font-size:10pt;color:#cfcfcf}}
.cta{{background:#e8662c;border-radius:3mm;padding:6mm;margin-top:6mm;color:#fff;font-size:11pt;line-height:1.5}}
.cta b{{font-weight:900;font-style:italic;font-size:16pt;display:block;margin-bottom:1.5mm}}

.plus{{display:flex;gap:4mm;align-items:center;background:#fff;color:#121418;border-radius:2.5mm;padding:4.5mm 5mm;margin-top:4.5mm;font-size:11pt;line-height:1.45}}
.pi{{flex:0 0 11mm;height:11mm;background:#121418;color:#fff;border-radius:1.5mm;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:20pt}}
b2{{display:block;font-weight:900;font-style:italic;font-size:15pt;color:#e8662c;margin-bottom:1mm}}
.note{{font-size:9.5pt;color:#9aa0a6;margin-top:5mm;line-height:1.5}}
</style></head><body><div class="page">
<div class="head"><img src="file://{D}/logo.png"><div class="tag">@_MANUELFERRANTE</div></div>
<h1>LA TUA SCHEDA</h1><div class="hl">VA FINITA O CAMBIATA? 5 DOMANDE</div>
<div class="intro">Prima di cercare una scheda nuova, rispondi a queste 5 domande pensando a quella che stai seguendo adesso.
Sono le stesse che faccio ai miei atleti prima di decidere se andare avanti o cambiare qualcosa.</div>
{cards}
<div class="cta"><b>MANDAMI LE TUE 5 RISPOSTE IN DM</b>Scrivimi su Instagram (@_manuelferrante) i tuoi SÌ e NO, anche solo "1 sì, 2 no...":
ti dico io se la tua scheda va finita, aggiustata o cambiata.
<div class="plus"><div class="pi">+</div><div><b2>MANDAMI ANCHE LA TUA SCHEDA</b2>Una foto o uno screenshot della settimana che stai facendo:
la guardo e ti dico esattamente cosa cambierei.</div></div></div>
</div></body></html>'''
(D / "checklist.html").write_text(html)
subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                "--allow-file-access-from-files", f"--print-to-pdf={D / 'checklist_scheda.pdf'}", f"file://{D}/checklist.html"],
               check=True, capture_output=True)
(D / "checklist.html").unlink()
print("ok")
