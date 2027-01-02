#!/usr/bin/env python3
"""The sound of the short version "Raaz" (35.2 s): voice, music, effects and the master.   python3 v2/audio/sound_raaz.py <out folder>    (numpy, scipy, ffmpeg with rubberband)
  -> raaz_stem_voice.wav, raaz_stem_music.wav, raaz_stem_effects.wav, raaz_final_mix.wav (-14 LUFS, true peak under -1.5 dBFS). engine/tools/voice_clear.py measures the stems.
  Music: a new cut of the same approved scores as in v1 (audio/score_v2.py: the channel's own "city as a body" at 90 bpm, one beat = 20 frames, and one held chord of the Morni score). Its strongest beat (52) stands on the lightning (4.2 s), on "Solar plant!" (27.6 s) and on "follow" (33.5 s).
  It stops with the power cut, and again while the voice asks "Toh phir kahan se?" and "Toh raaz kya hai?".
  Effects: every line of FX is (frame, file, loudness in LUFS over the part that is heard, seconds, seconds skipped, fade out, dB that it steps back under the voice)."""
import json, os, re, subprocess, sys, wave
import numpy as np
from scipy.signal import lfilter
H = os.path.dirname(os.path.abspath(__file__)); A = H + '/../../audio/'; V = H + '/../../..'; SR = 48000; LEN = 35.2; N = int(SR * LEN); BEAT = 60 / 90; db = lambda g: 10 ** (g / 20); F = lambda f: f / 30
def load(f, flt=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f] + (['-af', flt] if flt else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def lufs(x): a = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0); b = lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a, axis=0); return -0.691 + 10 * np.log10(np.mean(b ** 2, axis=0).sum() + 1e-12)
def wr(f, x): q = (np.clip(x, -1, 1) * 8388607).round().astype('<i4').reshape(-1); w = wave.open(f, 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(q.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()); w.close()
sm = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); T = np.arange(N) / SR; W = json.load(open(H + '/words.json')); PH = []
for w in W:
    if PH and w['s'] - PH[-1][1] < .35: PH[-1][1] = w['e']
    else: PH.append([w['s'], w['e']])
said = np.zeros(N)
for a, b in PH: said = np.maximum(said, sm((T - a + .16) / .13) * sm((b + .30 - T) / .28))
# ---------------------------------------------------------------- voice
voice = load(H + '/voice_raaz.wav')[:N]; voice = np.vstack([voice, np.zeros((N - len(voice), 2))]); on = said > .9; voice *= db(-16.0 - lufs(voice[on]))
# ---------------------------------------------------------------- music: (score, its beat, from, to in frames, loudness, fade in, fade out in s)
SRC = {'c': (f'{V}/01_city_human_body/audio/music_v2.mp3', 92.00, .350), 'm': (f'{V}/02_morni_twin_lakes/audio/music_v1.mp3', 83.95, .280)}; B = {k: load(f, f'rubberband=tempo={90 / b:.6f}:transients=crisp:detector=compound:phase=laminar:window=standard:pitchq=quality') for k, (f, b, _) in SRC.items()}; T0 = {k: a * b / 90 for k, (_, b, a) in SRC.items()}
M = [('c', 32, 0, 45, -21.5, .005, .03),              # the sign is on: it starts in the middle of the beat
     ('c', 4, 50, 126, -26.0, .30, .02),              # power cut: only the drone
     ('c', 52, 126, 280, -18.0, .004, .05),           # lightning on the strongest beat; it walks on through the dam and the power house
     ('m', 39, 280, 322, -23.5, .03, .05),            # "Toh phir kahan se?": one held chord
     ('c', 40, 322, 526, -19.5, .01, .03),            # down to the lake, the fountains
     ('c', 76, 526, 618, -18.5, .01, .03),            # fifteen houses; the golden one on the strongest beat of the end
     ('c', 34, 618, 743, -20.0, .02, .10),            # the way to Sector 9
     ('c', 4, 743, 788, -24.5, .05, .05),             # "Toh raaz kya hai?": the drone
     ('c', 50, 788, 945, -18.0, .02, .03),            # the camera goes up; "Solar plant!"
     ('c', 49, 945, 1049, -18.0, .01, .004)]          # follow and subscribe, until the light goes out
