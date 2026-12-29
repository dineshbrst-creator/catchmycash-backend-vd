"""Music PROPOSAL for this reel (the kit: "use original or cleared ambience"; it needs the owner's yes):   python3 audio/score_v1.py   (numpy, scipy, ffmpeg with rubberband)
  bed_v1    a new cut of three of the channel's own scores, all in A minor: the water journey (03, 88.00 bpm), the twin lakes of Morni (02, 83.95 bpm) and the flower colour code (04, 92.00 bpm), brought to
            90 bpm without a change of pitch. At 90 bpm one beat is exactly 20 frames, so the reel's cuts at 2, 8, 28, 40, 46, 52 and 54 s fall on beats, and the pieces' own sections fall on the story: see the list P.
            Two places stay without music on purpose: the first two seconds (waterfalls) and "34 %".
  bed_v1_ducked   the bed under this voice: 14 dB down from just before each phrase until just after it (audio/words.json)"""
import json, os, subprocess, numpy as np
from scipy.signal import lfilter
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; LEN = 67.0; N = int(SR * LEN); BEAT = 60 / 90; db = lambda g: 10 ** (g / 20)
def load(f, tempo): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', f'rubberband=tempo={tempo:.6f}:transients=crisp:detector=compound:phase=laminar:window=standard:pitchq=quality', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def save(name, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '256k', f'{H}/{name}.mp3'], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)
def lufs(x): a = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0); b = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a, axis=0); return -0.691 + 10 * np.log10(np.mean(b ** 2, axis=0).sum() + 1e-12)      # BS.1770, no gate
DEEP = [(15.2, 16.0, 18), (21.4, 22.0, 18), (51.2, 51.62, 26)]                                                      # (from, to, dB): places where a drum of the score would cover a quiet word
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
# (score, its beat, first and last beat in the reel, loudness, fade in, fade out in s). The water score's bars start on its beats 3, 7, 11 ...: every section starts on one, so the bars of the reel are its beats 0, 4, 8, 12 (8.0 s) ... 36 (24.0 s)
P = [('w', 3, 3, 8, -21.5, .40, .02),          #  2.0-5.3   "Question": sparse notes like water drops. Before it only the waterfalls and the voice
     ('w', 8, 8, 12, -20.0, .02, .40),         #  5.3-8.0   "Mountains": it opens with the magnifying glass
     ('f', 0, 12, 19.5, -20.0, .02, .50),      #  8.0-13.0  "Quiz": plucked, playful: the eyes, water in the forest
     ('w', 35, 20, 25, -21.5, .20, .80),       # 13.3-16.7  "Underground": the rain and the brown water
     ('m', 17, 26, 33.2, -20.5, .30, .35),     # 17.3-22.1  "Lake": bansuri over the lake of 1958; it stops before "34 %", which stands alone
     ('m', 39, 39, 42, -21.0, .15, .40),       # 26.0-28.0  "Same level": one held chord: "Jheel ki teh mein jami mitti"
     ('w', 19, 42, 60, -19.5, .10, .40),       # 28.0-40.0  "Canal" and "Waterworks": running water, light tabla: how the small dam works
     ('w', 55, 60, 69, -18.5, .05, .50),       # 40.0-46.0  "Reveal": the 190 dams
     ('f', 20, 69, 80.75, -19.5, .10, .40),    # 46.0-53.8  "Pink street": felt piano and bansuri: the deer, the birds
     ('w', 50, 80.75, LEN / BEAT, -18.0, .20, .05)]      # 53.8-67.0  back to the lake, the question, the follow card; the last chord falls on the tap on "follow" (65.17 s)
y = np.zeros((N + SR, 2))
for s, n0, a, b, L, fi, fo in P:
    st, en = a * BEAT, b * BEAT; i0 = int((T0[s] + n0 * BEAT - fi) * SR); pad = max(0, -i0); i0 = max(0, i0); m = int((en - st + fi + fo) * SR) - pad; x = B[s][i0:i0 + m].copy(); m = len(x); c = x[int(fi * SR) - pad:int((fi + en - st) * SR) - pad]; x *= db(L - lufs(c)); g = np.ones(m); q = max(1, int(fi * SR) - pad); g[:q] = np.sin(np.linspace(0, np.pi / 2, q)); q = min(m, int(fo * SR)); g[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 1.5
    o = max(0, int((st - fi) * SR) + pad); y[o:o + m] += (x * g[:, None])[:len(y) - o]; print(f'{st:5.2f}-{en:5.2f} s  {dict(w="water journey", m="Morni twin lakes", f="flower colour code")[s]:18s} from its beat {n0}, {len(x) / SR:5.2f} s, {L} LUFS')
y = y[:N]; q = int(.5 * SR); y[-q:] *= np.linspace(1, 0, q)[:, None] ** 1.5; k = min(1, .89 / np.abs(y).max()); y *= k; save('bed_v1', y); save('bed_v1_ducked', y * duck(N, 14)); print(f'bed {lufs(y):.1f} LUFS, peak {20 * np.log10(np.abs(y).max()):.1f} dB, {len(y) / SR:.2f} s, scaled {20 * np.log10(k):.1f} dB')
