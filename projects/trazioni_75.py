#!/usr/bin/env python3
"""Reel "Da 3 trazioni a +75 kg" (serie UN DETTAGLIO, 09/12/2026). Brief: projects/brief_editor_9dic.md + stile di Manuel
(09/12): animazioni SOLO a meta' schermo (split: animazione sopra, Manuel sotto), B-roll alternati intero / meta',
testi con piccolo pop e poi fermi, titoli tra y 300 e 1580, loop con il ponte che parte prima.
Girato (`src_9dic/`): IMG_9703 parlato; "Trazioni 75 kg gara" (HLG: apertura 5,0 in salita, ponte 3,6-5,0);
"Inizi trazioni al parco" (2021, riquadro "gli inizi", rep 12,0-13,2); IMG_7976 frontale (rep 9,5-11,6);
IMG_9686 anelli zavorrati (2,9-4,2); IMG_9503 di lato (6,0-8,7)."""
import math, sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/home/user/Video-maker/src_9dic"
P = f"{S}/IMG_9703.MOV"
TRJ = {P: "/home/user/Video-maker/out/9dic/tr_9703.json"}
GARA, PARCO, T76, T86, T03 = (f"{S}/trazioni_gara75.MOV", f"{S}/inizi_parco.mp4", f"{S}/IMG_7976.MOV",
                               f"{S}/IMG_9686.MOV", f"{S}/IMG_9503.MOV")
OUT = "/home/user/Video-maker/out/trazioni_75"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
SERIF_I = "/home/user/Video-maker/assets/fonts/InstrumentSerif-Italic.ttf"
F_XB = k.F_EB

# tagli controllati sull'energia: ogni pezzo finisce nella pausa dopo l'ultima parola (niente parole a meta')
PIECES = [
    (P, 8.33, 11.68, "Ho iniziato con 3 trazioni, | adesso la faccio / con 75 kg.", "fix_b"),
    (P, 19.38, 21.72, "La prima cosa / che ho cambiato | è avere un metodo.", "fix_b"),
    (P, 22.84, 26.3, "Non tirare sempre / al cedimento, | ma costruire / la giusta programmazione.", "fix_b"),
    (P, 29.5, 31.9, "Dividere le fasi dell'anno / in base ad obiettivi,", "fix_b"),
    (P, 41.4, 42.8, "colmare le proprie lacune.", "fix_b"),
    (P, 76.12, 79.05, "Il programma / che ho usato / te lo regalo: | commenta TRAZIONI.", "fix_b"),
    (P, 83.87, 85.42, "E tutto è partito così:", "fix_b"),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.2)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_HOOK, T_MET, T_CED, T_FASI, T_LAC, T_REG, T_PON, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s)
T_TRE = rt(9.0)            # "tre trazioni": riquadro del parco + "3 TRAZIONI"
T_75 = rt(10.75)           # "75 kg": il contatore corre a +75 KG
T_CEDW = rt(24.0)          # "cedimento"
T_PROG = rt(25.55)         # "programmazione"
T_OBI = rt(31.3)           # "obiettivi"
T_CTA = 6.0

GARA_SS, PON_SS = 5.0, 3.6  # gara: il reel parte in salita; il ponte (3,6-5,0) mette l'inizio della tirata sotto "cosi'"
T_PONV = T_END - (GARA_SS - PON_SS)
CAM_Y0 = 380               # camera nella meta' bassa: ricci da y ~1080, bocca ~1530, mento sotto
DARKC = (12, 14, 19)


# ------------------------------------------------------------------ split
def dark_panel():
    im = Image.new("RGB", (k.W, 960), DARKC)
    d = ImageDraw.Draw(im)
    for y in range(960):
        c = int(12 + 12 * (1 - abs(y - 620) / 620))
        d.line([(0, y), (k.W, y)], fill=(c, c + 2, c + 8))
    return im


DARK = dark_panel()


