#!/usr/bin/env python3
"""Copertine nuove dei reel tecnici nel feed (analisi in `projects/copertine_feed_6dic.md`).
Stile: l'alzata a tutto schermo come protagonista, kg enormi in alto (zona soffitto), etichetta di serie
"UN DETTAGLIO" + titolo nero/arancio in basso (copre i sottotitoli bruciati), tutto nel ritaglio 3:4 (y 240-1680).
Sorgente: il reel pubblicato scaricato via API (`src_cover_feed/`). Uso: python3 projects/cover_feed_tecnici.py tira_giu"""
import subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

R, W, H = "/home/user/Video-maker", 1080, 1920
ORANGE, NAVY = (232, 102, 44), (20, 48, 79)
FB = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"

COVERS = {
    # t = fotogramma; erase = riquadri (x0,y0,x1,y1 in 1080x1920) con scritte bruciate da togliere (inpaint)
    "tira_giu": dict(src="tira_giu_hq.mp4", t=3.6, zoom=1.0, dy=0,
                     big="+75 KG", big_xy=(22, 738), l1="TIRO GIÙ", l2="LA SBARRA", gap=0, erase=[]),
    # in buca a 200 kg con le guance gonfie: il respiro si vede
    "aria_pancia": dict(src="aria_pancia.mp4", t=0.4, zoom=1.0, dy=0, big="200 KG", big_xy=(22, 440), big_pady=32,
                        l1="L'ARIA VA", l2="IN PANCIA", gap=0, padx=150, padx2=158, erase=[]),
    # titolo sopra il sottotitolo bruciato (y ~860-1040) e niente etichetta kg: il numero e' nel titolo
    "tempo": dict(src="tempo.mp4", t=0.3, zoom=1.0, dy=0, big=None, tag="TEMPO IN PALESTRA", ty=792,
                  l1="NON TI RUBA TEMPO.", l2="LO PERDI TU.", size=84, gap=0, padx=62, erase=[]),
    # sorgente originale (Drive, 1072x1920): chiusura dello stacco, io dietro che lo incito
    "vincenzo": dict(src="../src_vincenzo/IMG_5763.MOV", t=28.9, zoom=1.0, dy=0, big="160 KG", big_xy=(22, 590),
                     tag="I MIEI ATLETI", l1="16 ANNI", l2="57 KG DI PESO", erase=[]),
}


def box(im, txt, x, y, size, bg, fg=(255, 255, 255), pad=(34, 18), align="c"):
    ft = ImageFont.truetype(FB, size)
    l, t, r, b = ft.getbbox(txt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    x0 = x - w / 2 if align == "c" else x
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y, x0 + w, y + h], fill=bg + (255,))
    d.text((x0 + pad[0] - l, y + pad[1] - t), txt, font=ft, fill=fg)
    return y + h


def make(name):
    c = COVERS[name]
    D = f"{R}/out/cover_feed/nuove"
    subprocess.run(["mkdir", "-p", D])
    fr = f"{D}/{name}_frame.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["t"]), "-i", f"{R}/src_cover_feed/{c['src']}",
                    "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", fr], check=True)
    a = cv2.imread(fr)
    for x0, y0, x1, y1 in c["erase"]:
        m = np.zeros(a.shape[:2], np.uint8)
        m[y0:y1, x0:x1] = 255
        a = cv2.inpaint(a, m, 15, cv2.INPAINT_TELEA)
    if c.get("enhance"):
        a = cv2.detailEnhance(a, sigma_s=6, sigma_r=0.08)          # solo per sorgenti 720p
    if c["zoom"] != 1.0:
        z = c["zoom"]
        a = cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_LANCZOS4)
        x0 = (a.shape[1] - W) // 2
        y0 = max(0, min(a.shape[0] - H, (a.shape[0] - H) // 2 + c["dy"]))
        a = a[y0:y0 + H, x0:x0 + W]
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGB")
    # sfumature: scuro in alto (kg) e in basso (titolo), il centro (l'alzata) resta pieno
    f = np.asarray(im).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    shade = 1 - 0.65 * np.clip((yy - 0.66) / 0.14, 0, 1) if c.get("ty", 1300) > 1000 else np.ones_like(yy)
    im = Image.fromarray(np.clip(f * shade, 0, 255).astype(np.uint8)).convert("RGBA")

    # kg grandi in riquadro arancio (copre l'etichetta piccola bruciata nel reel)
    if c.get("big"):
        box(im, c["big"], c["big_xy"][0], c["big_xy"][1], 122, ORANGE, pad=(26, c.get("big_pady", 22)), align="l")

    # serie + titolo
    y = box(im, c.get("tag", "UN DETTAGLIO"), W / 2, c.get("ty", 1300), 40, (255, 255, 255), fg=(0, 0, 0), pad=(20, 10))
    y = box(im, c["l1"], W / 2, y + 14, c.get("size", 104), (0, 0, 0), pad=(c.get("padx", 34), 18))
    p2 = c.get("padx2", 34)
    box(im, c["l2"], W / 2, y + c.get("gap", 4), c.get("size", 104), ORANGE, pad=(p2, 18))
    im = im.convert("RGB")
    im.save(f"{D}/copertina_{name}.jpg", quality=95)
    im.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(f"{D}/griglia_{name}.jpg", quality=92)
    print("ok", name)


if __name__ == "__main__":
    for n in sys.argv[1:] or COVERS:
        make(n)
