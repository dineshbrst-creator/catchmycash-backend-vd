# cues_v1.py -> cues_v1.json (55 s, with the follow card), cues_v1_50.json (the exact 50 s story) and the same two without music (_nomusic): every sound by its reel frame (30 fps)
# Effects: make_sfx.py (nature), sounds_v1.py (made in code for these pictures) and the channel's earlier reels. The kit's sound ideas (story/Voice_and_sound.md) are followed. Music: score_v1.py, a PROPOSAL until the owner says yes.
# All nature sounds become ONE layer, sfx_ambience.mp3 (needs numpy, ffmpeg): it steps back DUCK dB under every phrase of the voice, so water and rain are near in the pauses and never cover a word.
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); L = []; A = []; SR = 48000; DUCK = 12
NATURE = ('garden_loop', 'stream_long', 'river_long', 'rain', 'crowd_far', 'crowd_in', 'birds.mp3', 'wind.mp3')
def c(file, f, gain, dur=None, fi=None, fo=None):
    q = {'file': f'sfx_{file}' if '.' in file else f'sfx_{file}.wav', 'at': round(max(0, f) / 30, 3), 'gain': gain}
    if dur: q['dur'] = dur
    if fi: q['fade_in'] = fi
    if fo: q['fade_out'] = fo
    (A if file in NATURE else L).append(q)
PO, WH, WI, BI = 'pop_soft.mp3', 'whoosh_soft.mp3', 'wind.mp3', 'birds.mp3'; wh = lambda f, g=-24: c(WH, f, g, 1.2, None, .4); word = lambda f, g=-9: c('word', f, g); lab = lambda f: c('label', f, -4)
# 0-234 the garden after rain; the drop lets go (33) and falls; "Ruko!": time and every sound stand still (88); the hint: lamps in the drop, a crowd heard through water; the question mark; time runs again (213)
c('garden_loop', 0, -3, 2.95, None, .05); c('tear', 33, -10); c('fall', 34, -10); c('stop', 87, -7.5); c('hint', 120, -8); c('grow', 124, -8); c('lamps', 142, -9); c('crowd_in', 146, -4, 1.9, .5, .5); c('ask', 191, -8); wh(211, -22)
# 234-378 map E01: the drop lands on the garden (243), turns into the rose; two drops hop; rain; a glass is touched at the name
c('land_rose', 242, -7); c('turn', 254, -7); c('duo', 252, -8); c('rain', 286, -5, 2.3, .5, .7); c('ping', 340, -11); c(BI, 262, -26, 4.0, .6, .9)
# 378-480 the leaf, the fall, the splash (451), a golden thread
wh(372, -26); c('stream_long', 374, -4, 3.7, .5, .7); c('roll', 390, -7); c('splash_big', 449, -5); c('thread', 457, -8)
# 480-624 map E02: 36 (522), a jump, 53 (572), Mohali
wh(474, -24); c('land_36', 521, -7); lab(530); c('hop', 548, -9); c('land_53', 571, -7); lab(578); word(597); c(WI, 482, 1, 4.6, .6, .8)
# 624-774 map E03: the ring closes; it runs back like a clock; the name: a crowd, far away, no commentary
wh(618, -25); c('ring_in', 629, -7); c('land_oval', 635, -10); c('clock', 658, -7); c('name', 692, -10.4); c('crowd_far', 690, 1, 5.0, .25, 2.2)
# 774-894 evening beside the stadium: the stream passes and goes; the lamps; the question on the horizon
c('stream_long', 776, -5, 3.8, .4, 1.4); lab(786); c('lamps_out', 806, -8); c('ask_far', 852, -9)
# 894-1068 map E04: two fingers, out and out, the drop hops on
c('zoom', 894, -7); c('fingers', 896, -9); c('hops_far', 950, -8); lab(942); word(1018); c(WI, 900, 2, 5.8, .8, 1.2)
# 1068-1185 map E05: the wide river; the last drop shows what it is (1144)
wh(1060, -25); c('river_long', 1060, -4, 4.6, .8, 1.0); word(1084, -11); c('found', 1142, -7.5)
# 1185-1488 back over the land to the rose; the light runs, a knock for every 10 km; the number; the question
c('flight', 1184, -8); c('bloom_', 1250, -9); lab(1236); c('run', 1265, -8); lab(1296); lab(1304); c('seventy', 1312, -8); c('sink', 1386, -9); c(PO, 1392, -21); c('type', 1398, -6); c(WI, 1196, 0, 9.6, .8, 1.6)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{f}', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def layer():
    sm = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); y = np.zeros((55 * SR, 2)); t = np.arange(len(y)) / SR; g = np.zeros(len(y)); P = []
    for q in A:
        x = rd(q['file'])[:int(q.get('dur', 99) * SR)] * 10 ** (q['gain'] / 20); u = np.arange(len(x)) / SR; x *= (sm(u / q.get('fade_in', .003)) * sm((len(x) / SR - u) / q.get('fade_out', .05)))[:, None]; i = int(q['at'] * SR); y[i:i + len(x)] += x[:len(y) - i]
    for w in json.load(open(f'{D}/words.json')):
        if P and w['s'] - P[-1][1] < .4: P[-1][1] = w['e']
        else: P.append([w['s'], w['e']])
    for a, b in P: g = np.maximum(g, sm((t - max(0, a - .14)) / .15) * sm((b + .42 - t) / .34))          # the first word comes at once: the garden of the last frames steps back only under it
    y *= 10 ** (-DUCK * g / 20)[:, None]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', f'{D}/sfx_ambience.mp3'], input=np.clip(y, -1, 1).astype(np.float32).tobytes(), check=True); print(len(A), 'nature sounds in one layer, peak %.1f dB' % (20 * np.log10(np.abs(y).max())))
layer(); L.append({'file': 'sfx_ambience.mp3', 'at': 0, 'gain': 0}); STORY = [dict(q) for q in L]
pre = lambda at: {'file': 'sfx_garden_pre.wav', 'at': at, 'gain': -3}; STORY.append(pre(49.6))      # the 50 s version ends on the garden that begins: frame 0 goes on with the same recording
# 1488-1638 the follow card: the sign falls in, three drops, a finger taps on "follow", drops of water fly
c('plate_left', 1489, -10); c('plate_right', 1498, -12); c(PO, 1505, -18); c('trio', 1512, -8); c('sign_click.mp3', 1600, -7); c('chime.mp3', 1601, -19, 1.2, None, .3); c('splash_card', 1601, -9); c('hops', 1601, -9); wh(1621, -25); L.append(pre(54.6))
def out(name, T, S, fo, music):                            # 'until' (read by master_v1.py): the voice file goes on with the follow line at 49.86 s, the 50 s version must not start it
    C = {'length': T, 'lufs': -14, 'voice': {'file': 'voice.wav', 'gain': 0, **({'until': 49.6} if T < 52 else {})}, **({'bed': {'file': 'bed_v1_ducked.mp3', 'gain': -5, 'duck': False, 'fade_out': fo}} if music else {}), 'sfx': sorted(S, key=lambda q: q['at'])}; json.dump(C, open(f'{D}/{name}.json', 'w'), indent=1); print(name, len(S), 'effects', 'with the music proposal' if music else 'no music')
for m, x in ((True, ''), (False, '_nomusic')): out('cues_v1' + x, 55.0, L, .3, m); out('cues_v1_50' + x, 50.0, STORY, .6, m)
