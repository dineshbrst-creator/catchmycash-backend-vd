"""Sound effects made in code for this reel, and its nature sounds brought to one level:   python3 audio/sounds_v1.py   ->  sfx_*.wav beside this file   (numpy, scipy, ffmpeg)
Water, mud, stone and small wooden knocks. Times are the reel frames of the pictures (edit.ts, blender/build_*.py), so every knock sits on its picture. The nature sounds come from make_sfx.py, the others from the channel's earlier reels (copied beside this file)."""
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
from scipy.signal import lfilter
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/{f}', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def lufs(x): a = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0); b = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a, axis=0); return -0.691 + 10 * np.log10(np.mean(b ** 2, axis=0).sum() + 1e-12)
def level(x, L=-23, top=-3): x = x * 10 ** ((L - lufs(x)) / 20); p = 10 ** (top / 20); return np.where(np.abs(x) > p * .7, np.sign(x) * (p * .7 + p * .3 * np.tanh((np.abs(x) - p * .7) / (p * .3))), x)
def put(name, x): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', f'{H}/sfx_{name}.wav'], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True); print(f'{name:12s} {len(x) / SR:5.2f} s  {lufs(x):.1f} LUFS  peak {20 * np.log10(np.abs(x).max()):.1f} dB')
def longer(x, T, cross=.8):                                   # a steady sound made longer than its recording, with soft joins
    c = int(cross * SR); y = x.copy()
    while len(y) < T * SR: u = np.linspace(0, np.pi / 2, c)[:, None]; y = np.concatenate([y[:-c], y[-c:] * np.cos(u) + x[:c] * np.sin(u), x[c:]])
    return y[:int(T * SR)]
def drop(f, tau, up=2.1, seed=0):                             # one water drop: a small bubble rings and rises
    n = int(tau * 9 * SR); t = tt(n); e = np.exp(-t / tau) * np.minimum(1, t / .002); y = np.sin(TAU * np.cumsum(f * (1 + (up - 1) * (1 - np.exp(-t / (tau * 1.3))))) / SR) * e; r = np.random.default_rng(seed); k = min(n, 700); y[:k] += .22 * high(r.standard_normal(k) * np.exp(-np.arange(k) / 120), 2500); return y / np.abs(y).max()
