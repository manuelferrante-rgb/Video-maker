#!/usr/bin/env python3
"""GoodLift: video di presentazione v3 (30/12, feedback di Manuel), ~20 s, voce di Manuel + musica originale bassa.
Le immagini seguono la voce:
  "Hai dubbi sulla tua alzata?"  -> trazione al mento, panca al petto, squat in buca, con cerchio sul punto chiave e
                                    "VALIDA? / NO REP?" che si alternano
  "Ci pensa GoodLift"            -> analisi dello squat con le leve (replay fotogramma per fotogramma)
  "Scegli l'alzata e carica il video" -> griglia con tocco su Squat, tocco su Carica, analisi
  "Ti dice se e' valida, ripetizione per ripetizione, e perche'" -> verdetti di squat, trazioni, panca (+ motivo)
  "Vai avanti e indietro"        -> dito che trascina il cursore avanti e indietro (squat che sale e scende)
  "Vedi la traiettoria del bilanciere" -> squat con la traiettoria (sulla panca si vede poco)
  "e l'RPE stimato"              -> velocita'/RPE di squat, trazioni, panca
  "Provala, il link e' qui sotto" -> chiusura, la musica si ferma qui
Fotogrammi dell'app: projects/goodlift_capture.js (screenshot 1620x2880 a ogni passo di 1/30 s del replay).
Scritte: una alla volta, sincronizzate con la voce, nella fascia libera sotto il contenuto (y ~1620).
Versione precedente (registrazione in tempo reale, scattosa): goodlift_promo_v1.py.
Uscita: out/goodlift_promo/goodlift_promo.mp4"""
import json, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sfx"))
from reel_kit import W, H, FPS, ORANGE, FBI, run, pop, ease, load, SFXD  # noqa: E402
from make_goodlift_music import make as make_music  # noqa: E402

R = "/home/user/video-maker"
S = f"{R}/src_goodlift"
CAP = f"{S}/cap"   # copia delle catture (src_goodlift/cap)
OUT = f"{R}/out/goodlift_promo"
os.makedirs(f"{OUT}/intro", exist_ok=True)
VOICE = f"{S}/up/voce.m4a"
BG = (11, 11, 11)
K = 4.0                       # pixel dello screenshot per pixel CSS
SR = 48000

# ---------------- voce (pezzo nel file grezzo -> istante in uscita), 1,1x senza pause ----------------
SP = 1.1
VP = [((3.98, 5.42), 0.25), ((5.45, 6.62), 1.85), ((7.38, 9.38), 3.25), ((10.76, 11.95), 5.35),
      ((12.18, 13.75), 6.65), ((13.85, 14.62), 8.15), ((15.50, 16.90), 9.50), ((17.53, 19.32), 12.75),
      ((19.52, 20.88), 15.10), ((21.43, 23.22), 17.65)]

# ---------------- timeline ----------------
TL = [("intro", 0.0, 1.8), ("cpg", 1.8, 3.2), ("home", 3.2, 4.55), ("scan", 4.55, 5.3), ("v_squat", 5.3, 6.6),
      ("v_traz", 6.6, 8.0), ("v_panca", 8.0, 9.3), ("scrub", 9.3, 12.6), ("path", 12.6, 15.0), ("rpe", 15.0, 17.4),
      ("close", 17.4, 20.2)]
TOTAL = TL[-1][2]
CAPS = [("CI PENSA GOODLIFT", 1.85, 3.2), ("SCEGLI L'ALZATA", 3.25, 4.32), ("E CARICA IL VIDEO", 4.32, 5.3),
        ("SE È VALIDA", 5.35, 6.6), ("RIPETIZIONE PER RIPETIZIONE", 6.65, 8.0), ("E PERCHÉ", 8.1, 9.3),
        ("AVANTI E INDIETRO", 9.5, 12.6), ("TRAIETTORIA DEL BILANCIERE", 12.75, 15.0), ("RPE STIMATO", 15.1, 17.4)]
CAP_Y = 1660


def frames(tag, shot):
    d = f"{CAP}/{tag}/{shot}"
    return [f"{d}/{f}" for f in sorted(os.listdir(d))]


