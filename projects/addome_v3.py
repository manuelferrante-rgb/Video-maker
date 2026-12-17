#!/usr/bin/env python3
"""Reel ADDOME V3 (17/12/2026): rimontaggio dopo V1 63% / V2 73% di salti (media 2 s, il selfie allo specchio non
fermava). Due versioni, stesso materiale e stessa CTA:
  python3 addome_v3.py corta   (voce V1)
  python3 addome_v3.py lunga   (voce V2 + chiusura della V1: nella take V2 si sente "Scrimi")
Apertura: SQUAT 200 KG (IMG_6947, 3a ripetizione) gia' in movimento, "200 KG" in riquadro arancio fisso + "L'ADDOME CHE
REGGE 200 KG"; niente sottotitoli nel primo secondo; poi ADDOME senza telefono, poi gli esercizi. Loop: taglio dopo
"mando", lo squat rientra 0,15 s prima. Voce 1,0x senza pause e respiri, -14 LUFS.
Squat: pre-render `src_addome/sq200_cut.mp4` (prep_squat): colore scelto da Manuel (tonemap hable, nient'altro) e
ritaglio fisso 1860x3307 da x 200, y 0 (schiena, testa e disco sempre interi), lanczos a 1080x1920."""
import os
import subprocess
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw

S = "/home/user/Video-maker/src_addome"
OUT = "/home/user/Video-maker/out/addome"
V1, V2 = f"{S}/voce1.m4a", f"{S}/voce2.m4a"
TRJ = {V1: f"{OUT}/tr_voce1.json", V2: f"{OUT}/tr_voce2.json"}
SPV = 1.0
X = lambda n: f"{S}/IMG_{n}.mov"
ADD = f"{S}/addome.mov"
ADD_SS, ADD_C, ADD_Z = 0.5, (605, 1215), (2.8, 2.88)   # Manuel 17/12: distanza B (meno zoom, telefono davanti alla faccia)
SQ_RAW, SQ = f"{S}/IMG_6947.MOV", f"{S}/sq200_cut.mp4"
SQ_T0 = 18.5                  # inizio del pre-render (secondi di IMG_6947)
SQ_SS = 18.7 - SQ_T0          # in discesa; buca a 19,7, espressione forte a 20,6
HABLE = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
         "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
BRIDGE = 0.15

EX = {   # (file, inizio, centro zoom, zoom)
    "plank": (X(5524), 4.0, (420, 1050), 1.3),
    "situp": (X(9865), 29.5, (520, 1100), 1.25),
    "russian": (X(9956), 1.0, (540, 1100), 1.15),
    "pallof": (X(9867), 10.3, (540, 1000), 1.1),
    "landmine": (X(9473), 16.6, (540, 960), 1.0),
    "legraise": (X(9790), 13.5, (540, 900), 1.35),
    "sidehyper": (X(9958), 6.5, (480, 1150), 1.3),
    "ghd": (X(9469), 6.6, (480, 1150), 1.3),
    "jefferson": (X(9787), 7.8, (450, 1000), 1.3),
    "goodmorning": (X(9454), 1.8, (420, 1000), 1.2),
    "sidebend": (X(9462), 10.75, (540, 900), 1.15),    # si piega di lato (10,6 dritto -> 11,6 piegato)
}

VER = sys.argv[1] if len(sys.argv) > 1 else "corta"
HOOK = "La routine | che mi ha permesso | di ottenere / questo risultato,"
CTA_TXT = "Scrivimi *ADDOME* | e ti mando..."
if VER == "corta":
    PIECES = [(V1, 5.0, 7.55, HOOK), (V1, 7.85, 8.84, "non solo estetica,"), (V1, 8.84, 9.55, "ma anche rinforzo."),
              (V1, 9.55, 11.35, CTA_TXT)]
else:
    PIECES = [(V2, 2.45, 5.15, HOOK), (V2, 5.9, 7.8, "non solo estetica, | ma anche rinforzo."),
              (V2, 10.4, 12.2, "Lavoro a 360 gradi:"), (V2, 27.4, 28.15, "torsioni,"), (V2, 28.15, 28.95, "flessioni"),
              (V2, 29.25, 30.05, "e isometria."), (V1, 9.55, 11.35, CTA_TXT)]
VOICE, TOTAL = vo.layout(PIECES, sp=SPV, min_gap=0.1)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_END = TOTAL
T_BR = T_END - BRIDGE
T_CTA = T[-2]


def prep_squat():
    if os.path.exists(SQ):
        return
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(SQ_T0), "-t", "3.2", "-i", SQ_RAW, "-vf",
                    f"{HABLE},crop=1860:3307:200:0,scale=1080:1920:flags=lanczos,setsar=1", "-an", "-c:v", "libx264",
                    "-crf", "10", "-preset", "slow", "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-colorspace", "bt709", SQ], check=True)


