#!/usr/bin/env python3
"""allarme.wav: sirena leggera a due toni (niente licenze)."""
import os, wave
import numpy as np
SR = 48000
STEP, N = 0.30, 6
t = np.arange(int(SR * STEP * N)) / SR
f = np.where((t // STEP) % 2 == 0, 880.0, 660.0)
ph = 2 * np.pi * np.cumsum(f) / SR
x = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
u = t % STEP
x *= np.minimum(1, u / 0.02) * np.minimum(1, (STEP - u) / 0.05)
x *= np.linspace(1, 0.35, len(t))
x = x / np.abs(x).max() * 0.8
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "allarme.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