META = {t: json.load(open(f"{CAP}/{t}/meta.json")) for t in ("squat", "traz", "panca")}
FR = {(t, s): frames(t, s) for t in ("squat", "traz", "panca") for s in ("verdict", "scrub", "path", "stats", "key")}
HOME = frames("squat", "home")[0]; HOME_SEL = frames("squat", "home_sel")[0]; SCAN = frames("squat", "scan")
_cache = {}


def img(path):
    if path not in _cache:
        if len(_cache) > 40:
            _cache.clear()
        _cache[path] = Image.open(path).convert("RGB")
    return _cache[path]


def fit(src, css, box=(40, 110, 1040, 1560)):
    """ritaglia css=(x,y,w,h) dallo screenshot e lo adatta nel riquadro box (x0,y0,x1,y1)."""
    x, y, w, h = css
    c = src.crop((int(x * K), int(y * K), int((x + w) * K), int((y + h) * K)))
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = min(bw / c.width, bh / c.height)
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    return c, (box[0] + (bw - c.width) // 2, box[1] + (bh - c.height) // 2), s


def css_to_out(pt, css, pos, s):
    return pos[0] + (pt[0] - css[0]) * K * s, pos[1] + (pt[1] - css[1]) * K * s


# ---------------- grafica ----------------
F = lambda n: ImageFont.truetype(FBI, n)


def label(txt, size=74, bg=(0, 0, 0, 150), fg=(255, 255, 255), padx=34, pady=18, maxw=960):
    """scritta in riquadro morbido; se e' troppo larga va su due righe (spezzata a meta' parole)."""
    f = F(size)
    lines = [txt]
    if f.getbbox(txt)[2] + 2 * padx > maxw and " " in txt:
        w = txt.split(); k = (len(w) + 1) // 2
        lines = [" ".join(w[:k]), " ".join(w[k:])]
    bbs = [f.getbbox(x) for x in lines]
    lh = max(b[3] - b[1] for b in bbs) + 14
    wd = max(b[2] - b[0] for b in bbs) + 2 * padx
    im = Image.new("RGBA", (wd, lh * len(lines) - 14 + 2 * pady), bg[:3] + (0,))
    d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 22, fill=bg)
    for i, (x, bb) in enumerate(zip(lines, bbs)):
        d.text(((wd - (bb[2] - bb[0])) / 2 - bb[0], pady - bb[1] + i * lh), x, font=f, fill=fg + (255,))
    return im


def box(txt, bg, size=84, padx=30, h=124, fg=(255, 255, 255)):
    f = F(size); l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (int(r - l + 2 * padx), h), bg + (255,))
    ImageDraw.Draw(im).text(((r - l) / 2 + padx, h / 2 + 2), txt, font=f, fill=fg + (255,), anchor="mm")
    return im


def paste_pop(fr, im, cx, cy, u, dur_in=0.22, alpha=1.0):
    s = pop(u / dur_in)
    if s <= 0:
        return
    sim = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if alpha < 1:
        sim.putalpha(sim.split()[3].point(lambda q: int(q * alpha)))
    fr.alpha_composite(sim, (int(cx - sim.width / 2), int(cy - sim.height / 2)))


CAPIM = {c[0]: label(c[0]) for c in CAPS}
TITLE1, TITLE2 = box("DUBBI SULLA", (12, 12, 12)), box("TUA ALZATA?", ORANGE)
CHIP_OK = label("VALIDA?", 58, bg=(30, 140, 70, 235), padx=26, pady=12)
CHIP_NO = label("NO REP?", 58, bg=(205, 45, 45, 235), padx=26, pady=12)
TOUCH = Image.new("RGBA", (120, 120))
ImageDraw.Draw(TOUCH).ellipse((6, 6, 114, 114), fill=(255, 255, 255, 110), outline=(255, 255, 255, 235), width=5)


def finger_img():
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (160, 160)); ImageDraw.Draw(im).text((80, 80), "👇", font=f, embedded_color=True, anchor="mm")
    return im.resize((260, 260), Image.LANCZOS)


FINGER = finger_img()


def ring(fr, c, r, u):
    k = ease(min(1, u / 0.18)); rr = r * (1.25 - 0.25 * k)
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for wdt, al in ((18, 70), (7, 255)):
        d.ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), outline=ORANGE + (int(al * k),), width=wdt)
    fr.alpha_composite(lay)


