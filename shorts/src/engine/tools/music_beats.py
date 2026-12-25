#!/usr/bin/env python3
"""ENGINE tool: tempo, first beat, bar phase, key and loudness beat by beat of a piece of music, to cut a new score from the channel's own earlier ones (joins on beats, sections in related keys).
usage: python3 music_beats.py <file> [bpm guess, default 92]      Needs numpy, scipy, ffmpeg.
Prints: the tempo (searched +-5 bpm round the guess), the second of a beat, which of four beats carries the low drum, the key, then for every beat: its number, second, loudness, onset strength, three strongest notes."""
import subprocess, sys, numpy as np
from scipy.signal import lfilter
f = sys.argv[1]; g = float(sys.argv[2]) if len(sys.argv) > 2 else 92.0; SR = 44100
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
H, N = 441, 2048; w = np.hanning(N); fr = np.arange(0, len(x) - N, H); S = np.abs(np.stack([np.fft.rfft(x[i:i + N] * w) for i in fr])); L = np.log1p(200 * S / S.max()); fq = np.fft.rfftfreq(N, 1 / SR); D = np.maximum(0, np.diff(L, axis=0, prepend=L[:1])); on = D.sum(1); lo = D[:, (fq > 30) & (fq < 160)].sum(1); on = on - np.convolve(on, np.ones(40) / 40, 'same'); lo = lo - np.convolve(lo, np.ones(40) / 40, 'same'); t = (fr + N / 2) / SR; dt = H / SR
def comb(e, bpm, ph, k=1): b = np.arange(ph, t[-1], 60 / bpm * k); return np.interp(b, t, np.maximum(0, e)).mean()
best = max(((comb(on, b, p), b, p) for b in np.arange(g - 5, g + 5.01, .05) for p in np.arange(0, 60 / g, .01))); _, bpm, ph = best; B = 60 / bpm
print(f'{f.split("/")[-3]}: {bpm:.2f} bpm, a beat at {ph:.3f} s; bar phase by the low drum:', [round(comb(lo, bpm, ph + k * B, 4) / (lo.std() + 1e-9), 2) for k in range(4)], 'by all onsets:', [round(comb(on, bpm, ph + k * B, 4) / on.std(), 2) for k in range(4)])
# key: chroma from a long window
N2 = 16384; w2 = np.hanning(N2); f2 = np.fft.rfftfreq(N2, 1 / SR); ok = (f2 > 65) & (f2 < 2100); pc = np.round(12 * np.log2(f2[ok] / 440)).astype(int) % 12; names = 'A A# B C C# D D# E F F# G G#'.split()
maj = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); mnr = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
def chroma(a, b): c = np.zeros(12); [np.add.at(c, pc, (np.abs(np.fft.rfft(x[i:i + N2] * w2))[ok]) ** 1.2) for i in range(int(a * SR), max(int(a * SR) + 1, int(b * SR) - N2), N2 // 2) if i + N2 <= len(x)]; return c / (c.sum() + 1e-9)
def key(c): return max((np.corrcoef(np.roll(p, k), c)[0, 1], names[k] + n) for k in range(12) for p, n in ((maj, ' major'), (mnr, ' minor')))
print('key of the piece:', key(chroma(0, len(x) / SR))[1])
a1 = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x); k_ = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a1)
beats = np.arange(ph - B * int(ph / B), len(x) / SR, B); row = []
for i, b in enumerate(beats):
    q = k_[max(0, int(b * SR)):int((b + B) * SR)]
    if len(q) < 1000: continue
    c = chroma(b, b + 2 * B); top = np.argsort(-c)[:3]; row.append(f'{i:3d} {b:6.2f}s {-0.691 + 10 * np.log10(np.mean(q ** 2) + 1e-12) + 3:6.1f} on {np.interp(b, t, np.maximum(0, on)) / on.std():4.1f} {" ".join(names[k] for k in top)}')
n = (len(row) + 3) // 4
for i in range(n): print(' | '.join(f'{row[i + j * n]:37s}' for j in range(4) if i + j * n < len(row)))
