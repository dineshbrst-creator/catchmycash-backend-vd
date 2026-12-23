# cues_v1.py -> cues_v1.json (61 s, with the follow card) and cues_v1_56.json (the exact 56 s story): every sound by its reel frame (30 fps)
import json, os
D = os.path.dirname(os.path.abspath(__file__)); L = []
def c(file, f, gain, dur=None, fi=None, fo=None):
    q = {'file': f'sfx_{file}', 'at': round(f / 30, 3), 'gain': gain}
    if dur: q['dur'] = dur
    if fi: q['fade_in'] = fi
    if fo: q['fade_out'] = fo
    L.append(q)
DA, DB, DC = 'drop_a.wav', 'drop_b.wav', 'drop_c.wav'; PO, CK, WH, WI, BI, HIT, SW, TI = 'pop_soft.mp3', 'sign_click.mp3', 'whoosh_soft.mp3', 'wind.mp3', 'birds.mp3', 'hit_soft.mp3', 'swish.wav', 'tick.mp3'
wh = lambda f, g=-24: c(WH, f, g, 1.2, None, .4)
# 01 the question
c(HIT, 1, -15); c(WI, 0, 6, 5.9, .05, .8); wh(4, -25); [c(PO, 12 + 5 * i, -26) for i in range(3)]; wh(86, -25); c(DA, 150, -9); c(DB, 158, -10); c(PO, 168, -19); c(SW, 164, -22)
# the ridge and the photos
c(SW, 179, -13); wh(180, -24); c(BI, 194, -20, 2.9, .3, .6); c(CK, 200, -22); c(CK, 258, -17); c('thunder.mp3', 274, -9, 1.75, .1, .8); c(WI, 274, 9, 1.7, .3, .7); wh(288, -21)
# 02 two lakes by name, then to the right
c(DA, 313, -10); c(DB, 328, -11); wh(364, -23); c(WI, 366, 5, 2.4, .5, .7); [c(PO, 413 + 6 * i, -26) for i in range(3)]; c('shimmer.mp3', 434, -29, 1.3, .1, .6); c(DC, 435, -15)
# 03 the eye finds the water; the name
wh(452, -26); c(WI, 452, 3, 3.3, .5, 1.2); [c(TI, 545 + 3 * i, -34, .12, None, .05) for i in range(3)]; c(HIT, 577, -15); c('shimmer.mp3', 577, -25, 1.6, None, .6); c(DA, 579, -13); c(DB, 590, -21); c(BI, 590, -26, 1.9, .4, .5)
# the painting, the ripple
c('pond.mp3', 598, -3, 1.9, .15, .5); c(DB, 604, -13); c(DB, 620, -17); c(DC, 636, -18)
# rain on the pond: the first ring, a bed of rain, the drops that fall near the camera, then the rivulets
c(DA, 645, -10); c('rain_pond.mp3', 648, -2, 5.9, .6, .35)
for f, g, k in ((657.8, -17, DB), (681.2, -17, DC), (692.2, -25, DA), (715.6, -18, DC), (725.2, -18, DB), (734, -17, DC), (744.8, -18, DA), (753.7, -19, DC), (765.2, -20, DB), (782.4, -26, DC), (795.5, -18, DB), (806.2, -20, DC)): c(k, f, g)
c('flow.mp3', 736, -8, 3.0, .5, .4)
# 2023: the digger, cut dead at 35.1 s
c('digger.mp3', 825, -11); [c('squelch.mp3', b + 9, g) for b, g in ((868, -21), (916, -25), (964, -21))]; c(CK, 827, -20); c(PO, 949, -20); c(PO, 1014, -20)
# into the mud, back in time, the corer
c('mud.mp3', 1053, -11); c(HIT, 1080, -18); c('rewind.wav', 1160, -9); c('corer_in.mp3', 1177, -8); c('squelch.mp3', 1231, -24); c('corer_out.mp3', 1243, -8)
# one metre, and a pause
c('glass.wav', 1299, -11); c('tape.mp3', 1301, -13, .72, .03, .08); c(CK, 1323, -17)
# about 600 years: little rain, much rain
wh(1346, -25); c(HIT, 1406, -13); c('rain_little.mp3', 1474, 3, 1.38, .3, .15); c('rain_heavy.mp3', 1512, -7, .86, .08, .28); c('thunder.mp3', 1511, -15, 1.1, .05, .5)
# 04 how many have you seen?
wh(1531, -23); c(WI, 1534, 5, 4.6, .6, 1.2); [c(PO, 1560 + 4 * i, -24) for i in range(4)]; [c(TI, 1583 + 10 * i, -31, .12, None, .05) for i in range(4)]; c(DA, 1628, -12); c(DB, 1634, -13); c(DC, 1640, -14)
STORY = [q for q in L]
# the follow card
wh(1680, -21); c('plate_left.wav', 1688, -10); c('plate_right.wav', 1697, -12); c(PO, 1705, -18); c(CK, 1787, -7); c('chime.mp3', 1788, -19, 1.2, None, .3); c(DA, 1788, -13); c(DC, 1792, -17); c(DB, 1797, -21)
def out(name, T, S, fo): json.dump({'length': T, 'lufs': -14, 'voice': {'file': 'voice.wav', 'gain': 0}, 'bed': {'file': 'bed_v1_ducked.mp3', 'gain': -5, 'duck': False, 'fade_out': fo}, 'sfx': [{'file': 'notes_v1.mp3', 'at': 0, 'gain': -4}] + sorted(S, key=lambda q: q['at'])}, open(f'{D}/{name}.json', 'w'), indent=1); print(name, len(S), 'effects')
out('cues_v1', 61.0, L, .3); out('cues_v1_56', 56.0, STORY, .9)
