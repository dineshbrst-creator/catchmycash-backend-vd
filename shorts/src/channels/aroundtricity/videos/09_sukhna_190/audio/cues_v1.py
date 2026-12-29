# cues_v1.py -> cues_v1.json (67 s, with the follow card), cues_v1_62.json (the exact 62 s story) and the same two without music (_nomusic): every sound by its reel frame (30 fps)
# Effects: make_sfx.py (nature), sounds_v1.py (made in code for these pictures) and the channel's earlier reels. The kit's sound ideas (story/Edit_decisions.csv) are followed. Music: score_v1.py, a PROPOSAL until the owner says yes.
# All nature sounds become ONE layer, sfx_ambience.mp3 (needs numpy, ffmpeg): it steps back DUCK dB under every phrase of the voice, so water and rain are near in the pauses and never cover a word.
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); L = []; A = []; SR = 48000; DUCK = 13
NATURE = ('falls_loop', 'lap_long', 'rain', 'rain_in', 'mud', 'under', 'settle', 'deer', 'geese_far', 'birds.mp3', 'wind.mp3')
def c(file, f, gain, dur=None, fi=None, fo=None):
    q = {'file': f'sfx_{file}' if '.' in file else f'sfx_{file}.wav', 'at': round(max(0, f) / 30, 3), 'gain': gain}
    if dur: q['dur'] = dur
    if fi: q['fade_in'] = fi
    if fo: q['fade_out'] = fo
    (A if file in NATURE else L).append(q)
PO, WH, WI, BI = 'pop_soft.mp3', 'whoosh_soft.mp3', 'wind.mp3', 'birds.mp3'; wh = lambda f, g=-24: c(WH, f, g, 1.2, None, .4); head = lambda f, k='a': c(f'head_{k}', f, -13); lab = lambda f: c('label', f, -4)
# 0-142 the wave of mud comes nearer; the number 190 falls and lands (84), its waterfalls; seven letters; all sinks away and the camera rises to the real map
c('wave', 0, 0); c('slam', 82, -3); c('falls_loop', 88, -7, 1.9, .3, .7); c('letters', 96, -6); c('sink', 119, -8); c('lap_long', 124, -7, 4.0, .8, 1.0); c('boat', 144, -9); lab(150)
# 142-240 map E1: the magnifying glass; a little air
c(WI, 122, 2, 4.0, .8, 1.0); c('lens', 146, -8); head(178)
# 240-390 map E2: the eyes, away from the boats; the area behind the lake lights up; four pins set down on real dams; quiet air into rain
c('eyes', 246, -7); c('area_a', 278, -6); head(284, 'a'); c('look', 292, -9); head(330, 'b'); c('pins_a', 326, -8); lab(334); lab(350); c(BI, 300, -24, 3.0, .5, .9); c('rain', 366, -9, 2.4, 1.2, .8)
# 390-510 brown water: rain on leaves, the muddy stream, then low, under water
c('rain', 384, -5, 3.0, .5, .8); c('mud', 404, -6, 3.4, .4, .7); head(424); c('rain_in', 462, -6, 2.2, .5, .8)
# 510-750 the lake cut open: almost still water; a tick for every year from 1958 to 1988; 34 % lands and stands alone
c('under', 500, -8, 8.3, .6, .8); c('ring', 512, -17); c('years', 580, -5); c('p34', 674, -6); lab(690); lab(698)
# 750-840 the boats of 2012; a short pause; "Wajah?"; the mud climbs
c('photo.wav', 747, -11); c('lap_long', 748, -8, 1.8, .3, .6); head(754); c('mudrise', 795, -8); c('mud', 798, -9, 2.0, .4, .8)
# 840-1200 the small dam: a trickle and soft grit; the dial; the mud settles; clearer water goes on
c('falls_loop', 846, -15, 11.4, .8, 1.0); lab(864); c('dial', 928, -7); c('settle', 1026, -7, 4.0, .5, 1.2); head(1040); lab(1060); head(1136, 'b'); lab(1158); c('lap_long', 1130, -10, 3.0, .8, .8)
# 1200-1380 the number comes up over the lake in 3D; the camera rises, the area lights up, 190 marks; then the real pictures with three pins
wh(1194, -25); c('num190', 1204, -7); c('plate', 1244, -9); c('lap_long', 1196, -8, 2.6, .5, .9); lab(1210); c('area_b', 1236, -6); c('count', 1262, -6); lab(1290); lab(1282); c(WI, 1240, 1, 3.6, .8, 1.0); wh(1330, -25); c('pins_b', 1344, -8); lab(1350)
# 1380-1620 the deer drinks, a few birds; the lake with its birds, one ring on the water
c('deer', 1378, -5, 6.4, .6, .9); c(BI, 1386, -23, 6.0, .6, 1.0); head(1406, 'b'); head(1503, 'c'); c('photo.wav', 1556, -12); c('geese_far', 1558, -4, 2.2, .3, .7); c('ring', 1590, -9); c('lap_long', 1556, -8, 9.8, .6, 1.2)
# 1620-1842 map E4: back to the lake; the eyes look at the hills, nine pins run from the far hills to the lake; the question
wh(1612, -26); c('area_c', 1626, -7); c('boat', 1634, -11); lab(1650); c('eyes', 1660, -9); c('look', 1674, -10); head(1672, 'b'); c('pins_c', 1676, -8); lab(1708); c(BI, 1700, -26, 3.4, .5, .9); c(PO, 1762, -20); c('type', 1765, -6)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{f}', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def layer():
    sm = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); y = np.zeros((67 * SR, 2)); t = np.arange(len(y)) / SR; g = np.zeros(len(y)); P = []
    for q in A:
        x = rd(q['file'])[:int(q.get('dur', 99) * SR)] * 10 ** (q['gain'] / 20); u = np.arange(len(x)) / SR; x *= (sm(u / q.get('fade_in', .003)) * sm((len(x) / SR - u) / q.get('fade_out', .05)))[:, None]; i = int(q['at'] * SR); y[i:i + len(x)] += x[:len(y) - i]
    for w in json.load(open(f'{D}/words.json')):
        if P and w['s'] - P[-1][1] < .4: P[-1][1] = w['e']
        else: P.append([w['s'], w['e']])
    for a, b in P: g = np.maximum(g, sm((t - max(0, a - .14)) / .15) * sm((b + .42 - t) / .34))          # the first word comes at once: the water of the last frames steps back only under it
    y *= 10 ** (-DUCK * g / 20)[:, None]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', f'{D}/sfx_ambience.mp3'], input=np.clip(y, -1, 1).astype(np.float32).tobytes(), check=True); print(len(A), 'nature sounds in one layer, peak %.1f dB' % (20 * np.log10(np.abs(y).max())))
