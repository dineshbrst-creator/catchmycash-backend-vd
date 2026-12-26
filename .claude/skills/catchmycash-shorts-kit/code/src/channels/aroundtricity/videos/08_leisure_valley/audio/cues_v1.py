# cues_v1.py -> cues_v1.json (63 s, with the follow card), cues_v1_58.json (the exact 58 s story) and the same two without music (_nomusic): every sound by its reel frame (30 fps)
# Effects: the channel's earlier reels + sounds_v1.py (made in code for these pictures). Music: score_v1.py, a PROPOSAL until the owner says yes.
import json, os
D = os.path.dirname(os.path.abspath(__file__)); L = []
def c(file, f, gain, dur=None, fi=None, fo=None):
    q = {'file': f'sfx_{file}', 'at': round(max(0, f) / 30, 3), 'gain': gain}
    if dur: q['dur'] = dur
    if fi: q['fade_in'] = fi
    if fo: q['fade_out'] = fo
    L.append(q)
PO, CK, WH, WI, BI, HIT, LE, FL = 'pop_soft.mp3', 'sign_click.mp3', 'whoosh_soft.mp3', 'wind.mp3', 'birds.mp3', 'hit_soft.mp3', 'leaves.mp3', 'flow.mp3'; wh = lambda f, g=-24: c(WH, f, g, 1.2, None, .4)
# the hook: the city opens like a lid and light comes out; "Ruko!": it runs down like a tape and falls shut; the sign and its lamp; a gap with steps and birds below; the flight to the Rose Garden
c('lid.wav', 0, -3.5); c('slam.wav', 117, -5); c('hint.wav', 139, -13); c('gap.wav', 150, -17); c('steps.wav', 155, -5); c(BI, 156, -26, 3.0, .5, .6); c('dive.wav', 212, -14)
# three gardens from above: the stand lands, flies up and docks beside the name
for s, land, fly, dock, nm in ((240, 243, 267, 281, 'rose'), (330, 330, 337, 349, 'bridge'), (420, 423, 444, 458, 'flowers')): c(f'land_{nm}.wav', land, -13); c('swish.wav', fly, -23); c('dock.wav', dock, -9)
wh(329, -27); wh(419, -27); c(BI, 246, -26, 5.2, .6, .9); c(BI, 392, -26, 4.4, .9, .9); c(WI, 250, 2, 5.6, .8, 1.2); c(WI, 384, 2, 5.4, 1.2, 1.2)          # birds and a little air under the maps, so that no pause is dead
# the climb, the green strip, eight kilometres, the name, the frame round the land
c('climb.wav', 512, -9); c('strip.wav', 588, -9); c('km.wav', 624, -11); c('shimmer.mp3', 670, -26, 1.6, .05, .7); c('frame.wav', 696, -7); wh(717, -20); c(HIT, 721, -18)
# the model: the city sinks, block by block; wind over the empty land; the valley
c(WI, 726, 2, 3.4, .5, 1.0); c('city_out.wav', 836, -11); c(WI, 880, 5, 2.6, .8, .8); c(BI, 884, -29, 2.2, .5, .6); c('ghaati.wav', 903, -9)
# rain, and the soil goes
c('thunder.mp3', 948, -23, 2.6, .05, 1.0); c('rain_heavy.mp3', 948, -27, 4.0, .6, .8); c(FL, 966, -25, 3.3, .5, .6); c('rain_little.mp3', 1050, -24, 2.2, .3, .7); c('soil.wav', 1056, -10); c(BI, 1102, -25, 1.5, .4, .4)
# the portrait is laid down and taken away; the city comes back
c('photo.wav', 1137, -11); c('swish.wav', 1199, -21); c('city_in.wav', 1212, -12); c(BI, 1236, -29, 2.6, .5, .8); c('twist.wav', 1274, -19); wh(1294, -24)
# Sector 1; the question among flowers; Sector 3; Sector 53
c('shimmer.mp3', 1322, -27, 1.6, .1, .7); c('coin1.wav', 1359, -10); c('petals_b.wav', 1419, -12); c(LE, 1420, -19, 1.1, .1, .4); c('petals_b.wav', 1491, -13); c('coin3.wav', 1512, -10); c(FL, 1524, -27, 3.8, .4, .8); wh(1582, -23); c('coin53.wav', 1628, -9)
# the question for the viewer
c(BI, 1662, -25, 2.3, .3, .3); c(PO, 1673, -22); c('type.wav', 1679, -5); c('petals_a.wav', 1716, -13)
STORY = [dict(q) for q in L]
for q in STORY:                                               # the 58 s version ends at 58.0 s, on the lid that begins to open (the sound goes on at frame 0)
    if q['at'] < 58 and q['file'].startswith('sfx_petals_a') and q['at'] > 50: q['dur'] = .78; q['fade_out'] = .25
pre = {'file': 'sfx_lid_pre.wav', 'at': 57.6, 'gain': -3.5}; STORY.append(pre)
# the follow card: the sign falls in, the three stands, a finger taps on "follow"
c('plate_left.wav', 1737, -10); c('plate_right.wav', 1746, -12); c(PO, 1753, -18); c('trio.wav', 1756, -8); c(CK, 1840, -7); c('chime.mp3', 1841, -19, 1.2, None, .3); c('hops.wav', 1841, -8); wh(1864, -25); L.append({**pre, 'at': 62.6})
def out(name, T, S, fo, music):                            # 'until' (read by master_v1.py): the voice file goes on with the follow line at 57.85 s, the 58 s version must not start it
    C = {'length': T, 'lufs': -14, 'voice': {'file': 'voice.wav', 'gain': 0, **({'until': 57.8} if T < 60 else {})}, **({'bed': {'file': 'bed_v1_ducked.mp3', 'gain': -5, 'duck': False, 'fade_out': fo}} if music else {}), 'sfx': sorted(S, key=lambda q: q['at'])}; json.dump(C, open(f'{D}/{name}.json', 'w'), indent=1); print(name, len(S), 'effects', 'with the music proposal' if music else 'no music')
for m, x in ((True, ''), (False, '_nomusic')): out('cues_v1' + x, 63.0, L, .3, m); out('cues_v1_58' + x, 58.0, STORY, .75, m)
