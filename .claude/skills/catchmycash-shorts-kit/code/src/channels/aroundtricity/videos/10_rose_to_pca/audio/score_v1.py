"""Music PROPOSAL for this reel (it needs the owner's yes):   python3 audio/score_v1.py   (numpy, scipy, ffmpeg with rubberband)
  bed_v1    a new cut of three of the channel's own scores, all in A minor: the water journey (03, 88.00 bpm), the twin lakes of Morni (02, 83.95 bpm) and the flower colour code (04, 92.00 bpm), brought to 90 bpm
            without a change of pitch. Every section starts on one of its own strong beats exactly at a beat of the picture (list P, seconds of the reel).
            Places without music on purpose: "Ruko!" (time stands still), the water before the drop hits (15.0 s), the guess at the oval (21.9-23.1 s), the breath before "sattar kilometre".
  bed_v1_ducked   the bed under this voice: 14 dB down from just before each phrase until just after it (audio/words.json)"""
import json, os, subprocess, numpy as np
from scipy.signal import lfilter
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; LEN = 55.0; N = int(SR * LEN); BEAT = 60 / 90; db = lambda g: 10 ** (g / 20)
def load(f, tempo): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', f'rubberband=tempo={tempo:.6f}:transients=crisp:detector=compound:phase=laminar:window=standard:pitchq=quality', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def save(name, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '256k', f'{H}/{name}.mp3'], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)
def lufs(x): a = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0); b = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a, axis=0); return -0.691 + 10 * np.log10(np.mean(b ** 2, axis=0).sum() + 1e-12)      # BS.1770, no gate
DEEP = [(47.6, 48.3, 24), (5.7, 6.2, 18)]                                                      # (from, to, dB): places where a drum of the score would cover a quiet word
def duck(n, depth, pre=.16, post=.12, down=.16, up=.55):       # gain curve: `depth` dB under every phrase of the voice; phrases closer than 0.5 s stay one
    P = []
    for w in json.load(open(f'{H}/words.json')):
        if P and w['s'] - P[-1][1] < .5: P[-1][1] = w['e']
        else: P.append([w['s'], w['e']])
    t = np.arange(n) / SR; g = np.zeros(n); q = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))
    for a, b in P: g = np.maximum(g, q((t - (a - pre - down)) / down) * q(((b + post + up) - t) / up))
    e = np.zeros(n)
    for a, b, d in DEEP: e = np.maximum(e, (d - depth) * q((t - (a - pre - down)) / down) * q(((b + post + up) - t) / up))
    return db(-depth * g - e)[:, None]
V = H + '/../..'; SRC = {'w': (f'{V}/03_water_journey/audio/music_v1.mp3', 88.00, .020), 'm': (f'{V}/02_morni_twin_lakes/audio/music_v1.mp3', 83.95, .280), 'f': (f'{V}/04_flower_colour_code/audio/music_v1.mp3', 92.00, .020)}      # file, measured tempo, first beat (engine/tools/music_beats.py)
B = {k: load(f, 90 / b) for k, (f, b, _) in SRC.items()}; T0 = {k: a * b / 90 for k, (_, b, a) in SRC.items()}
# (score, its beat, from and to in the reel in seconds, loudness, fade in, fade out in s)
P = [('w', 3, .10, 2.90, -22.5, .10, .03),            # "Question": sparse notes like water drops; it stops dead at "Ruko!"
     ('f', 0, 4.00, 7.75, -21.0, .02, .30),           # "Quiz": plucked, playful: the hint
     ('m', 17, 8.10, 12.55, -20.5, .05, .40),         # "Lake": bansuri: the garden, the rain, the name N-Choe
     ('w', 35, 12.60, 14.55, -21.5, .10, .40),        # "Underground": the drop on the leaf; silence before it hits the water
     ('w', 19, 16.00, 20.75, -19.5, .03, .25),        # "Canal": running water, light tabla: 36, 53, Mohali
     ('m', 39, 20.80, 21.95, -22.0, .10, .60),        # one held chord, then nothing: "Ab ye oval pehchaana?"
     ('w', 55, 23.10, 25.75, -18.5, .01, .30),        # "Reveal": the name
     ('f', 20, 25.80, 29.75, -20.0, .05, .35),        # "Pink street": felt piano and bansuri: evening at the stadium
     ('w', 23, 29.85, 38.05, -19.5, .03, .20),        # "Canal" and "Waterworks" go on: out and away, along the channel
     ('w', 55, 38.13, 41.95, -18.5, .02, .35),        # "Reveal": the river
     ('w', 8, 42.10, 43.40, -20.5, .05, .30),         # the light runs; a breath
     ('w', 50, 43.77, LEN, -18.5, .02, .05)]          # "Home": the number, the question, the follow card
y = np.zeros((N + SR, 2))
for s, n0, a, b, L, fi, fo in P:
    st, en = a, b; i0 = int((T0[s] + n0 * BEAT - fi) * SR); pad = max(0, -i0); i0 = max(0, i0); m = int((en - st + fi + fo) * SR) - pad; x = B[s][i0:i0 + m].copy(); m = len(x); c = x[int(fi * SR) - pad:int((fi + en - st) * SR) - pad]; x *= db(L - lufs(c)); g = np.ones(m); q = max(1, int(fi * SR) - pad); g[:q] = np.sin(np.linspace(0, np.pi / 2, q)); q = min(m, int(fo * SR)); g[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 1.5
    o = max(0, int((st - fi) * SR) + pad); y[o:o + m] += (x * g[:, None])[:len(y) - o]; print(f'{st:5.2f}-{en:5.2f} s  {dict(w="water journey", m="Morni twin lakes", f="flower colour code")[s]:18s} from its beat {n0}, {len(x) / SR:5.2f} s, {L} LUFS')
y = y[:N]; q = int(.5 * SR); y[-q:] *= np.linspace(1, 0, q)[:, None] ** 1.5; k = min(1, .89 / np.abs(y).max()); y *= k; save('bed_v1', y); save('bed_v1_ducked', y * duck(N, 14)); print(f'bed {lufs(y):.1f} LUFS, peak {20 * np.log10(np.abs(y).max()):.1f} dB, {len(y) / SR:.2f} s, scaled {20 * np.log10(k):.1f} dB')
