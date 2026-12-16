#!/usr/bin/env python3
"""Reel ADDOME "La routine che mi ha permesso di ottenere questo risultato" (16/12/2026, brief
projects/brief_editor_addome.md). Due trial con lo stesso materiale, cambia solo il parlato:
  python3 addome.py v1   (~5 s: addome -> stacchi veloci -> CTA)
  python3 addome.py v2   (~10 s: addome -> 360 gradi -> TORSIONI / FLESSIONI / ISOMETRIA -> CTA)
Solo per questo reel (Manuel 16/12): voce a 1,03x, tutte le pause e i respiri tagliati. Loop: la voce finisce su
"e ti mando" e l'addome rientra 0,15 s prima della fine. Girato in `src_addome/` (Drive 1v35UYwKGfgUFYo07FdaJdYZtvN8Acj0r).
Clip a tempo reale e a tutto schermo (verticali una volta ruotate)."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw

S = "/home/user/Video-maker/src_addome"
OUT = "/home/user/Video-maker/out/addome"
V1, V2 = f"{S}/voce1.m4a", f"{S}/voce2.m4a"
TRJ = {V1: f"{OUT}/tr_voce1.json", V2: f"{OUT}/tr_voce2.json"}
SPV = 1.03
X = lambda n: f"{S}/IMG_{n}.mov"
ADD = f"{S}/addome.mov"
ADD_SS, ADD_C, ADD_Z = 0.3, (605, 1040), (2.2, 2.3)   # Manuel 16/12: meno zoom (piu' curiosita'), bordo dello specchio fuori
BRIDGE = 0.15

# esercizi: (file, inizio della ripetizione piu' pulita, centro dello zoom, zoom)
EX = {
    "russian": (X(9956), 1.0, (540, 1100), 1.15),     # russian twist landmine (seduto)
    "legraise": (X(9790), 13.5, (540, 900), 1.35),    # leg raises alla sbarra
    "situp": (X(9865), 29.5, (520, 1100), 1.25),      # sit-up GHD con rotazione
    "pallof": (X(9867), 10.3, (540, 1000), 1.1),      # pallof press in ginocchio
    "landmine": (X(9473), 16.6, (540, 960), 1.0),     # landmine twist in piedi
    "plank": (X(5524), 4.0, (420, 1050), 1.3),        # plank zavorrato (HLG: tonemap automatico)
    "sidehyper": (X(9958), 6.5, (480, 1150), 1.3),    # side hyperextension
    "ghd": (X(9469), 6.6, (480, 1150), 1.3),          # GHD
    "jefferson": (X(9787), 7.8, (450, 1000), 1.3),    # Jefferson curl sul box (scende vertebra per vertebra)
}

VER = sys.argv[1] if len(sys.argv) > 1 else "v1"
if VER == "v1":
    PIECES = [
        (V1, 5.0, 7.55, "La routine | che mi ha permesso | di ottenere / questo risultato,"),
        (V1, 7.85, 9.55, "non solo estetica, | ma anche rinforzo."),
        (V1, 9.55, 11.35, "Scrivimi *ADDOME* | e ti mando..."),
    ]
else:
    PIECES = [
        (V2, 2.45, 5.15, "La routine | che mi ha permesso | di ottenere / questo risultato,"),
        (V2, 5.9, 7.8, "non solo estetica, | ma anche rinforzo."),
        (V2, 10.4, 12.2, "Lavoro a 360 gradi:"),
        (V2, 27.4, 28.15, "torsioni,"),
        (V2, 28.15, 28.95, "flessioni"),
        (V2, 29.25, 30.05, "e isometria."),
        (V1, 9.55, 11.35, "Scrivimi *ADDOME* | e ti mando..."),   # la take della V2 dice "Scrimi": chiusura dalla V1
    ]
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.1)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_END = TOTAL
T_BR = T_END - BRIDGE
T_ADD = T[1] - 0.5                 # Manuel 16/12: addome 0,5 s piu' corto, gli esercizi entrano prima


def ex_shot(name, t0, t1):
    src, ss, c, z = EX[name]
    return dict(t0=t0, t1=t1, src=src, ss=ss, sp=1.0, z0=z, z1=z + 0.04, c=c, nosw=True)


def cuts(names, t0, t1):
    n = len(names)
    return [ex_shot(nm, t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n) for i, nm in enumerate(names)]


def shots():
    out = [dict(t0=0.0, t1=T_ADD, src=ADD, ss=ADD_SS, sp=1.0, z0=ADD_Z[0], z1=ADD_Z[1], c=ADD_C)]
    if VER == "v1":
        out += cuts(["russian", "legraise", "situp", "pallof"], T_ADD, T[2])     # ~0,5 s l'uno
        out += cuts(["sidehyper", "landmine"], T[2], T_BR)                      # ultimo sotto la CTA
    else:
        out += cuts(["ghd", "sidehyper"], T_ADD, T[2])
        out += cuts(["legraise", "pallof", "jefferson"], T[2], T[3])   # Manuel 16/12: niente sit-up due volte di fila
        out += [ex_shot("russian", T[3], T[4]), ex_shot("situp", T[4], T[5]), ex_shot("plank", T[5], T[6])]
        out += [ex_shot("landmine", T[6], T_BR)]
    # ponte: l'addome rientra con i fotogrammi appena prima del primo (loop)
    out.append(dict(t0=T_BR, t1=T_END + 0.1, src=ADD, ss=ADD_SS - BRIDGE, sp=1.0, z0=ADD_Z[0] - 0.015,
                    z1=ADD_Z[0], c=ADD_C))
    return out


def cta_img():
    f = k.font(k.F_BI, 54)                       # Manuel 16/12: un po' piu' grande
    parts = [("SCRIVIMI ", k.WHITE), ("ADDOME", k.ORANGE), (" IN DM", k.WHITE)]
    w = sum(f.getlength(p) for p, _ in parts)
    im = Image.new("RGBA", (int(w + 56), 84), k.BLACK + (255,))
    d = ImageDraw.Draw(im)
    x = 28
    for p, c in parts:
        d.text((x, 43), p, font=f, fill=c + (255,), anchor="lm")
        x += f.getlength(p)
    return im


T_CTA = max(3.0, T_ADD)            # Manuel 16/12: CTA dal 3° s in tutte e due, quando l'addome non c'e' piu'


def cta():
    img = cta_img()
    assert img.width <= 840, img.width

    def fn(im, t):
        if T_CTA <= t < T_BR:
            k.put(im, img, 510, 1450, k.pop((t - T_CTA) / 0.3))
    return fn


def titles():
    if VER != "v2":
        return lambda im, t: None
    labs = [(T[3], T[4], k.label_img("TORSIONI", k.ORANGE, size=70, padx=34)),
            (T[4], T[5], k.label_img("FLESSIONI", k.ORANGE, size=70, padx=34)),
            (T[5], T[6], k.label_img("ISOMETRIA", k.ORANGE, size=70, padx=34))]

    def fn(im, t):
        for a, b, img in labs:
            if a <= t < b:
                k.put(im, img, 540, 360, k.pop((t - a) / 0.2))
    return fn


def sub_y(t):
    return 380 if t < T_ADD else 1310      # gancio: sul muro sopra la testa, poi sopra la CTA


def build():
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    L = [titles(), cta(), vo.kara_layer(pages, y=sub_y, size=72, end=T_BR, maxw=960, first_from=0.0)]
    sh = shots()
    sw = 0.05
    sfx = [(s["t0"] - 0.03, "swoosh", sw) for s in sh[1:-1]]
    sfx += [(T_CTA, "pop", 0.14)]
    if VER == "v2":
        sfx += [(T[i] + 0.02, "pop", 0.1) for i in (3, 4, 5)]
    print(VER, {f"T{i}": round(x, 2) for i, x in enumerate(T)})
    out = f"{OUT}/addome_{VER}.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] + (SPV,) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet_{VER}.jpg", n=30, cols=10)


if __name__ == "__main__":
    if sys.argv[2:] == ["layout"]:
        for v in VOICE:
            print(round(v[0], 2), round(v[2], 2), round(v[3], 2), v[4])
        print("TOTAL", round(TOTAL, 2))
    else:
        build()
