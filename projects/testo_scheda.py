#!/usr/bin/env python3
"""Reel SOLO TESTO "Non ti serve una scheda nuova" (14/12/2026, brief projects/brief_editor_testo_scheda.md).
Clip: IMG_9126 non c'e' piu' su Drive (l'id del brief e' un omonimo di un altro account) -> squat di Manuel 180 x 4
(Drive "nuova", 180per4Postinfortunio.MOV), ripetizioni 1-2, tempo reale. Loop: 2,9 (discesa gia' partita) -> 14,12
(posa subito prima, nella 3a discesa, controllato a occhio). Audio muto: la musica la mette Manuel.
Storia delle correzioni di Manuel (14/12):
- V2: ~7 s, frasi brevi max 2 s / lunghe ~3 s, MAX 2 RIGHE per scritta.
- V3: prima scritta 3 s, zoom lento su "Ti serve finire", la CTA non si toglie mai -> 11,2 s.
- V4: parola chiave SCHEDA nei commenti (non piu' ANALISI) con la checklist; testi come make_text_reel.py ("tempo in
  palestra"): blocchi grandi su riquadri bianchi, parola chiave su riquadro arancio, un blocco alla volta con pop, nella
  parte alta libera, MAI sopra la faccia. In piedi la testa sta a y ~365-640 del girato: l'inquadratura scende di 240 px
  (sopra resta una fascia sfocata che sta sotto l'intestazione di Instagram; sotto si perdono solo i piedi, che starebbero
  sotto la caption) e i blocchi stanno a y ~340-580, sopra i ricci."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = "/home/user/Video-maker/src_14dic/sq180x4.MOV"
OUT = "/home/user/Video-maker/out/testo_scheda"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
F_BLK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
SS0, SS1 = 2.9, 14.12
TOTAL = round(SS1 - SS0, 3)
T1, T2, T3, T4 = 3.0, 5.0, 7.2, 9.7     # cambi di blocco (Manuel 14/12: ultima frase anticipata da 8,0 a 7,2)
ZC = (560, 820)                         # centro dello zoom lento su "Ti serve finire"
SHIFT = 240                             # l'inquadratura scende: in alto spazio libero per i blocchi
BAND = (14, 16, 20)                     # #0E1014


def shift_down(fr, t):
    """Abbassa il fotogramma di SHIFT px; in alto fascia NERA piena #0E1014 con bordo netto (Manuel 14/12, come la
    copertina; la fascia sfocata e' stata bocciata)."""
    im = Image.new("RGB", (k.W, k.H), BAND)
    im.paste(fr.crop((0, 0, k.W, k.H - SHIFT)), (0, SHIFT))
    return im


SHOTS = [dict(t0=0.0, t1=T1, src=SRC, ss=SS0, pre=shift_down),
         dict(t0=T1, t1=T2, src=SRC, ss=SS0 + T1, z0=1.0, z1=1.07, c=ZC, pre=shift_down),  # zoom leggero
         dict(t0=T2, t1=TOTAL, src=SRC, ss=SS0 + T2, pre=shift_down)]                       # stacco netto

# fascia libera sopra i ricci (in piedi partono da y ~600): prima della CTA y 262-595, dopo y 335-595
ZONE_FREE, ZONE_CTA = (262, 595), (335, 595)
T_CTA = 6.0       # "COMMENTA SCHEDA" piccola e fissa dal 6° s
Y_CTA = 1480      # in basso, centrata: in buca il mento arriva a y ~1410, nel feed 4:5 si vede fino a 1635
BLOCKS = [        # (inizio, fine, righe; *parola = riquadro arancio; max 2 righe)
    (0.0, T1, ["NON TI SERVE UNA", "*SCHEDA *NUOVA."]),
    (T1, T2, ["Ti serve *FINIRE", "quella che hai."]),
    (T2, T3, ["Cambiarla ogni 3 settimane", "= *RIPARTIRE da zero."]),
    (T3, TOTAL, ["Commenta *SCHEDA: ti mando la checklist 📩", "per capire se va *FINITA o *CAMBIATA"]),  # un solo blocco
]


