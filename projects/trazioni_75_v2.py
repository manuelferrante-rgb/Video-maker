#!/usr/bin/env python3
"""Reel "Da 3 trazioni a +75 kg" V2 (rimontaggio del 10/12/2026, brief projects/brief_editor_trazioni_v2.md).
V1 (trazioni_75.py) nel trial: salti 49,5%, meta' del pubblico perso entro 4 s (gara larga col giudice davanti, numero
che cambiava 4 volte, "avere un metodo" astratto, fasi/lacune generiche).
V2: gara STRETTA su Manuel (giudice fuori o al bordo), gia' in tirata; "+75 KG" fisso fino al 3° s; gancio scritto
"HO SMESSO DI ANDARE A CEDIMENTO"; parco 2021 in riquadro con "3 TRAZIONI"; subito la regola "La prima cosa che ho
cambiato: non tirare sempre al cedimento" con il grafico da ricordare (barre rosse che toccano CEDIMENTO e crollano
contro barre arancio sotto la linea che salgono) e "NON OGNI SERIE A CEDIMENTO"; tagliate fasi dell'anno e lacune;
CTA fissa dal 6° s; loop "E tutto e' partito cosi'" sullo stesso fotogramma della gara.
Girato (`src_9dic/`): IMG_9703 parlato; trazioni_gara75.MOV (tirata 12,7-14,1, il giudice passa davanti da ~15,4);
inizi_parco.mp4 (2021); IMG_9686 anelli; IMG_9503 di lato."""
import sys
sys.path.insert(0, "/home/user/Video-maker/projects")
import tl_kit as k
import vo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = "/home/user/Video-maker/src_9dic"
P = f"{S}/IMG_9703.MOV"
TRJ = {P: "/home/user/Video-maker/out/9dic/tr_9703.json"}
GARA, PARCO, T86, T03 = (f"{S}/trazioni_gara75.MOV", f"{S}/inizi_parco.mp4", f"{S}/IMG_9686.MOV",
                         f"{S}/IMG_9503.MOV")
OUT = "/home/user/Video-maker/out/trazioni_75_v2"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
RED = (226, 58, 48)

# tagli controllati con l'ASR a piu' punti e sull'energia (10/12):
# "cambiato" finisce a 20,65 (a 20,7 parte "e'"); "cedimento" finisce a 24,42, poi "ma costruire..."
PIECES = [
    (P, 8.33, 11.68, "Ho iniziato con 3 trazioni, | adesso la faccio / con 75 kg.", "fix_b"),
    (P, 19.33, 20.65, "La prima cosa / che ho cambiato:", "fix_b", "nosplit"),
    (P, 22.8, 26.3, "Non tirare sempre / al cedimento, | ma costruire la giusta / programmazione.", "fix_b"),
    (P, 76.12, 79.05, "Il programma / che ho usato / te lo regalo: | commenta TRAZIONI.", "fix_b"),
    (P, 83.87, 85.42, "E tutto è partito così:", "fix_b"),
]
VOICE, TOTAL = vo.layout(PIECES, min_gap=0.14)
G = vo.groups(VOICE)
T = [g[0] for g in G] + [TOTAL]
T_HOOK, T_CAMB, T_CED, T_REG, T_PON, T_END = T
rt = lambda s: vo.src_to_reel(VOICE, P, s)
T_TRE = rt(9.0)             # "tre trazioni": riquadro del parco
T_75 = rt(10.75)            # "75 kg": il riquadro esce, resta il +75
T_CEDW = rt(24.0)           # "cedimento": le barre rosse crollano
T_PROG = rt(25.2)           # "giusta programmazione": salgono le arancio
T_CTA = 6.0
T_LAB = T_CAMB                    # "+75 KG" fisso fino al 3° s: resta fino allo stacco sulla regola (3,05)

# gara: crop stretto (giudice fuori: e' a x < 480 fino a ~15,3); il ponte e' il tratto subito prima dell'apertura
Z_G, C_G = 2.1, (790, 850)
GARA_SS = 12.55
PON_LEN = 0.55             # solo l'ultimo tratto prima della tirata: prima di 12,0 il giudice e' chinato nell'angolo
PON_SS = GARA_SS - PON_LEN  # il ponte arriva esatto su GARA_SS (primo fotogramma del reel)
T_PONV = T_END - PON_LEN
CAM_Y0 = 380                # camera nella meta' bassa (come V1): ricci da y ~1080, bocca ~1530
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


def split_pre(fr, t):
    im = Image.new("RGB", (k.W, k.H))
    im.paste(DARK, (0, 0))
    im.paste(fr.crop((0, CAM_Y0, k.W, CAM_Y0 + 960)), (0, 960))
    ImageDraw.Draw(im).rectangle([0, 957, k.W, 962], fill=k.ORANGE)
    return im


