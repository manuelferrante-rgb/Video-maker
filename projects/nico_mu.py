#!/usr/bin/env python3
"""Reel "Nico muscle up: la scelta" (22/12/2026). Brief: projects/brief_editor_gara_nico_elia.md, sez. 2.
Parlato IMG_0139 (`src_nico_mu/parlato_0139.mov`). Video in `src_nico_mu/`: mu_old28 (gara vecchia, tirata 32,9 ->
sopra la sbarra 34,5); v_nullo_a / v_nullo_b / v_mu20 / v_squat = registrazioni dello schermo ritagliate in verticale
SENZA banner (crop in `prepare()`); mu_all2 (muscle up di allenamento dal box: salti 1,5 e 4,25); dip 0134/0135 dal reel
del dip. A schermo i numeri detti da Manuel (28 e 25). TOTALE 360 = banner dello squat (350 -> 360).
Voce 1,1x (frasi lente 1,15-1,25), pause tolte, false partenze ("ripeto", "Tu avessi s...") fuori."""
import math, os, subprocess, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
import pip
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/Video-maker/src_nico_mu"
P = f"{S}/parlato_0139.mov"
TRJ = {P: "/home/user/Video-maker/out/nico_mu/tr_0139.json"}
OLD28, NUA, NUB, MU20, SQ = (f"{S}/mu_old28.mp4", f"{S}/v_nullo_a.mp4", f"{S}/v_nullo_b.mp4", f"{S}/v_mu20.mp4",
                             f"{S}/v_squat.mp4")
ALL2 = f"{S}/mu_all2.mp4"
D134, D135 = "/home/user/Video-maker/src_nico/dip_0134.mov", "/home/user/Video-maker/src_nico/dip_0135.mov"
OUT = "/home/user/Video-maker/out/nico_mu"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
SPEED = 1.1


def prepare():
    """Registrazioni orizzontali 2622x1206: ritaglio verticale stretto su Nico, banner dei punteggi tagliato. Sono a 60 fps
    con dentro la diretta a 25 fps (fotogrammi doppi irregolari = scatti): mpdecimate toglie i doppi tenendo i tempi
    originali, poi fps=30 regolare."""
    crops = [("mu_nullo_a.mov", "596:1060:722:0", NUA), ("mu_nullo_b.mov", "596:1060:752:0", NUB),
             ("mu20.mp4", "596:1060:692:0", MU20), ("squat180.mp4", "450:800:1005:150", SQ)]
    for src, cr, out in crops:
        if not os.path.exists(out):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{S}/{src}", "-vf",
                            f"mpdecimate,fps=30,crop={cr},scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,setsar=1", "-c:v", "libx264",
                            "-crf", "15", "-preset", "fast", "-an", out], check=True)


PIECES = [
    (P, 8.48, 10.24, "Aveva già fatto / 28 kg in gara."),
    (P, 16.88, 18.83, "Ma questa volta / ne abbiamo sbagliati 25."),
    (P, 21.18, 26.55, "L'avevamo messo in conto. | In questa programmazione | ci siamo voluti concentrare | "
                      "più sul dip / e sullo squat.", 1.15),
    (P, 27.88, 31.38, "Il muscle up / era il suo punto forte, | quindi abbiamo deciso / di mantenerlo,", 1.15),
    (P, 36.07, 41.02, "abbassando la frequenza, | mantenendo un gesto / da gara completo | e una trazione / "
                      "modalità muscle up."),
    (P, 49.27, 51.20, "E infatti questa strategia / ha ripagato:"),
    (P, 55.83, 57.45, "abbiamo fatto / record sul totale."),
    (P, 73.71, 77.40, "Tu avresti spinto tutto? | Avresti scelto? / Scrivilo nei commenti.", 1.25),
    (P, 102.33, 105.55, "Nel prossimo reel spiegherò | perché ha sbagliato / tecnicamente l'alzata.", 1.2),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.12)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T1, T2, T3, T4, T5, T6a, T6b, TQ, T7, T_END = T     # TQ = domanda (Manuel nel riquadro), T7 = "Nel prossimo reel"
