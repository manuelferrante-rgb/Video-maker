#!/usr/bin/env python3
"""Reel SOLO TESTO "Non ti serve una scheda nuova" (14/12/2026, brief projects/brief_editor_testo_scheda.md).
Format del "tempo in palestra" (tempo_palestra.py, approvato da Manuel il 20/11): testo bianco con bordo nero, parole
chiave arancio, ogni blocco entra tutto insieme senza animazioni, niente sfx, audio muto (musica di Manuel).
Clip: IMG_9126 non c'e' piu' su Drive (l'id del brief e' un omonimo di un altro account: un sentiero nella giungla) ->
squat di Manuel 180 x 4 (Drive "nuova", 180per4Postinfortunio.MOV), ripetizioni 1-2 (mai usate: infortunio_v2 usa
17,4-21,2). Tempo reale, inquadratura intera. Loop: 2,9 (discesa gia' partita) -> 14,12 (posa subito prima, nella 3a discesa: controllato a occhio,
il confronto automatico sbagliava per lo sfondo fermo). V3 (Manuel 14/12): 11,2 s, 4 scritte su 2 righe, zoom lento sulla 2a.
Testa nel reel: in piedi y ~370-740 (testi a y 960 sul busto), in buca y ~900-1220; CTA piccola
in alto a y 290 (sopra i ricci)."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
from PIL import Image, ImageDraw, ImageFont

SRC = "/home/user/Video-maker/src_14dic/sq180x4.MOV"
OUT = "/home/user/Video-maker/out/testo_scheda"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
# Manuel 14/12 (2a correzione): la prima scritta piu' a lungo (3 s, prima non si leggeva), su "Ti serve finire" il video
# si avvicina piano, la CTA con ANALISI torna alla fine su 2 righe -> video piu' lungo: le due ripetizioni intere senza
# tagli (2,9 -> 14,12, loop sulla 3a discesa). Max 2 righe per scritta, sempre nella safe zone.
SS0, SS1 = 2.9, 14.12
TOTAL = round(SS1 - SS0, 3)
T1, T2, T3 = 3.0, 5.0, 8.0          # cambi di scritta
ZC = (560, 820)                     # centro dello zoom lento: busto e viso
SHOTS = [dict(t0=0.0, t1=T1, src=SRC, ss=SS0),
         dict(t0=T1, t1=T2, src=SRC, ss=SS0 + T1, z0=1.0, z1=1.07, c=ZC),   # "Ti serve finire": zoom leggero
         dict(t0=T2, t1=TOTAL, src=SRC, ss=SS0 + T2)]                        # stacco netto (niente zoom indietro)

YC = 960   # Manuel 20/11 (tempo in palestra): testi proprio al centro, anche se in buca passano sul viso
T_CTA = T2       # CTA piccola fissa in alto dalla 3a scritta
CTA_TXT = "Ti dico se finirla o cambiarla:\nscrivimi *ANALISI*"


def fit_size(tx, mail, maxw=900, start=76):
    f_len = lambda sz: max(k.font(k.F_EB, sz).getlength(l.replace("*", "")) + (sz + 26 if mail and i == len(
        tx.split("\n")) - 1 else 0) for i, l in enumerate(tx.split("\n")))
    sz = start
    while f_len(sz) > maxw:
        sz -= 2
    return sz


BLOCKS = [
    (0.0, T1, "Non ti serve una\n*scheda* *nuova.*", 76, False),
    (T1, T2, "Ti serve *finire*\nquella che hai.", 76, False),
    (T2, T3, "Cambiarla ogni 3 settimane\n= *ripartire* *da* *zero.*", fit_size("Cambiarla ogni 3 settimane", False), False),
    (T3, TOTAL, CTA_TXT, fit_size(CTA_TXT, True), True),
]


def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def block(tx, sz, mail):
    im = k.text_img(tx, size=sz, maxw=1000)
    if not mail:
        return im
    # 📩 in fondo all'ultima riga (il testo e' centrato: l'emoji va subito dopo la fine della riga)
    f = k.font(k.F_EB, sz)
    last = tx.split("\n")[-1].replace("*", "")
    lw = f.getlength(last)
    lines = tx.count("\n") + 1
    es = int(sz * 0.95)
    out = Image.new("RGBA", (im.width + 2 * (es + 14), im.height), (0, 0, 0, 0))
    out.alpha_composite(im, (es + 14, 0))
    x = (es + 14) + im.width / 2 + lw / 2 + 12
    y = 7 + 12 + (lines - 1) * (sz * 1.12 + 8) + (sz * 1.12 - es) / 2 + 4
    out.alpha_composite(emoji("📩", es), (int(x), int(y)))
    return out


def cta_small():
    f = k.font(k.F_BI, 42)
    pre, kw = "SCRIVIMI ", "ANALISI"
    w = f.getlength(pre + kw)
    es = 44
    r = Image.new("RGBA", (int(w + 48 + es + 12), 66), k.BLACK + (255,))
    d = ImageDraw.Draw(r)
    d.text((24, 33), pre, font=f, fill=k.WHITE + (255,), anchor="lm")
    d.text((24 + f.getlength(pre), 33), kw, font=f, fill=k.ORANGE + (255,), anchor="lm")
    r.alpha_composite(emoji("📩", es), (int(24 + w + 12), 11))
    return r


def layers():
    L = [k.popped(lambda tx=tx, sz=sz, m=m: block(tx, sz, m), t0, t1, 540, YC, dur_out=0.001, still=True)
         for t0, t1, tx, sz, m in BLOCKS]
    L.append(k.popped(cta_small, T_CTA, TOTAL + 1, 540, 290, dur_out=0.001, still=True))
    return L


if __name__ == "__main__":
    k.build(f"{OUT}/testo_scheda.mp4", TOTAL, SHOTS, layers(), [], cut_swoosh=0)
    k.sheet(f"{OUT}/testo_scheda.mp4", f"{OUT}/sheet.jpg", n=16, cols=8)