def split_pre(top):
    def pre(fr, t):
        im = Image.new("RGB", (k.W, k.H))
        im.paste(top(t), (0, 0))
        im.paste(fr.crop((0, CAM_Y0, k.W, CAM_Y0 + 960)), (0, 960))
        ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
        return im
    return pre


def cam_split(gi, t_end):
    shots = vo.cam_shots(G[gi], t_end, z0=1, z1=1, c=(540, 960))
    pre = split_pre(lambda t: DARK)
    for s in shots:
        s["pre"] = pre
    return shots


def shots():
    return ([dict(t0=0, t1=T_MET, src=GARA, ss=GARA_SS),
             dict(t0=T_MET, t1=T_CED, src=T76, ss=9.5)] +
            cam_split(2, T_FASI) + cam_split(3, T_LAC) +
            [dict(t0=T_LAC, t1=T_REG, src=T86, ss=2.9),
             dict(t0=T_REG, t1=T_PONV, src=T03, ss=6.0),
             dict(t0=T_PONV, t1=T_END, src=GARA, ss=PON_SS)])


# ------------------------------------------------------------------ grafiche
def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def hook_labels():
    """0 -> "+75 KG"; su "tre trazioni" -> "3 TRAZIONI" (nero); su "75 kg" il contatore corre a "+75 KG"."""
    serie = k.label_img("UN DETTAGLIO", k.WHITE, size=44, padx=22, fg=k.BLACK)
    cache = {}

    def lab(txt, col):
        if (txt, col) not in cache:
            cache[(txt, col)] = k.label_img(txt, col, size=140, padx=44)
        return cache[(txt, col)]

    def fn(im, t):
        if t >= T_MET:
            return
        a = 1 - k.ease((t - (T_MET - 0.12)) / 0.12)
        k.put(im, serie, 540, 340, 1, a)
        if t < T_TRE:
            k.put(im, lab("+75 KG", k.ORANGE), 540, 500, 1, a)
        elif t < T_75:
            k.put(im, lab("3 TRAZIONI", k.BLACK), 540, 500, k.pop((t - T_TRE) / 0.25), a)
        else:
            u = k.ease((t - T_75) / 0.55)
            n = int(round(3 + 72 * u))
            k.put(im, lab(f"+{n} KG", k.ORANGE), 540, 500, 1.0 + 0.06 * math.sin(min(u, 1) * math.pi), a)
    return fn


