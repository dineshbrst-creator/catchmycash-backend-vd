# score_v2.py <Original_score.wav> <out.wav>: the kit's score has transition sounds baked in at v1's cuts. Each one is replaced by the same beat from a clean bar (the music loops every 5.12 s),
# and v1's gap (74.4-75.3) is filled the same way. score_v2.sh then does the level, the stereo and the new quiet beat.
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels())[:, 0].astype(float); T = len(x) / sr; P = 5.12; N = int(.02 * sr)
F = np.fft.rfftfreq(N * 2, 1 / sr); H = np.hanning(N * 2); hf = lambda y: np.array([np.sum(np.abs(np.fft.rfft(y[i:i + 2 * N] * H))[F > 2500] ** 2) for i in range(0, len(y) - 2 * N, N)]); lo = lambda y: np.array([np.sum(y[i:i + 2 * N] ** 2) for i in range(0, len(y) - 2 * N, N)])
E = 10 * np.log10(hf(x) + 1); t = np.arange(len(E)) * .02; ph = np.round((t % P) / .02).astype(int) % 256
base = np.array([np.median(E[ph == k]) if (ph == k).any() else np.median(E) for k in range(256)]); L = 10 * np.log10(lo(x) + 1); lb = np.array([np.median(L[ph == k]) if (ph == k).any() else np.median(L) for k in range(256)])
bad = (E - base[ph] > 5) | (L - lb[ph] < -9); bad[t < .1] = False; bad &= t < T - .1
b = np.convolve(bad, np.ones(9), 'same') > 0; R = []; i = 0                                   # 0.08 s round every hit
while i < len(b):
    if b[i]:
        j = i
        while j < len(b) and b[j:j + 8].any(): j += 1
        R.append((max(0, t[i] - .05), min(T, t[min(j, len(t) - 1)] + .1))); i = j
    else: i += 1
y = x.copy(); fx = int(.04 * sr); print(f'{len(R)} places:', ' '.join(f'{a:.1f}-{c:.1f}' for a, c in R))
for a, c in R:
    best = None
    for k in range(-16, 17):
        s = a + k * P
        if k == 0 or s < .1 or s + (c - a) > T - .3: continue
        q = b[int(s / .02):int((s + c - a) / .02) + 1].mean() + abs(k) * 1e-3
        if best is None or q < best[0]: best = (q, k)
    i, n, d = int(a * sr), int((c - a) * sr), int(round(best[1] * P * sr)); n = min(n, len(x) - i, len(x) - i - d); g = np.ones(n); f = min(fx, n // 2); r = np.sin(np.linspace(0, np.pi / 2, f)) ** 2
    if a > .01: g[:f] = r
    g[-f:] = r[::-1]; y[i:i + n] = y[i:i + n] * (1 - g) + x[i + d:i + d + n] * g
    if best[0] > .05: print(f'  {a:.1f}: source only {100 * (1 - best[0]):.0f}% clean ({best[1]:+d} loops)')
Z = 10 * np.log10(hf(y) + 1); print(f'frames over the loop by 5 dB: before {100 * np.mean(E - base[ph] > 5):.1f}%, after {100 * np.mean(Z - base[ph] > 5):.1f}%')
o = wave.open(sys.argv[2], 'w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes()); o.close()
