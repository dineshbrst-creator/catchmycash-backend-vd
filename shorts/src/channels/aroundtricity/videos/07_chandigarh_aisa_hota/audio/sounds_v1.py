"""Sound effects made in code for this reel (no samples):   python3 audio/sounds_v1.py   ->  sfx_*.wav beside this file   (numpy, scipy, ffmpeg)
Everything is small and near, like a model on a table: wood, paper, brass. Times are the reel frames of the 3D scenes (blender/build_*.py), so every knock sits on its picture. The other sounds come from the channel's earlier reels (copied beside this file)."""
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
# 98-150: the straight city bends: a wooden flex that rises and rests, houses that turn with it, from the front of the street to the back
f0 = 96; n = int(2.1 * SR); t = tt(n); u = sm((t - F(98, f0)) / (52 / 30)); sp = 4 * u * (1 - u); fr = 58 * 2 ** (1.0 * u); y = two(np.sin(TAU * np.cumsum(fr) / SR) * (.15 + .85 * sp) * sm(t / .15) * .55 + np.sin(TAU * np.cumsum(fr * 2.003) / SR) * sp * .22)
rate = 17 + 34 * u; ph = np.cumsum(rate) / SR; cr = np.zeros(n); k = np.flatnonzero(np.diff(np.floor(ph)) > 0); cr[k] = np.random.default_rng(3).uniform(.4, 1, len(k)); cr = sum(a * band(cr, c / 1.12, c * 1.12) for c, a in ((430, 1), (980, .8), (1870, .5))); y += two(cr / np.abs(cr).max()) * (sp * .16)[:, None]; y += sweep(n, curve(n, [0, .9, 2.1], [260, 1100, 420], True), 2.2, 5) * (sp * .5)[:, None]; q = random.Random(4)
for i in range(64): w = q.random(); f = 100 + 46 * w + q.uniform(-3, 3); add(y, wood(q.uniform(620, 1500), .018, .4, i), F(f, f0), (-1) ** i * (.75 - .6 * w), (.09 + .13 * q.random()) * (1 - .55 * w))
save('bend', under(fade(room(y, .7, .14), .05, .35), f0, 7), -5)
# 155-242: the ride: a freewheel that ticks, tyres on clean asphalt, a little air
f0 = 155; n = int(3.0 * SR); t = tt(n); y = band(noise(n), 260, 1500) * (.050 * slow(n, 6, .7, 1.1, 2))[:, None] + band(noise(n), 1500, 5200) * (.012 * slow(n, 3, .5, 1.1, 8))[:, None]; tk = 0.0; q = random.Random(2)
while tk < 2.95: c = q.uniform(.75, 1.1); x = np.sin(TAU * 3150 * c * tt(420)) * np.exp(-np.arange(420) / 55) + .6 * np.sin(TAU * 5200 * c * tt(420)) * np.exp(-np.arange(420) / 30); add(y, x, tk, .05 + q.uniform(-.08, .08), .085 * q.uniform(.7, 1)); tk += (1 / 13.5) * (1 + .05 * np.sin(tk * 5.2)) * q.uniform(.97, 1.03)
save('ride', under(fade(y, .25, .35), f0, 5), -14)
# 252-272: 1 9 5 0 rise out of the fields: four stones that come to rest
f0 = 250; n = int(1.4 * SR); y = np.zeros((n, 2)); [(add(y, thud(88 + 9 * i, .085, 900, i), F(257.5 + 2.5 * i, f0), -.5 + .33 * i, .8 - .06 * i), add(y, band(R.standard_normal(9000), 200, 1500) * np.hanning(9000), F(251 + 2.5 * i, f0), -.5 + .33 * i, .05)) for i in range(4)]; save('year', fade(room(y, .8, .18, 120, 3000), .002, .3), -4)
# 344-446: graphite on paper, as fast as the compass really turns; it touches down, runs from left to right, lifts off
f0 = 342; n = int(3.65 * SR); t = tt(n); u = np.clip((t - F(344, f0)) / (102 / 30), 0, 1); sp = 4 * u * (1 - u); g = np.repeat(np.random.default_rng(9).random(n // 60 + 2), 60)[:n]; g = .35 + .65 * low(g, 900); a = (sp ** .8 * .9 + .1 * (sp > 0)) * g; x = band(R.standard_normal(n), 1500, 6800) * a + .5 * band(R.standard_normal(n), 420, 1100) * a; pn = (np.clip(-.55 + 1.1 * u, -1, 1) + 1) * np.pi / 4; y = np.stack([x * np.cos(pn), x * np.sin(pn)], 1); y *= .5 / np.abs(y).max(); add(y, wood(1250, .012, 1), F(343.4, f0), -.5, .30); add(y, wood(980, .014, 1), F(446, f0), .5, .22); save('compass', under(fade(room(y, .25, .06), .002, .05), f0, 5), -8)
# 366-, 404-: the letters of the two names stand up, one card after the other
f0 = 364; n = int(2.6 * SR); y = np.zeros((n, 2)); q = random.Random(6)
for s0, N in ((366, 12), (404, 15)):
    for i in range(N): add(y, wood(880 + 16 * i + q.uniform(-30, 30), .010, 1.2, i), F(s0 + i + 4.5, f0), -.6 + 1.2 * i / (N - 1), .5 * q.uniform(.75, 1))
save('letters', fade(room(y, .25, .10), .001, .1), -9)
# 494-: thirteen straight roads come loose and fly off past the camera
f0 = 492; n = int(1.75 * SR); t = tt(n); y = np.zeros((n, 2)); q = random.Random(8)
for i in range(13): s = F(494 + i * 1.15 + q.uniform(0, 3), f0); m = int(1.05 * SR); v = tt(m) / 1.05; x = sweep(m, 330 * 11 ** (v ** 1.5), 1.5, 40 + i)[:, 0] * (sm(v / .8) * sm((1 - v) / .2)) ** 1.6; add(y, x, s, (-1) ** i * .7 * q.random(), .30); add(y, wood(720 + 60 * i, .014, .9, i), s, (-1) ** i * .5, .16)
save('lift', under(fade(room(y, .6, .12), .002, .25), f0, 13), -5)
# 522-628: the gold line runs ahead along its curve and the city opens beside it; everything has stopped before "Pehchaana?"
f0 = 520; n = int(3.62 * SR); t = tt(n); u = np.clip((t - F(522, f0)) / (104 / 30), 0, 1); a = sm(u / .12) * sm((1 - u) / .10); y = sweep(n, curve(n, [0, 1.6, 3.6], [900, 1500, 2100], True), 1.35, 60) * (a * .10)[:, None]; q = random.Random(12)
for i in range(96): w = q.random() ** .9; add(y, wood(q.choice((523, 587, 659, 784, 880, 1047, 1175, 1319)) * q.uniform(.995, 1.005), .020, .35, i), F(526 + 98 * w, f0), q.uniform(-.8, .8), .055 + .11 * q.random() ** 2)
save('curves', under(fade(room(y, .35, .10), .1, .05), f0, 7), -9)
# 636-664: the hand fan sweeps in front of the lens and lies down on the plan; 666-: two waves
f0 = 634; n = int(1.35 * SR); t = tt(n); v = F(1, 0); e = np.interp(t, [0, F(640, f0), F(650, f0), F(659, f0), F(664, f0), 1.35], [0, .25, 1, .45, 0, 0]); y = sweep(n, curve(n, [0, .45, .9, 1.35], [240, 760, 330, 250], True), 2.4, 71) * (e * .8)[:, None]; fl = np.maximum(0, np.sin(TAU * np.cumsum(np.interp(t, [0, .5, .9], [22, 34, 26])) / SR)) ** 3; y += band(noise(n), 1700, 7000) * (fl * e * .20)[:, None]; add(y, wood(410, .030, .9, 1), F(661.5, f0), .0, .42); add(y, thud(120, .05, 1600, 3), F(661.5, f0), 0, .35); save('fan', fade(room(y, .5, .12), .01, .15), -4)
n = int(.5 * SR); t = tt(n); e = np.sin(np.pi * np.clip(t / .42, 0, 1)) ** 1.6; y = sweep(n, curve(n, [0, .2, .5], [300, 620, 280], True), 2.3, 75) * (e * .8)[:, None] + band(noise(n), 1800, 6000) * (e * .06 * (.5 + .5 * np.sin(TAU * 29 * t)))[:, None]; save('flap', fade(y, .01, .08), -8)
# 786-808: the neighbourhood comes up out of the table and drops into its place (802, just after the word)
f0 = 784; n = int(1.3 * SR); t = tt(n); e = np.interp(t, [0, F(787, f0), F(792, f0), F(797, f0), 1.3], [0, .5, 1, .1, 0]); y = band(noise(n), 150, 700) * (e * .7 * slow(n, 40, .5, 1, 3))[:, None]; add(y, thud(74, .10, 420, 5), F(802, f0), 0, .9); add(y, wood(236, .05, .3, 5), F(802, f0), 0, .30); save('block', under(fade(room(y, .5, .12, 90, 2500), .02, .2), f0, 9), -6)
# 806-: the park, plant by plant; 850-: the homes around it; 844: one stroke of the bat
def pops(name, f0, L, T, peak, wet=.12): n = int(T * SR); y = np.zeros((n, 2)); [add(y, wood(f, tau, ck, i), F(fr, f0), pan, g) for i, (fr, f, tau, ck, pan, g) in enumerate(L)]; save(name, fade(room(y, .35, wet), .001, .12), peak)
q = random.Random(3); PENTA = [440 * 2 ** (k / 12) for k in (0, 3, 5, 7, 10, 12, 15, 17, 19, 22)]
pops('park', 804, [(806 + 1.6 * i + q.uniform(-.5, .5), 1000 + 420 * q.random(), .016, .25, q.uniform(-.5, .5), .25 + .2 * q.random()) for i in range(19)], 1.4, -13)
pops('homes', 848, [(853 + 1.05 * i, 392 * (1 + .045 * i), .040, .55, -.7 * np.cos(i * .57), .7) for i in range(12)], 1.0, -7)
n = int(.5 * SR); y = np.zeros((n, 2)); add(y, wood(540, .022, 1.6, 9), 0, .15, 1); add(y, wood(1130, .012, .8, 10), .001, .15, .4); save('bat', fade(room(y, .4, .22), .0005, .15), -8)
# 888: a shop shutter rolls up, the board settles
f0 = 886; n = int(1.0 * SR); t = tt(n); y = np.zeros((n, 2)); q = random.Random(5); s = F(888, f0)
for i in range(17): add(y, band(np.random.default_rng(i).standard_normal(1500) * np.exp(-np.arange(1500) / 260), 700, 4200) + .3 * ting(1480 + 40 * i, .012)[:1500], s + .024 * i * (1 + .012 * i), -.1 + .012 * i, .5 * q.uniform(.7, 1) * (1 - .02 * i))
add(y, thud(150, .05, 1500, 8), s + .50, .1, .55); add(y, wood(330, .035, .8, 8), s + .50, .1, .45); save('shutter', fade(room(y, .3, .12), .001, .12), -9)
# 930-: ten letters, ten blocks, a scale that climbs
pops('word', 928, [(930 + 2 * i + 4, PENTA[i], .060, .45, -.7 + .155 * i, .55 + .03 * i) for i in range(10)], 1.5, -5, .18)
# 978-1139: the hum of two lamps, right and left; each stops with its light (1052-1100, 1132-1139). Nothing else: no crash, no hit
f0 = 978; n = int(5.6 * SR); t = tt(n); h = lambda s: sum(a * np.sin(TAU * 100 * k * t + s * k) for k, a in ((1, 1), (2, .55), (3, .22), (4, .16), (6, .07), (8, .04))); gR = 1 - sm((t - F(1052, f0)) / (48 / 30)); gL = 1 - sm((t - F(1132, f0)) / (7 / 30)); y = np.stack([h(.3) * gL * .8 + h(1.1) * gR * .25, h(1.1) * gR * .8 + h(.3) * gL * .25], 1) + band(noise(n), 2000, 7000) * (.010 * (gL + gR))[:, None]; save('hum', under(fade(y, .8, .1), f0, 6), -30)
n = int(.35 * SR); y = np.zeros((n, 2)); add(y, wood(760, .008, 1.6, 21), 0, -.4, 1); add(y, wood(520, .010, 1.0, 22), .028, -.4, .5); save('switch', fade(room(y, .5, .25), .0005, .1), -14)
# 1276-: the real sectors light up from the chowk outwards (the same delays as in Reel.tsx)
S = [(lambda P: (P[:, 0].mean(), P[:, 1].mean()))(np.array(P)) for P in json.load(open(f'{H}/../ges/lines.json'))['sectors'].values()]; mk = __import__('re').search(r'MATKA[^=]*=\s*\[([\d.]+),\s*([\d.]+)', open(f'{H}/../places.ts').read()); M0 = (float(mk[1]), float(mk[2])); D = sorted((np.hypot((x - M0[0]) * .863, y - M0[1]), x - M0[0]) for x, y in S)
f0 = 1274; n = int(2.6 * SR); y = np.zeros((n, 2)); add(y, thud(82, .13, 500, 6), F(1276, f0), 0, .9); q = random.Random(9); fr = [1276 + d * 380 for d, _ in D]; print('sector lines light up on frames', round(fr[0]), '...', round(fr[-1]), f'({len(D)} sectors)')
for i, ((d, dx), f) in enumerate(zip(D, fr)): add(y, ting(PENTA[min(9, int(i * 10 / len(D)))] * 2, .045, i), F(f + 5, f0), np.clip(dx * 28, -.8, .8), .16 * (1 - .4 * i / len(D))); add(y, wood(1500 + 20 * i, .010, .6, i), F(f + 5, f0), np.clip(dx * 28, -.8, .8), .20)
save('grid', fade(room(y, .8, .2), .001, .4), -6)
# 1438, 1492: a brass pin drops onto both models, its ring glows
for nme, f in (('pin1', 880), ('pin2', 1175)): n = int(1.3 * SR); y = np.zeros((n, 2)); [(add(y, wood(300 + 40 * i, .034, 1.0, i), .034 * i, p, .8), add(y, thud(130, .045, 900, i), .034 * i, p, .5), add(y, ting(f * (1 + .001 * i), .20), .034 * i + .004, p, .22)) for i, p in ((0, -.45), (1, .45))]; save(nme, fade(room(y, .7, .18), .0005, .3), -5)
# 1630, 1656: a model jumps on its letter (lands 16 frames later, then a small second one)
for nme, p, f in (('hopA', -.5, 1.0), ('hopB', .5, 1.12)):
    n = int(1.35 * SR); t = tt(n); y = np.zeros((n, 2)); x = sweep(n, curve(n, [0, .22, .55, 1.35], [320, 1100, 420, 300], True), 1.9, int(80 * f))[:, 0] * np.interp(t, [0, .06, .2, .5, 1.35], [0, .7, .5, 0, 0]); add(y, x, 0, p, .45); add(y, wood(392 * f, .05, .3, 1), .01, p, .30)
    for dt, g in ((16.1 / 30, 1), (26 / 30, .30)): add(y, thud(92 * f, .075, 600, 7), dt, p, .85 * g); add(y, wood(262 * f, .055, .7, 7), dt, p, .55 * g)
    save(nme, fade(room(y, .5, .14, 120, 4000), .002, .2), -5)
# 1697-: the comment is typed
n = int(1.0 * SR); y = np.zeros((n, 2)); q = random.Random(14); [add(y, wood(q.uniform(1250, 1700), .006, 1.8, i), .062 * i + q.uniform(0, .012), q.uniform(-.2, .2), .5 * q.uniform(.6, 1)) for i in range(11)]; save('type', fade(y, .001, .08), -16)
