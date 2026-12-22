# score_v3.py <clean.wav from score_v2.py> <out.wav> <seconds>: makes the bed longer with its own loop (5.12 s), from just before the old ending
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); L = int(float(sys.argv[3]) * sr); P = int(round(5.12 * sr)); c = int(84.6 * sr); f = int(.04 * sr)
y = np.zeros(L); y[:c] = x[:c]
for i in range(c, L, P): n = min(P, L - i); y[i:i + n] = x[c - P:c - P + n]
g = np.sin(np.linspace(0, np.pi / 2, f)) ** 2
for i in range(c, L, P): s = x[c:c + f] if i == c else x[c - 0:c - 0 + f]; y[i:i + f] = s * (1 - g) + y[i:i + f] * g      # the old music goes out as the loop comes in
o = wave.open(sys.argv[2], 'w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes()); o.close(); print(len(y) / sr, 's')
