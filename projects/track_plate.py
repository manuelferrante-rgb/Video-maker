#!/usr/bin/env python3
"""Traccia il centro del disco blu (bilanciere) in una clip: componente blu piu' grande vicino alla posizione
precedente. Uso: track_plate.py clip t0 t1 x0 y0 [out.json]  (coordinate nel fotogramma 1080x1920)."""
import json, subprocess, sys
import numpy as np, cv2


def track(f, t0, t1, start, fps=30):
    W, H = 540, 960
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", f, "-vf",
                          f"fps={fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    p = np.array(start, float) / 2
    out = []
    for i, fr in enumerate(a):
        hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
        m = cv2.inRange(hsv, (100, 70, 40), (125, 255, 255))
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab, st, cen = cv2.connectedComponentsWithStats(m)
        best, bd = None, 1e9
        for j in range(1, n):
            if st[j, 4] < 400:
                continue
            d = np.hypot(*(cen[j] - p))
            if d < 80 and (best is None or st[j, 4] > st[best, 4] * 0.6 and d < bd):
                best, bd = j, d
        if best is not None:
            # centro = centro del cerchio che contiene il blob (il disco puo' essere coperto in parte)
            ys, xs = np.nonzero(lab == best)
            pts = np.stack([xs, ys], 1).astype(np.float32)
            (cx, cy), r = cv2.minEnclosingCircle(pts)
            p = np.array([cx, cy])
        out.append([round(t0 + i / fps, 3), round(p[0] * 2, 1), round(p[1] * 2, 1)])
    return out


if __name__ == "__main__":
    f, t0, t1, x, y = sys.argv[1], *map(float, sys.argv[2:6])
    r = track(f, t0, t1, (x, y))
    for q in r[::3]:
        print(q)
    if len(sys.argv) > 6:
        json.dump(r, open(sys.argv[6], "w"))