def cam_split(gi, t_end, t_start=None):
    sh = vo.cam_shots(G[gi], t_end, z0=1, z1=1, c=(540, 960))
    for s in sh:
        s["pre"] = split_pre
    return sh


def shots():
    t_86 = T_REG + 1.25
    return ([dict(t0=0, t1=T_CAMB, src=GARA, ss=GARA_SS, z0=Z_G, z1=Z_G, c=C_G)] +
            cam_split(1, T_CED) + cam_split(2, T_REG) +
            [dict(t0=T_REG, t1=t_86, src=T86, ss=2.9),
             dict(t0=t_86, t1=T_PONV, src=T03, ss=6.0),
             dict(t0=T_PONV, t1=T_END, src=GARA, ss=PON_SS, z0=Z_G, z1=Z_G, c=C_G)])


# ------------------------------------------------------------------ grafiche
def emoji(ch, size):
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return em.crop(em.getbbox()).resize((size, size), Image.LANCZOS)


def hook():
    """Gancio scritto in alto (fino all'inizio della regola) + "+75 KG" grande e fisso: mai cambiare numero."""
    g1 = k.label_img("HO SMESSO DI ANDARE", k.BLACK, size=62, padx=26)
    g2 = k.label_img("A CEDIMENTO", k.ORANGE, size=62, padx=26)
    kg = k.label_img("+75 KG", k.ORANGE, size=130, padx=40)

    def fn(im, t):
        if t < T_CAMB:
            a = 1
            k.put(im, g1, 540, 345, 1, a)
            k.put(im, g2, 540, 345 + g1.height + 4, 1, a)
        if t < T_LAB:
            k.put(im, kg, 540, 600, 1, a)   # tra il gancio e la testa (al massimo della tirata e' a y ~780)
    return fn