T8 = T_END - 0.45                                    # ultimi 0,45 s: la gara vecchia arriva sul primo fotogramma
rt = lambda s: vo.src_to_reel(VOICE, P, s, SPEED)
W_ = 0.3                                     # tempi parola di parakeet in anticipo ~0,3 s
T_DIP, T_SQW = rt(25.26 + W_), rt(25.98 + W_)
T_FORTE = rt(28.98 + W_)
T_FREQ = rt(36.71 + W_)
T_GESTO = rt(37.75 + W_)
T_TRAZ = rt(39.51 + W_)
T_RECORD = rt(56.44 + W_)
T_PIU, T_E = rt(24.86 + W_), rt(25.66 + W_)        # "piu' sul dip" -> dip, "e sullo squat" -> squat
T_MANT, T_E2 = rt(37.19 + W_), rt(39.43 + W_)      # "mantenendo" -> muscle up completo, "e una trazione" -> mu_all2
T_SCR = T8
T_CTA = T4                                   # "TUTTO o SCEGLIERE?" fisso in basso da ~8 s

# ------------------------------------------------------------------ inquadrature
OLD_Z, OLD_C, OLD_SS = 1.3, (790, 640), 32.9      # gara vecchia: tirata e passaggio sopra la sbarra
NUA_SS = 3.4                                        # nullo: tirata 3,5 -> sopra 4,0-4,5 -> scivola giu' 5,0
NUA_FAIL = 4.85
NUB_SS, NUB_FAIL = 12.4, 15.1                       # nello split: oscillazione, tentativo, cade prima di "piu'"
ALL1 = f"{S}/mu_all1.mp4"                           # muscle up completo da dietro (stacco 2,0, chiusura 3,0-4,0)
SG_Y0, CAM_Y0 = 250, 300                            # split: meta' alta = gara da y 250, bassa = Manuel da y 300
NUP_SS, NUP_FAIL, NUP_C = 3.4, 4.85, (590, 650)     # "Nel prossimo reel": stessa prova nulla, zoom sull'errore
END_SS = OLD_SS - (T_END - T_SCR)                   # finale: arriva sul primo fotogramma del gancio


def cam(t0, t1):
    out = []
    for tr, path, a, b, _ in VOICE:
        q = vo.spd(path, a, SPEED)
        e = tr + (b - a) / q
        if e <= t0 or tr >= t1:
            continue
        x0 = max(t0, tr)
        out.append(dict(t0=x0, t1=min(e, t1), src=P, ss=a + (x0 - tr) * q, sp=q))
    out[-1]["t1"] = t1
    return out


def split_pre(path, ss, dur):
    st = {}

    def pre(fr, t):
        if "c" not in st:
            st["c"] = k.Clip(path, ss, round(dur * k.FPS) + 4)
        top = st["c"].read()
        im = Image.new("RGB", (k.W, k.H))
        im.paste(top.crop((0, SG_Y0, k.W, SG_Y0 + 960)), (0, 0))
        im.paste(fr.crop((0, CAM_Y0, k.W, CAM_Y0 + 960)), (0, 960))
        ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
        return im
    return pre


def split_shots():
    """"L'avevamo messo in conto... concentrare": sopra la prova nulla in gara, sotto Manuel a labiale."""
    pre = split_pre(NUB, NUB_SS, T_PIU - T3)
    out = cam(T3, T_PIU)
    for x in out:
        x["pre"] = pre
    return out


def shots():
    return [
        dict(t0=0, t1=T2, src=OLD28, ss=OLD_SS, z0=OLD_Z, z1=OLD_Z + 0.06, c=OLD_C),
        dict(t0=T2, t1=T3, src=NUA, ss=NUA_SS),
        dict(t0=T3, t1=T_PIU, src=NUB, ss=NUB_SS),                                      # Manuel 24/12: niente split con la faccia
        dict(t0=T_PIU, t1=T_E, src=D134, ss=15.15, z0=1.45, z1=1.5, c=(420, 820)),     # "piu' sul dip": risale
        dict(t0=T_E, t1=T4, src=SQ, ss=5.2),                                            # "e sullo squat": risale
        dict(t0=T4, t1=T5, src=MU20, ss=6.4),
        dict(t0=T5, t1=T_E2, src=ALL1, ss=1.0),                                         # gesto da gara completo (intero)
        dict(t0=T_E2, t1=T6a, src=ALL2, ss=1.9),                                        # trazione modalita' MU: tira (2,0) -> tocca la sbarra (~2,85)
        dict(t0=T6a, t1=T7, src=SQ, ss=4.6),                                            # totale + domanda (Manuel nel riquadro)
        dict(t0=T7, t1=T8, src=NUA, ss=NUP_SS, z0=1.0, z1=1.3, c=NUP_C, ez=True),        # "Nel prossimo reel": l'errore
        dict(t0=T8, t1=T_END, src=OLD28, ss=END_SS, z0=OLD_Z, z1=OLD_Z, c=OLD_C),
    ]


