"""Sound effects made in code for this reel (no samples):   python3 audio/sounds_v1.py   ->  sfx_*.mp3 / .wav beside this file   (numpy, scipy, ffmpeg)
Rain = a soft hiss + thousands of single drops (small ringing bubbles on water, short ticks on leaves). Digger = a diesel engine from its firing pulses + hydraulics. The other sounds of the reel come from the channel's earlier reels."""
import json, os, random, subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt, sosfilt, fftconvolve
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; R = np.random.default_rng(7); TAU = 2 * np.pi
band = lambda x, lo, hi, o=2: sosfiltfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0); low = lambda x, f, o=2: sosfiltfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0); high = lambda x, f, o=2: sosfiltfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
noise = lambda n: R.standard_normal((n, 2)); tt = lambda n: np.arange(n) / SR
def slow(n, hz, lo, hi, seed): r = np.random.default_rng(seed); k = int(n / SR * hz) + 4; return lo + (hi - lo) * np.clip(np.interp(np.arange(n) / SR * hz, np.arange(k), r.random(k)), 0, 1)
def room(x, t60, wet, lo=250, hi=6000): n = int(t60 * SR); ir = R.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; ir = band(ir, lo, hi); ir /= np.sqrt((ir ** 2).sum(0)); return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
def fade(x, a, b): n = len(x); g = np.ones(n); i, j = int(a * SR), int(b * SR); g[:i] = np.sin(np.linspace(0, np.pi / 2, i)) ** 2; g[n - j:] *= np.cos(np.linspace(0, np.pi / 2, j)) ** 2; return x * g[:, None]
def save(name, x, peak):
    x = x * 10 ** (peak / 20) / np.abs(x).max(); ext = name[-3:]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *(['-c:a', 'libmp3lame', '-b:a', '160k'] if ext == 'mp3' else ['-c:a', 'pcm_s16le']), f'{H}/{name}'], input=x.astype(np.float32).tobytes(), check=True); print(f'{name:22s} {len(x) / SR:5.2f} s  peak {peak} dB  rms {20 * np.log10(np.sqrt(np.mean(x ** 2))):.1f} dB')
def under(x, t0, depth):                                      # a long sound steps back under the words of the voice (t0 = its start in the reel, seconds)
    t = np.arange(len(x)) / SR + t0; g = np.zeros(len(x)); q = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))
    for w in json.load(open(f'{H}/words.json')): g = np.maximum(g, q((t - w['s'] + .16) / .12) * q((w['e'] + .30 - t) / .26))
    return x * 10 ** (-depth * g / 20)[:, None]
def add(y, x, t, pan, g): i = int(t * SR); x = x[:max(0, len(y) - i)]; a = (pan + 1) * np.pi / 4; y[i:i + len(x), 0] += x * g * np.cos(a); y[i:i + len(x), 1] += x * g * np.sin(a)
def plink(f, tau, rise=.35): n = int(min(.22, tau * 7) * SR); t = tt(n); ph = TAU * f * (t + rise * t ** 2 / (2 * tau * 5)); return np.sin(ph) * np.exp(-t / tau) * np.minimum(1, t / .0008)      # a bubble that closes: a short ringing tone, rising a little
def rain(T, water, leaves, hiss, seed):                       # drops a second on water and on leaves, and the level of the hiss
    r = random.Random(seed); n = int(T * SR); y = np.zeros((n, 2)); h = band(noise(n), 900, 11000) * .8 + band(noise(n), 250, 1200) * .35; y += h * hiss * slow(n, 1.7, .8, 1.15, seed)[:, None]
    for _ in range(int(water * T)): f = r.uniform(900, 5200); add(y, plink(f, r.uniform(.004, .014) * (2200 / f) ** .3), r.uniform(0, T - .05), r.uniform(-.9, .9), .16 * r.random() ** 3 + .012)
    tick = high(R.standard_normal((400, 1))[:, 0] * np.exp(-np.arange(400) / 60), 2200)
    for _ in range(int(leaves * T)): add(y, tick[:r.randint(120, 390)] , r.uniform(0, T - .05), r.uniform(-1, 1), .10 * r.random() ** 2.5 + .006)
    return y