# ---------------- intro: fotogrammi dai video grezzi ----------------
INTRO = [("traz", f"{S}/up/IMG_9853.mp4", 5.45, (285, 610), 135, 820),
         ("panca", f"{S}/up/IMG_0288.mp4", 3.5, (440, 760), 170, 990),
         ("squat", f"{S}/IMG_7646.MOV", 6.7, (400, 1500), 190, 1235)]
MOT, SEG = 0.42, 0.6


def prep_intro():
    for name, src, key, *_ in INTRO:
        d = f"{OUT}/intro/{name}"; os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            os.remove(f"{d}/{f}")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{key - MOT}", "-t", f"{MOT + 0.04}", "-i", src, "-vf",
             f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}",
             "-q:v", "2", f"{d}/f%03d.jpg"])


def draw_intro(t):
    i = min(int(t // SEG), 2); u = t - i * SEG
    name, _, _, c, r, chip_y = INTRO[i]
    fs = sorted(os.listdir(f"{OUT}/intro/{name}"))
    n = min(int(u * FPS), len(fs) - 1) if u < MOT else len(fs) - 1
    fr = img(f"{OUT}/intro/{name}/{fs[n]}").copy().convert("RGBA")
    if u >= MOT:                              # fermo: lampo + cerchio sul punto chiave
        v = u - MOT
        if v < 0.1:
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(80 * (1 - v / 0.1)))))
        ring(fr, c, r, v)
    if u >= MOT - 0.05:                       # VALIDA? / NO REP? che si alternano (il dubbio)
        v = u - (MOT - 0.05)
        paste_pop(fr, CHIP_OK if int(v / 0.11) % 2 == 0 else CHIP_NO, c[0], chip_y, v, 0.12)
    if t >= 0.25:                             # titolo che entra con la voce
        paste_pop(fr, TITLE1, W / 2, 300, t - 0.25)
    if t >= 0.7:
        paste_pop(fr, TITLE2, W / 2, 424, t - 0.7)
    return fr


# ---------------- inquadrature dell'app ----------------
def seq(tag, shot, u, speed=1.0, start=0):
    fs = FR[(tag, shot)]
    return fs[min(len(fs) - 1, start + int(u * FPS * speed))]


