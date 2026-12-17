#!/usr/bin/env python3
"""Reel ADDOME V4 (17/12/2026): versione LUNGA da pubblicare come trial (la corta V3 e' archiviata: 44% di salti contro
63%, media 4 s -> l'apertura sullo squat funziona, il parlato era lento e con vuoti).
Rispetto alla V3 lunga: voce a 1,15x con silenzi > 0,08 s, respiri e attacchi lenti tagliati; "200 KG" da solo nel
primo secondo, poi "L'ADDOME CHE REGGE 200 KG" (solo sullo squat); TORSIONI / FLESSIONI / ISOMETRIA si accumulano uno
sotto l'altro (l'ultimo arancio, i precedenti neri) e restano fino alla fine; CTA "SCRIVI ADDOME NEI COMMENTI".
Squat 200 (IMG_6947, 3a ripetizione da 19,0): pre-render di addome_v3.prep_squat (hable, ritaglio 1860x3307 da x 200 y 0,
schiena/testa/disco sempre interi). Addome alla distanza B scelta da Manuel (zoom 2,8)."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import numpy as np
import tl_kit as k
import vo
from PIL import Image, ImageDraw

S = "/home/user/Video-maker/src_addome"
OUT = "/home/user/Video-maker/out/addome"
V1, V2 = f"{S}/voce1.m4a", f"{S}/voce2.m4a"
TRJ = {V1: f"{OUT}/tr_voce1.json", V2: f"{OUT}/tr_voce2.json"}
SPV = 1.15
X = lambda n: f"{S}/IMG_{n}.mov"
ADD = f"{S}/addome.mov"
ADD_SS, ADD_C, ADD_Z = 0.5, (605, 1215), (2.8, 2.88)   # distanza B (Manuel 17/12)
SQ = f"{S}/sq200_cut.mp4"          # pre-render da 18,5 s di IMG_6947 (addome_v3.prep_squat)
SQ_SS = 19.0 - 18.5
BRIDGE = 0.15

EX = {   # (file, inizio, centro zoom, zoom)
    "ghd": (X(9469), 6.6, (480, 1150), 1.3),          # GHD con manubrio
    "jefferson": (X(9787), 7.8, (450, 1000), 1.3),
    "sidebend": (X(9462), 10.75, (540, 835), 1.15),   # testa sotto i titoli impilati
    "russian": (X(9956), 1.0, (540, 1100), 1.15),
    "landmine": (X(9473), 16.6, (540, 960), 1.0),
    "situp": (X(9865), 27.2, (520, 1100), 1.25),     # Manuel: dall'allungamento dietro fino al parallelo
    "legraise": (X(9790), 14.2, (540, 1120), 1.35),   # Manuel: gambe a 90 gradi (14,4-14,8), sopra la CTA
    "plank": (X(5524), 4.0, (420, 1050), 1.3),
    "pallof": (X(9867), 11.95, (491, 1000), 1.1),    # Manuel: mani alte con l'elastico e rotazione; faccia a destra dei titoli
    "sidehyper": (X(9958), 6.3, (540, 1060), 1.1),    # addome laterale alla GHD
}

PIECES = [(V2, 2.45, 5.15, "La routine | che mi ha permesso | di ottenere / questo risultato,"),
          (V2, 5.9, 7.8, "non solo estetica, | ma anche rinforzo."),
          (V2, 10.4, 12.2, "Lavoro a 360 gradi:"), (V2, 27.4, 28.15, "torsioni,"), (V2, 28.15, 28.95, "flessioni"),
          (V2, 29.25, 30.05, "e isometria."),
          (V1, 9.55, 11.35, "Scrivimi *ADDOME* | e ti mando...")]   # chiusura dalla V1 (nella V2 si sente "Scrimi")
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.08)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_END, T_BR, T_CTA = TOTAL, TOTAL - BRIDGE, T[6]
PAGES = vo.kara_pages(VOICE, TRJ, sp=SPV)
for _gt in T[1:-1]:                  # la prima pagina di ogni frase parte con la voce
    for _p in PAGES:
        _i0 = next(i for i, (w, tt) in enumerate(_p) if tt is not None)
        if 0 < _p[_i0][1] - _gt < 0.4:
            _p[_i0] = (_p[_i0][0], _gt)
PSTART = [next(tt for w, tt in p if tt is not None) for p in PAGES]
# Manuel 17/12: l'addome finisce su "estetica" (ultimo fotogramma nello specchio), poi pallof su "ma anche rinforzo"
T_ADD = next(t for p, t in zip(PAGES, PSTART) if p[0][0].lower() == "ma")
# sottotitoli: non a meta' pagina dopo il primo secondo, partono con la prima pagina che inizia da 0,95 s in poi
T_SUB = next(t for t in PSTART if t >= 0.95)


def ex_shot(name, t0, t1):
    src, ss, c, z = EX[name]
    return dict(t0=t0, t1=t1, src=src, ss=ss, sp=1.0, z0=z, z1=z + 0.04, c=c, nosw=True)


def cuts(names, t0, t1):
    n = len(names)
    return [ex_shot(nm, t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n) for i, nm in enumerate(names)]


def shots():
    out = [dict(t0=0.0, t1=T[1], src=SQ, ss=SQ_SS, sp=1.0, hdr=False),
           dict(t0=T[1], t1=T_ADD, src=ADD, ss=ADD_SS, sp=1.0, z0=ADD_Z[0], z1=ADD_Z[1], c=ADD_C),
           ex_shot("russian", T_ADD, T[2])]           # "ma anche rinforzo"
    # Manuel 17/12 (2): sit-up GHD -> GHD con manubrio -> torsioni col pallof -> side hyper -> plank -> side bend con
    # manubrio + leg raises in chiusura; niente good morning ne' Jefferson curl
    t_m = (T[2] + T[3]) / 2
    out += [ex_shot("situp", T[2], t_m), ex_shot("ghd", t_m, T[3]),   # "Lavoro a 360 gradi"
            ex_shot("pallof", T[3], T[4]),         # "torsioni" (anti-rotazione)
            ex_shot("sidehyper", T[4], T[5]),      # "flessioni" (flessione laterale)
            ex_shot("plank", T[5], T[6])]          # "e isometria"
    t_c = (T[6] + T_BR) / 2
    out += [ex_shot("sidebend", T[6], t_c), ex_shot("legraise", t_c, T_BR)]   # CTA
    out.append(dict(t0=T_BR, t1=T_END + 0.1, src=SQ, ss=SQ_SS - BRIDGE, sp=1.0, hdr=False))
    return out


def hook_layer():
    box = k.label_img("200 KG", k.ORANGE, size=96, padx=40, h=126)
    txt = k.text_img("L'ADDOME CHE REGGE 200 KG", size=60, fpath=k.F_BI, maxw=960)

    def fn(im, t):
        on_squat = t < T[1] or t >= T_BR
        if on_squat:
            k.put(im, box, 540, 360)
            if 1.0 <= t < T[1]:          # entra dopo ~1 s; nel ponte no (il loop riparte con il solo 200 KG)
                k.put(im, txt, 540, 478, k.pop((t - 1.0) / 0.25))
    return fn


def titles():
    words = [("TORSIONI", T[3]), ("FLESSIONI", T[4]), ("ISOMETRIA", T[5])]
    imgs = {(w, c): k.label_img(w, c, size=64, padx=32, h=92) for w, _ in words for c in (k.ORANGE, k.BLACK)}
    ys = [336, 436, 536]             # si accumulano (y 290-582) e restano fino alla fine

    def fn(im, t):
        if t >= T_BR:
            return
        shown = [(w, t0) for w, t0 in words if t >= t0]
        for i, (w, t0) in enumerate(shown):
            col = k.ORANGE if i == len(shown) - 1 else k.BLACK
            img = imgs[(w, col)]   # allineati a sinistra (x da 70): al centro coprivano la faccia sul pallof
            k.put(im, img, 70 + img.width / 2, ys[i], k.pop((t - t0) / 0.15))
    return fn


def cta_img():
    f = k.font(k.F_BI, 42)
    parts = [("SCRIVI ", k.WHITE), ("ADDOME", k.ORANGE), (" NEI COMMENTI", k.WHITE)]
    w = sum(f.getlength(p) for p, _ in parts)
    im = Image.new("RGBA", (int(w + 48), 74), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x = 24
    for p, c in parts:
        d.text((x, 38), p, font=f, fill=c + (255,), anchor="lm")
        x += f.getlength(p)
    return im


def cta():
    img = cta_img()
    assert img.width <= 780, img.width

    def fn(im, t):
        if T_CTA <= t < T_BR:
            k.put(im, img, 540, 1450, k.pop((t - T_CTA) / 0.3))
    return fn


def build():
    pages = PAGES
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    # squat: sotto il mento; addome: sulla tuta; esercizi: sopra la CTA
    kara = vo.kara_layer(pages, y=lambda t: 1440 if t < T[1] else (1470 if t < T_ADD or T[4] <= t < T[5] else 1310), size=72, first_from=0.0,
                         end=T_BR, maxw=960)

    def subs(im, t):
        if True:                         # Manuel 17/12: sottotitoli dal primo fotogramma
            kara(im, t)
    L = [hook_layer(), titles(), cta(), subs]
    sh = shots()
    sfx = [(s["t0"] - 0.03, "swoosh", 0.05) for s in sh[1:-1]] + [(T_CTA, "pop", 0.14), (1.0, "pop", 0.08)]
    sfx += [(T[i] + 0.01, "pop", 0.1) for i in (3, 4, 5)]
    print({f"T{i}": round(x, 2) for i, x in enumerate(T)}, "addome fino a", round(T_ADD, 2), "sottotitoli da", round(T_SUB, 2))
    out = f"{OUT}/addome_v4.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] + (SPV,) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet_v4.jpg", n=30, cols=10)


if __name__ == "__main__":
    if sys.argv[1:] == ["layout"]:
        for v in VOICE:
            print(round(v[0], 2), round(v[2], 2), round(v[3], 2), v[4])
        print("TOTAL", round(TOTAL, 2))
    else:
        build()