# ------------------------------------------------------------------ grafiche
WH, OR, RED = k.WHITE, k.ORANGE, (225, 35, 35)


def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def chip(txt, bg=k.BLACK, size=56, fg=WH):
    return k.label_img(txt, bg, size=size, padx=24, fg=fg)


def show(img, t0, t1, cx, cy):
    def fn(im, t):
        if t0 <= t < t1:
            k.put(im, img, cx, cy, 1 if t0 <= 0 else k.pop((t - t0) / 0.25))
    return fn


def kg_labels():
    """28 KG sulla gara vecchia (dal primo fotogramma; nel finale rientra con un pop sugli ultimi fotogrammi prima
    dell'inizio, cosi' il loop non salta), 25 KG + NULLO rosso sulla prova sbagliata."""
    k28 = k.label_img("28 KG", OR, size=100, padx=32)
    k25 = k.label_img("25 KG", OR, size=100, padx=32)
    nul = k.label_img("NULLO", RED, size=78, padx=28)
    t_f2 = T2 + (NUA_FAIL - NUA_SS)
    t_28 = T_END - 0.45

    def fn(im, t):
        if t < T2:
            k.put(im, k28, 290, 360, 1)
        elif t < T3:
            k.put(im, k25, 540, 340, k.pop((t - T2) / 0.25))
            if t >= t_f2:
                k.put(im, nul, 540, 480, k.pop((t - t_f2) / 0.25))
        elif t >= t_28:
            k.put(im, k28, 290, 360, k.pop((t - t_28) / 0.25))
    return fn


def errore():
    """"Nel prossimo reel spiegherò perche' ha sbagliato": zoom sulla prova nulla, cerchio rosso tratteggiato che si
    disegna attorno a busto e spalle nel momento dell'errore, NULLO e PERCHE'? con pop."""
    nul = k.label_img("NULLO", RED, size=78, padx=28)
    why = k.label_img("PERCHÉ?", OR, size=84, padx=30)
    t_f = T7 + (NUP_FAIL - NUP_SS)
    P0, R0 = (600, 640), 210                   # centro del cerchio nel fotogramma (busto/spalle sopra la sbarra)

    def fn(im, t):
        if not (T7 <= t < T8):
            return
        u = min(max((t - T7) / (T8 - T7), 0), 1)
        z = 1.0 + 0.3 * k.ease(u)
        if t >= t_f - 0.35:
            v = k.ease((t - (t_f - 0.35)) / 0.35)
            c = k.map_pt(P0, z, NUP_C)
            r = R0 * z * (1 + 0.04 * math.sin((t - t_f) * 14)) if v >= 1 else R0 * z

            def draw(d, P_, ss):
                n = 36
                for j in range(int(n * v)):
                    if j % 2:
                        continue
                    a0, a1 = 2 * math.pi * j / n - math.pi / 2, 2 * math.pi * (j + 1) / n - math.pi / 2
                    d.line([P_(c[0] + r * math.cos(a0), c[1] + r * math.sin(a0)),
                            P_(c[0] + r * math.cos(a1), c[1] + r * math.sin(a1))], fill=RED + (255,), width=12 * ss)
            k.aa(im, (c[0] - r - 20, c[1] - r - 20, c[0] + r + 20, c[1] + r + 20), draw)
        if t >= t_f:
            k.put(im, nul, 540, 330, k.pop((t - t_f) / 0.22))
        if t >= t_f + 0.3:
            k.put(im, why, 540, 450, k.pop((t - t_f - 0.3) / 0.22))
    return fn


def dip_squat():
    """Su "piu' sul dip" il dip in gara, su "e sullo squat" lo squat 180: il riquadro compare con la clip."""
    cd, cs = chip("DIP", OR, 70), chip("SQUAT", OR, 70)

    def fn(im, t):
        if T_PIU <= t < T_E:
            k.put(im, cd, 540, 340, k.pop((t - T_PIU) / 0.2))
        elif T_E <= t < T4:
            k.put(im, cs, 540, 340, k.pop((t - T_E) / 0.2))
    return fn