def draw_app(name, u):
    fr = Image.new("RGBA", (W, H), BG + (255,))
    if name == "cpg":                         # analisi squat con le leve, video ingrandito
        st = META["squat"]["shots"]["verdict"]["rects"]["replay-stage"]
        c, pos, s = fit(img(seq("squat", "verdict", u, 1.0, 10)), (st[0] - 4, st[1] - 4, st[2] + 8, st[3] + 8), (90, 120, 990, 1540))
        fr.paste(c, pos)
    elif name == "home":                      # griglia + carica, con i tocchi
        m = META["squat"]["home"]
        css = (0, 268, 405, 440)
        c, pos, s = fit(img(HOME_SEL if u >= 0.55 else HOME), css, (0, 160, 1080, 1560))
        fr.paste(c, pos)
        for tt, pt in ((0.4, m["squat"]), (1.15, m["upload"])):
            v = u - tt
            if 0 <= v < 0.45:
                x, y = css_to_out(pt, css, pos, s)
                a = 1 - v / 0.45; sc = 0.8 + 0.5 * v / 0.45
                tim = TOUCH.resize((int(120 * sc), int(120 * sc)))
                tim.putalpha(tim.split()[3].point(lambda q: int(q * a)))
                fr.alpha_composite(tim, (int(x - tim.width / 2), int(y - tim.height / 2)))
    elif name == "scan":
        n = len(SCAN)
        c, pos, s = fit(img(SCAN[min(n - 1, int(u / 0.75 * n))]), (0, 0, 405, 560), (0, 140, 1080, 1560))
        fr.paste(c, pos)
    elif name in ("v_squat", "v_traz"):
        tag = name[2:]; r = META[tag]["shots"]["verdict"]["rects"]
        top = r["verdict"][1] - 6; bot = r["replay-stage"][1] + r["replay-stage"][3] + 6
        c, pos, s = fit(img(seq(tag, "verdict", u, 1.0, 8 if tag == "squat" else 0)), (0, top, 405, bot - top))
        fr.paste(c, pos)
    elif name == "v_panca":
        if u < 0.65:
            r = META["panca"]["shots"]["verdict"]["rects"]
            top = r["verdict"][1] - 6; bot = r["replay-stage"][1] + r["replay-stage"][3] + 6
            c, pos, s = fit(img(seq("panca", "verdict", u)), (0, top, 405, bot - top))
        else:                                 # il perche': fermo al petto + OCCHIO AI COMANDI
            rs = META["panca"]["shots"]["stats"]["rects"]
            top = rs["pn-stats"][1] - 8; tp = rs["tips"]; bot = tp[1] + tp[3] + 8
            c, pos, s = fit(img(seq("panca", "stats", u - 0.65)), (14, top, 377, bot - top), (40, 480, 1040, 1320))
        fr.paste(c, pos)
    elif name == "scrub":                     # dito sul cursore: avanti e indietro
        tag = "squat"; r = META[tag]["shots"]["scrub"]["rects"]
        top = r["replay-stage"][1] - 6; ch = r["pn-chart"]; bot = ch[1] + ch[3] + 6
        css = (0, top, 405, bot - top)
        i = min(len(FR[(tag, "scrub")]) - 1, int(u * FPS * 2.0))
        c, pos, s = fit(img(FR[(tag, "scrub")][i]), css, (40, 100, 1040, 1560))
        fr.paste(c, pos)
        x, y = css_to_out((META[tag]["shots"]["scrub"]["finger"][i], ch[1] + ch[3] / 2), css, pos, s)
        fr.alpha_composite(TOUCH, (int(x - 60), int(y - 60)))
    elif name == "path":                      # squat con la traiettoria del bilanciere (linea gialla), video grande
        st = META["squat"]["shots"]["path"]["rects"]["replay-stage"]
        c, pos, s = fit(img(seq("squat", "path", u, 1.15)), (st[0] - 4, st[1] - 4, st[2] + 8, st[3] + 8), (90, 110, 990, 1540))
        fr.paste(c, pos)
    elif name == "rpe":                       # velocita' e RPE: squat, trazioni, panca
        k = min(int(u / 0.8), 2); tag = ("squat", "traz", "panca")[k]
        r = META[tag]["shots"]["stats"]["rects"]
        top = r["panel"][1] - 6; ps = r["pn-stats"]; bot = ps[1] + ps[3] + 10
        css = (10, top, 385, bot - top)
        c, pos, s = fit(img(seq(tag, "stats", u - k * 0.8)), css, (40, 420, 1040, 1400))
        fr.paste(c, pos)
        half = 0.5 if tag == "panca" else 0.0  # nella panca a sinistra c'e' il fermo al petto
        x0, y0 = css_to_out((ps[0] + ps[2] * half, ps[1]), css, pos, s)
        x1, y1 = css_to_out((ps[0] + ps[2], ps[1] + ps[3]), css, pos, s)
        a = int(255 * ease(min(1, (u - k * 0.8) / 0.15)))
        lay = Image.new("RGBA", (W, H))
        ImageDraw.Draw(lay).rounded_rectangle((x0 - 8, y0 - 8, x1 + 8, y1 + 8), 22, outline=ORANGE + (a,), width=7)
        fr.alpha_composite(lay)
    return fr