# rain on the pond (reel 21.5-27.5 s), then rain on the core: little, and a lot
save('sfx_rain_pond.mp3', under(fade(room(rain(6.6, 75, 260, .020, 1), .5, .12), .5, .5), 648 / 30, 9), -9); save('sfx_rain_little.mp3', fade(rain(2.4, 26, 60, .006, 2), .25, .4), -12); save('sfx_rain_heavy.mp3', fade(room(rain(2.2, 420, 1500, .10, 3), .4, .1), .12, .35), -6)
# single drops that fall with the picture (closer = louder is set in the cues)
for k, f, tau in (('a', 760, .055), ('b', 1010, .046), ('c', 1330, .038)): n = int(1.1 * SR); y = np.zeros((n, 2)); add(y, plink(f, tau, .55), .004, 0, 1); add(y, plink(f * 1.62, tau * .55, .5), .062, .2, .38); c = high(R.standard_normal(300) * np.exp(-np.arange(300) / 40), 1500); add(y, c, 0, 0, .10); save(f'sfx_drop_{k}.wav', fade(room(y, .9, .32, 500, 7000), .0005, .3), -5)
# the digger, 7.6 s: starts on the painting, three bites (reel frames 868, 916, 964), stops dead at 35.1 s
T = 7.62; n = int(T * SR); t = tt(n); f0 = 825; load = np.full(n, .22)
for b in (868, 916, 964): p = (t * 30 + f0 - b); load += .62 * np.clip(np.interp(p, [2, 10, 24, 34, 44], [0, .75, 1, .55, 0]), 0, 1)
load += .35 * np.clip(np.interp(t, [0, .25, .9], [0, 1, 0]), 0, 1); load = low(load[:, None], 3)[:, 0]; rpm = 980 + 760 * load + 14 * np.cumsum(R.standard_normal(n)) / np.sqrt(n) * 3; ph = np.cumsum(rpm / 60 * 2) / SR
cyc = np.floor(ph).astype(int); jit = 1 + .16 * np.random.default_rng(5).standard_normal(cyc.max() + 2)[cyc]; fr = ph % 1; pulse = np.exp(-fr * 9) * jit; e = np.zeros(n)
for k in range(1, 26): f = k * np.gradient(ph) * SR; a = k ** -.75 * (1 + 2.2 * np.exp(-((f - 95) / 45) ** 2) + 1.4 * np.exp(-((f - 260) / 90) ** 2) + .8 * np.exp(-((f - 640) / 180) ** 2)); e += a * np.sin(TAU * k * ph + k * 1.7)
e *= .75 + .25 * jit; e += .55 * np.sin(TAU * ph / 2 + .4) + .3 * np.sin(TAU * ph / 4); ex = band(noise(n), 180, 2600) * (pulse * (.35 + .65 * load))[:, None]; hyd = np.sin(TAU * np.cumsum(620 + 420 * load + 6 * np.sin(TAU * 5.1 * t)) / SR) * load ** 2 * .05; y = np.stack([e, np.roll(e, 23)], 1) * .16 * (.55 + .6 * load)[:, None] + ex * .85 + hyd[:, None]; y = np.tanh(low(high(y, 38), 4200) * 1.6)
for b in (868, 916, 964):                                     # teeth into the mud, the lift, the load falls on the bank
    for d, L_, g, lo, hi in ((9, .40, .55, 120, 900), (13, .55, .40, 90, 600), (37, .5, .85, 60, 420), (40, .4, .7, 50, 340)): m = int(L_ * SR); z = band(noise(m), lo, hi) * (np.exp(-tt(m) / (L_ * .28)) * np.minimum(1, tt(m) / .012))[:, None]; i = int((b + d - f0) / 30 * SR); y[i:i + m] += g * 1.6 * z[:len(y) - i]
    for f, a in ((610, 1), (1430, .6), (2260, .4), (3710, .25)): add(y, np.sin(TAU * f * tt(9000)) * np.exp(-tt(9000) / .05) * a * .10, (b + 37 - f0) / 30, .3, 1)
