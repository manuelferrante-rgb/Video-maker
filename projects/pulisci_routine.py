#!/usr/bin/env python3
"""Toglie le scritte bruciate dal dip coi piedi in assistenza (routine_estensione_spalla.mp4, 36,3-37,9 s: dopo le lettere coprono il viso).
Camera fissa: dietro le lettere si rimette lo sfondo pulito (mediana di altri momenti del video) e il corpo preso
dal fotogramma senza scritte (36,97), spostato di quanto si e' mosso il busto."""
import subprocess, sys
import cv2, numpy as np
S = "/home/user/Video-maker/src_dipspalla"
W, H, F = 540, 960, 30
A, B = 36.3, 37.95
Y0, Y1, X0, X1 = 560, 642, 95, 450          # fascia delle scritte


def frames(a, d, fps=F):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a}", "-t", f"{d}", "-i", f"{S}/routine.mp4", "-vf",
                          f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def textmask(fr):
    """Lettere bianche + riquadro viola (con il bordo scuro delle lettere)."""
    m = np.zeros((H, W), np.uint8)
    z = fr[Y0:Y1, X0:X1].astype(int)
    b, g, r = z[..., 0], z[..., 1], z[..., 2]
    white = (z.min(2) > 205)
    purple = (b - g > 45) & (r - g > 25)
    q = ((white | purple) * 255).astype(np.uint8)
    q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    m[Y0:Y1, X0:X1] = cv2.dilate(q, np.ones((9, 9), np.uint8))
    return m


def main():
    src = frames(A, B - A)
    ok = frames(36.0, 44, fps=2)
    st = ok.astype(np.float32)
    for i in range(len(ok)):
        st[i][textmask(ok[i]) > 0] = np.nan
    # sfondo: 62° percentile dei momenti senza scritte (legno chiaro, senza la persona)
    R0, R1 = 400, 780
    plate = np.nan_to_num(np.nanpercentile(st[:, R0:R1], 62, axis=0)).astype(np.float32)
    ic = next(i for i in range(12, 32) if not textmask(src[i]).any()) + 2        # fotogramma senza scritte
    clean = src[ic][R0:R1].astype(np.float32)
    body = (np.abs(clean - plate).max(2) > 26).astype(np.uint8)
    body = cv2.morphologyEx(body, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    body = cv2.morphologyEx(body, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, stt, _ = cv2.connectedComponentsWithStats(body)
    body = (lab == 1 + np.argmax(stt[1:, 4])).astype(np.float32)
    dark = clean.max(2) < 75
    body[:, 332:] = 0
    body[:, 316:332] *= dark[:, 316:332]
    #                                     # braccia e mani: ferme sulla panca, trattate a parte
    armfix = (np.abs(clean - plate).max(2) > 26).astype(np.float32)
    armfix[:, :316] = 0
    armfix[:, 316:345] *= ~dark[:, 316:345]

    def comp(dx, dy):
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        a = cv2.warpAffine(cv2.GaussianBlur(body, (3, 3), 0), M, (W, R1 - R0))[..., None]
        c = cv2.warpAffine(clean, M, (W, R1 - R0))
        f = cv2.GaussianBlur(armfix, (3, 3), 0)[..., None]
        base = plate * (1 - f) + clean * f
        return base * (1 - a) + c * a

    pos, masks = [], []
    for i, fr in enumerate(src):
        m = textmask(fr)[R0:R1]
        masks.append(m)
        if not m.any():
            pos.append((0, 0) if i == ic else None)
            continue
        ring = (cv2.dilate(m, np.ones((31, 31), np.uint8)) > 0) & (m == 0)
        ring[:, 330:] = False
        z = fr[R0:R1].astype(np.float32)
        px, py = next((p for p in reversed(pos) if p), None) or (0, 0)
        rng = [(dx, dy) for dx in range(-30, 31, 2) for dy in range(-46, 47, 2)] if not pos else \
              [(px + a, py + b) for a in range(-5, 6) for b in range(-5, 6)]
        pos.append(min(rng, key=lambda q: np.abs(comp(*q) - z)[ring].mean()))
    print("spostamenti", pos[::6])
    ii = [i for i, p in enumerate(pos) if p]
    sx, sy = (np.convolve(np.pad(np.interp(range(len(src)), ii, [pos[i][j] for i in ii]), 2, "edge"), np.ones(5) / 5, "valid")
              for j in (0, 1))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(F),
                            "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", f"{S}/routine_dip.mp4"],
                           stdin=subprocess.PIPE)
    for i, fr in enumerate(src):
        out = fr.copy()
        if masks[i].any():
            a = (cv2.GaussianBlur(masks[i], (5, 5), 0) / 255.0)[..., None]
            out[R0:R1] = np.clip(fr[R0:R1] * (1 - a) + comp(float(sx[i]), float(sy[i])) * a, 0, 255).astype(np.uint8)
        enc.stdin.write(out.tobytes())
    enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    main()
