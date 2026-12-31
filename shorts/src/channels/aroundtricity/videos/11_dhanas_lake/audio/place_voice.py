#!/usr/bin/env python3
"""One natural take (voice_rudra_v1f, speed 1.14) and three lines with their own takes, the same voice: the fish line (voice_line8b: written again after the laboratory report of 2019 was found, facts.md), the second secret (voice_secret_b, read between its two neighbours so that the tone fits) and the
last call (voice_call_a, speed 1.12), both asked for by the owner on 2026-12-31. No word changed, stretched or cut: every part between two breaths is moved to the picture it belongs to; only silences differ.
python3 audio/place_voice.py -> audio/voice.wav (60 s: the story without its last 12 frames, the follow scene, the first picture again), audio/words.json (the story), audio/words_call.json, captions.json (the story), captions_call.json, captions.srt (everything), captions_story.srt, and a table of words in frames"""
import json, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); TAKE, FOLLOW, LEN, CARD, T_FOLLOW = 'voice_rudra_v1f', 'voice_call_a', 60.0, 1628 / 30, 1648 / 30; X = 140 / 30      # X: everything behind the second secret comes 140 frames later than in the first draft
OWN = {3: 'voice_secret_b', 8: 'voice_line8b'}                                                      # lines with their own take
# (line, first word of the part, second in the reel). A part starts at a breath of the take. Picture beats in brackets (frames / 30)
AT = [(0, 0, .10), (0, 5, 1.76),                                 # the plant in the mist; the question
      (1, 0, 3.00), (1, 2, 3.82),                                # the camera shoots up 66-114, the real satellite map from 114
      (2, 0, 5.50), (2, 2, 6.32),                                # the hint: the fish 163-244
      (3, 0, 248 / 30),                                           # the second secret: the town 260-320, the lock falls while he says "band hai" and snaps shut in the breath after it, 334
      (4, 0, 8.25 + X), (5, 0, 9.62 + X), (6, 0, 11.85 + X), (7, 0, 15.08 + X),      # the dive to the lake 384, the plant in daylight, 500 kilowatt, the fountains
      (8, 0, 17.867 + X), (8, 2, 18.667 + X), (8, 4, 19.90 + X), (8, 11, 22.133 + X), (8, 12, 22.633 + X),      # the first hint is paid off: 200 fish, 2019. The reason: oxygen
      (9, 0, 23.70 + X),                                          # the fountains mix air into the water
      (10, 0, 26.00 + X), (10, 3, 27.06 + X), (10, 6, 28.22 + X),  # hook 2 (picture 912): made here ... the bill four kilometres away
      (11, 0, 30.80 + X), (11, 7, 32.47 + X),                     # no wire of its own. How?
      (12, 0, 33.45 + X), (13, 0, 35.00 + X), (14, 0, 38.35 + X), (15, 0, 40.37 + X),
      (16, 0, 42.85 + X), (17, 0, 45.85 + X), (18, 0, 47.25 + X), (18, 1, 48.15 + X)]      # the second secret is out; "UFO? Ya helipad?"
LEVEL = 'acompressor=threshold=0.05:ratio=2:attack=6:release=140:knee=6:makeup=2.6'      # a light 2:1 levelling: the quiet ends of the sentences stay clear on a phone; the loudness stays the same
L = [l.rstrip('\n').split('|') for l in open(f'{H}/script_pairs.txt', encoding='utf-8') if l.strip() and l[0] != '#']
def silences(f):
    q = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'silencedetect=noise=-38dB:d=0.08', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st, en = [list(map(float, re.findall(rf'silence_{w}: ([\d.]+)', q))) for w in ('start', 'end')]; return list(zip(st, en + [1e9]))
