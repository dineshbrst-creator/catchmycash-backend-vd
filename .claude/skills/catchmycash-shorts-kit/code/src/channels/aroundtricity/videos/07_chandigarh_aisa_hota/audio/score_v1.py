"""The reel's music (the kit: "Use only audio assets I provide or explicitly approve": the owner approved it on 25 December 2026, "Use the music"):   python3 audio/score_v1.py   (numpy, scipy, ffmpeg)
  bed_v1    a new cut of the channel's own two 92 bpm scores: the flower colour code (04, A minor) and the city body (01, D minor). No tempo or pitch change. The reel's cuts fall on their bars:
            beat n of the reel = n x 0.6522 s; bar 9 would start at 20.87 s, there the music stops, so "Pehchaana?" stands alone; the lamps have almost nothing.
  notes_v1  this reel's own motif (6 dB down under the words), played by instruments made in code: STRAIGHT roads = even, repeated marimba notes; CURVES = a santoor line that bends upwards
  bed_v1_ducked   the bed under this voice: 14 dB down from just before each phrase until just after it (audio/words.json)
  score_v1  bed + notes, not ducked, for the project files"""
import json, os, subprocess, sys, numpy as np
from scipy.signal import lfilter, butter, sosfiltfilt, fftconvolve
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; LEN = 63.0; N = int(SR * LEN); BEAT = 60 / 92; db = lambda g: 10 ** (g / 20)
def load(f, af=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *(['-af', af] if af else []), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def save(name, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '256k', f'{H}/{name}.mp3'], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)
def lufs(x):                                                  # loudness with the K filter of BS.1770 (no gate)
    a = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0); b = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a, axis=0); return -0.691 + 10 * np.log10(np.mean(b ** 2, axis=0).sum() + 1e-12)
def duck(n, depth, t0=0.0, pre=.16, post=.12, down=.16, up=.55):       # gain curve: `depth` dB under every phrase of the voice; phrases closer than 0.5 s stay one
    W = json.load(open(f'{H}/words.json')); P = []
    for w in W:
        if P and w['s'] - P[-1][1] < .5: P[-1][1] = w['e']
        else: P.append([w['s'], w['e']])
    t = np.arange(n) / SR + t0; g = np.zeros(n)
    for a, b in P: q = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); g = np.maximum(g, q((t - (a - pre - down)) / down) * q(((b + post + up) - t) / up))
    return db(-depth * g)[:, None]
def room(x, t60=1.7, wet=.25, lo=220, hi=5200, seed=3, pre=.018):
    r = np.random.default_rng(seed); n = int(t60 * SR); ir = r.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; ir = sosfiltfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); p = int(pre * SR)
    w = np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); w = np.concatenate([np.zeros((p, 2)), w])[:len(x)]; return x + wet * w