def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def render(lines, maxw=940, start=96, maxh=245):
    """Righe su riquadri bianchi arrotondati (testo nero), parole con * su riquadro arancio (testo bianco).
    La grandezza si adatta perche' il blocco stia nella safe zone (x 60-1020) e sopra la testa."""
    def measure(sz):
        f = ImageFont.truetype(F_BLK, sz)
        pad = int(sz * 0.3)
        rows = []
        for line in lines:
            ws = []
            for w in line.split():
                if w == "📩":
                    ws.append(("📩", False, sz * 1.05))
                else:
                    ws.append((w.lstrip("*"), w.startswith("*"), f.getlength(w.lstrip("*"))))
            sp = f.getlength(" ")
            rows.append((ws, sum(x[2] for x in ws) + sp * (len(ws) - 1), sp))
        asc, desc = f.getmetrics()
        rh = asc + int(desc * 0.3) + 2 * pad
        return f, pad, rows, max(r[1] for r in rows) + 2 * pad, rh * len(rows) + int(sz * 0.14) * (len(rows) - 1)
    sz = start
    while True:
        f, pad, rows, bw, bh = measure(sz)
        if bw <= maxw and bh <= maxh:
            break
        sz -= 2
    asc, desc = f.getmetrics()
    rh = asc + int(desc * 0.3) + 2 * pad
    gap, r = int(sz * 0.14), int(sz * 0.28)
    img = Image.new("RGBA", (k.W, (rh + gap) * len(rows) + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = 10
    for ws, tw, sp in rows:
        x0 = (k.W - tw) / 2 - pad
        d.rounded_rectangle([x0, y, x0 + tw + 2 * pad, y + rh], r, fill=(255, 255, 255, 255))
        x = x0 + pad
        for w, hl, wd in ws:
            if w == "📩":
                es = int(sz * 1.0)
                img.alpha_composite(emoji("📩", es), (int(x), int(y + (rh - es) / 2)))
            else:
                if hl:
                    d.rounded_rectangle([x - pad * 0.4, y + pad * 0.3, x + wd + pad * 0.4, y + rh - pad * 0.3],
                                        int(r * 0.7), fill=k.ORANGE + (255,))
                d.text((x, y + pad), w, font=f, fill=(k.WHITE if hl else k.BLACK) + (255,))
            x += wd + sp
        y += rh + gap
    return img.crop(img.getbbox()), sz


def cta_small():
    f = k.font(k.F_BI, 40)
    pre, kw = "COMMENTA ", "SCHEDA"
    w = f.getlength(pre + kw)
    es = 42
    r = Image.new("RGBA", (int(w + 48 + es + 12), 62), k.BLACK + (255,))
    d = ImageDraw.Draw(r)
    d.text((24, 31), pre, font=f, fill=k.WHITE + (255,), anchor="lm")
    d.text((24 + f.getlength(pre), 31), kw, font=f, fill=k.ORANGE + (255,), anchor="lm")
    r.alpha_composite(emoji("📩", es), (int(24 + w + 12), 10))
    return r


def layers():
    L, sizes = [], []
    for t0, t1, lines in BLOCKS:
        y0, y1 = ZONE_FREE if t1 <= T_CTA else ZONE_CTA
        img, sz = render(lines, start=120, maxh=y1 - y0)
        sizes.append((sz, img.size))
        L.append(k.popped(img, t0, t1, 540, (y0 + y1) / 2, dur_in=0.2, dur_out=0.001))
    print("blocchi (grandezza, ingombro)", sizes)
    cta = cta_small()

    def fixed(im, t):   # Manuel 14/12: in BASSO (nel feed 4:5 si vede y ~285-1635: in alto si tagliava), x lontano dai pulsanti
        if t >= T_CTA:
            k.put(im, cta, 540, Y_CTA, k.pop((t - T_CTA) / 0.25))
    L.append(fixed)
    return L


if __name__ == "__main__":
    k.build(f"{OUT}/testo_scheda.mp4", TOTAL, SHOTS, layers(), [], cut_swoosh=0)
    k.sheet(f"{OUT}/testo_scheda.mp4", f"{OUT}/sheet.jpg", n=24, cols=12)