def times(take, spoken):                                          # (start, end) of every spoken word, trimmed to the sound itself
    A = json.load(open(f'{H}/alignment_{take}.json')); ch, S, E = ''.join(A['characters']), A['character_start_times_seconds'], A['character_end_times_seconds']; SIL, i, out = silences(f'{H}/{take}.mp3'), 0, []
    for line in spoken:
        T = []
        for tok in line.split(' '):
            a = b = None
            for t in tok.split('_'):
                i = ch.index(t, i); s, e = S[i], E[i + len(t) - 1]; i += len(t)
                s = next((y - 0.02 for x, y in SIL if x - 0.02 <= s < y < e), s); e = next((max(s + 0.08, x + 0.04) for x, y in SIL if s < x < e <= y + 0.06), e); a = s if a is None else a; b = e
            T.append((a, b))
        out.append(T)
    return out
CAPS = [[[r.split() for r in c.split(' / ')] for c in rom.split(' // ')] for _, rom, _ in L]
MAIN = [n for n in range(len(L)) if n not in OWN]; SRC = {n: TAKE for n in MAIN} | OWN; T = [None] * len(L)
# the main take says every line in order; a replaced line is skipped by its neighbours' search (its words are not looked for)
for n, w in zip(MAIN, times(TAKE, [L[n][2] for n in MAIN])): T[n] = w
for n, take in OWN.items(): T[n] = times(take, [L[n][2]])[0]
for n, k, _ in AT:                                               # inside a line a part may begin only where the reader breathes: after a mark, or after a pause of at least .1 s in the take
    q = L[n][2].split(' '); assert k == 0 or q[k - 1][-1] in ',।?!' or T[n][k][0] - T[n][k - 1][1] >= .1, f'the cut before "{q[k]}" tears a phrase apart: … {q[k - 1]} | {q[k]} …'
placed, parts, C, words = {}, [], [], []                          # parts: (source, from, to, at)
for i, (n, k, at) in enumerate(AT):
    end = AT[i + 1][1] if i + 1 < len(AT) and AT[i + 1][0] == n else len(T[n]); W = T[n][k:end]; same = [w for m in range(len(L)) if SRC[m] == SRC[n] for w in T[m]]; q = same.index(W[0]); before = same[q - 1][1] if q else 0; z = same.index(W[-1]); after = same[z + 1][0] if z + 1 < len(same) else W[-1][1] + 1
    room = AT[i + 1][2] - .06 - (at + W[-1][1] - W[0][0]) if i + 1 < len(AT) else 1; assert room >= .02, f'{L[n][1][:30]}: no room before the next part ({room:.2f} s)'
    pre, post = min(.06, max(0, (W[0][0] - before) / 2)), min(.16, room, max(0, (after - W[-1][1]) / 2)); parts.append((SRC[n], W[0][0] - pre, W[-1][1] + post, at - pre))
    for j, (a, b) in enumerate(W): placed[(n, k + j)] = (round(a - W[0][0] + at, 3), round(b - W[0][0] + at, 3))
for (_, a, b, at), (_, _, _, nx) in zip(parts, parts[1:]): assert at + b - a <= nx + .02, f'the part at {at:.2f} runs into the next one ({at + b - a:.2f} > {nx:.2f})'
for n, cc in enumerate(CAPS):
    k = 0; assert sum(len(r) for c in cc for r in c) == len(T[n]), cc
    for c in cc:
        R = []
        for r in c: R.append([{'w': w, 's': placed[(n, k + j)][0], 'e': placed[(n, k + j)][1]} for j, w in enumerate(r)]); k += len(r)
        C.append({'s': R[0][0]['s'], 'e': R[-1][-1]['e'], 'rows': R}); words += [w for r in R for w in r]