layer(); L.append({'file': 'sfx_ambience.mp3', 'at': 0, 'gain': 0}); STORY = [dict(q) for q in L]
pre = lambda at: {'file': 'sfx_wave_pre.wav', 'at': at, 'gain': 0}; STORY.append(pre(61.4))      # the 62 s version ends on the wave of mud that begins: frame 0 goes on with the same recording
# 1842-2010 the follow card: the sign falls in, three icons, a finger taps on "follow", drops of water fly
c('plate_left.wav', 1843, -10); c('plate_right.wav', 1852, -12); c(PO, 1859, -18); c('trio.wav', 1866, -8); c('sign_click.mp3', 1954, -7); c('chime.mp3', 1955, -19, 1.2, None, .3); c('splash', 1955, -9); c('hops.wav', 1955, -9); wh(1975, -25); L.append(pre(66.4))
def out(name, T, S, fo, music):                            # 'until' (read by master_v1.py): the voice file goes on with the follow line at 61.65 s, the 62 s version must not start it
    C = {'length': T, 'lufs': -14, 'voice': {'file': 'voice.wav', 'gain': 0, **({'until': 61.5} if T < 64 else {})}, **({'bed': {'file': 'bed_v1_ducked.mp3', 'gain': -5, 'duck': False, 'fade_out': fo}} if music else {}), 'sfx': sorted(S, key=lambda q: q['at'])}; json.dump(C, open(f'{D}/{name}.json', 'w'), indent=1); print(name, len(S), 'effects', 'with the music proposal' if music else 'no music')
for m, x in ((True, ''), (False, '_nomusic')): out('cues_v1' + x, 67.0, L, .3, m); out('cues_v1_62' + x, 62.0, STORY, .75, m)