def bar(name, f0, T, peak, L, wet=.16, t60=.5, tail=.15): n = int(T * SR); y = np.zeros((n, 2)); [add(y, x, F(fr, f0) if fr > 50 else fr, pan, g) for fr, x, pan, g in L]; save(name, fade(room(y, t60, wet), .0005, tail), peak)
# ================ nature, all at -23 LUFS (the cue list sets the final gain)
fa = low(rd('sfx_falls.mp3'), 7000); fa = longer(fa, 16); k = int(.6 * SR); i0 = int(2.0 * SR); lv = 10 ** ((-23 - lufs(fa)) / 20); put('falls_pre', fa[i0 - k:i0] * lv * np.linspace(0, 1, k)[:, None] ** 1.2); put('falls_loop', fa[i0:i0 + int(13 * SR)] * lv)      # the reel ends on falls_pre and starts on falls_loop: one recording, no step
put('lap_long', level(longer(rd('sfx_lap.mp3'), 15), -23)); put('rain', level(low(rd('sfx_rain_leaves.mp3'), 9000), -23)); x = rd('sfx_rain_leaves.mp3'); n = len(x); u = np.clip(tt(n) / 1.0, 0, 1)[:, None]; put('rain_in', level(x * (1 - u) + low(x, 420) * u, -23))      # "Rain on leaves, then low pass": the camera goes under water
put('mud', level(high(rd('sfx_mudflow.mp3'), 55), -23)); put('under', level(high(longer(rd('sfx_underwater.mp3'), 9), 60), -26)); put('settle', level(rd('sfx_grit.mp3'), -26)); put('deer', level(rd('sfx_deer_drink.mp3'), -24)); put('geese_far', level(low(rd('sfx_geese.mp3'), 3800), -26))
# 121-139: the dam of numbers sinks away: stone on soil, leaves close over it, and the rise to the map
f0 = 119; n = int(1.35 * SR); t = tt(n); e = sm(t / .18) * sm((1.12 - t) / .5); y = band(noise(n), 38, 150) * (e * 1.6 * slow(n, 22, .35, 1, 4))[:, None] + sweep(n, curve(n, [0, .8, 1.35], [420, 900, 2600], True), 2.0, 9) * (sm((t - .35) / .4) * sm((1.25 - t) / .4) * .55)[:, None]
for i in range(26): add(y, thud(R.uniform(70, 150), .03, 700, i), .06 + .9 * R.random(), R.uniform(-.7, .7), R.uniform(.06, .3))
save('sink', under(fade(room(y, .5, .12), .01, .2), f0, 8), -8)
# one low tap at "190" (the kit's own idea), and its plate; the plate's sound comes back for every headline
bar('tap190', 84, 1.4, -6, [(84, thud(62, .16, 420, 1), 0, 1), (84, wood(196, .09, .5, 1), 0, .45), (84.4, ting(392, .30, 1), 0, .16)], .22, .8, .4)
for i, (nm, f) in enumerate((('head_a', 392), ('head_b', 523.25), ('head_c', 659.26))): bar(nm, 0, .5, -13, [(0, wood(f, .045, .9, i), 0, .9), (.05, wood(f * 1.5, .03, .4, i + 3), .1, .4)], .14)
bar('label', 0, .3, -18, [(0, wood(1046, .014, 1.1, 4), -.2, 1)], .12)
# the swan boat: two soft splashes and a wooden knock
bar('boat', 60, .9, -11, [(60, drop(330, .05, 1.7, 1), -.2, .7), (64, drop(495, .04, 1.8, 2), .2, .5), (62, wood(262, .06, .4, 5), 0, .5)], .16)
# 146-242: the magnifying glass comes in, slides over the forest, and goes
f0 = 146; n = int(3.3 * SR); t = tt(n); y = np.zeros((n, 2)); x = sweep(n, curve(n, [0, .3, 1.2, 2.2, 3.3], [900, 1700, 1100, 1900, 700], True), 1.6, 12) * (sm(t / .2) * sm((3.2 - t) / .7) * (.35 + .65 * np.abs(np.sin(TAU * t / 2.2))) * .55)[:, None]; y += x; add(y, ting(1318.5, .22, 3), .10, .3, .34); add(y, ting(1760, .16, 4), .17, .4, .2); add(y, wood(330, .05, .7, 2), .08, .3, .5); save('lens', under(fade(room(y, .6, .16), .003, .3), f0, 6), -12)
# the eyes: two soft pops when they open, and a small rising slide when they look up
def slide(f1, f2, T, seed=0): n = int(T * SR); t = tt(n); u = sm(t / T); return np.sin(TAU * np.cumsum(f1 * (f2 / f1) ** u) / SR) * np.sin(np.pi * np.clip(t / T, 0, 1)) ** .7
bar('eyes', 0, .5, -13, [(0, drop(240, .035, 1.5, 3), -.3, .9), (.09, drop(290, .035, 1.5, 4), .3, .9)], .12); bar('look', 0, .7, -16, [(0, slide(420, 900, .24), 0, .8), (.25, wood(880, .03, .6, 6), .2, .7)], .16)
# water you can see: every drop its own note, A minor pentatonic like the music
for i, f in enumerate((440, 523.25, 659.26, 783.99, 880)): bar(f'plip{i}', 0, .9, -10, [(0, drop(f, .075, 1.9, i), -.4 + .2 * i, 1), (.13, drop(f * 1.5, .04, 1.7, i + 9), -.2 + .2 * i, .3)], .22, .8)
# 583-668: thirty years: one tick for every year, and the tone falls as the room for water gets smaller; 674: 34 %
f0 = 580; n = int(3.1 * SR); y = np.zeros((n, 2)); us = np.linspace(0, 1, 4001); es = us * us * (3 - 2 * us)
for k in range(1, 31): fr = 583 + 85 * float(np.interp(k / 30, es, us)); share = k / 30; add(y, wood(1180 - 640 * share, .012 + .010 * share, 1.1, k), F(fr, f0), -.3 + .6 * share, .34 + .22 * share); add(y, thud(150 - 70 * share, .03, 600, k), F(fr, f0), 0, .10 + .35 * share)
save('years', under(fade(room(y, .4, .12), .001, .2), f0, 5), -11); bar('p34', 674, 1.5, -5, [(674, thud(55, .20, 380, 7), 0, 1), (674, wood(220, .09, .5, 7), 0, .55), (674.5, ting(440, .30, 7), .1, .13)], .22, .9, .4)
# 797-854: the mud climbs over the picture: wet, heavy, near
f0 = 795; n = int(2.15 * SR); t = tt(n); fr = f0 + t * 30; e = np.interp(fr, [795, 806, 838, 846, 858], [0, .55, 1, .5, 0]); y = band(noise(n), 45, 420) * (e * 1.3 * slow(n, 14, .4, 1, 8))[:, None] + low(noise(n), 1500) * (e * .32 * slow(n, 30, .1, 1, 9))[:, None]
for i in range(34): a = 798 + 50 * R.random() ** .8; add(y, drop(R.uniform(90, 210), R.uniform(.025, .06), R.uniform(1.2, 1.9), i), F(a, f0), R.uniform(-.8, .8), R.uniform(.15, .6))
save('mudrise', under(fade(room(y, .35, .10, 90, 3000), .01, .2), f0, 11), -7)
# 928-1032: the dial opens; the needle falls from fast to slow (950-992) and the stream with it
f0 = 928; n = int(2.6 * SR); t = tt(n); fr = f0 + t * 30; u = sm(np.clip((fr - 950) / 42, 0, 1)); y = sweep(n, 2600 * (420 / 2600) ** u, 1.7, 14) * (np.interp(fr, [928, 936, 950, 992, 1004], [0, .55, .75, .22, 0]))[:, None]; add(y, wood(392, .05, .9, 8), .02, 0, .5); ph = np.cumsum(np.interp(fr, [928, 950, 992], [22, 20, 3.5])) / SR
for q in np.flatnonzero(np.diff(np.floor(ph)) > 0): v = fr[q]; (add(y, wood(1500 - 700 * float(np.interp(v, [950, 992], [0, 1])), .008, 1.2, q % 97), q / SR, .1, .20) if v < 994 else None)
save('dial', under(fade(room(y, .4, .12), .003, .25), f0, 5), -12)
# 1206-: the digits come up out of the pool one by one, 1236: the water breaks through, 1244: the plate drops
f0 = 1204; L = []
for i, f in enumerate((220, 261.63, 329.63)): L += [(1211 + 6 * i, wood(f, .10, .7, i), -.4 + .4 * i, .8), (1211 + 6 * i, thud(88 + 9 * i, .07, 700, i), -.4 + .4 * i, .7), (1213 + 6 * i, drop(300 + 60 * i, .05, 1.8, i), -.4 + .4 * i, .4)]
bar('num190', f0, 1.5, -6, L, .18, .6, .3); bar('plate', 1244, .8, -8, [(1246, thud(98, .07, 900, 2), 0, .9), (1246, wood(262, .06, .9, 3), 0, .7), (1249, wood(392, .03, .4, 4), .2, .3)], .15)
# 1500, 1600: a ring on the water
bar('ring', 0, 1.6, -12, [(0, drop(392, .12, 1.5, 21), 0, 1), (.22, drop(587, .06, 1.5, 22), .3, .25)], .30, 1.2, .5)
# 1762-: the comment is typed (27 letters); 1956: a splash of drops on the follow card
n = int(1.3 * SR); y = np.zeros((n, 2)); q = random.Random(14); [add(y, wood(q.uniform(1250, 1700), .006, 1.8, i), .038 * i + q.uniform(0, .008), q.uniform(-.2, .2), .45 * q.uniform(.55, 1)) for i in range(27)]; save('type', fade(y, .001, .08), -17)
f0 = 1955; n = int(1.5 * SR); t = tt(n); y = sweep(n, curve(n, [0, .15, 1.5], [1800, 3800, 1200], True), 2.4, 31) * (np.exp(-t / .16) * np.minimum(1, t / .01) * .9)[:, None]
for i in range(26): add(y, drop(R.uniform(500, 1500), R.uniform(.02, .05), 1.8, i + 40), .05 + .8 * R.random() ** 1.4, R.uniform(-.9, .9), R.uniform(.08, .3))
save('splash', fade(room(y, .5, .16), .001, .3), -9)
# the pins on the real dams: every pin sets down on its wall 4 frames after it appears: a wooden tock with a small thud and a bright touch, each a step higher
NOTE = (440, 523.25, 587.33, 659.26, 783.99, 880, 1046.5, 1174.66, 1318.5)
for name, f0, FR, k0, pk in (('pins_a', 326, (326, 332, 338, 344), 0, -8), ('pins_b', 1344, (1344, 1346, 1348), 1, -9), ('pins_c', 1676, tuple(range(1676, 1709, 4)), 0, -11)):
    bar(name, f0, 1.9, pk, [q for i, f in enumerate(FR) for q in ((f + 4, wood(NOTE[i + k0], .05, .9, i + 50), -.35 + .7 * i / max(1, len(FR) - 1), .9), (f + 4, thud(120, .035, 700, i + 50), 0, .5), (f + 4.4, ting(NOTE[i + k0] * 2, .10, i + 50), -.35 + .7 * i / max(1, len(FR) - 1), .10))], .16, .6)