for n, c in enumerate(C): c['s'] = round(max(0, c['s'] - .06, C[n - 1]['rows'][-1][-1]['e'] if n else 0), 3)
for n, c in enumerate(C): c['e'] = round(min(c['e'] + .6, C[n + 1]['s'] if n + 1 < len(C) else CARD), 3)
C[-1]['e'] = round(CARD - .1, 3)                              # the last question stays until the follow scene
json.dump(words, open(f'{H}/words.json', 'w'), ensure_ascii=False, indent=0); json.dump(C, open(f'{H}/../captions.json', 'w'), ensure_ascii=False, indent=0)
ts = lambda x: f'{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(round(x % 1 * 1000)) % 1000:03}'
def srt(name, C): open(f'{H}/../{name}', 'w', encoding='utf-8').write('\n'.join(f"{i + 1}\n{ts(c['s'])} --> {ts(c['e'])}\n" + '\n'.join(' '.join(w['w'] for w in r) for r in c['rows']) + '\n' for i, c in enumerate(C)))
# the last call, spoken by the voice while the fish press the buttons (blender/build_follow.py): shown only in the version with the follow scene
CALL = [('Machhliyon ne follow bhi / kar liya, // aur subscribe bhi… // ab aapki baari!', 'मछलियों ने follow भी कर लिया, और subscribe भी… अब आपकी बारी!')]
W = times(FOLLOW, [CALL[0][1]])[0]; a0 = W[0][0]; parts.append((FOLLOW, max(0, a0 - .05), W[-1][1] + .15, T_FOLLOW - min(.05, a0))); K, k = [], 0
for c in CALL[0][0].split(' // '):
    R = []
    for r in c.split(' / '): r = r.split(); R.append([{'w': w, 's': round(W[k + j][0] - a0 + T_FOLLOW, 3), 'e': round(W[k + j][1] - a0 + T_FOLLOW, 3)} for j, w in enumerate(r)]); k += len(r)
    K.append({'s': round(R[0][0]['s'] - .06, 3), 'e': R[-1][-1]['e'], 'rows': R})
assert k == len(W)
for n, c in enumerate(K): c['e'] = round(min(c['e'] + .6, K[n + 1]['s'] if n + 1 < len(K) else CARD + 140 / 30), 3)
json.dump([w for c in K for r in c['rows'] for w in r], open(f'{H}/words_call.json', 'w'), ensure_ascii=False, indent=0); json.dump(K, open(f'{H}/../captions_call.json', 'w'), ensure_ascii=False, indent=0); srt('captions_story.srt', C); srt('captions.srt', C + K)
LIFT = [(323, 329, 3.5), (372, 379, 4.0), (1708, 1715, 2.0)]                      # three last words that trail off ("hai…", "mein!", "bhi…"), lifted by a few dB (from, to in frames, dB; soft edges of 2 frames)
lift = "asetnsamples=n=64,volume=volume='1" + ''.join(f"+{10 ** (d / 20) - 1:.4f}*clip((t-{a / 30:.4f})*15,0,1)*clip(({b / 30:.4f}-t)*15,0,1)" for a, b, d in LIFT) + "':eval=frame"
IN = list(dict.fromkeys(p[0] for p in parts))
fl = [f"[{IN.index(s)}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.010,afade=t=out:st={b - a - 0.03:.3f}:d=0.03,adelay={round(x * 1000)}[p{i}]" for i, (s, a, b, x) in enumerate(parts)]
fl.append(''.join(f'[p{i}]' for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,{LEVEL},{lift},aresample=48000:resampler=soxr,apad=whole_dur={LEN},atrim=0:{LEN}[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + [x for s in IN for x in ('-i', f'{H}/{s}.mp3')] + ['-filter_complex', ';'.join(fl), '-map', '[o]', '-ar', '48000', '-ac', '1', f'{H}/voice.wav'], check=True)
print('the call, in card frames: ' + ' '.join(f"{w['w']}@{(w['s'] - CARD) * 30:.0f}" for c in K for r in c['rows'] for w in r) + f", ends {(K[-1]['rows'][-1][-1]['e'] - CARD) * 30:.0f}")
for n, c in enumerate(C): w = [x for r in c['rows'] for x in r]; g = C[n + 1]['rows'][0][0]['s'] - w[-1]['e'] if n + 1 < len(C) else 0; print(f"{w[0]['s']:6.2f}-{w[-1]['e']:5.2f} then {g:4.2f}  " + ' '.join(f"{x['w']}@{x['s'] * 30:.0f}" for x in w))