save('sfx_digger.mp3', under(fade(room(y, .35, .10, 120, 3000), .10, .035), f0 / 30, 8), -4)
# into the mud: the air closes, a low push; then the quiet of the layers
n = int(3.7 * SR); t = tt(n); x = noise(n); y = np.zeros((n, 2)); cut = np.exp(np.interp(t, [0, .25, .75, 3.7], np.log([300, 1500, 190, 90]))); st = 1024
for i in range(0, n - st, st // 2): s = x[max(0, i - 2048):i + st]; w = np.hanning(st)[:, None]; y[i:i + st] += (sosfilt(butter(2, cut[i + st // 2], 'low', fs=SR, output='sos'), s, axis=0)[-st:]) * w
y *= np.interp(t, [0, .32, .9, 3.7], [0, 1, .30, .16])[:, None]; s = np.sin(TAU * np.cumsum(np.interp(t, [0, .3, 1.1, 3.7], [92, 60, 41, 37])) / SR) * np.interp(t, [0, .22, 1.0, 3.7], [0, .8, .22, .05]); save('sfx_mud.mp3', under(fade(y / np.abs(y).max() + .8 * s[:, None], .02, .8), 1053 / 30, 6), -5)
# time runs backwards (18 frames): a whirr that rises and stops
n = int(.75 * SR); t = tt(n); u = t / .62; f = 420 * 2 ** (1.7 * np.clip(u, 0, 1)); w = np.sin(TAU * np.cumsum(f) / SR) * .22 + np.sin(TAU * np.cumsum(f * 2.01) / SR) * .10; z = band(noise(n), 700, 5200) * .5; am = .55 + .45 * np.sign(np.sin(TAU * np.cumsum(16 + 20 * np.clip(u, 0, 1)) / SR)); am = low(am[:, None], 220)[:, 0]; g = np.interp(t, [0, .08, .56, .62, .75], [0, .7, 1, 0, 0]); save('sfx_rewind.wav', fade((z + w[:, None]) * (am * g)[:, None], .004, .05), -7)
# the tube goes in: water closes over it, then a soft grind through silt; and out again with water running off
n = int(2.0 * SR); t = tt(n); y = np.zeros((n, 2)); [add(y, plink(f, .05, .5), q, 0, a) for f, q, a in ((330, .02, .9), (520, .07, .5), (410, .13, .5), (690, .20, .3))]; g = np.interp(t, [0, .42, .62, 1.45, 1.6, 2.0], [0, 0, 1, .7, 0, 0]) * slow(n, 22, .35, 1, 9); y += band(noise(n), 140, 900) * (g * .5)[:, None]; save('sfx_corer_in.mp3', under(fade(room(y, .5, .2), .002, .3), 1177 / 30, 4), -7)
r = random.Random(4); n = int(2.4 * SR); y = np.zeros((n, 2)); t = tt(n); y += band(noise(n), 500, 5200) * (np.interp(t, [0, .10, .5, 1.6, 2.4], [0, .5, .22, .03, 0]) * slow(n, 14, .5, 1, 12))[:, None] * .4; [add(y, plink(r.uniform(600, 1900), r.uniform(.012, .03), .5), min(2.2, .1 + 2.0 * r.random() ** 1.4), r.uniform(-.4, .4), r.uniform(.12, .55)) for _ in range(34)]; save('sfx_corer_out.mp3', under(fade(room(y, .6, .22), .02, .4), 1243 / 30, 5), -7)
# a glass tube set down; a soft swish for lines that draw themselves; far thunder for the monsoon photo
n = int(1.5 * SR); t = tt(n)[:, None]; save('sfx_glass.wav', fade(room(sum(np.sin(TAU * f * t + i) * np.exp(-t / d) * a for i, (f, d, a) in enumerate(((1720, .34, 1), (1731, .30, .6), (3960, .20, .5), (7210, .11, .3), (10400, .06, .15)))) * np.ones((1, 2)), .8, .22, 800, 9000), .001, .4), -9)
n = int(.95 * SR); t = tt(n); x = noise(n); y = np.zeros((n, 2)); c = np.exp(np.interp(t, [0, .5, .95], np.log([500, 2300, 900])))
for i in range(0, n - st, st // 2): s = x[max(0, i - 2048):i + st]; y[i:i + st] += sosfilt(butter(2, [c[i + st // 2] * .6, c[i + st // 2] * 1.6], 'band', fs=SR, output='sos'), s, axis=0)[-st:] * np.hanning(st)[:, None]
save('sfx_swish.wav', fade(y * (np.sin(np.pi * np.clip(t / .95, 0, 1)) ** 1.6)[:, None], .01, .1), -8)
n = int(3.4 * SR); t = tt(n); y = low(noise(n), 95, 3) * np.interp(t, [0, .35, .8, 1.2, 1.7, 3.4], [0, 1, .45, .75, .3, 0])[:, None] * slow(n, 9, .45, 1, 21)[:, None]; y = y / np.abs(y).max() + .10 * band(noise(n), 90, 420) * np.interp(t, [0, .3, 1.4, 3.4], [0, 1, .3, 0])[:, None]; save('sfx_thunder.mp3', fade(room(y, 1.6, .3, 60, 500), .15, .9), -5)
