#!/usr/bin/env python3
"""Reel ADDOME V3 (17/12/2026, brief projects/brief_editor_addome.md sezione V3). Rimontaggio dopo V1 63% / V2 73% di
salti (media 2 s): il selfie allo specchio come primo fotogramma non fermava nessuno.
UNA versione, voce della V1 a 1,0x senza pause. Struttura:
  "La routine ... questo risultato,"  -> SQUAT 200 KG dal fotogramma 0 (in movimento, stretto), "200 KG" in riquadro
                                         arancio fisso + "L'ADDOME CHE REGGE 200 KG"; niente sottotitoli prima di 1 s
  "non solo estetica,"                 -> ADDOME ~1,4 s, telefono fuori inquadratura, zoom lento
  "ma anche rinforzo."                 -> plank zavorrato, sit-up GHD con rotazione, russian twist landmine
  "Scrivimi ADDOME e ti mando..."      -> pallof + CTA "COMMENTA ADDOME: TE LA MANDO"; taglio dopo "mando", loop sullo
                                         squat (rientra 0,15 s prima).
Squat: SQ (file e tempi in SQ_SS/SQ_C/SQ_Z); il file di "L'aria in pancia" (S1) va rimesso in src_addome/squat200.mov."""
import os
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw

S = "/home/user/Video-maker/src_addome"
OUT = "/home/user/Video-maker/out/addome"
V1 = f"{S}/voce1.m4a"
TRJ = {V1: f"{OUT}/tr_voce1.json"}
SPV = 1.0
X = lambda n: f"{S}/IMG_{n}.mov"
ADD = f"{S}/addome.mov"
ADD_SS, ADD_C, ADD_Z = 0.5, (605, 1240), (3.8, 3.9)   # busto sotto il telefono (mano fino a y ~985), bordo specchio fuori
SQ = os.environ.get("SQ", f"{S}/squat200.mov")
SQ_SS = float(os.environ.get("SQ_SS", "19.0"))          # in discesa: il reel parte gia' in movimento
SQ_C = tuple(int(v) for v in os.environ.get("SQ_C", "540,1000").split(","))
SQ_Z = float(os.environ.get("SQ_Z", "1.25"))
BRIDGE = 0.15
ADD_LEN = 1.4

EX = {   # (file, inizio, centro zoom, zoom)
    "plank": (X(5524), 4.0, (420, 1050), 1.3),
    "situp": (X(9865), 29.5, (520, 1100), 1.25),
    "russian": (X(9956), 1.0, (540, 1100), 1.15),
    "pallof": (X(9867), 10.3, (540, 1000), 1.1),
}

PIECES = [
    (V1, 5.0, 7.55, "La routine | che mi ha permesso | di ottenere / questo risultato,"),
    (V1, 7.85, 8.84, "non solo estetica,"),
    (V1, 8.84, 9.55, "ma anche rinforzo."),
    (V1, 9.55, 11.35, "Scrivimi *ADDOME* | e ti mando..."),
]
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.1)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_END = TOTAL
T_BR = T_END - BRIDGE
T_EX = T[1] + ADD_LEN               # fine dell'addome
T_SUB = 1.0                         # niente sottotitoli nel primo secondo


def ex_shot(name, t0, t1):
    src, ss, c, z = EX[name]
    return dict(t0=t0, t1=t1, src=src, ss=ss, sp=1.0, z0=z, z1=z + 0.04, c=c, nosw=True)


def shots():
    out = [dict(t0=0.0, t1=T[1], src=SQ, ss=SQ_SS, sp=1.0, z0=SQ_Z, z1=SQ_Z + 0.05, c=SQ_C),
           dict(t0=T[1], t1=T_EX, src=ADD, ss=ADD_SS, sp=1.0, z0=ADD_Z[0], z1=ADD_Z[1], c=ADD_C)]
    names = ["plank", "situp", "russian"]
    d = (T[3] - T_EX) / len(names)
    out += [ex_shot(nm, T_EX + d * i, T_EX + d * (i + 1)) for i, nm in enumerate(names)]
    out += [ex_shot("pallof", T[3], T_BR)]
    out.append(dict(t0=T_BR, t1=T_END + 0.1, src=SQ, ss=SQ_SS - BRIDGE, sp=1.0, z0=max(SQ_Z - 0.0025, 1.0), z1=SQ_Z, c=SQ_C))
    return out


def kg_box():
    return k.label_img("200 KG", k.ORANGE, size=96, padx=40, h=126)


def hook_text():
    return k.text_img("L'ADDOME CHE REGGE 200 KG", size=64, fpath=k.F_BI, maxw=960)


def hook_layer():
    box, txt = kg_box(), hook_text()

    def fn(im, t):
        if t < T[1] or t >= T_BR:        # fissi dal fotogramma 0 (anche nel ponte: loop identico)
            k.put(im, box, 540, 360)
            k.put(im, txt, 540, 490)
    return fn


def cta_img():
    f = k.font(k.F_BI, 39)       # testo lungo: piu' grande esce da x 120-900
    parts = [("COMMENTA ", k.WHITE), ("ADDOME", k.ORANGE), (": TE LA MANDO", k.WHITE)]
    w = sum(f.getlength(p) for p, _ in parts)
    im = Image.new("RGBA", (int(w + 44), 70), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x = 22
    for p, c in parts:
        d.text((x, 36), p, font=f, fill=c + (255,), anchor="lm")
        x += f.getlength(p)
    return im


def cta():
    img = cta_img()
    assert img.width <= 780, img.width

    def fn(im, t):
        if T[3] <= t < T_BR:
            k.put(im, img, 540, 1450, k.pop((t - T[3]) / 0.3))
    return fn


def build():
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    kara = vo.kara_layer(pages, y=1310, size=72, end=T_BR, maxw=960)

    def subs(im, t):
        if t >= T_SUB:
            kara(im, t)
    L = [hook_layer(), cta(), subs]
    sh = shots()
    sfx = [(s["t0"] - 0.03, "swoosh", 0.05) for s in sh[1:-1]] + [(T[3], "pop", 0.14)]
    print({f"T{i}": round(x, 2) for i, x in enumerate(T)}, "addome fino a", round(T_EX, 2))
    out = f"{OUT}/addome_v3.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] + (SPV,) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet_v3.jpg", n=24, cols=8)


if __name__ == "__main__":
    build()