# ================ the opening of draft v3
# the wave of mud: one recording for the start and for the last frames of the reel (the loop); it comes nearer, breaks at the dam (84) and is gone at 100
wa = longer(high(rd('sfx_mudwave.mp3'), 32), 14); k = int(.6 * SR); i0 = int(2.0 * SR); n = int(3.6 * SR); fr = tt(n) * 30; lv = 10 ** ((-21 - lufs(wa)) / 20); g = np.interp(fr, [0, 40, 80, 86, 92, 108], [.62, .85, 1.25, 1.0, .35, 0]); put('wave_pre', wa[i0 - k:i0] * lv * .62 * np.linspace(0, 1, k)[:, None] ** 1.2); x = wa[i0:i0 + n] * lv * g[:, None]; r = sm(tt(n) / .12)[:, None]; put('wave', x * (1 - r) + under(x, 0, 11) * r)      # it begins as loud as wave_pre ends and steps back within the first word
# 84: the number lands: a deep blow, stones and water; the voice says "190" one frame later, so the low part carries it
f0 = 82; n = int(2.4 * SR); y = np.zeros((n, 2)); x = rd('sfx_slam.mp3'); p = int(np.argmax(np.abs(x).max(1) > .35 * np.abs(x).max())); x = x[max(0, p - 400):][:int(2.2 * SR)]; y[int(F(84, f0) * SR):][:len(x)] += low(x, 5200)[:n - int(F(84, f0) * SR)] / np.abs(x).max() * .8; add(y, thud(44, .26, 300, 5), F(84, f0), 0, 1.0); add(y, thud(70, .12, 600, 6), F(84, f0), 0, .6); save('slam', under(fade(room(y, .7, .14), .002, .5), f0, 7), -5)
# 96-113: seven letters come up out of the lake, a step each
bar('letters', 96, 1.6, -13, [q for i, f in enumerate((220, 261.63, 293.66, 329.63, 392, 440, 523.25)) for q in ((97 + 1.3 * i, drop(f, .05, 1.8, i + 60), -.6 + .2 * i, .8), (101 + 1.3 * i, wood(f, .04, .6, i + 60), -.6 + .2 * i, .4))], .16)
# the area lights up: a soft breath of air that opens, with a few high touches (278 on map E2, 1236 in 3D, 1626 on map E4)
def lights(name, f0, T, peak, seed):
    n = int(T * SR); t = tt(n); y = sweep(n, curve(n, [0, T * .7, T], [500, 3200, 2200], True), 1.7, seed) * (sm(t / (T * .6)) * sm((T - t) / (T * .4)) * .35)[:, None]
    for i in range(9): add(y, ting(A5[2 + i % 9] * 2, .12, i + seed), T * (.12 + .085 * i), -.6 + .15 * i, .10 + .012 * i)
    save(name, under(fade(room(y, .6, .22), .02, .3), f0, 5), peak)
lights('area_a', 278, 1.9, -15, 70); lights('area_b', 1236, 2.6, -15, 71); lights('area_c', 1626, 1.8, -17, 72)
# 1262-1321: 190 small touches, one for every mark (they come in the same rhythm as in blender/build_area.py), rising
f0 = 1262; n = int(2.4 * SR); y = np.zeros((n, 2)); [add(y, wood(700 + 900 * i / 189 + R.uniform(-60, 60), .010, 1.0, i % 89), F(1264 + 48 * i / 189, f0), R.uniform(-.7, .7), R.uniform(.10, .24)) for i in range(190)]; save('count', under(fade(room(y, .4, .14), .001, .3), f0, 5), -14)