music = np.zeros((N + SR, 2))
for s, n0, a, b, L, fi, fo in M:
    a, b = F(a), F(b); i0 = int((T0[s] + n0 * BEAT - fi) * SR); x = B[s][i0:i0 + int((b - a + fi + fo) * SR)].copy(); m = len(x); x *= db(L - lufs(x)); g = np.ones(m); q = max(1, int(fi * SR)); g[:q] = np.sin(np.linspace(0, np.pi / 2, q)); q = int(fo * SR); g[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 1.5; o = int((a - fi) * SR); k = max(0, -o); o = max(0, o); x = (x * g[:, None])[k:]; music[o:o + len(x)] += x
music = music[:N] * db(-10.5 * said)[:, None]
# ---------------------------------------------------------------- effects
O = [(x, A) for x in ('bigsplash.mp3', 'pop_soft.mp3', 'hit_soft.mp3', 'dive.wav', 'jets.wav', 'fountain_long.wav', 'ding.wav', 'high_wind.wav', 'land9.wav', 'dawn_long.wav', 'answer.wav', 'solved.wav', 'meter.wav', 'sign_up.wav', 'tail_follow.wav', 'tail_sub.wav', 'windows.wav', 'name.wav')]; OLD = dict(O)
HIT = [526 + round(28 + 44 * n / 13) for n in range(14)]
FX = [(0, 'neon_on', -25, 1.3, 0, .3, 4), (44, 'powercut', -19.5, 1.2, 0, .4, 9), (50, 'night', -33, 2.7, 0, .5, 3), (86, 'charge', -23, 1.33, 0, .06, 7),
      (125, 'strike', -13.5, 2.3, 0, 1.3, 9), (128, 'crackle', -24, 1.2, 0, .4, 7), (129, 'neon_on', -23, 1.3, 0, .3, 4), (186, 'rise', -19, 1.5, 0, .6, 8), (213, 'cross', -16.5, .9, 0, .4, 7), (227, 'sink', -21.5, 1.0, 0, .4, 8), (233, 'steam', -19.5, 1.3, 0, .5, 9), (257, 'cross', -16.5, .9, 0, .4, 7), (270, 'sink', -21.5, .9, 0, .4, 8), (281, 'fly', -19, 1.1, 0, .4, 9), (291, 'bigsplash.mp3', -27, .9, 0, .5, 8), (297, 'windows.wav', -24, 1.0, .03, .2, 5), (318, 'dive.wav', -23, 1.5, .5, .6, 6),
      (333, 'flip', -25, .6, .45, .15, 4), (414, 'pop_soft.mp3', -27, .4, 0, .1, 4), (452, 'jets.wav', -24, 2.2, 0, .6, 8), (452, 'fountain_long.wav', -28, 2.45, .5, .25, 7),
      (526, 'charge', -26, .5, .6, .05, 7), (540, 'strike', -17, 1.9, 0, 1.2, 10), (543, 'crackle', -27, 2.3, .5, .5, 7), (606, 'ding.wav', -23, 1.4, .90, .6, 6), (618, 'dive.wav', -25, 1.5, .5, .5, 6), (622, 'high_wind.wav', -33, 4.0, 2.0, .8, 4), (728, 'land9.wav', -25, 1.0, .03, .4, 5),
      (743, 'dawn_long.wav', -33, 4.4, 0, 1.0, 4), (784, 'fly', -26, 1.1, 0, .4, 9), (826, 'answer.wav', -20, 2.3, 0, .8, 7), (834, 'solved.wav', -28, .9, 0, .2, 4), (868, 'meter.wav', -24, 2.1, 0, .5, 6),
      (945, 'sign_up.wav', -25, 1.9, .10, .8, 8), (954, 'tail_follow.wav', -22.5, 2.2, 0, .8, 9), (989, 'tail_sub.wav', -22.5, 1.9, 0, .8, 9), (998, 'ding.wav', -24, 1.7, 0, .3, 7), (1049, 'powercut', -19, .22, 0, .05, 0)]
FX += [(56 + i * 2.2, 'pop_soft.mp3', -30, .25, 0, .08, 4) for i in range(6)] + [(69 + i * 1.6, 'pop_soft.mp3', -30, .25, 0, .08, 4) for i in range(4)] + [(h, 'pop_soft.mp3', -29, .25, 0, .08, 3) for h in HIT] + [(f, 'pop_soft.mp3', -28, .25, 0, .08, 4) for f in (192, 238, 224, 268)]
C, fx = {}, np.zeros((N + 5 * SR, 2))
for f, n, L, d, skip, fo, duck in FX:
    p = OLD[n] + 'sfx_' + n if n in OLD else f'{H}/sfx_{n}.mp3'; C.setdefault(p, load(p)) if p not in C else 0; x = C[p][int(skip * SR):int((skip + d) * SR)].copy(); x *= db(L - lufs(x)); m = len(x); g = np.ones(m); q = int(fo * SR); g[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 1.5; q = int(.004 * SR); g[:q] *= np.linspace(0, 1, q); o = int(F(f) * SR); u = np.pad(said, (0, 5 * SR))[o:o + m]; fx[o:o + m] += x * g[:, None] * db(-duck * u)[:, None]
fx = fx[:N]
# every word stays CLEAR dB above the rest: where music or effects come too near, both step back during that word (a few rounds, because each word changes its neighbours)
CLEAR = 9.5; kw = lambda x: lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0), axis=0); lev = lambda x, a, b: 10 * np.log10((x[int(a * SR):int(b * SR)] ** 2).mean(0).sum() + 1e-12); kv = kw(voice); extra = np.zeros(len(W))
for _ in range(6):
    e = np.zeros(N)
    for w, d in zip(W, extra): e = np.maximum(e, d * sm((T - w['s'] + .09) / .08) * sm((w['e'] + .11 - T) / .10))
    rest = kw((music + fx) * db(-e)[:, None]); need = np.array([CLEAR - lev(kv, w['s'], w['e']) + lev(rest, w['s'], w['e']) for w in W])
    if need.max() < .3: break
    extra = np.clip(extra + np.maximum(need, -1.0), 0, 18)
