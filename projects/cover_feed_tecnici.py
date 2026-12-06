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
    "panca_palmo": dict(src="panca_palmo.mp4", t=1.0, zoom=1.0, dy=0, big="150 KG", big_xy=(250, 500),
                        cover=(250, 455, 830, 645), l1="LA LINEA", l2="SUL PALMO", gap=0, padx=205, padx2=150,
                        erase=[]),
    "panca_leve": dict(src="panca_leve.mp4", t=0.9, zoom=1.0, dy=0, big="150 KG", big_xy=(300, 340),
                       cover=(310, 600, 770, 746), l1="NON SCENDE", l2="DRITTO", gap=0, padx=110, padx2=250,
                       erase=[], patch=(14.8, (296, 318, 800, 524))),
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
    if c.get("patch"):   # stessa inquadratura senza scritta presa da un altro istante del video, bordi sfumati
        tp, (px0, py0, px1, py1) = c["patch"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(tp), "-i", f"{R}/src_cover_feed/{c['src']}",
                        "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", f"{D}/{name}_patch.png"], check=True)
        pb = cv2.imread(f"{D}/{name}_patch.png").astype(np.float32)
        mk2 = np.zeros(a.shape[:2], np.float32)
        mk2[py0 - 20:py1 + 20, px0 - 20:px1 + 20] = 1
        mk2 = cv2.GaussianBlur(mk2, (0, 0), 8)[..., None]
        a = (a.astype(np.float32) * (1 - mk2) + pb * mk2).astype(np.uint8)
    for x0, y0, x1, y1 in c["erase"]:
        m = np.zeros(a.shape[:2], np.uint8)
        m[y0:y1, x0:x1] = 255
        a = cv2.inpaint(a, m, 25, cv2.INPAINT_NS)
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
        # trova l'etichetta arancio bruciata nel reel e la copre tutta con un riquadro unico, testo centrato
        bx, by = c["big_xy"]
        src = np.asarray(Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))).astype(int)
        y0s, y1s = max(0, by - 200), min(H, by + 350)
        sub = src[y0s:y1s, :W * 2 // 3]
        m = (sub[..., 0] > 170) & (sub[..., 1] > 60) & (sub[..., 1] < 150) & (sub[..., 2] < 100)
        ft = ImageFont.truetype(FB, 122)
        l, t, r, b = ft.getbbox(c["big"])
        tw, th = r - l, b - t
        X0, Y0, X1, Y1 = bx, by, bx + tw + 52, by + th + 44
        n = 0
        if c.get("cover"):                                    # riquadro dato a mano (etichetta senza fondo)
            X0, Y0, X1, Y1 = c["cover"]
        else:
            n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)))
        if n > 1:
            k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))        # il blocco arancio piu' grande = l'etichetta
            x, y, w, h = st[k, :4]
            if st[k, cv2.CC_STAT_AREA] > 3000:
                X0, Y0 = min(X0, x - 10), min(Y0, y + y0s - 10)
                X1, Y1 = max(X1, x + w + 10), max(Y1, y + y0s + h + 10)
                print("etichetta vecchia", x, y + y0s, x + w, y + y0s + h)
        d = ImageDraw.Draw(im)
        d.rectangle([X0, Y0, X1, Y1], fill=ORANGE + (255,))
        d.text(((X0 + X1 - tw) / 2 - l, (Y0 + Y1 - th) / 2 - t), c["big"], font=ft, fill=(255, 255, 255))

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
