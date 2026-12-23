"""The reel's music, in A minor at 84 bpm (a beat every 0.7143 s, beat 0 on frame 0):   python3 audio/score_v1.py   (needs numpy, scipy and ffmpeg with rubberband)
  bed_v1    a new arrangement of the channel's own two scores: Morni twin lakes (02) and the water journey (03, 88 -> 84 bpm). Every join lies on a beat, near a cut of the story.
  notes_v1  santoor notes on the picture's own moments (lakes, letters, choices), plucked strings modelled in code
  bed_v1_ducked   the bed under this voice: 12 dB down from just before each phrase until just after it (audio/words.json), eased, so no last word of a line is lost
  score_v1  bed + notes, not ducked, for the project files"""
import json, os, subprocess, sys, numpy as np
from scipy.signal import lfilter, butter, sosfiltfilt, fftconvolve
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; LEN = 61.0; N = int(SR * LEN); BEAT = 60 / 84; db = lambda g: 10 ** (g / 20)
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
# ---------------------------------------------------------------- the bed: (score, second in it, first beat, last beat, loudness, low-pass)
def bed():
    B = {'m': load(f'{H}/../../02_morni_twin_lakes/audio/music_v1.mp3'), 'w': load(f'{H}/../../03_water_journey/audio/music_v1.mp3', 'rubberband=tempo=0.9545454:pitch=1:transients=smooth')}; k = 88 / 84
    m = lambda bar: .275 + bar * 4 * BEAT; w = lambda bar: 2.055 * k + bar * 4 * BEAT                # the bars of each score (measured: beat.py)
    P = [('w', w(0), 0, 8, -19.5, None),        # 0.0   the question: plucked drops over a low drone
         ('m', m(2), 8, 14, -19.0, None),       # 5.7   the valley opens
         ('m', m(7), 14, 21, -19.0, None),      # 10.0  a light pulse: look at the map
         ('m', m(1), 21, 27, -28.0, 1400),      # 15.0  hush: the eye finds the water
         ('m', m(4), 27, 39, -18.0, None),      # 19.3  Sherla: the lake theme, bansuri and santoor
         ('w', w(6), 39, 49, -18.5, None),      # 27.9  2023: work
         ('m', m(12), 49, 63, -20.0, None),     # 35.0  into the mud
         ('m', m(15), 63, 72, -20.5, None),     # 45.0  600 years, a ticking pulse
         ('w', w(14), 72, 85.4, -18.0, None)]   # 51.4  the rise, warm strings, a soft open end
    y = np.zeros((N + SR, 2))
    for i, (s, t, a, b, L, lp) in enumerate(P):
        fi, fo = (.004, .45) if i == 0 else (.55, .5) if lp else (.05, .42); st, en = a * BEAT, min(b * BEAT, LEN); i0 = max(0, int((t - fi) * SR)); n = int((en - st + fi + fo) * SR); x = B[s][i0:i0 + n].copy(); n = len(x)
        core = x[int(fi * SR):int((fi + en - st) * SR)]; x *= db(L - lufs(core))
        if lp: x = sosfiltfilt(butter(2, lp, 'low', fs=SR, output='sos'), x, axis=0)
        g = np.ones(n); q = int(fi * SR); g[:q] = np.sin(np.linspace(0, np.pi / 2, q)); q = min(n, int(fo * SR)); g[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 1.5; o = max(0, int((st - fi) * SR)) if i else 0; y[o:o + n] += (x * g[:, None])[:len(y) - o]
        print(f'{st:5.2f}-{en:5.2f}  {dict(m="Morni twin lakes", w="water journey")[s]:17s} from {t / (k if s == "w" else 1):5.2f} s  {L} LUFS')
    y = y[:N]; q = int(1.1 * SR); y[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None]; return y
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
def notes():
    y = np.zeros((N + 4 * SR, 2))
    def hit(f, n, v=.5, pan=0.0, bright=.55):
        x = strike(n, bright) * v; i = int(f / 30 * SR); a = (pan + 1) * np.pi / 4; y[i:i + len(x)] += np.stack([x * np.cos(a), x * np.sin(a)], 1)
    def chord(f, L, v=.4, step=.9, **k): [hit(f + i * step, n, v * (1 - .05 * i), (-.35 + .7 * i / max(1, len(L) - 1)), **k) for i, n in enumerate(L)]
    chord(1, ['A3', 'E4', 'B4'], .42, 1.2)                                                      # the question, left open
    hit(150, 'A4', .40, .2); hit(158, 'E5', .36, -.3); [hit(167 + i * 1.9, 'B4', .20 + .05 * i, .35) for i in range(5)]      # two lakes found, a third that is not (a small roll that does not resolve)
    chord(200, ['E4', 'A4', 'C5'], .30, 1.5); hit(258, 'E5', .30, .2)
    hit(313, 'A3', .46, .15); hit(314, 'A4', .30, .15); hit(328, 'E5', .40, -.3); [hit(413 + 6 * i, n, .20, .1 + .25 * i) for i, n in enumerate(('E5', 'G5', 'A5'))]; hit(435, 'E6', .26, .45, .35); hit(436, 'A5', .20, .45, .35)
    for i, n in enumerate(('E4', 'A4', 'B4', 'C5', 'E5', 'A5', 'B5', 'C6', 'E6', 'A6')): hit(555 + 2.5 * i, n, .11 + .032 * i, -.6 + .12 * i, .5)      # ten letters, ten notes
    chord(577.5, ['A3', 'E4', 'A4', 'C5', 'E5'], .50, .8); hit(589, 'A5', .30, .3)
    hit(645, 'E5', .24, .25); hit(825, 'A3', .38); hit(949, 'E3', .40, -.1); hit(1014, 'A4', .34, .1); hit(1022, 'E5', .26, .2)
    hit(1088, 'B4', .22, .3, .4); hit(1112, 'E5', .18, -.3, .35)
    chord(1179, ['A3', 'E4'], .27, 1.4); hit(1306, 'A5', .30, -.35); hit(1318, 'E6', .20, -.35, .4)
    chord(1406, ['A3', 'E4', 'A4', 'E5', 'A5'], .44, 1.1); hit(1430, 'C5', .24, .3); [hit(1440 + 12 * i, n, .18, -.4 + .2 * i, .4) for i, n in enumerate(('E5', 'C5', 'A4'))]
    chord(1546, ['E4', 'B4'], .34, 1.4); [hit(1560 + 4 * i, n, .30, -.45 + .3 * i) for i, n in enumerate(('A4', 'C5', 'D5', 'E5'))]; [hit(1583 + 10 * i, n, .26 - .045 * i, -.45 + .3 * i) for i, n in enumerate(('A4', 'C5', 'E5', 'A5'))]
    hit(1628, 'A5', .34, .45); hit(1634, 'A4', .34, -.4); hit(1640, 'E5', .30, -.45)
    chord(1681, ['A3', 'E4', 'A4'], .36, 1.4); [hit(1787 + 1.6 * i, n, .32 - .02 * i, -.3 + .2 * i) for i, n in enumerate(('A4', 'C5', 'E5', 'A5', 'C6'))]
    y = room(y, 1.9, .42)[:N]; q = int(.5 * SR); y[-q:] *= np.linspace(1, 0, q)[:, None]; return y * db(-6) / np.abs(y).max()
if __name__ == '__main__':
    b, n = bed(), notes(); save('bed_v1', b); save('bed_v1_ducked', b * duck(len(b), 12)); save('notes_v1', n); s = b + n * db(-9); s *= min(1, .89 / np.abs(s).max()); save('score_v1', s); print(f'bed {lufs(b):.1f} LUFS, peak {20 * np.log10(np.abs(b).max()):.1f} | notes {lufs(n):.1f} LUFS | {len(b) / SR:.2f} s')