music *= db(-e)[:, None]; fx *= db(-e)[:, None]; print('stepped back for:', ', '.join(f'{w["w"]} {d:.0f}' for w, d in zip(W, extra) if d > 3)); S = [voice, music, fx]
for s in S: s[-480:] *= np.linspace(1, 0, 480)[:, None]
# ---------------------------------------------------------------- master: one constant gain, a limiter for the true peak
out = sys.argv[1]; os.makedirs(out, exist_ok=True); g = 0.0; master = out + '/raaz_final_mix.wav'; wr(out + '/sum.wav', sum(S) * .5)
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '/sum.wav', '-af', f'volume={g + 6.0206:.3f}dB,aresample=192000,alimiter=limit={10 ** (-1.7 / 20):.5f}:attack=3:release=80:level=disabled:latency=1,aresample=48000', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', master], check=True); r = subprocess.run(['ffmpeg', '-hide_banner', '-i', master, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; I, P = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
    if abs(I + 14) < .06: break
    g += -14 - I
for n, s in zip(('voice', 'music', 'effects'), S): wr(f'{out}/raaz_stem_{n}.wav', s * db(g))
os.remove(out + '/sum.wav'); print(f'{LEN} s, {I} LUFS, true peak {P} dBFS, gain {g:+.2f} dB, {len(FX)} effects')