def parco_pip():
    """Il parco 2021 in riquadro a destra (Manuel in gara e' a sinistra-centro) con "3 TRAZIONI" piccolo dentro."""
    st = {}
    t0, t1 = T_TRE - 0.05, T_75 - 0.05
    W_, H_ = 300, 405
    lab = k.label_img("3 TRAZIONI", k.BLACK, size=36, padx=14)
    yr = k.label_img("2021", k.WHITE, size=30, padx=12, fg=k.BLACK)

    def fn(im, t):
        if not (t0 <= t < t1):
            return
        if "c" not in st:
            st["c"] = k.Clip(PARCO, 11.9, round((t1 - t0) * k.FPS) + 3)
        fr = st["c"].read()
        crop = fr.crop((140, 0, 140 + 780, 1053)).resize((W_, H_), Image.LANCZOS)
        card = Image.new("RGBA", (W_ + 12, H_ + 12), (255, 255, 255, 255))
        card.paste(crop, (6, 6))
        card.alpha_composite(yr, (12, 12))
        card.alpha_composite(lab, ((card.width - lab.width) // 2, card.height - lab.height - 14))
        s = k.pop((t - t0) / 0.28)
        a = 1 - k.ease((t - (t1 - 0.12)) / 0.12)
        sh = Image.new("RGBA", (card.width + 40, card.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([20, 26, card.width + 20, card.height + 26], fill=(0, 0, 0, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        sh.alpha_composite(card, (20, 20))
        k.put(im, sh, 880, 885, s, a)   # sotto y 1100 a destra ci sono i pulsanti
    return fn


def cta_img():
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
    return img


def cta():
    img = cta_img()

    def fn(im, t):
        if T_CTA <= t < T_END:
            k.put(im, img, 540, 395, k.pop((t - T_CTA) / 0.3))
    return fn


def anim_cedimento():
    """Meta' alta (T_CAMB -> T_REG): titolo "NON OGNI SERIE A CEDIMENTO" (fino alla CTA), linea rossa CEDIMENTO.
    A sinistra 4 serie rosse che arrivano alla linea e poi crollano (fatica); a destra, su "programmazione", 4 serie
    arancio che si fermano sotto la linea e salgono serie dopo serie."""
    title = k.label_img("NON OGNI SERIE A CEDIMENTO", k.WHITE, size=54, padx=24, fg=k.BLACK)
    lab_ced = k.label_img("CEDIMENTO", RED, size=34, padx=14)
    fl = k.font(k.F_BI, 38)
    base, line_y = 880, 560
    xs_r, xs_o = [150, 245, 340, 435], [645, 740, 835, 930]
    hr_end = [1.0, 0.74, 0.52, 0.34]          # dopo il crollo
    ho = [0.52, 0.64, 0.76, 0.88]             # sotto la linea, in salita
    H = base - line_y

    def fn(im, t):
        if not (T_CAMB <= t < T_REG):
            return
        a_out = 1 - k.ease((t - (T_REG - 0.12)) / 0.12)

        def draw(d, P_, ss):
            al = int(255 * a_out)
            lp = k.ease((t - T_CAMB) / 0.35)
            d.line([P_(60, base), P_(60 + 960 * lp, base)], fill=(255, 255, 255, al), width=4 * ss)
            x = 60
            while x < 60 + 960 * lp:
                d.line([P_(x, line_y), P_(min(x + 26, 1020), line_y)], fill=RED + (al,), width=5 * ss)
                x += 42
            # rosse: salgono fino alla linea una dopo l'altra, su "cedimento" crollano
            crash = k.ease((t - T_CEDW) / 0.45)
            for i, xc in enumerate(xs_r):
                g = k.ease((t - T_CAMB - 0.25 - i * 0.16) / 0.28)
                if g <= 0:
                    continue
                h = H * g * (1 - (1 - hr_end[i]) * crash)
                d.rectangle([P_(xc - 36, base - h), P_(xc + 36, base)], fill=RED + (al,))
            if crash > 0.3:
                ga = k.ease((t - T_CEDW - 0.15) / 0.35)
                k.arrow(d, P_, ss, [(135, line_y + 40), (290, line_y + 120), (460, base - H * 0.34 - 40)],
                        ga, color=(255, 255, 255), accent=RED, width=7, head=28)
            # arancio: su "programmazione"
            for i, xc in enumerate(xs_o):
                g = k.ease((t - T_PROG - i * 0.12) / 0.3)
                if g <= 0:
                    continue
                h = H * ho[i] * g
                d.rectangle([P_(xc - 36, base - h), P_(xc + 36, base)], fill=k.ORANGE + (al,))
            go = k.ease((t - T_PROG - 0.5) / 0.35)
            if go > 0:
                k.arrow(d, P_, ss, [(620, base - H * 0.52 - 50), (780, base - H * 0.66 - 60),
                                    (955, base - H * 0.88 - 55)], go, width=7, head=28)
        k.aa(im, (40, 470, 1040, 900), draw)
        dd = ImageDraw.Draw(im)
        if t >= T_CAMB + 0.25:
            dd.text((292, 910), "SEMPRE A CEDIMENTO", font=fl, fill=RED + (int(255 * a_out),), anchor="mm")
        if t >= T_PROG:
            dd.text((788, 910), "PROGRAMMATE", font=fl,
                    fill=k.ORANGE + (int(255 * a_out * k.ease((t - T_PROG) / 0.2)),), anchor="mm")
        k.put(im, lab_ced, 540, line_y, 1, a_out * k.ease((t - T_CAMB - 0.2) / 0.2))
        if t < T_CTA:
            k.put(im, title, 540, 350, k.pop((t - T_CAMB) / 0.25), 1 - k.ease((t - (T_CTA - 0.12)) / 0.12))
    return fn


def sub_y(t):
    return 1040 if T_CAMB <= t < T_REG else 1430


def build():
    sh = shots()
    pages = vo.kara_pages(VOICE, TRJ)
    # la prima pagina di ogni frase parte esattamente con la voce (niente pagina vecchia sullo stacco)
    for gt in T[1:-1]:
        for p in pages:
            i0 = next(i for i, (w, tt) in enumerate(p) if tt is not None)
            if 0 < p[i0][1] - gt < 0.4:
                p[i0] = (p[i0][0], gt)
    L = [hook(), parco_pip(), anim_cedimento(), cta(),
         vo.kara_layer(pages, y=sub_y, size=70, end=T_END, maxw=880, first_from=0.0)]
    sfx = [(T_TRE, "pop", 0.18), (T_CAMB + 0.05, "disegno", 0.14), (T_CEDW, "whoosh", 0.12),
           (T_PROG, "pop", 0.2), (T_CTA, "pop", 0.2)]
    print({n: round(x, 2) for n, x in zip(["hook", "camb", "ced", "reg", "pon", "end"], T)},
          "tre", round(T_TRE, 2), "75", round(T_75, 2), "cedw", round(T_CEDW, 2), "prog", round(T_PROG, 2),
          "ponv", round(T_PONV, 2), "pon_ss", round(PON_SS, 2))
    out = f"{OUT}/trazioni_75_v2.mp4"
    k.build(out, round(TOTAL, 3), sh, L, sfx, [x[:4] for x in VOICE])
    k.sheet(out, f"{OUT}/sheet.jpg", n=40, cols=10)


if __name__ == "__main__":
    if "--times" in sys.argv:
        print([(round(v[0], 2), round(v[2], 2), round(v[3], 2)) for v in VOICE], round(TOTAL, 2))
        print({n: round(x, 2) for n, x in zip(["hook", "camb", "ced", "reg", "pon", "end"], T)},
              "tre", round(T_TRE, 2), "75", round(T_75, 2), "cedw", round(T_CEDW, 2), "prog", round(T_PROG, 2))
    else:
        build()
