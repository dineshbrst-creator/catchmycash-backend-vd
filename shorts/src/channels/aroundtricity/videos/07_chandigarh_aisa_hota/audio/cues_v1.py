# cues_v1.py -> cues_v1.json (63 s, with the follow card), cues_v1_58.json (the exact 58 s story) and the same two without music (_nomusic): every sound by its reel frame (30 fps)
# Effects: the channel's earlier reels + sounds_v1.py (made in code for these scenes). Music: score_v1.py, a PROPOSAL until the owner says yes.
import json, os
D = os.path.dirname(os.path.abspath(__file__)); L = []
def c(file, f, gain, dur=None, fi=None, fo=None):
    q = {'file': f'sfx_{file}', 'at': round(f / 30, 3), 'gain': gain}
    if dur: q['dur'] = dur
    if fi: q['fade_in'] = fi
    if fo: q['fade_out'] = fo
    L.append(q)
PO, CK, WH, WI, BI, HIT = 'pop_soft.mp3', 'sign_click.mp3', 'whoosh_soft.mp3', 'wind.mp3', 'birds.mp3', 'hit_soft.mp3'; wh = lambda f, g=-24: c(WH, f, g, 1.2, None, .4)
# the real avenue from above; the ring opens into 3D; the dive; the bend (sounds_v1.py: the sound of a file starts at the frame in its comment)
c(HIT, 0, -15); c(WI, 0, 4, 5.0, .05, .8); wh(41, -20); c('shimmer.mp3', 43, -28, 1.3, .05, .7); c('bend.wav', 96, -13); c('shimmer.mp3', 118, -27, 1.5, .2, .6); c('leaves.mp3', 140, -13, 1.3, .15, .5); wh(140, -21)
# the golden road
c('ride.wav', 155, -5); c(BI, 158, -25, 2.8, .4, .5); c('cycle_bell.mp3', 226, -20)
# from above: 1 9 5 0
wh(240, -22); c('year.wav', 250, -9); c(BI, 246, -25, 2.6, .4, .8); c(WI, 262, 5, 2.2, .6, .5)
# the drafting table
wh(328, -24); c('compass.wav', 342, -11); c('letters.wav', 364, -11)
# the straight roads leave; the curves run; everything stops for "Pehchaana?"
wh(478, -23); c('lift.wav', 492, -13); c('curves.wav', 520, -10)
# the hand fan
c('fan.wav', 634, -5); c('flap.wav', 667, -14); c('flap.wav', 679, -16); c('swish.wav', 676, -21); c('shimmer.mp3', 662, -28, 1.6, None, .7)
# the neighbourhood: up from the table, park, homes, market, its name
wh(749, -23); c('block.wav', 784, -11); c('park.wav', 804, -7); c(BI, 806, -25, 3.6, .5, .8); c('bat.wav', 843, -12); c('homes.wav', 848, -9); c('shutter.wav', 886, -8); c(PO, 893, -23); c('word.wav', 928, -9)
# two lamps: their hum, and one quiet switch
c('hum.wav', 978, 0); c(PO, 981, -27); c('switch.wav', 1137, -9)
# 1951: the real map, the portrait leaves, the grid lights up
wh(1181, -23); c(CK, 1183, -24); wh(1268, -26); c('grid.wav', 1274, -8)
# the two plans
wh(1331, -24); wh(1368, -24); c(PO, 1389, -23); c('pin1.wav', 1442, -9); c('pin2.wav', 1496, -9)
# your choice
wh(1571, -24); c(PO, 1575, -23); c('hopA.wav', 1630, -8); c('hopB.wav', 1656, -8); c(PO, 1690, -20); c('type.wav', 1697, -6)
STORY = [q for q in L]; wh58 = [{'file': f'sfx_{WH}', 'at': round(1726 / 30, 3), 'gain': -25, 'dur': .42, 'fade_out': .2}]
# the follow card: the sign falls in, a finger taps on "follow"
wh(1728, -21); c('plate_left.wav', 1736, -10); c('plate_right.wav', 1745, -12); c(PO, 1753, -18); c(CK, 1840, -7); c('chime.mp3', 1841, -19, 1.2, None, .3); wh(1864, -25)
def out(name, T, S, fo, music):
    C = {'length': T, 'lufs': -14, 'voice': {'file': 'voice.wav', 'gain': 0}, **({'bed': {'file': 'bed_v1_ducked.mp3', 'gain': -5, 'duck': False, 'fade_out': fo}} if music else {}), 'sfx': ([{'file': 'notes_v1.mp3', 'at': 0, 'gain': -4}] if music else []) + sorted(S, key=lambda q: q['at'])}; json.dump(C, open(f'{D}/{name}.json', 'w'), indent=1); print(name, len(S), 'effects', 'with the music proposal' if music else 'no music')
for m, x in ((True, ''), (False, '_nomusic')): out('cues_v1' + x, 63.0, L, .3, m); out('cues_v1_58' + x, 58.0, STORY + wh58, .75, m)