def ex_shot(name, t0, t1):
    src, ss, c, z = EX[name]
    return dict(t0=t0, t1=t1, src=src, ss=ss, sp=1.0, z0=z, z1=z + 0.04, c=c, nosw=True, hdr=None)


def cuts(names, t0, t1):
    n = len(names)
    return [ex_shot(nm, t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n) for i, nm in enumerate(names)]


def shots():
    out = [dict(t0=0.0, t1=T[1], src=SQ, ss=SQ_SS, sp=1.0, hdr=False)]
    if VER == "corta":
        t_ex = T[2] + 0.3                                  # addome ~1,3 s: tutta "non solo estetica" + inizio di "ma"
        out.append(dict(t0=T[1], t1=t_ex, src=ADD, ss=ADD_SS, sp=1.0, z0=ADD_Z[0], z1=ADD_Z[1], c=ADD_C))
        out += cuts(["plank", "situp", "russian", "pallof"], t_ex, T_BR)   # ~0,5 s l'uno, pallof sotto la CTA
    else:
        t_ex = T[1] + 1.5                                  # addome 1,5 s, poi GHD su "ma anche rinforzo"
        out.append(dict(t0=T[1], t1=t_ex, src=ADD, ss=ADD_SS, sp=1.0, z0=ADD_Z[0], z1=ADD_Z[1], c=ADD_C))
        out += [ex_shot("ghd", t_ex, T[2])]
        out += cuts(["goodmorning", "jefferson", "sidebend"], T[2], T[3])
        out += cuts(["russian", "landmine"], T[3], T[4])
        out += cuts(["situp", "legraise"], T[4], T[5])
        out += [ex_shot("plank", T[5], T[6]), ex_shot("pallof", T[6], T_BR)]   # pallof: la CTA non copre la faccia
    out.append(dict(t0=T_BR, t1=T_END + 0.1, src=SQ, ss=SQ_SS - BRIDGE, sp=1.0, hdr=False))
    return out


def hook_layer():
    box = k.label_img("200 KG", k.ORANGE, size=96, padx=40, h=126)
    txt = k.text_img("L'ADDOME CHE REGGE 200 KG", size=60, fpath=k.F_BI, maxw=960)

    def fn(im, t):
        if t < T[1] or t >= T_BR:        # fissi dal fotogramma 0 (anche nel ponte: il loop riparte identico)
            k.put(im, box, 540, 360)
            k.put(im, txt, 540, 478)
    return fn


def cta_img():
    f = k.font(k.F_BI, 39)            # testo lungo: piu' grande esce da x 120-900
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
        if T_CTA <= t < T_BR:
            k.put(im, img, 540, 1450, k.pop((t - T_CTA) / 0.3))
    return fn


def titles():
    if VER != "lunga":
        return lambda im, t: None
    labs = [(T[3], T[4], k.label_img("TORSIONI", k.ORANGE, size=70, padx=34)),
            (T[4], T[5], k.label_img("FLESSIONI", k.ORANGE, size=70, padx=34)),
            (T[5], T[6], k.label_img("ISOMETRIA", k.ORANGE, size=70, padx=34))]

    def fn(im, t):
        for a, b, img in labs:
            if a <= t < b:
                k.put(im, img, 540, 360, k.pop((t - a) / 0.15))   # entra insieme alla parola
    return fn


def build():
    prep_squat()
    pages = vo.kara_pages(VOICE, TRJ, sp=SPV)
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    t_add_end = (T[2] + 0.3) if VER == "corta" else (T[1] + 1.5)
    # squat: sotto il mento (in buca arriva a ~1300); addome: sulla tuta, non sugli addominali; poi sopra la CTA
    kara = vo.kara_layer(pages, y=lambda t: 1440 if t < T[1] else (1470 if t < t_add_end else 1310), size=72,
                         end=T_BR, maxw=960)

    def subs(im, t):
        if 1.0 <= t:                   # niente sottotitoli nel primo secondo
            kara(im, t)
    L = [hook_layer(), titles(), cta(), subs]
    sh = shots()
    sfx = [(s["t0"] - 0.03, "swoosh", 0.05) for s in sh[1:-1]] + [(T_CTA, "pop", 0.14)]
    if VER == "lunga":
        sfx += [(T[i] + 0.01, "pop", 0.1) for i in (3, 4, 5)]
    print(VER, {f"T{i}": round(x, 2) for i, x in enumerate(T)})
    out = f"{OUT}/addome_{VER}.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] + (SPV,) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet_{VER}.jpg", n=30, cols=10)


if __name__ == "__main__":
    build()
