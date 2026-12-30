"""Sound effects made in code for this reel, and its nature sounds brought to one level:   python3 audio/sounds_v1.py   ->  sfx_*.wav beside this file   (numpy, scipy, ffmpeg)
Water drops, glass, small wooden knocks, floodlight switches. Times are the reel frames of the pictures (edit.ts, blender/build_*.py), so every knock sits on its picture. The nature sounds come from make_sfx.py, the others from the channel's earlier reels (copied beside this file)."""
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
def bar(name, f0, T, peak, L, wet=.16, t60=.5, tail=.15, dep=0): n = int(T * SR); y = np.zeros((n, 2)); [add(y, x, F(fr, f0) if fr > 50 else fr, pan, g) for fr, x, pan, g in L]; y = fade(room(y, t60, wet), .0005, tail); save(name, under(y, f0, dep) if dep else y, peak)
def glass(f, tau, seed=0): n = int(tau * 7 * SR); t = tt(n); y = sum(a * np.sin(TAU * f * m * t + i) * np.exp(-t / (tau * d)) for i, (m, a, d) in enumerate(((1, 1, 1), (2.32, .34, .55), (4.25, .20, .30), (6.63, .10, .16)))); r = np.random.default_rng(seed); k = min(n, 200); y[:k] += .25 * high(r.standard_normal(k) * np.exp(-np.arange(k) / 30), 4000); return y * np.minimum(1, t / .0006) / np.abs(y).max()      # a thin glass touched once
def switch(seed): n = int(.5 * SR); t = tt(n); r = np.random.default_rng(seed); y = thud(74, .06, 900, seed)[:n]; y = np.pad(y, (0, n - len(y))); y[:900] += .8 * high(r.standard_normal(900) * np.exp(-np.arange(900) / 110), 900); y += .10 * np.sin(TAU * 100 * t) * np.sign(np.sin(TAU * 50 * t)) * np.exp(-t / .16); return y / np.abs(y).max()      # a floodlight goes on
def glide(f1, f2, T, p=.7): n = int(T * SR); t = tt(n); u = sm(t / T); return np.sin(TAU * np.cumsum(f1 * (f2 / f1) ** u) / SR) * np.sin(np.pi * np.clip(t / T, 0, 1)) ** p
def air(name, f0, T, cut, env, peak, seed, wid=2.0, dep=6, more=()):
    n = int(T * SR); t = tt(n); y = sweep(n, curve(n, [0] + [a * T for a, _ in cut[1:-1]] + [T], [c_ for _, c_ in cut], True), wid, seed) * np.interp(t / T, [a for a, _ in env], [b for _, b in env])[:, None]; [add(y, x, F(fr, f0), pan, g) for fr, x, pan, g in more]; save(name, under(fade(room(y, .6, .16), .004, .2), f0, dep), peak)
