#!/usr/bin/env python3
"""One natural take (voice_rudra_v1e, speed 1.1), no word changed, stretched or cut: every part between two breaths is moved to the picture it belongs to; only silences differ.
python3 audio/place_voice.py -> audio/voice.wav (67 s; the first 62 s are the story, then the follow line), audio/words.json, captions.json, captions.srt, and a table of words in frames"""
import json, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); TAKE, FOLLOW, LEN, CARD, T_FOLLOW = 'voice_rudra_v1e', 'voice_follow', 67.0, 61.4, 61.65
OWN = {}                                                      # lines with their own take
# (line, first word of the part, second in the reel). A part starts at a breath of the take. Picture beats in brackets (frames / 30)
AT = [(0, 0, .06), (0, 2, 1.12), (1, 0, 4.85),                   # the dam made of the number 190; map E1 from 60: the lake, then the search over the forest
      (2, 0, 8.05), (3, 0, 10.15), (3, 2, 10.90),                # map E2 from 240: away from the boats, the water in the forest lights up
      (4, 0, 13.10),                                             # brown water 390
      (5, 0, 16.78), (6, 0, 19.42), (6, 4, 20.80), (6, 6, 22.25),  # the lake cut open 510: 1958 ... 1988, 34 % is left
      (7, 0, 25.12), (7, 1, 25.95),                              # the boats, 2012, 750
      (8, 0, 28.05), (9, 0, 31.00), (10, 0, 34.55), (10, 8, 37.40),   # the little dam cut open 840: the water slows down, the mud sinks, clearer water goes on to the lake (v3: the cut lies at the comma after "hai"; before, it tore "jaata | hai" apart)
      (11, 0, 40.15),                                           # map E3 1200: 190
      (12, 0, 46.15), (13, 0, 48.50), (13, 5, 50.20),            # the deer 1380, the birds 1560
      (14, 0, 54.10), (14, 5, 55.75), (15, 0, 58.75)]            # map E4 1620: back to the lake, the question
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
C[-1]['e'] = 61.4                                             # the last question stays until the camera falls back to the first picture
json.dump(words, open(f'{H}/words.json', 'w'), ensure_ascii=False, indent=0); json.dump(C, open(f'{H}/../captions.json', 'w'), ensure_ascii=False, indent=0)
ts = lambda x: f'{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(round(x % 1 * 1000)) % 1000:03}'
open(f'{H}/../captions.srt', 'w', encoding='utf-8').write('\n'.join(f"{i + 1}\n{ts(c['s'])} --> {ts(c['e'])}\n" + '\n'.join(' '.join(w['w'] for w in r) for r in c['rows']) + '\n' for i, c in enumerate(C)))
FL = ['और अपने ट्राई-सिटी के ऐसे ही interesting facts और updates', 'के लिए, follow करो!']; F = times(FOLLOW, FL); a0 = F[0][0][0]; parts.append((FOLLOW, max(0, a0 - .05), F[-1][-1][1] + .15, T_FOLLOW - min(.05, a0)))
IN = list(dict.fromkeys(p[0] for p in parts))
fl = [f"[{IN.index(s)}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.010,afade=t=out:st={b - a - 0.03:.3f}:d=0.03,adelay={round(x * 1000)}[p{i}]" for i, (s, a, b, x) in enumerate(parts)]
fl.append(''.join(f'[p{i}]' for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,{LEVEL},aresample=48000:resampler=soxr,apad=whole_dur={LEN},atrim=0:{LEN}[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + [x for s in IN for x in ('-i', f'{H}/{s}.mp3')] + ['-filter_complex', ';'.join(fl), '-map', '[o]', '-ar', '48000', '-ac', '1', f'{H}/voice.wav'], check=True)
fk = F[1][2][0] - a0 + T_FOLLOW; print(f"follow line {T_FOLLOW:.2f}-{F[-1][-1][1] - a0 + T_FOLLOW:.2f}, 'follow' at {fk:.2f} = frame {fk * 30:.0f} (card frame {(fk - CARD) * 30:.0f})")
for n, c in enumerate(C): w = [x for r in c['rows'] for x in r]; g = C[n + 1]['rows'][0][0]['s'] - w[-1]['e'] if n + 1 < len(C) else 0; print(f"{w[0]['s']:6.2f}-{w[-1]['e']:5.2f} then {g:4.2f}  " + ' '.join(f"{x['w']}@{x['s'] * 30:.0f}" for x in w))
