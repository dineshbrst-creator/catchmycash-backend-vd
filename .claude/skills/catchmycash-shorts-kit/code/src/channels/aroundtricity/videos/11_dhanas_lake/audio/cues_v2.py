# cues_v2.py -> cues_v2.json and cues_v2_nomusic.json (60 s with the follow scene): every sound by its reel frame (30 fps). The story alone (54.7 s) is cut out of the same sound (master_v2.py story).
# The second secret came in at frame 244 and is 140 frames long: the cues of the first draft keep their numbers and are moved by SHIFT.
# Effects: make_sfx.py (recorded by ElevenLabs' sound service), sounds_v1.py and sounds_v2.py (made in code for these pictures); the birds come from the channel's earlier reels. Music: score_v2.py, a PROPOSAL until the owner says yes.
# All nature sounds become ONE layer, sfx_ambience.mp3 (needs numpy, ffmpeg): it steps back DUCK dB under every phrase of the voice, so the lake is near in the pauses and never covers a word.
import json, os, subprocess
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); L = []; A = []; SR = 48000; DUCK = 15; LEN = 60.0; LATER = 140; SHIFT = [0]
NATURE = ('dawn_long', 'geese_far', 'under_long', 'high_wind', 'fountain_long', 'gasp.mp3', 'birds.mp3')
def c(file, f, gain, dur=None, fi=None, fo=None):
    q = {'file': f'sfx_{file}' if '.' in file else f'sfx_{file}.wav', 'at': round(max(0, f + SHIFT[0]) / 30, 3), 'gain': gain}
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
c('plunge_in', 161, -4); c('under_long', 163, -7.5, 7.42, .05, .08); c('hint', 169, -6.5); c('fish', 196, -4)
# 244-384 the second secret: "DOOSRA RAAZ?"; fourteen windows go on and a golden house; two chains; the padlock falls and snaps shut in the breath after "band hai"; the lights go out; light in the keyhole, a young rohu looks in; the lock flies up to the marks
c('ask2', 252, -7); c('windows', 284, -8); c('chains_', 304, -10.5); c('lock_falls', 322, -12); c('snap', 332, -3.5); c('dark', 334, -8); c('keyhole', 340, -9); c('young', 336, -8); word(347, -10); c('solved', 360, -17)
SHIFT[0] = LATER                                                  # ---- from here on the frame numbers are those of the first draft; the picture is 140 frames later
# 384-486 out of the water, the dive to the lake, its name; "Solar panel!"; the first mark gets its tick
c('out', 240, -5); c('dive', 243, -5); c('name', 249, -9); c('dawn_long', 286, -4, 5.2, .6, .8); c(BI, 290, -24, 4.6, .6, .9); c('answer', 322, -10); c('solved', 330, -11)
# 506-582 the meter spins up to 500; 582-676 late light, the three fountains
word(366, -14); c('meter', 372, -8); c('light1', 444, -7); c('dawn_long', 440, -6, 3.3, .5, .1); c('jets', 462, -9); c('fountain_long', 480, -4, 1.95, .5, .08); c('metres', 476, -9); word(480, -11)
# 676-912 under water: 200 fish at the surface, the last oxygen; then the drops of the fountains bring air
c('plunge_in', 534, -9); c('under_long', 536, -7.5, 5.5, .05, .1); c('gasp.mp3', 545, 3, 3.7, .2, .5); c('date', 555, -9); c('many', 611, -8); c('drain', 662, -13); word(673, -12); c('last', 698, -8); c('break_in', 704, -8.5); c('under_long', 705, -7, 2.35, .1, .08); c('fill', 712, -14); word(728, -12); c('solved', 758, -18)
# ---- hook 2. 912-1138 out of the water, on the real map
c('out', 768, -7); c('dawn_long', 772, -5, 1.9, .05, .8); c('swell', 771, -5); c('twist', 784, -9.5); c('bolt', 808, -6); lab(824); c('high_wind', 828, -4, 5.6, .8, .5)
c('bill_out', 848, -4); c('hops', 866, -7); c('far', 865, -5); c('land9', 909, -6); lab(913); c('cable', 923, -5); pop(932); c('snip_', 944, -5.5); c('how', 971, -7)
# 1138-1500 the panels are here; the credit is in the bill; fourteen buildings and one more
c('site', 996, -9); c('dawn_long', 998, -6, 12.0, .1, .5); c('light2', 1043, -7); c('bill_up', 1048, -8); c('credit', 1082, -9); c('seal', 1119, -9.5); c('bill_down', 1138, -9); c('fourteen', 1145, -8); c('golden', 1215, -9); lab(1240); c('light3', 1283, -7); word(1292, -11); c('fifteen', 1322, -8); c('unlock', 1222, -9)
# 1500-1628 back in the mist: what did you think it was? The two guesses come true for a moment
c('dawn_long', 1356, -4.5, 4.4, .4, .5); c('geese_far', 1364, -8, 3.0, .2, .8); word(1374, -11); c('type', 1381, -5); c('ufo_up', 1409, -8); c('ufo_word', 1415, -9); c('ufo_down', 1445, -9); c('heli_by', 1441, -7)
SHIFT[0] = 0
# ---- 1628-1788 follow and subscribe (card frame + 1628): down to the water, the sign bursts out, a tail slaps FOLLOW (1668), another one SUBSCRIBE (1698), a small rohu rings the bell (1718), the buttons turn back (1733), a wall of water (1774), then the first picture's morning again
c('swoop', 1628, -7); c('sign_up', 1634, -8); c('spouts', 1667, -8); c('tail_follow', 1647, -7.5); c('tail_sub', 1682, -9.5); c('ding', 1691, -8.5); c('your_turn', 1731, -8); c('last_splash', 1763, -7)
c('dawn_long', 1640, -9, 4.3, .5, .3); c('dawn_long', 1776, -3, .80, .3, .002)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{f}', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def layer():
    sm = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); y = np.zeros((int(LEN * SR), 2)); t = np.arange(len(y)) / SR; g = np.zeros(len(y)); P = []
    for q in A:
        x = rd(q['file'])[:int(q.get('dur', 99) * SR)] * 10 ** (q['gain'] / 20); u = np.arange(len(x)) / SR; x *= (sm(u / q.get('fade_in', .003)) * sm((len(x) / SR - u) / q.get('fade_out', .05)))[:, None]; i = int(q['at'] * SR); y[i:i + len(x)] += x[:len(y) - i]
    for w in json.load(open(f'{D}/words.json')) + json.load(open(f'{D}/words_call.json')):
        if P and w['s'] - P[-1][1] < .4: P[-1][1] = w['e']
        else: P.append([w['s'], w['e']])
    for a, b in P: g = np.maximum(g, sm((t - max(0, a - .14)) / .15) * sm((b + .42 - t) / .34))
    y *= 10 ** (-DUCK * g / 20)[:, None]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', f'{D}/sfx_ambience.mp3'], input=np.clip(y, -1, 1).astype(np.float32).tobytes(), check=True); print(len(A), 'nature sounds in one layer, peak %.1f dB' % (20 * np.log10(np.abs(y).max())))
layer(); L.append({'file': 'sfx_ambience.mp3', 'at': 0, 'gain': 0})
def out(name, music):
    C = {'length': LEN, 'lufs': -14, 'voice': {'file': 'voice.wav', 'gain': 0}, **({'bed': {'file': 'bed_v2_ducked.mp3', 'gain': -1, 'duck': False, 'fade_out': .3}} if music else {}), 'sfx': sorted(L, key=lambda q: q['at'])}; json.dump(C, open(f'{D}/{name}.json', 'w'), indent=1); print(name, len(L), 'effects', 'with the music proposal' if music else 'no music')
for m, x in ((True, ''), (False, '_nomusic')): out('cues_v2' + x, m)