# ================ nature, all at -23 LUFS (the cue list sets the final gain)
g_ = high(rd('sfx_garden.mp3'), 90); k = int(.4 * SR); i0 = int(1.2 * SR); g_ = level(g_, -23, -6); put('garden_pre', g_[i0 - k:i0] * np.linspace(0, 1, k)[:, None] ** 1.2); put('garden_loop', g_[i0:])      # the reel ends on garden_pre and starts on garden_loop: one recording, no step
put('stream_long', level(longer(high(rd('sfx_stream.mp3'), 80), 12), -23)); put('river_long', level(longer(high(rd('sfx_river.mp3'), 45), 12), -23)); put('rain', level(low(rd('sfx_rain_leaves.mp3'), 9000), -23))
c_ = high(rd('sfx_crowd.mp3'), 70); put('crowd_far', level(low(c_, 2600), -23)); x = low(c_, 520, 3); put('crowd_in', level(x, -25))      # the second one: the same crowd heard from inside a drop of water
# ================ the hook
bar('tear', 33, 1.0, -9, [(.001, glass(1760, .16, 1), -.1, .55), (.001, drop(620, .06, 1.8, 1), 0, .9), (.07, glass(2637, .10, 2), .3, .22)], .24, .9)                      # 33: the drop lets go: "one small water click"
air('fall', 34, 1.86, [(0, 700), (.5, 1500), (1, 3400)], [(0, 0), (.25, .35), (.85, 1), (.975, 1), (1, 0)], -13, 3, 1.8, 11)                                       # it falls, faster and faster, and the air stops with it at 88
f0 = 87; n = int(1.9 * SR); y = np.zeros((n, 2)); [add(y, x, F(fr, f0), pan, g) for fr, x, pan, g in [(88, thud(46, .22, 320, 3), 0, 1), (88, thud(92, .07, 900, 4), 0, .5)] + [(88 + .5 * i, glass(A5[4 + i] * 2, .30, i), -.7 + .28 * i, .15) for i in range(6)]]; save('stop', under(fade(room(y, 1.1, .20), .001, .5), f0, 10), -5)      # 88: time stands still
bar('hint', 120, 1.2, -12, [(120, wood(523.25, .045, .9, 1), 0, .8), (122, wood(783.99, .035, .5, 2), .1, .4), (143, ting(1318.5, .16, 3), 0, .30)], .18)
air('grow', 124, .85, [(0, 500), (.7, 2200), (1, 1500)], [(0, 0), (.6, .8), (1, 0)], -18, 5, 1.7, 5)
bar('lamps', 142, 1.5, -10, [q for i, fr in enumerate((143, 149, 155, 161)) for q in ((fr, switch(i), -.6 + .4 * i, .9), (fr + .3, ting(A5[3 + i] * 2, .12, i), -.6 + .4 * i, .10))], .22, .9, .4, 5)
f0 = 191; bar('ask', f0, 2.0, -9, [(193, glide(420, 150, .24), 0, .35), (201, drop(330, .09, 1.7, 5), 0, .7), (201, thud(82, .08, 600, 6), 0, .7), (201, glass(880, .26, 7), -.2, .34), (205, glass(1318.5, .34, 8), .2, .36)], .26, 1.1, .5)     # the stadium sinks, the question mark comes: two glass notes that go up, like a question
# ================ the maps and the drops on them. Every landing: a drop of water, a soft body and a wooden touch, each stop a step higher
def land_(name, fr, f, peak, T=1.2, w=1.0): bar(name, fr - 1, T, peak, [(fr, drop(f * .5, .08, 1.8, int(f)), 0, .9), (fr, thud(70 * w, .09, 600, int(f)), 0, .7), (fr + .3, wood(f, .05, .8, int(f)), 0, .5), (fr + 5, drop(f * 1.5, .03, 1.7, int(f) + 1), .4, .16), (fr + 8, drop(f * 1.9, .03, 1.7, int(f) + 2), -.4, .12)], .22, .8, .3)
land_('land_rose', 243, 440, -6, 1.4, .9); land_('land_36', 522, 523.25, -8); land_('land_53', 572, 659.26, -8); land_('land_oval', 636, 392, -10)
bar('turn', 0, 1.2, -13, [(.04 * i, glass(A5[3 + i] * 2, .14, i), -.6 + .3 * i, .20 + .03 * i) for i in range(5)] + [(0, glide(500, 1100, .30), 0, .20)], .24, .9)                     # a drop turns round and shows what it was
bar('duo', 252, .9, -13, [(253, drop(392, .05, 1.7, 11), -.4, .8), (262, drop(523.25, .05, 1.7, 12), .5, .8)], .18)
bar('ping', 340, 2.6, -9, [(341, glass(1046.5, .62, 21), 0, .9), (341, glass(1568, .40, 22), .25, .30), (350, glass(1046.5, .34, 23), -.5, .16), (359, glass(1046.5, .28, 24), .5, .09)], .30, 1.6, .8)       # 341: N-Choe: "light glass ping", nothing low under the name
# 392-451: the drop rolls down the leaf, lets go (436), hits the water (451)
f0 = 390; n = int(1.75 * SR); t = tt(n); u = np.clip((f0 + t * 30 - 392) / 44, 0, 1); y = two(np.sin(TAU * np.cumsum(260 + 240 * u ** 2 + 14 * np.sin(TAU * 7 * t)) / SR) * sm(t / .1) * (f0 + t * 30 < 436) * .10 * (.4 + u)); add(y, drop(700, .04, 1.9, 31), F(436, f0), 0, .5); add(y, glass(1975, .08, 32), F(436, f0), .1, .18); save('roll', under(fade(room(y, .4, .16), .02, .1), f0, 4), -17)
f0 = 449; n = int(2.4 * SR); y = np.zeros((n, 2)); x = rd('sfx_splash.mp3'); p = int(np.argmax(np.abs(x).max(1) > .3 * np.abs(x).max())); x = x[max(0, p - 300):][:int(2.0 * SR)] / np.abs(x).max(); y[int(F(451, f0) * SR):][:len(x)] += x[:n - int(F(451, f0) * SR)] * .8; add(y, drop(170, .13, 2.0, 33), F(451, f0), 0, .8); add(y, thud(58, .14, 420, 33), F(451, f0), 0, .5); add(y, drop(420, .06, 1.8, 34), F(464, f0), .2, .3); save('splash_big', under(fade(room(y, .8, .18), .001, .5), f0, 4), -6)
bar('thread', 457, 1.6, -16, [(457 + 2.4 * i, glass(A5[i] * 2, .18, i + 40), -.5 + .1 * i, .16 + .012 * i) for i in range(10)], .30, 1.2, .5)
bar('hop', 548, 1.0, -13, [(548, glide(330, 760, .40), -.3, .55), (560, glide(760, 480, .36), .3, .45)], .16)
bar('word', 0, .5, -12, [(0, wood(392, .05, .9, 5), 0, .9), (.05, wood(587.33, .03, .4, 6), .1, .4), (0, thud(90, .05, 700, 7), 0, .5)], .14); bar('label', 0, .3, -18, [(0, wood(1046, .014, 1.1, 4), -.2, 1)], .12)
# 624-770: the oval. The ring closes, runs back like a clock (660-693), then the name
air('ring_in', 629, .7, [(0, 900), (.6, 2600), (1, 1600)], [(0, 0), (.5, .7), (1, 0)], -20, 7, 1.6, 4)
bar('clock', 658, 1.4, -12, [(660 + 8.25 * i, wood((1180, 990)[i % 2], .016, 1.2, i), (-.2, .2)[i % 2], .55 + .11 * i) for i in range(4)], .14, .4)
bar('name', 692, 2.2, -6, [(693, thud(60, .20, 420, 41), 0, 1), (693, wood(220, .08, .7, 42), 0, .5), (693, ting(880, .30, 43), -.2, .22), (695, ting(1318.5, .30, 44), .2, .22), (697, ting(1760, .26, 45), 0, .14)], .26, 1.2, .6, 9)
bar('lamps_out', 806, 1.6, -15, [(fr, switch(i + 9), pan, .8) for i, (fr, pan) in enumerate(((808, -.6), (816, .5), (824, -.2), (832, .3)))], .34, 1.4, .5); bar('ask_far', 852, 2.0, -14, [(853, glide(196, 392, .7), 0, .22), (876, glass(880, .30, 51), -.2, .34), (882, glass(1318.5, .40, 52), .2, .36)], .34, 1.4, .6, 8)
# 896-1066: two fingers, then out and out; the drop hops on along the channel, a plip whenever it touches (blender: none; Reel.tsx: up = |sin(.16 t)|)
air('zoom', 894, 3.6, [(0, 420), (.12, 1500), (.5, 2600), (1, 700)], [(0, 0), (.05, .7), (.15, .45), (.45, 1), (1, 0)], -14, 9, 2.4, 6); bar('fingers', 896, 1.3, -17, [(896 + 21 * i, glide(900, 380, .42), 0, .6) for i in range(2)], .10)
bar('hops_far', 950, 3.9, -15, [(950 + 19.635 * i, drop(A5[i] * 1.0, .05, 1.8, i + 60), -.3 + .1 * i, .85 - .05 * i) for i in range(6)], .30, 1.2, .5)
bar('found', 1142, 2.8, -7, [(1144, thud(56, .24, 380, 61), 0, .9), (1146, drop(220, .12, 1.9, 62), 0, .6)] + [(1146 + 2.2 * i, glass(A5[2 + i] * 2, .30, i + 63), -.6 + .2 * i, .20) for i in range(7)] + [(1150, ting(880, .45, 70), 0, .20)], .32, 1.6, .8, 6)      # the last drop shows the river: the question of second 7 is answered
# 1185-1500: back to the rose, the light runs, one knock for each 10 km, the number
air('flight', 1184, 2.5, [(0, 500), (.45, 1700), (1, 600)], [(0, 0), (.35, 1), (.8, .5), (1, 0)], -16, 11, 2.2, 7); bar('bloom_', 1250, 1.6, -17, [(1252 + 2 * i, glass(A5[4 + i] * 2, .22, i + 80), -.5 + .16 * i, .2) for i in range(7)], .30, 1.2, .5)
f0 = 1265; us = np.linspace(0, 1, 4001); es = us * us * us * (us * (us * 6 - 15) + 10); n = int(2.2 * SR); y = np.zeros((n, 2)); u = np.clip((f0 + tt(n) * 30 - 1267) / 51, 0, 1); y += two(np.sin(TAU * np.cumsum(220 * 2 ** (u * 1.6)) / SR) * sm(u / .1) * sm((1 - u) / .06) * .16)
for i in range(7): fr = 1267 + 51 * float(np.interp((i + 1) * 10 / 74, es, us)); add(y, wood(A5[2 + i], .045, .9, i + 90), F(fr, f0), -.6 + .2 * i, .7); add(y, ting(A5[2 + i] * 2, .10, i + 90), F(fr, f0), -.6 + .2 * i, .12)
save('run', under(fade(room(y, .5, .16), .002, .2), f0, 4), -11)
bar('seventy', 1312, 3.0, -5, [(1313 + 5 * i, thud(64 + 6 * i, .10, 520, i + 100), -.4 + .2 * i, .55) for i in range(4)] + [(1313, thud(44, .30, 260, 99), 0, .7), (1314, ting(440, .70, 101), -.2, .34), (1314, ting(659.26, .70, 102), .2, .26), (1318, glass(880, .60, 103), 0, .20)], .30, 1.8, 1.0, 8)      # "one restrained resolving note": A and E
bar('sink', 1386, .9, -15, [(1388 + 3 * i, drop(330 - 40 * i, .06, .55, i + 110), -.4 + .25 * i, .7) for i in range(4)], .22)
n = int(1.3 * SR); y = np.zeros((n, 2)); q = random.Random(14); [add(y, wood(q.uniform(1250, 1700), .006, 1.8, i), .030 * i + q.uniform(0, .008), q.uniform(-.2, .2), .45 * q.uniform(.55, 1)) for i in range(27)]; save('type', fade(y, .001, .08), -17)
f0 = 1600; n = int(1.5 * SR); t = tt(n); y = sweep(n, curve(n, [0, .15, 1.5], [1800, 3800, 1200], True), 2.4, 31) * (np.exp(-t / .16) * np.minimum(1, t / .01) * .9)[:, None]
for i in range(26): add(y, drop(R.uniform(500, 1500), R.uniform(.02, .05), 1.8, i + 40), .05 + .8 * R.random() ** 1.4, R.uniform(-.9, .9), R.uniform(.08, .3))
save('splash_card', fade(room(y, .5, .16), .001, .3), -9)