# ---------------------------------------------------------------- the bed: (score, its first beat, start and end in the reel in seconds, loudness, low-pass, fade in, fade out)
def bed():
    B = {'f': load(f'{H}/../../04_flower_colour_code/audio/music_v1.mp3'), 'c': load(f'{H}/../../01_city_human_body/audio/music_v2.mp3')}; T0 = {'f': .020, 'c': .350}; b = lambda n: n * BEAT       # both measured: exactly 92.00 bpm
    P = [('f', 0, b(0), b(16), -20.5, None, .004, .42),        # 0.0   the question, then the golden road (its own second section starts with the ride)
         ('c', 16, b(16), b(24), -19.0, None, .05, .42),       # 10.4  the drawing board: a light pulse
         ('c', 72, b(24), b(32), -17.5, None, .05, .16),       # 15.7  the curves: plucked strings and tabla, then a dead stop at 20.87 s
         ('c', 56, 22.05, 24.62, -17.5, None, .02, .42),       # 22.05 the hand fan: the one major chord of the piece
         ('f', 20, 25.0, 32.55, -19.0, None, .05, .55),        # 25.0  the neighbourhood
         ('c', 0, 33.0, 37.75, -33.0, 900, 1.2, .9),           # 32.6  two lamps: almost nothing, and it ends with the light
         ('c', 32, b(60), b(68), -18.5, None, .10, .42),       # 39.1  1951: a steady pulse, the grid
         ('f', 32, b(68), b(80), -19.0, None, .05, .42),       # 44.3  the two plans
         ('c', 80, b(80), LEN, -18.0, None, .05, .05)]         # 52.2  your choice, and the piece's own soft end under the follow card
    y = np.zeros((N + SR, 2))
    for s, n0, st, en, L, lp, fi, fo in P:
        t = T0[s] + n0 * BEAT; i0 = int((t - fi) * SR); pad = max(0, -i0); i0 = max(0, i0); m = int((en - st + fi + fo) * SR) - pad; x = B[s][i0:i0 + m].copy(); m = len(x); c = x[int(fi * SR) - pad:int((fi + en - st) * SR) - pad]; x *= db(L - lufs(c))
        if lp: x = sosfiltfilt(butter(2, lp, 'low', fs=SR, output='sos'), x, axis=0)
        g = np.ones(m); q = max(1, int(fi * SR) - pad); g[:q] = np.sin(np.linspace(0, np.pi / 2, q)); q = min(m, int(fo * SR)); g[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 1.5; o = max(0, int((st - fi) * SR) + pad); y[o:o + m] += (x * g[:, None])[:len(y) - o]
        print(f'{st:5.2f}-{en:5.2f}  {dict(f="flower colour code", c="city body")[s]:18s} from {t:5.2f} s  {L} LUFS')
    return y[:N]
# ---------------------------------------------------------------- santoor: three strings per note, struck, slightly out of tune with each other
NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; hz = lambda s: 440 * 2 ** ((NOTE[s[:-1]] + 12 * int(s[-1]) - 57) / 12)
def string(f, t60, dur, seed, bright):
    r = np.random.default_rng(seed); P = SR / f; b = .5 - .38 * bright; M = int(P - b - .02); c = P - b - M; g = 10 ** (-3 * P / (SR * t60)); a = np.zeros(M + 3); a[0] = 1; lp = np.convolve([1 - b, b], [1 - c, c]); a[M:M + 3] -= g * lp
    n = int(dur * SR); x = np.zeros(n); e = r.standard_normal(M + 1); e = lfilter([1 - .55 * (1 - bright)], [1, -.55 * (1 - bright)], e); p = max(1, int(.13 * M)); e = e - np.roll(e, p); x[:M + 1] = e * np.hanning(M + 1) ** .25; y = lfilter([1], a, x); return y / (np.abs(y[:SR // 4]).max() + 1e-9)
CACHE = {}
def strike(n, bright=.55, dur=2.6):
    k = (n, bright, dur)
    if k not in CACHE:
        f = hz(n); t = 2.9 * (440 / f) ** .45; y = sum(string(f * 2 ** (c / 1200), t, dur, 11 + 7 * i + int(f), bright) * w for i, (c, w) in enumerate(((0, 1), (2.6, .75), (-2.2, .7)))); r = np.random.default_rng(int(f)); m = int(.006 * SR); hit = r.standard_normal(m) * np.hanning(m); hit = sosfiltfilt(butter(2, [1800, 6500], 'band', fs=SR, output='sos'), np.r_[hit, np.zeros(400)]); y[:len(hit)] += .5 * hit; y = sosfiltfilt(butter(2, 140, 'high', fs=SR, output='sos'), y); y *= np.r_[np.ones(len(y) - SR // 4), np.linspace(1, 0, SR // 4) ** 2]; CACHE[k] = y / np.abs(y).max()
    return CACHE[k]
def marimba(n, dur=1.1, soft=.5):                               # a tuned wooden bar over its tube, a soft mallet
    f = hz(n); t = np.arange(int(dur * SR)) / SR; k = (330 / f) ** .5; y = np.sin(2 * np.pi * f * t) * np.exp(-t / (.30 * k)) + .22 * np.sin(2 * np.pi * f * 3.93 * t + .4) * np.exp(-t / (.055 * k)) + .07 * np.sin(2 * np.pi * f * 9.4 * t + 1.1) * np.exp(-t / .018); y *= np.minimum(1, t / (.0012 + .002 * soft)); r = np.random.default_rng(int(f)); q = r.standard_normal(700) * np.exp(-np.arange(700) / 110); y[:700] += .10 * (1 - soft) * q; return y / np.abs(y).max()
def notes():
    y = np.zeros((N + 4 * SR, 2)); G = BEAT * 30                                                # one beat in frames
    def put(f, x, pan): i = int(f / 30 * SR); a = (pan + 1) * np.pi / 4; x = x[:len(y) - i]; y[i:i + len(x)] += np.stack([x * np.cos(a), x * np.sin(a)], 1)
    hit = lambda f, n, v=.4, pan=0.0, bright=.55: put(f, strike(n, bright) * v, pan); mar = lambda f, n, v=.4, pan=0.0: put(f, marimba(n) * v, pan)
    straight = lambda f, n, k, v, step=G / 2, pan=-.3: [mar(f + i * step, n, v * (.85 + .15 * (i % 2 == 0)), pan) for i in range(k)]
    def curve(f, L, v, step=G / 2, pan=.3): [hit(f + i * step, n, v * (.7 + .3 * np.sin(np.pi * (i + .5) / len(L))), pan * (2 * i / max(1, len(L) - 1) - 1)) for i, n in enumerate(L)]
    straight(.5, 'A4', 4, .17); mar(.5, 'A3', .20, .1)                                           # two straight avenues
    curve(5 * G, ['A4', 'C5', 'D5', 'E5', 'G5', 'A5'], .46); hit(8 * G, 'E5', .34, .1); hit(8 * G + 1.5, 'A4', .30, -.1)      # they bend; the golden road
    [hit(257.5 + 2.5 * i, n, .24 + .02 * i, -.45 + .3 * i, .4) for i, n in enumerate(('A4', 'C5', 'E5', 'A5'))]             # 1 9 5 0
    hit(366, 'A4', .30, -.3); hit(367.5, 'E5', .24, -.2); hit(404, 'D5', .30, .3); hit(405.5, 'A4', .24, .2)                 # two names
    [(mar if i % 2 else hit)(27 * G + i * G / 2, n, .20 + .026 * i, -.7 + .15 * i) for i, n in enumerate(('D4', 'F4', 'G4', 'A4', 'C5', 'D5', 'F5', 'G5', 'A5'))]      # the gold line runs ahead, step by step, until the stop
    [hit(661.5 + 1.2 * i, n, .42 - .03 * i, -.4 + .2 * i) for i, n in enumerate(('A#3', 'F4', 'A#4', 'D5', 'F5'))]; mar(661.5, 'A#2', .46, 0); curve(712, ['D5', 'F5', 'A5', 'F5', 'D5'], .24, 7)      # the hand fan
    straight(1276, 'D5', 5, .40, G / 2, 0); mar(1276, 'D3', .50, 0)                              # and we got this grid
    straight(1389, 'A4', 2, .26, 9); curve(1410, ['A4', 'C5', 'E5'], .24, 8)                     # what stayed the same in both?
    [(hit(f + 5, n, .32, .3), mar(f + 5, m, .34, -.3)) for f, n, m in ((1438, 'E5', 'A4'), (1492, 'G5', 'C5'))]
    straight(1630, 'A4', 3, .44, 8, -.45); curve(1656, ['A4', 'D5', 'F5', 'D5'], .44, 7, .5); hit(1690, 'A5', .28, .1)          # A: even. B: a bend
    [hit(1841 + 1.6 * i, n, .36 - .02 * i, -.3 + .15 * i) for i, n in enumerate(('D4', 'A4', 'D5', 'F5', 'A5'))]             # follow
    y = room(y, 1.6, .34)[:N]; q = int(.5 * SR); y[-q:] *= np.linspace(1, 0, q)[:, None]; return y * db(-6) / np.abs(y).max()
if __name__ == '__main__':
    b, n = bed(), notes(); n = n * duck(len(n), 6, pre=.05, down=.10); save('bed_v1', b); save('bed_v1_ducked', b * duck(len(b), 14)); save('notes_v1', n); s = b + n * db(-9); s *= min(1, .89 / np.abs(s).max()); save('score_v1', s); print(f'bed {lufs(b):.1f} LUFS, peak {20 * np.log10(np.abs(b).max()):.1f} | notes {lufs(n):.1f} LUFS | {len(b) / SR:.2f} s')
