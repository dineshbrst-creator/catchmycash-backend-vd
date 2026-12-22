# cues_v3.py -> cues_v3.json: v3's sound effects, by frame of the reel (30 fps)
import json, os
D = os.path.dirname(os.path.abspath(__file__)); L = []
def c(file, f, gain, dur=None, fi=None, fo=None):
    q = {'file': f'sfx_{file}', 'at': round(f / 30, 3), 'gain': gain}
    if dur: q['dur'] = dur
    if fi: q['fade_in'] = fi
    if fo: q['fade_out'] = fo
    L.append(q)
PL, PR, CK, WH, PO, LV, BI, WI = 'plate_left.wav', 'plate_right.wav', 'sign_click.mp3', 'whoosh_soft.mp3', 'pop_soft.mp3', 'leaves.mp3', 'birds.mp3', 'wind.mp3'
wh = lambda f, g=-25: c(WH, f, g, 1.2, None, .4)
# opening
c(BI, 0, -22, 1.8, .15, .5); c(PL, 5, -14); wh(36, -23); [c(CK, 58 + i * 8, -18 + (i == 0)) for i in range(5)]; c(CK, 108, -12); c(CK, 132, -12); c(CK, 150, -11); c(LV, 150, -5, 1.2, .1, .4)
wh(186); c(PO, 293, -18); c(PO, 309, -18); wh(346, -23); c(LV, 350, -7, 2.2, .3, .6); c(PR, 446, -13); c(PO, 468, -20)
# 01, 02
c(PL, 518, -13); c(CK, 526, -12); c(PR, 578, -12); wh(638); c(LV, 640, -4, 1.9, .2, .5); c(PO, 642, -21); c(PL, 700, -14); c(CK, 711, -13); c(PR, 785, -12); wh(822); c(WI, 828, 2, 1.8, .4, .5)
# 03
c(PL, 883, -14); c(CK, 888, -15); c(CK, 904, -16); [c(PO, 924 + i * 5, -25) for i in range(4)]; c(PR, 957, -12); c(PO, 965, -22); wh(996); [c(PO, 1017 + i * 5, -19 + (i == 4) * 2) for i in range(5)]; c(BI, 1066, -24, 2.6, .4, .7); c(PO, 1080, -21)
# 04, 05
c(PL, 1151, -13); c(CK, 1164, -13); c(PL, 1228, -11); c(LV, 1236, -8, 2.0, .3, .6); c(PO, 1262, -21); wh(1340, -21); c(BI, 1350, -23, 2.2, .4, .6)
c(PR, 1417, -14); c(CK, 1422, -13); c(CK, 1434, -16); c(PR, 1457, -12); c(LV, 1470, -6, 2.4, .3, .6); c(PO, 1558, -21); c('tape.mp3', 1575, -8, 1.45, .05, .12); c(CK, 1619, -9)
# 06, 07
c(PL, 1662, -14); c(CK, 1667, -16); c(CK, 1681, -17); wh(1700, -26); c(PL, 1760, -12); c('pod.mp3', 1812, -8); c(WI, 1836, 7, 2.6, .4, .7); c(PR, 1908, -14); c(CK, 1913, -16); c(CK, 1923, -17); wh(1926, -26); c(PR, 1962, -12); c('bloom.mp3', 2034, 11, 1.9, None, .5)
# 08
wh(2084, -22); c(PL, 2140, -13); c(CK, 2150, -14); c(PL, 2222, -12); c(LV, 2214, -8, 2.0, .3, .6); c(PO, 2272, -21); c(PR, 2333, -15); c('pond.mp3', 2380, -4, 2.5, .15, .6); c(PR, 2402, -12)
# the end
wh(2440, -23); [c(PO, 2447 + i * 4, -23) for i in range(4)]; c(PO, 2498, -19); wh(2486, -26)
# the follow card
wh(2544, -22); c(PL, 2553, -11); c(PR, 2562, -13); c(PO, 2570, -19); c(CK, 2659, -8); c('chime.mp3', 2660, -17, 1.2, None, .3); c(LV, 2661, -4, 1.1, .05, .4)
json.dump({'length': 90.0, 'lufs': -14, 'voice': {'file': 'voice_v3.wav', 'gain': 0}, 'bed': {'file': 'score_v3.mp3', 'gain': -5.5, 'duck': True, 'fade_out': 0.25}, 'sfx': sorted(L, key=lambda q: q['at'])}, open(f'{D}/cues_v3.json', 'w'), indent=1); print(len(L), 'effects')