def forte():
    return show(chip("PUNTO FORTE", OR, 62), T_FORTE - 0.05, T5, 540, 340)


def programma():
    """Muscle up di allenamento: FREQUENZA con 3 barre che scendono a 1 (meno sedute), poi due riquadri a linee che si
    accendono uno alla volta: GESTO DA GARA COMPLETO / TRAZIONE MODALITA' MU."""
    lf = chip("FREQUENZA", k.BLACK, 50)
    f = k.font(k.F_BI, 40)
    boxes = [("GESTO DA GARA", "COMPLETO", T_GESTO), ("TRAZIONE", "MODALITÀ MU", T_TRAZ)]
    bw, bh, by = 380, 140, 950

    def fn(im, t):
        if not (T5 <= t < T6a):
            return
        # FREQUENZA: chip + 3 barre (altezze 100/70/40) che si spengono fino a lasciarne una
        if t >= T_FREQ - 0.1:
            u = (t - T_FREQ + 0.1)
            k.put(im, lf, 230, 340, k.pop(u / 0.25))
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            for i in range(3):
                on = i == 0 or u < 0.35 + 0.25 * (2 - i)     # si spengono la 3a e poi la 2a
                x = 90 + i * 100
                hgt = 150
                d.rounded_rectangle([x, 580 - hgt, x + 76, 580], radius=12,
                                    fill=(OR + (255,)) if on else (0, 0, 0, 90), outline=WH + (255,), width=5)
            im.alpha_composite(lay)
            if u > 0.9:
                def dr(dd, P_, ss):
                    k.arrow(dd, P_, ss, [(420, 440), (420, 590)], min((u - 0.9) / 0.25, 1), color=OR, width=10, head=28)
                k.aa(im, (380, 420, 460, 620), dr)
        # riquadri a linee
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for i, (l1, l2, t0) in enumerate(boxes):
            if t < T_MANT:
                continue
            x = 130 + i * (bw + 60)
            lit = t >= t0
            a = k.ease((t - T_MANT) / 0.3)
            p = k.pop((t - t0) / 0.25) if lit else 1.0

            def draw(d, P_, ss, x=x, lit=lit, a=a):
                d.rounded_rectangle([P_(x, by), P_(x + bw, by + bh)], radius=18 * ss,
                                    fill=(OR + (int(255 * a),)) if lit else (0, 0, 0, int(120 * a)),
                                    outline=(255, 255, 255, int(255 * a)), width=6 * ss)
            box = Image.new("RGBA", im.size, (0, 0, 0, 0))
            k.aa(box, (x - 10, by - 10, x + bw + 10, by + bh + 10), draw)
            dd = ImageDraw.Draw(box)
            dd.text((x + bw / 2, by + 47), l1, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")
            dd.text((x + bw / 2, by + 95), l2, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")
            if p != 1.0:
                cx, cy = x + bw / 2, by + bh / 2
                piece = box.crop((x - 10, by - 10, x + bw + 10, by + bh + 10))
                box = Image.new("RGBA", im.size, (0, 0, 0, 0))
                k.put(box, piece, cx, cy, p)
            lay.alpha_composite(box)
            if i == 0 and t >= T_TRAZ - 0.3:     # "+" tra i due riquadri
                d2 = ImageDraw.Draw(lay)
                d2.text((540, by + bh / 2), "+", font=k.font(k.F_BI, 80), fill=WH + (255,), anchor="mm",
                        stroke_width=5, stroke_fill=(0, 0, 0, 255))
        im.alpha_composite(lay)
    return fn


def totale():
    """Squat 180: contatore TOTALE che sale fino a 360 KG, RECORD arancio sulla parola."""
    lab = chip("TOTALE", k.BLACK, 52)
    rec = k.label_img("RECORD", OR, size=70, padx=28)
    f = k.font(k.F_BI, 110)
    t0 = T6a + 0.3

    def fn(im, t):
        if not (T6a <= t < T7):
            return
        xc = 540 + 170 * k.ease((t - TQ) / 0.3) if t >= TQ else 540   # sulla domanda si sposta: a sinistra c'e' Manuel
        k.put(im, lab, xc, 310, k.pop((t - T6a) / 0.25))
        u = k.ease_out(min(max((t - t0) / 1.4, 0), 1))
        val = int(round(360 * u / 2.5) * 2.5) if u < 1 else 360
        num = Image.new("RGBA", (640, 160), (0, 0, 0, 0))
        ImageDraw.Draw(num).text((320, 80), f"{val} KG", font=f, fill=WH + (255,), anchor="mm",
                                 stroke_width=8, stroke_fill=(0, 0, 0, 255))
        k.put(im, num, xc, 412)
        if t >= T_RECORD - 0.05:
            k.put(im, rec, xc, 518, k.pop((t - T_RECORD + 0.05) / 0.25))
    return fn


def domanda():
    a = k.label_img("TUTTO", k.BLACK, size=60, padx=24)
    o = k.label_img("o", WH, size=46, padx=14, fg=k.BLACK)
    b = k.label_img("SCEGLIERE?", OR, size=60, padx=24)
    em = emoji("👇", 56)
    w = a.width + o.width + b.width + 16 + 70
    img = Image.new("RGBA", (w, a.height), (0, 0, 0, 0))
    img.alpha_composite(a, (0, 0))
    img.alpha_composite(o, (a.width + 8, (a.height - o.height) // 2))
    img.alpha_composite(b, (a.width + o.width + 16, 0))
    img.alpha_composite(em, (w - 60, (a.height - 56) // 2))

    def fn(im, t):
        if T_CTA <= t < T_END:      # sfuma negli ultimi 0,3 s: nel primo fotogramma del loop non c'e'
            k.put(im, img, 540, 1440, k.pop((t - T_CTA) / 0.3), 1 - k.ease((t - (T_END - 0.3)) / 0.3))
    return fn


def sub_y(t):
    return 1270


def build():
    prepare()
    pages = vo.kara_pages(VOICE, TRJ, SPEED)
    for pg in pages:     # la prima pagina di ogni frase parte con la frase
        i0 = next(i for i, (w, tt) in enumerate(pg) if tt is not None)
        for g0 in T[:-1]:
            if -0.05 <= pg[i0][1] - g0 <= 0.4:
                pg[i0] = (pg[i0][0], g0)
    L = [kg_labels(), errore(), dip_squat(), forte(), programma(), totale(), domanda(),
         pip.layer(VOICE, SPEED, TQ, T7),
         vo.kara_layer(pages, y=sub_y, size=74, end=T_END, maxw=900, first_from=0.0)]
    sfx = [(T2 + (NUA_FAIL - NUA_SS), "hit", 0.08), (T3, "whoosh", 0.08), (T_PIU, "swoosh", 0.10),
           (T_E, "swoosh", 0.10), (T_FORTE, "pop", 0.16), (T_CTA, "pop", 0.16), (T_FREQ, "pop", 0.14),
           (T_MANT, "whoosh", 0.07), (T_GESTO, "punto_1", 0.14), (T_TRAZ, "punto_2", 0.14),
           (T6a + 0.3, "trascina", 0.10), (T_RECORD, "pop", 0.18), (T7, "whoosh", 0.08),
           (T7 + (NUP_FAIL - NUP_SS) - 0.35, "disegno", 0.16), (T7 + (NUP_FAIL - NUP_SS), "hit", 0.08),
           (T7 + (NUP_FAIL - NUP_SS) + 0.3, "pop", 0.18)]
    print({n: round(x, 2) for n, x in zip(["1", "2", "3", "4", "5", "6a", "6b", "7", "8", "end"], T)})
    print("piu", round(T_PIU, 2), "e", round(T_E, 2), "mant", round(T_MANT, 2), "e2", round(T_E2, 2), "scr", round(T_SCR, 2), "end_ss", round(END_SS, 2), "forte", round(T_FORTE, 2), "freq", round(T_FREQ, 2),
          "gesto", round(T_GESTO, 2), "traz", round(T_TRAZ, 2), "record", round(T_RECORD, 2))
    out = f"{OUT}/nico_mu.mp4"
    k.build(out, round(TOTAL, 3), shots(), L, sfx, [x[:4] + (vo.spd(x[1], x[2], SPEED),) for x in VOICE], cut_swoosh=0)
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
