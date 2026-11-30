#!/usr/bin/env python3
"""Aggiunge l'etichetta fissa di serie "DUE ATLETI, UNA SCELTA" a una copertina gia' fatta, senza toccare il resto.
Uso: python3 serie_label_cover.py copertina.jpg out.jpg [y_titolo]
L'etichetta (stessa di cover_eli_martina.serie_label) va centrata subito sopra la riga nera del titolo: y_titolo =
bordo alto della riga nera (tacco_v2 e dip_sguardo: 1385). Se non si passa, si cerca la prima riga quasi nera e
larga al centro sotto y 1000."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "/home/user/Video-maker/projects")
from cover_eli_martina import serie_label

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
if im.size != (1080, 1920):
    im = im.resize((1080, 1920), Image.LANCZOS)
if len(sys.argv) > 3:
    yt = int(sys.argv[3])
else:
    a = np.asarray(im).astype(int)
    dark = (a[:, 380:700].max(axis=2) < 30).mean(axis=1)
    yt = next(y for y in range(1000, 1700) if dark[y] > 0.9)
s = serie_label()
im = im.convert("RGBA")
im.alpha_composite(s, ((1080 - s.width) // 2, yt - s.height - 16))
im.convert("RGB").save(out, quality=95)
im.convert("RGB").crop((0, 240, 1080, 1680)).save(out.replace(".jpg", "_griglia.jpg"), quality=90)
print("etichetta sopra y", yt)
