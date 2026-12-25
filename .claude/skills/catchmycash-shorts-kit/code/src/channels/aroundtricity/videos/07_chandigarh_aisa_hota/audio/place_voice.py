#!/usr/bin/env python3
"""One natural take (voice_rudra_v1d, speed 1.1). No word is changed, stretched or cut: every part between two breaths is moved to the picture it belongs to; only silences differ.
python3 audio/place_voice.py -> audio/voice.wav (63 s; the first 57.6 s are the story, then the follow line), audio/words.json, captions.json, captions.srt, and a table of words against the beats of edit.ts"""
import json, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); TAKE, FOLLOW, LEN, CARD, T_FOLLOW = 'voice_rudra_v1d', 'voice_follow', 63.0, 57.6, 57.85
# (line, first word of the part, second in the reel). A part starts at a breath of the take. Picture beats in brackets (frames / 30)
AT = [(0, 0, .10), (0, 2, 1.45),                                  # "ye seedhi sadkein": the ring opens on the straight roads (43-52)
      (1, 0, 3.00),                                               # the road bends 100-125; the ride starts 155, on "toh raasta kuch aisa"
      (2, 0, 8.05), (2, 2, 8.97),
      (3, 0, 11.05),                                              # the names stand up at 366 and 404
      (4, 0, 15.62),                                              # the grid lifts off at 494, on "hata ke"
      (5, 0, 18.70), (6, 0, 21.05),                               # the kit's pause before "Pehchaana?" (630)
      (7, 0, 22.10), (8, 0, 25.05),
      (9, 0, 27.00), (9, 4, 28.33), (9, 6, 29.55), (9, 9, 30.82),  # park 806, homes 850, market 888, the word 930
      (10, 0, 32.70), (11, 0, 34.30), (12, 0, 37.05),             # the right lamp fades 1052-1100; the left one goes out at 1139, on "chhod"
      (13, 0, 39.50), (13, 11, 42.65),                            # the real grid lights up at 1276
      (14, 0, 44.50), (15, 0, 46.70), (15, 9, 49.64),             # pins at 1438 and 1492
      (16, 0, 52.50), (17, 0, 54.30), (17, 3, 55.12), (18, 0, 56.35)]  # A hops at 1630, B at 1656, the comment bar at 1690
SOFT = {10: -2, 11: -4, 12: -4}                                    # dB before the levelling below (half of it stays): "Use a quiet, respectful tone" for the two lamps
LEVEL = 'acompressor=threshold=0.05:ratio=2:attack=6:release=140:knee=6:makeup=2.6'      # a light 2:1 levelling: the quiet ends of the sentences stay clear on a phone (word levels: spread 4.9 -> 3.3 dB); the loudness stays the same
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
CAPS = [[[r.split() for r in c.split(' / ')] for c in rom.split(' // ')] for _, rom, _ in L]; T = times(TAKE, [s for _, _, s in L]); flat = [(n, k, *w) for n, W in enumerate(T) for k, w in enumerate(W)]
placed, parts, C, words = {}, [], [], []                          # parts: (source, from, to, at, gain dB)
for i, (n, k, at) in enumerate(AT):
    end = next((AT[j][1] for j in range(i + 1, i + 2) if j < len(AT) and AT[j][0] == n), len(T[n])); W = T[n][k:end]; q = flat.index((n, k, *T[n][k])); before = flat[q - 1][3] if q else 0; z = flat.index((n, end - 1, *T[n][end - 1])); after = flat[z + 1][2] if z + 1 < len(flat) else W[-1][1] + 1
    room = AT[i + 1][2] - .06 - (at + W[-1][1] - W[0][0]) if i + 1 < len(AT) else 1; assert room >= .02, f'{L[n][1][:30]}: no room before the next part ({room:.2f} s)'
    pre, post = min(.06, max(0, (W[0][0] - before) / 2)), min(.16, room, max(0, (after - W[-1][1]) / 2)); parts.append((0, W[0][0] - pre, W[-1][1] + post, at - pre, SOFT.get(n, 0)))
    for j, (a, b) in enumerate(W): placed[(n, k + j)] = (round(a - W[0][0] + at, 3), round(b - W[0][0] + at, 3))
for (_, a, b, at, _), (_, _, _, nx, _) in zip(parts, parts[1:]): assert at + b - a <= nx + .02, f'the part at {at:.2f} runs into the next one ({at + b - a:.2f} > {nx:.2f})'
for n, cc in enumerate(CAPS):
    k = 0; assert sum(len(r) for c in cc for r in c) == len(T[n]), cc
    for c in cc:
        R = []
        for r in c: R.append([{'w': w, 's': placed[(n, k + j)][0], 'e': placed[(n, k + j)][1]} for j, w in enumerate(r)]); k += len(r)
        C.append({'s': R[0][0]['s'], 'e': R[-1][-1]['e'], 'rows': R}); words += [w for r in R for w in r]
for n, c in enumerate(C): c['s'] = round(max(0, c['s'] - .06, C[n - 1]['rows'][-1][-1]['e'] if n else 0), 3)
for n, c in enumerate(C): c['e'] = round(min(c['e'] + .6, C[n + 1]['s'] if n + 1 < len(C) else CARD), 3)
json.dump(words, open(f'{H}/words.json', 'w'), ensure_ascii=False, indent=0); json.dump(C, open(f'{H}/../captions.json', 'w'), ensure_ascii=False, indent=0)
ts = lambda x: f'{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(round(x % 1 * 1000)) % 1000:03}'
open(f'{H}/../captions.srt', 'w', encoding='utf-8').write('\n'.join(f"{i + 1}\n{ts(c['s'])} --> {ts(c['e'])}\n" + '\n'.join(' '.join(w['w'] for w in r) for r in c['rows']) + '\n' for i, c in enumerate(C)))
FL = ['और अपने ट्राई-सिटी के ऐसे ही interesting facts और updates', 'के लिए, follow करो!']; F = times(FOLLOW, FL); a0 = F[0][0][0]; parts.append((1, max(0, a0 - .05), F[-1][-1][1] + .15, T_FOLLOW - min(.05, a0), 0))
fl = [f"[{s}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,volume={g}dB,afade=t=in:d=0.010,afade=t=out:st={b - a - 0.03:.3f}:d=0.03,adelay={round(x * 1000)}[p{i}]" for i, (s, a, b, x, g) in enumerate(parts)]
fl.append(''.join(f'[p{i}]' for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,{LEVEL},aresample=48000:resampler=soxr,apad=whole_dur={LEN},atrim=0:{LEN}[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/{TAKE}.mp3', '-i', f'{H}/{FOLLOW}.mp3', '-filter_complex', ';'.join(fl), '-map', '[o]', '-ar', '48000', '-ac', '1', f'{H}/voice.wav'], check=True)
fk = F[1][2][0] - a0 + T_FOLLOW; print(f"follow line {T_FOLLOW:.2f}-{F[-1][-1][1] - a0 + T_FOLLOW:.2f}, 'follow' at {fk:.2f} = frame {fk * 30:.0f} (card frame {(fk - CARD) * 30:.0f})")
for n, c in enumerate(C): w = [x for r in c['rows'] for x in r]; g = C[n + 1]['rows'][0][0]['s'] - w[-1]['e'] if n + 1 < len(C) else 0; print(f"{w[0]['s']:6.2f}-{w[-1]['e']:5.2f} then {g:4.2f}  " + ' '.join(f"{x['w']}@{x['s'] * 30:.0f}" for x in w))
