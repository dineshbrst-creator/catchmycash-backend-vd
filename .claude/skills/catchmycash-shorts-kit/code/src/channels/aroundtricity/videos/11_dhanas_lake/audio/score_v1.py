"""Music PROPOSAL for the whole reel (it needs the owner's yes):   python3 audio/score_v1.py   (numpy, scipy, ffmpeg with rubberband)
  bed_v1    a new cut of the channel's own first score, the city drawn as a human body (01, 92.00 bpm, D minor: a quiet drone that starts to breathe and then to walk), brought to 90 bpm without a change of pitch.
            One beat = 20 frames. Every part starts on one of its own strong beats exactly at a beat of the picture (list P, seconds of the reel).
            Under water (5.43-8.13 s) the SAME music goes on behind the surface: a low filter closes with the splash and opens when the camera comes out.
            The strongest beat of the piece stands on "Solar panel!" (10.80 s). The last bubble of oxygen stops the music (23.30 s), the first drops of the fountains bring it back (23.53 s).
            In hook 2 the scissors cut the cable AND the music (31.90 s): "Kaise?" stands in silence, on one held chord of the Morni score, which then carries the answer. The buildings jump up to its drums,
            the golden one stands on the strongest beat of the end (41.23 s). Then only the drone of the beginning is left, so the last picture runs into the first.
  bed_v1_ducked   the bed under this voice: 11 dB down from just before each phrase until just after it (audio/words.json)"""
import json, os, subprocess, numpy as np
from scipy.signal import lfilter, butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; LEN = 55.0; N = int(SR * LEN); BEAT = 60 / 90; db = lambda g: 10 ** (g / 20)
def load(f, tempo): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', f'rubberband=tempo={tempo:.6f}:transients=crisp:detector=compound:phase=laminar:window=standard:pitchq=quality', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def save(name, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '256k', f'{H}/{name}.mp3'], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)
def lufs(x): a = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0); b = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a, axis=0); return -0.691 + 10 * np.log10(np.mean(b ** 2, axis=0).sum() + 1e-12)      # BS.1770, no gate
DEEP = [(38, 45, 6), (77, 81, 9), (147, 150, 8), (207, 235, 10), (270, 278, 6), (334, 344, 6),
        (425, 440, 4), (517, 526, 5), (589, 597, 3), (650, 656, 7), (697, 705, 4), (761, 768, 11), (1033, 1044, 3), (1131, 1138, 3), (1216, 1234, 7), (1269, 1274, 8), (1352, 1358, 6), (1403, 1413, 8)]                # (from, to in frames, dB): the last, quiet words of a sentence need more room
q3 = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))
def duck(n, depth, pre=.16, post=.12, down=.16, up=.55):       # gain curve: `depth` dB under every phrase of the voice; phrases closer than 0.5 s stay one
    P = []
    for w in json.load(open(f'{H}/words.json')):
        if P and w['s'] - P[-1][1] < .5: P[-1][1] = w['e']
        else: P.append([w['s'], w['e']])
    t = np.arange(n) / SR; g = np.zeros(n)
    for a, b in P: g = np.maximum(g, q3((t - (a - pre - down)) / down) * q3(((b + post + up) - t) / up))
    e = np.zeros(n)
    for a, b, d in DEEP: e = np.maximum(e, d * q3((t - (a / 30 - .20)) / .16) * q3((b / 30 + .34 - t) / .26))
    return db(-depth * g - e)[:, None]
V = H + '/../..'; SRC = {'c': (f'{V}/01_city_human_body/audio/music_v2.mp3', 92.00, .350), 'm': (f'{V}/02_morni_twin_lakes/audio/music_v1.mp3', 83.95, .280)}      # file, measured tempo, first beat (engine/tools/music_beats.py)
B = {k: load(f, 90 / b) for k, (f, b, _) in SRC.items()}; T0 = {k: a * b / 90 for k, (_, b, a) in SRC.items()}
F = lambda f: f / 30
# (score, its beat, from and to in the reel in seconds, loudness, fade in, fade out in s)
P = [('c', 0, 0, F(76), -23.5, .02, .30),              # the drone alone: a lake in the mist
     ('c', 20, F(76), F(116), -21.5, .10, .06),        # a soft pulse: the camera goes up
     ('c', 32, F(116), F(163), -19.5, .02, .03),       # the first drums: seen from space
     ('c', 34, F(163), F(244), -21.0, .02, .03),       # under water: the same music behind the surface
     ('c', 48, F(244), F(536), -18.0, .01, .03),       # out of the water; four beats later its strongest beat: "Solar panel!"; in the B flat part the fountains rise
     ('c', 4, F(536), F(699), -22.5, .03, .05),        # under water again, only the drone: 200 fish. It ends with the last bubble
     ('c', 64, F(706), F(772), -19.0, .02, .05),       # the first drops: the music is back
     ('c', 40, F(785), F(957), -19.5, .02, .012),      # "Asli twist!": it walks; the scissors cut it off
     ('m', 39, F(977), F(1044), -22.5, .03, .10),      # one held chord: "Kaise?", then "Panel toh jheel par"
     ('m', 42, F(1044), F(1147), -20.0, .03, .03),     # the bill; two beats later "credit"
     ('c', 72, F(1147), F(1237), -18.5, .02, .02),     # fourteen buildings, and one more grows
     ('c', 80, F(1237), F(1360), -17.5, .02, .30),     # it stands: "UT Secretariat"; "one lake, fifteen buildings"
     ('c', 4, F(1360), F(1488), -23.0, .20, .12),      # back in the mist: the drone
     ('m', 56, F(1488), F(1638), -21.0, .04, .30),     # the follow card
     ('c', 7, F(1638), F(1650), -24.0, .30, .002)]     # the breath before the first picture
WET = [(F(163), F(244)), (F(536), F(702))]              # the filter is closed here
y = np.zeros((N + SR, 2))
for s, n0, a, b, L, fi, fo in P:
    i0 = int((T0[s] + n0 * BEAT - fi) * SR); pad = max(0, -i0); i0 = max(0, i0); m = int((b - a + fi + fo) * SR) - pad; x = B[s][i0:i0 + m].copy(); m = len(x); c = x[int(fi * SR) - pad:int((fi + b - a) * SR) - pad]; x *= db(L - lufs(c)); g = np.ones(m); q = max(1, int(fi * SR) - pad); g[:q] = np.sin(np.linspace(0, np.pi / 2, q)); q = min(m, int(fo * SR)); g[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 1.5
    o = max(0, int((a - fi) * SR) + pad); x = x[:max(0, len(y) - o)] * g[:len(y) - o][:, None]; x = x[-min(0, o):]; y[o:o + len(x)] += x; print(f'{a:5.2f}-{b:5.2f} s  {dict(c="city as a body", m="Morni twin lakes")[s]:16s} from its beat {n0}, {len(x) / SR:5.2f} s, {L} LUFS')
y = y[:N]; t = np.arange(N) / SR; k = np.zeros(N)
for a, b in WET: k = np.maximum(k, q3((t - a) / .10) * q3((b + .06 - t) / .16))
dull = sosfilt(butter(2, 420, 'low', fs=SR, output='sos'), y, axis=0); y = y * (1 - k)[:, None] + dull * (k * 1.6)[:, None]
g = min(1, .89 / np.abs(y).max()); y *= g; save('bed_v1', y); save('bed_v1_ducked', y * duck(N, 11)); print(f'peak {20 * np.log10(np.abs(y).max()):.1f} dB, {len(y) / SR:.2f} s, scaled {20 * np.log10(g):.1f} dB')