def closing_bg():
    home = img(HOME).resize((W, H))
    logo = home.crop((0, 120, W, 420))
    m = np.asarray(logo.convert("L")) > 70
    cols = np.where(m.any(0))[0]; rows = np.where(m.any(1))[0]
    logo = logo.crop((max(cols[0] - 8, 0), max(rows[0] - 8, 0), min(cols[-1] + 8, W), rows[-1] + 8))
    logo = logo.resize((800, int(logo.height * 800 / logo.width)), Image.LANCZOS)
    bg = Image.new("RGB", (W, H), BG)
    bg.paste(logo, ((W - logo.width) // 2, 560))
    return bg.convert("RGBA")


C1 = box("PROVALA", ORANGE, 110, h=170)
C2 = label("manuelferrante.it/goodlift", 52, bg=(0, 0, 0, 0), fg=ORANGE)
CLOSE = None


def draw_close(u):
    fr = CLOSE.copy()
    paste_pop(fr, C1, W / 2, 1060, u - 0.15)
    if u > 0.35:
        paste_pop(fr, C2, W / 2, 1230, u - 0.35)
    if u > 0.6:
        v = u - 0.6; s = min(1.0, pop(v / 0.25))
        if s > 0:
            fi = FINGER.resize((int(260 * s), int(260 * s)))
            fr.alpha_composite(fi, (int(W / 2 - fi.width / 2), 1330 + int(26 * abs(np.sin(v * 4.2)))))
    return fr


def draw_caption(fr, t):
    for txt, a, b in CAPS:
        if a <= t < b:
            al = 1.0 if b - t > 0.1 else (b - t) / 0.1
            paste_pop(fr, CAPIM[txt], W / 2, CAP_Y, t - a, 0.2, al)


def build_video():
    global CLOSE
    prep_intro(); CLOSE = closing_bg()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                          "-pix_fmt", "yuv420p", f"{OUT}/base.mp4"], stdin=subprocess.PIPE)
    for n in range(round(TOTAL * FPS)):
        t = n / FPS
        name, a, b = next((x for x in TL if x[1] <= t < x[2]), TL[-1])
        u = t - a
        if name == "intro":
            fr = draw_intro(u)
        elif name == "close":
            fr = draw_close(u)
        else:
            fr = draw_app(name, u); draw_caption(fr, t)
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait()


# ---------------- audio ----------------
def load_filtered(path, af):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def voice_track(n):
    raw = load(VOICE)
    trk = np.zeros((n + 2 * SR, 2), np.float32); mask = np.zeros(n + 2 * SR, np.float32)
    for (a, b), t0 in VP:
        x = raw[int(a * SR):int(b * SR)].copy()
        f = 240; x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        with wave.open(f"{OUT}/_v.wav", "wb") as wv:
            wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
            wv.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
        y = load_filtered(f"{OUT}/_v.wav", f"atempo={SP}")
        i = int(t0 * SR); trk[i:i + len(y)] += y; mask[i:i + len(y)] = 1
    return trk[:n], mask[:n]


SFX = [(0.42, "hit", 0.10), (1.02, "hit", 0.10), (1.62, "hit", 0.10), (1.8, "whoosh", 0.06),
       (3.6, "click", 0.22), (4.35, "click", 0.22), (4.55, "swoosh", 0.05),
       (5.45, "ding", 0.12), (6.75, "ding", 0.12), (8.1, "ding", 0.12),
       (9.4, "trascina", 0.10), (12.6, "disegno", 0.08), (15.0, "punto_1", 0.12), (15.8, "punto_2", 0.12),
       (16.6, "punto_3", 0.12), (17.4, "whoosh", 0.06), (18.0, "pop", 0.15)]


def build_audio():
    n = int(TOTAL * SR)
    v, mask = voice_track(n)
    mus = make_music(TOTAL, 1.8, 17.45)[:n].astype(np.float32)
    mus = np.pad(mus, ((0, max(0, n - len(mus))), (0, 0)))
    k = int(0.25 * SR)
    m = np.convolve(mask, np.ones(k) / k, mode="same")
    duck = 0.13 - 0.07 * m                     # musica molto bassa, ancora piu' bassa sotto la voce
    sfx = np.zeros((n, 2), np.float32)
    for t, nm, g in SFX:
        a = load(f"{SFXD}/{nm}.wav") * g; i = int(t * SR); j = min(i + len(a), n)
        sfx[i:j] += a[: j - i]
    mix = v + mus * duck[:, None] + sfx
    with wave.open(f"{OUT}/mix_pre.wav", "wb") as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
        wv.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", f"{OUT}/mix_pre.wav", "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    il = float([l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/mix_pre.wav", "-af",
         f"volume={-14.0 - il:.2f}dB,alimiter=limit=0.89:level=false", f"{OUT}/mix.wav"])
    print("loudness pre", il)


if __name__ == "__main__":
    build_video(); build_audio()
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/base.mp4", "-i", f"{OUT}/mix.wav", "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL}", "-movflags", "+faststart",
         f"{OUT}/goodlift_promo.mp4"])
    print("ok", TOTAL)
