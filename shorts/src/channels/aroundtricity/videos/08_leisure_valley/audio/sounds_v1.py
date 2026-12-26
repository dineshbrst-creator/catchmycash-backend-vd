"""Sound effects made in code for this reel (no samples):   python3 audio/sounds_v1.py   ->  sfx_*.wav beside this file   (numpy, scipy, ffmpeg)
Small and near, like a model on a table: wood, paper, brass, leaves. Times are the reel frames of the pictures (edit.ts, blender/build_*.py), so every knock sits on its picture. The other sounds come from the channel's earlier reels (copied beside this file)."""
import json, os, random, subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt, sosfilt, fftconvolve
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; R = np.random.default_rng(7); TAU = 2 * np.pi
band = lambda x, lo, hi, o=2: sosfiltfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0); low = lambda x, f, o=2: sosfiltfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0); high = lambda x, f, o=2: sosfiltfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
noise = lambda n: R.standard_normal((n, 2)); tt = lambda n: np.arange(n) / SR; sm = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); two = lambda x: np.stack([x, x], 1)
def slow(n, hz, lo, hi, seed): r = np.random.default_rng(seed); k = int(n / SR * hz) + 4; return lo + (hi - lo) * np.clip(np.interp(np.arange(n) / SR * hz, np.arange(k), r.random(k)), 0, 1)
def room(x, t60=.45, wet=.16, lo=250, hi=6000): n = int(t60 * SR); ir = R.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; ir = band(ir, lo, hi); ir /= np.sqrt((ir ** 2).sum(0)); return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
def fade(x, a, b): n = len(x); g = np.ones(n); i, j = max(1, int(a * SR)), max(1, int(b * SR)); g[:i] = np.sin(np.linspace(0, np.pi / 2, i)) ** 2; g[n - j:] *= np.cos(np.linspace(0, np.pi / 2, j)) ** 2; return x * g[:, None]
def save(name, x, peak):
    x = x * 10 ** (peak / 20) / np.abs(x).max(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', f'{H}/sfx_{name}.wav'], input=x.astype(np.float32).tobytes(), check=True); print(f'{name:10s} {len(x) / SR:5.2f} s  peak {peak} dB  rms {20 * np.log10(np.sqrt(np.mean(x ** 2))):.1f} dB')
def under(x, f0, depth):                                      # a long sound steps back under the words of the voice (f0 = its start in the reel, frames)
    t = np.arange(len(x)) / SR + f0 / 30; g = np.zeros(len(x))
    for w in json.load(open(f'{H}/words.json')): g = np.maximum(g, sm((t - w['s'] + .16) / .12) * sm((w['e'] + .30 - t) / .26))
    return x * 10 ** (-depth * g / 20)[:, None]
def add(y, x, t, pan, g):
    i = int(t * SR); a = (np.clip(pan, -1, 1) + 1) * np.pi / 4; x = x[:max(0, len(y) - i)]
    if len(x): y[i:i + len(x), 0] += x * g * np.cos(a); y[i:i + len(x), 1] += x * g * np.sin(a)
def wood(f, tau=.032, click=.5, seed=0):                      # a small block set down: three damped modes of a wooden bar and the touch itself
    n = int(max(.12, tau * 8) * SR); t = tt(n); y = sum(a * np.sin(TAU * f * m * t + p) * np.exp(-t / (tau * d)) for m, a, d, p in ((1, 1, 1, 0), (2.71, .42, .55, .7), (5.15, .20, .30, 1.9))) * np.minimum(1, t / .0006); r = np.random.default_rng(seed + int(f)); c = r.standard_normal(260) * np.exp(-np.arange(260) / 38); y[:260] += click * high(c, 1400); return y / np.abs(y).max()
def ting(f, tau, seed=0): n = int(tau * 7 * SR); t = tt(n); return sum(a * np.sin(TAU * f * m * t + i) * np.exp(-t / (tau * d)) for i, (m, a, d) in enumerate(((1, 1, 1), (1.006, .5, .9), (2.63, .35, .5), (4.9, .16, .25)))) * np.minimum(1, t / .0008) / 1.6      # brass
def thud(f=95, tau=.07, soft=700, seed=0): n = int(.42 * SR); t = tt(n); y = np.sin(TAU * np.cumsum(f * (1 + .7 * np.exp(-t / .018))) / SR) * np.exp(-t / tau); r = np.random.default_rng(seed); y += .5 * low(r.standard_normal(n) * np.exp(-t / .02), soft); return y * np.minimum(1, t / .0015) / np.abs(y).max()
def sweep(n, cut, wid=1.8, seed=0):                           # noise through a moving band: air, cloth, a passing road
    r = np.random.default_rng(seed); x = r.standard_normal((n + 4096, 2)); y = np.zeros((n, 2)); st = 1024; w = np.hanning(st)[:, None]
    for i in range(0, n - st, st // 2): c = float(cut[i + st // 2]); y[i:i + st] += sosfilt(butter(2, [c / wid ** .5, min(20000, c * wid ** .5)], 'band', fs=SR, output='sos'), x[i:i + 4096 + st], axis=0)[-st:] * w
    return y
def curve(n, T, V, log=False): t = tt(n); return np.exp(np.interp(t, T, np.log(V))) if log else np.interp(t, T, V)
F = lambda f, f0: (f - f0) / 30                               # reel frame -> second in a sound that starts at frame f0
A5 = [440 * 2 ** (k / 12) for k in (0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24)]                                   # A minor pentatonic, like the music
def pops(name, f0, L, T, peak, wet=.12, more=None):
    n = int(T * SR); y = np.zeros((n, 2)); [add(y, wood(f, tau, ck, i), F(fr, f0), pan, g) for i, (fr, f, tau, ck, pan, g) in enumerate(L)]
    if more is not None: more(y, f0)
    save(name, fade(room(y, .35, wet), .001, .12), peak)
def flutter(name, seed, T=.95, lo=420, hi=1500, peak=-9, dir=1):      # petals fly past close to the ear: air and many soft edges
    n = int(T * SR); t = tt(n) / T; e = sm(t / .42) * sm((1 - t) / .5); y = sweep(n, lo * (hi / lo) ** np.sin(np.pi * t), 2.1, seed) * (e * .9)[:, None]; r = np.random.default_rng(seed); g = np.zeros(n)
    for _ in range(54): c = int(np.clip(r.normal(.48, .17), .05, .93) * n); w = int(r.uniform(.006, .016) * SR); g[c:c + w] += (np.hanning(w) * r.uniform(.3, 1))[:max(0, n - c)]
    y += band(noise(n), 1700, 6800) * (g * e * .55)[:, None]; p = (np.clip(-.85 + 1.7 * t, -1, 1) * dir + 1) * np.pi / 4; y = np.stack([y[:, 0] * np.cos(p), y[:, 1] * np.sin(p)], 1) * 1.3; save(name, fade(y, .02, .15), peak)
flutter('petals_a', 1); flutter('petals_b', 2, dir=-1, lo=380, hi=1250); flutter('petals_c', 3, lo=460, hi=1700)
# 181, 188, 195: the three little stands land on the table; 197-222: the dotted line runs past them; 219: the question mark
q = random.Random(3)
pops('stands', 178, [(181 + 7 * i, A5[(0, 2, 4)[i]] , .070, .8, -.5 + .5 * i, .9) for i in range(3)] + [(181 + 7 * i, 150 + 12 * i, .05, .2, -.5 + .5 * i, .8) for i in range(3)], 1.2, -8, .16)
pops('dots', 195, [(197 + 25 * (i / 21), A5[min(10, i // 2)] * 2, .012, .6, -.8 + 1.5 * i / 21, .34 + .012 * i) for i in range(22)], 1.2, -15)
n = int(1.4 * SR); y = np.zeros((n, 2)); add(y, wood(330, .05, 1.0, 1), 0, .5, .8); add(y, ting(1318.5, .22, 2), .004, .5, .34); add(y, ting(1975.5, .16, 3), .10, .5, .18); save('question', fade(room(y, .7, .2), .0005, .3), -9)
# a stand lands on the real garden (5 frames after it starts to grow), and later docks beside the title
for i, nm in enumerate(('rose', 'bridge', 'flowers')): n = int(.9 * SR); y = np.zeros((n, 2)); add(y, thud(96, .07, 700, i), 0, 0, .9); add(y, wood(A5[(0, 2, 4)[i]], .075, .8, i), 0, 0, .7); add(y, wood(A5[(0, 2, 4)[i]] * 2, .03, .3, i), .055, .1, .25); save(f'land_{nm}', fade(room(y, .5, .14), .0005, .15), -8)
n = int(.4 * SR); y = np.zeros((n, 2)); add(y, wood(880, .018, 1.2, 4), 0, -.4, 1); add(y, wood(1320, .012, .6, 5), .016, -.4, .4); save('dock', fade(room(y, .3, .12), .0005, .1), -14)
# 514-556: two fingertips on the glass, twice, and the air of the climb
f0 = 512; n = int(2.9 * SR); t = tt(n); e = sm(t / 1.1) * sm((2.9 - t) / 1.3); y = sweep(n, curve(n, [0, 1.6, 2.9], [260, 900, 520], True), 2.3, 21) * (e * .5)[:, None]
for k in (514, 535): add(y, wood(300, .016, 1.4, k), F(k + 1, f0), -.1, .30); add(y, wood(340, .016, 1.4, k + 1), F(k + 1, f0) + .012, .1, .30)
save('climb', under(fade(y, .1, .4), f0, 7), -10)
# 590-622: the green strip lights up from Sector 1 to Sector 53; its six markers
f0 = 588; n = int(1.75 * SR); t = tt(n); u = np.clip((t - F(590, f0)) / (32 / 30), 0, 1); e = sm(u / .15) * sm((1 - u) / .25); y = sweep(n, curve(n, [0, .6, 1.75], [2600, 1500, 900], True), 1.5, 33) * (e * .30)[:, None]
for i, (fr, side) in enumerate(((595, .4), (599, -.4), (605, .4), (608, -.4), (615, .4), (622, -.4))): add(y, wood(A5[(0, 2, 3, 4, 5, 7)[i]], .055, .7, i), F(fr + 2, f0), side, .55); add(y, ting(A5[(0, 2, 3, 4, 5, 7)[i]] * 2, .10, i), F(fr + 2, f0), side, .10)
save('strip', under(fade(room(y, .6, .16), .01, .3), f0, 5), -7)
# 626-648: 1, 2, 3 ... 8 kilometres (the same easing as the rolling number), a bell on 8; 698-717: the frame is drawn round the land
f0 = 624; n = int(2.0 * SR); y = np.zeros((n, 2)); us = np.linspace(0, 1, 4001); es = us ** 3 * (us * (us * 6 - 15) + 10) * 8
for k in range(1, 9): fr = 626 + 22 * float(np.interp(k - .02, es, us)); add(y, wood(700 + 55 * k, .012, 1.0, k), F(fr, f0), -.5, .45)
add(y, wood(440, .09, .7, 9), F(648, f0), 0, .55); add(y, ting(1318.5, .30, 4), F(648, f0), .1, .30); save('km', fade(room(y, .7, .18), .001, .3), -7)
f0 = 696; n = int(.95 * SR); t = tt(n); u = np.clip((t - F(698, f0)) / (19 / 30), 0, 1); g = .4 + .6 * low(np.repeat(R.random(n // 60 + 2), 60)[:n], 900); a = np.sin(np.pi * u) ** .6 * g; x = band(R.standard_normal(n), 1300, 6200) * a; y = two(x) * .8; add(y, wood(262, .03, .8, 3), F(717, f0), 0, .22); save('frame', fade(y, .005, .1), -15)
# 838-895: the city sinks, block by block, from the front of the table to the hills; 1203-1262: it comes back
def city(name, f0, a, b, up, seed, T, peak):
    n = int(T * SR); y = np.zeros((n, 2)); q = random.Random(seed); t = tt(n); u = np.clip((t - F(a, f0)) / ((b - a) / 30), 0, 1)
    for i in range(210): w = (i + q.random()) / 210; far = w; f = q.uniform(330, 900) * (1 + .7 * far) * (1 if up else .82); add(y, wood(f, .020 - .008 * far, .5, i), F(a + (b - a) * w + q.uniform(0, 7), f0), q.uniform(-1, 1) * (.95 - .75 * far), (.20 + .30 * q.random()) * (1 - .72 * far))
    e = sm(u / .06) * (1 - .8 * u) * sm((1 - u) / .10); y += band(noise(n), 45, 190) * (e * 1.5 * slow(n, 24, .5, 1, seed))[:, None]; y += sweep(n, curve(n, [0, T * .5, T], [300, 520, 900] if up else [700, 420, 260], True), 2.4, seed + 5) * (e * .5)[:, None]; save(name, under(fade(room(y, .7, .14, 120, 4500), .02, .4), f0, 17), peak)
city('city_out', 836, 838, 893, False, 5, 2.7, -5); city('city_in', 1200, 1203, 1262, True, 6, 2.7, -6)
# 905-928: the line along the land, and its name
f0 = 903; n = int(1.3 * SR); t = tt(n); u = np.clip((t - F(905, f0)) / (23 / 30), 0, 1); x = band(R.standard_normal(n), 900, 4200) * (np.sin(np.pi * u) ** .6 * .35); y = two(x); add(y, ting(659.3, .22, 7), F(919, f0), 0, .40); add(y, wood(330, .06, .7, 7), F(919, f0), 0, .55); save('ghaati', fade(room(y, .6, .16), .004, .2), -11)
# 1060-1102: the soil goes, clod by clod
f0 = 1056; n = int(1.9 * SR); y = np.zeros((n, 2)); q = random.Random(11)
for i in range(74): w = q.random() ** .8; m = int(q.uniform(.03, .10) * SR); x = low(np.random.default_rng(i).standard_normal(m) * np.exp(-np.arange(m) / (m * .22)), q.uniform(500, 1700)); x /= np.abs(x).max() + 1e-9; add(y, x, F(1060 + 42 * w, f0), q.uniform(-.7, .7), q.uniform(.15, .75)); add(y, thud(q.uniform(70, 130), .035, 500, i), F(1060 + 42 * w, f0), q.uniform(-.5, .5), q.uniform(.05, .35))
save('soil', under(fade(room(y, .4, .10, 90, 3000), .002, .25), f0, 5), -9)
# 1138: the photo is laid down; 1200: it is taken away
n = int(.55 * SR); y = np.zeros((n, 2)); e = np.exp(-tt(n) / .05); y += band(noise(n), 700, 5200) * (e * .30)[:, None]; add(y, thud(120, .05, 1300, 9), .012, 0, .6); save('photo', fade(y, .001, .1), -13)
# 1276: the twist: a wooden spring that swings with the headline
f0 = 1274; n = int(1.25 * SR); t = tt(n); v = np.maximum(0, t - F(1276, f0)); f = 392 * 2 ** (.34 * np.exp(-v / .30) * np.sin(TAU * v / .27)); y = two((np.sin(TAU * np.cumsum(f) / SR) + .4 * np.sin(TAU * np.cumsum(2.76 * f) / SR) * np.exp(-v / .10)) * np.exp(-v / .28) * (v > 0) * np.minimum(1, v / .002)) * .7; add(y, wood(523, .04, 1.0, 2), F(1276, f0), 0, .5); save('twist', fade(room(y, .5, .16), .001, .2), -11)
# 1368, 1521, 1637: a number coin drops onto the model
for nm, f, h in (('coin1', 880.0, 330), ('coin3', 1046.5, 392), ('coin53', 1318.5, 440)): n = int(1.4 * SR); y = np.zeros((n, 2)); x = sweep(n, curve(n, [0, .3, 1.4], [1500, 500, 300], True), 1.8, int(f))[:, 0] * np.interp(tt(n), [0, .2, .29, .31, 1.4], [0, .5, .8, 0, 0]); add(y, x, 0, 0, .35); add(y, wood(h, .045, 1.0, 1), .30, 0, .85); add(y, thud(118, .055, 900, 1), .30, 0, .55); add(y, ting(f, .26, 2), .304, 0, .30); save(nm, fade(room(y, .7, .18), .01, .3), -7)
# 1679-: the comment is typed (23 letters); 1753-, 1843-: the three stands on the follow card
n = int(1.1 * SR); y = np.zeros((n, 2)); q = random.Random(14); [add(y, wood(q.uniform(1250, 1700), .006, 1.8, i), .030 * i + q.uniform(0, .008), q.uniform(-.2, .2), .45 * q.uniform(.55, 1)) for i in range(23)]; save('type', fade(y, .001, .08), -17)
pops('trio', 1753, [(1755 + 5 * i, A5[(0, 2, 4)[i]], .055, .6, -.5 + .5 * i, .8) for i in range(3)], .9, -13); pops('hops', 1841, [(1843 + 4 * i + 16, A5[(5, 7, 9)[i]], .055, .6, -.5 + .5 * i, .8) for i in range(3)], 1.3, -13)
