# cues_v1.py -> cues_v1.json and cues_v1_nomusic.json (53 s with the follow card): every sound by its reel frame (30 fps).   State: hook 1 (0-346) and hook 2 (712-938); the other scenes follow with their pictures.
# Effects: make_sfx.py (recorded by ElevenLabs' sound service), sounds_v1.py (made in code for these pictures), birds, wind and chime from the channel's earlier reels. Music: score_v1.py, a PROPOSAL until the owner says yes.
# All nature sounds become ONE layer, sfx_ambience.mp3 (needs numpy, ffmpeg): it steps back DUCK dB under every phrase of the voice, so the lake is near in the pauses and never covers a word.
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); L = []; A = []; SR = 48000; DUCK = 15; LEN = 53.0
NATURE = ('dawn_long', 'geese_far', 'under_long', 'high_wind', 'birds.mp3')
def c(file, f, gain, dur=None, fi=None, fo=None):
    q = {'file': f'sfx_{file}' if '.' in file else f'sfx_{file}.wav', 'at': round(max(0, f) / 30, 3), 'gain': gain}
    if dur: q['dur'] = dur
    if fi: q['fade_in'] = fi
    if fo: q['fade_out'] = fo
    (A if file in NATURE else L).append(q)
BI = 'birds.mp3'; lab = lambda f, g=-4: c('label', f, g); word = lambda f, g=-8: c('word', f, g); pop = lambda f, g=-8: c('pop', f, g)
# ---- hook 1. 0-116 a lake in the mist, the first birds; the mist goes up; two guesses; the camera shoots up; a measuring tape
c('dawn_long', 0, -3, 3.7, .01, 1.1); c('geese_far', 6, -5, 3.2, .1, .8); c('wake', 0, -5); c('lift', 26, -4); c('guess', 56, -7); c('rise', 73, -9.5); c('size', 96, -12.5)
# 116-163 seen from space: radio pings of the satellite, wind far up, "Ye raha!"
c('high_wind', 104, -3, 2.1, .5, .15); c('sat', 118, -5); c('here', 138, -13); c('fall', 150, -7)
# 163-244 under the plant: everything sounds dull; the sign HINT, its lamp; the rohu passes
c('plunge_in', 161, -4); c('under_long', 163, -7.5, 2.75, .05, .08); c('hint', 169, -6.5); c('fish', 196, -4)
# 244-346 out of the water, the dive to the lake, its name; "Solar panel!"; the first mark gets its tick
c('out', 240, -5); c('dive', 243, -5); c('name', 249, -9); c('dawn_long', 286, -4, 5.2, .6, .8); c(BI, 290, -24, 4.6, .6, .9); c('answer', 322, -10); c('solved', 330, -11)
# ---- hook 2. 712-938 on the real map
c('dawn_long', 712, -5, 1.9, .05, .8); c('swell', 711, -5); c('twist', 724, -9.5); c('bolt', 748, -6); lab(764); c('high_wind', 768, -4, 5.6, .8, .5)
c('bill_out', 788, -4); c('hops', 806, -7); c('far', 805, -5); c('land9', 849, -6); lab(853); c('cable', 863, -5); pop(872); c('snip_', 884, -5.5); c('how', 911, -7)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{f}', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def layer():
    sm = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); y = np.zeros((int(LEN * SR), 2)); t = np.arange(len(y)) / SR; g = np.zeros(len(y)); P = []
    for q in A:
        x = rd(q['file'])[:int(q.get('dur', 99) * SR)] * 10 ** (q['gain'] / 20); u = np.arange(len(x)) / SR; x *= (sm(u / q.get('fade_in', .003)) * sm((len(x) / SR - u) / q.get('fade_out', .05)))[:, None]; i = int(q['at'] * SR); y[i:i + len(x)] += x[:len(y) - i]
    for w in json.load(open(f'{D}/words.json')):
        if P and w['s'] - P[-1][1] < .4: P[-1][1] = w['e']
        else: P.append([w['s'], w['e']])
    for a, b in P: g = np.maximum(g, sm((t - max(0, a - .14)) / .15) * sm((b + .42 - t) / .34))
    y *= 10 ** (-DUCK * g / 20)[:, None]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', f'{D}/sfx_ambience.mp3'], input=np.clip(y, -1, 1).astype(np.float32).tobytes(), check=True); print(len(A), 'nature sounds in one layer, peak %.1f dB' % (20 * np.log10(np.abs(y).max())))
layer(); L.append({'file': 'sfx_ambience.mp3', 'at': 0, 'gain': 0})
def out(name, music):
    C = {'length': LEN, 'lufs': -14, 'voice': {'file': 'voice.wav', 'gain': 0}, **({'bed': {'file': 'bed_v1_ducked.mp3', 'gain': -1, 'duck': False, 'fade_out': .3}} if music else {}), 'sfx': sorted(L, key=lambda q: q['at'])}; json.dump(C, open(f'{D}/{name}.json', 'w'), indent=1); print(name, len(L), 'effects', 'with the music proposal' if music else 'no music')
for m, x in ((True, ''), (False, '_nomusic')): out('cues_v1' + x, m)