def parco_pip():
    """Il parco 2021 in riquadro a sinistra (Manuel in gara e' a destra, x 660-1000) con didascalia "gli inizi"."""
    st = {}
    t0, t1 = T_TRE - 0.05, T_MET
    W_, H_ = 400, 540
    cap = k.text_img("gli inizi", size=76, fpath=SERIF_I, stroke=6)

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        if "c" not in st:
            st["c"] = k.Clip(PARCO, 11.9, round((t1 - t0) * k.FPS) + 3)
        fr = st["c"].read()
        crop = fr.crop((140, 0, 140 + 780, 1053)).resize((W_, H_), Image.LANCZOS)
        card = Image.new("RGBA", (W_ + 16, H_ + 16), (255, 255, 255, 255))
        card.paste(crop, (8, 8))
        s = k.pop((t - t0) / 0.3)
        a = 1 - k.ease((t - (t1 - 0.15)) / 0.15)
        sh = Image.new("RGBA", (card.width + 40, card.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([20, 26, card.width + 20, card.height + 26], fill=(0, 0, 0, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        sh.alpha_composite(card, (20, 20))
        k.put(im, sh, 285, 960, s, a)
        k.put(im, cap, 285, 960 + (H_ + 16) / 2 * s + 40, s, a)
    return fn


def cta():
    f = k.font(k.F_BI, 58)
    pre, kw = "COMMENTA ", "TRAZIONI"
    w1 = f.getlength(pre + kw)
    r1 = Image.new("RGBA", (int(w1 + 60), 84), k.BLACK + (255,))
    d = ImageDraw.Draw(r1)
    d.text((30, 42), pre, font=f, fill=k.WHITE + (255,), anchor="lm")
    d.text((30 + f.getlength(pre), 42), kw, font=f, fill=k.ORANGE + (255,), anchor="lm")
    r2 = k.label_img("PROGRAMMA GRATIS", k.ORANGE, size=50)
    em = emoji("📩", 52)
    w = max(r1.width, r2.width + 64)
    img = Image.new("RGBA", (w, r1.height + r2.height + 8), (0, 0, 0, 0))
    img.alpha_composite(r1, ((w - r1.width) // 2, 0))
    x2 = (w - r2.width - 64) // 2
    img.alpha_composite(r2, (x2, r1.height + 8))
    img.alpha_composite(em, (x2 + r2.width + 12, r1.height + 8 + (r2.height - 52) // 2))

    def fn(im, t):
        if T_CTA <= t < T_END:
            k.put(im, img, 540, 395, k.pop((t - T_CTA) / 0.3))
    return fn


def anim_cedimento():
    """Meta' alta (T_CED -> T_FASI): serie che arrivano tutte alla linea rossa CEDIMENTO (X sopra), poi su
    "programmazione" diventano una scala arancio che sale senza toccarla."""
    red = (230, 60, 50)
    lab_ced = k.label_img("CEDIMENTO", red, size=40, padx=16)
    lab_prog = k.label_img("PROGRAMMAZIONE", k.ORANGE, size=44, padx=18)
    base, top_y = 900, 590
    xs = [210, 365, 520, 675, 830]

    def fn(im, t):
        if not (T_CED <= t < T_FASI):
            return

        def draw(d, P_, ss):
            # asse e linea del cedimento (tratteggiata)
            d.line([P_(120, base), P_(960, base)], fill=(255, 255, 255, 200), width=4 * ss)
            x = 120
            while x < 960:
                d.line([P_(x, top_y), P_(min(x + 26, 960), top_y)], fill=red + (255,), width=5 * ss)
                x += 42
            u_old = 1 - k.ease((t - T_PROG + 0.1) / 0.3)
            if u_old > 0:
                for i, xc in enumerate(xs):
                    g = k.ease((t - T_CED - 0.1 - i * 0.18) / 0.3)
                    h = (base - top_y) * g
                    col = (255, 255, 255) if g < 1 else red
                    d.rectangle([P_(xc - 40, base - h), P_(xc + 40, base)],
                                fill=col + (int(230 * u_old),))
                xp = k.ease((t - T_CEDW - 0.05) / 0.3) * u_old
                if xp > 0:
                    k.xmark(d, P_, ss, 520, (base + top_y) / 2 + 10, 190 * xp, 1.0, width=22)
            if t >= T_PROG - 0.1:
                hs = [90, 140, 190, 240, 280]
                for i, (xc, hh) in enumerate(zip(xs, hs)):
                    g = k.ease((t - T_PROG - i * 0.1) / 0.3)
                    if g > 0:
                        d.rectangle([P_(xc - 40, base - hh * g), P_(xc + 40, base)], fill=k.ORANGE + (255,))
                ga = k.ease((t - T_PROG - 0.55) / 0.4)
                if ga > 0:
                    k.arrow(d, P_, ss, [(170, base - 120), (520, base - 230), (880, base - 330)], ga, width=7,
                            head=30)
        k.aa(im, (100, 480, 980, 930), draw)
        k.put(im, lab_ced, 850, top_y - 34, 1, 1 - k.ease((t - T_PROG) / 0.25))
        if t >= T_PROG:
            k.put(im, lab_prog, 330, 540, k.pop((t - T_PROG) / 0.25))
    return fn


def anim_anno():
    """Meta' alta (T_FASI -> T_LAC): l'anno diviso in fasi (BASE, FORZA, PICCO, GARA) che si accendono una dopo l'altra;
    su "obiettivi" un bersaglio sulla GARA."""
    mesi = "GFMAMGLASOND"
    x0, x1, y = 70, 1010, 810
    mw = (x1 - x0) / 12
    fasi = [("BASE", 0, 4, (255, 255, 255), k.BLACK), ("FORZA", 4, 8, (200, 200, 205), k.BLACK),
            ("PICCO", 8, 10, k.ORANGE, k.WHITE), ("GARA", 10, 12, k.ORANGE, k.WHITE)]
    fm = k.font(F_XB, 40)
    fl = k.font(k.F_BI, 42)
    title = k.label_img("1 ANNO = 4 FASI", k.WHITE, size=52, padx=22, fg=k.BLACK)

    def fn(im, t):
        if not (T_FASI <= t < T_LAC):
            return

        def draw(d, P_, ss):
            lp = k.ease((t - T_FASI) / 0.4)
            d.line([P_(x0, y), P_(x0 + (x1 - x0) * lp, y)], fill=(255, 255, 255, 255), width=5 * ss)
            for i in range(13):
                xx = x0 + i * mw
                if xx <= x0 + (x1 - x0) * lp + 1:
                    d.line([P_(xx, y - 10), P_(xx, y + 10)], fill=(255, 255, 255, 255), width=3 * ss)
            for i, (nm, a, b, col, fg) in enumerate(fasi):
                g = k.ease((t - T_FASI - 0.35 - i * 0.32) / 0.3)
                if g <= 0:
                    continue
                xa, xb = x0 + a * mw + 4, x0 + (a + (b - a) * g) * mw - 4
                if xb - xa < 24:
                    continue
                d.rounded_rectangle([P_(xa, y - 130), P_(xb, y - 26)], radius=12 * ss, fill=col + (255,))
                if g >= 1:
                    f = fl.font_variant(size=42 * ss)
                    d.text(P_((xa + xb) / 2, y - 78), nm, font=f, fill=fg + (255,), anchor="mm")
            if t >= T_OBI:
                s = k.pop((t - T_OBI) / 0.3)
                cx, cy = x0 + 11 * mw, y - 190
                for r_, c_ in ((40, k.WHITE), (29, k.ORANGE), (17, k.WHITE), (7, k.ORANGE)):
                    rr = r_ * s
                    d.ellipse([P_(cx - rr, cy - rr), P_(cx + rr, cy + rr)], fill=c_ + (255,))
        k.aa(im, (50, 560, 1030, 840), draw)
        dd = ImageDraw.Draw(im)
        for i, m in enumerate(mesi):
            if t >= T_FASI + 0.1 + i * 0.02:
                dd.text((x0 + (i + 0.5) * mw, y + 52), m, font=fm, fill=(255, 255, 255, 230), anchor="mm")
        k.put(im, title, 540, 560, k.pop((t - T_FASI) / 0.25))
    return fn


def sub_y(t):
    split = T_CED <= t < T_LAC
    return 1040 if split else 1430


def build(test=None):
    sh = shots()
    pages = vo.kara_pages(VOICE, TRJ)
    L = [hook_labels(), parco_pip(), anim_cedimento(), anim_anno(), cta(),
         vo.kara_layer(pages, y=sub_y, size=70, end=T_END, maxw=880, first_from=0.0)]
    sfx = [(T_TRE, "pop", 0.2), (T_75, "trascina", 0.12), (T_75 + 0.55, "pop", 0.22),
           (T_CED + 0.1, "disegno", 0.16), (T_CEDW, "pop", 0.2), (T_PROG, "pop", 0.22),
           (T_FASI, "disegno", 0.16), (T_FASI + 0.35, "punto_1", 0.16), (T_FASI + 0.67, "punto_2", 0.16),
           (T_FASI + 0.99, "punto_3", 0.16), (T_OBI, "pop", 0.2), (T_CTA, "pop", 0.22)]
    print({n: round(x, 2) for n, x in zip(["hook", "met", "ced", "fasi", "lac", "reg", "pon", "end"], T)},
          "tre", round(T_TRE, 2), "75", round(T_75, 2), "ced", round(T_CEDW, 2), "prog", round(T_PROG, 2),
          "obi", round(T_OBI, 2), "ponv", round(T_PONV, 2))
    if test is not None:
        return sh, L
    out = f"{OUT}/trazioni_75.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE])
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    build()
