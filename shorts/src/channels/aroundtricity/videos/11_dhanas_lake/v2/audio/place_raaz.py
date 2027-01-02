#!/usr/bin/env python3
"""The voice of the short version "Raaz": one natural take (voice_raaz_b, Rudra), no word changed, stretched or cut. Every part between two breaths is moved to the picture it belongs to; only the silences get shorter.
python3 v2/audio/place_raaz.py -> v2/audio/voice_raaz.wav, words.json, v2/captions.json, captions.srt and a table of words in frames (30 fps)"""
import json, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); TAKE, LEN = 'voice_raaz_b', 35.2
# (line, first word of the part, second in the reel)
AT = [(0, 0, .17), (0, 5, 1.66), (0, 13, 3.82),                  # the sign, power cut, the unknown name, lightning on "bijli"
      (1, 0, 5.45), (1, 3, 6.36), (1, 9, 7.90),                  # not a dam, not a power house
      (2, 0, 9.33), (2, 2, 9.97),                                # then from where?
      (3, 0, 10.90), (3, 4, 12.14), (3, 7, 13.00),               # Google Earth 01: the dive to the lake, something is hidden in the middle
      (4, 0, 15.05), (4, 4, 16.17),                              # the fountains
      (5, 0, 17.85),                                             # fifteen houses at night
      (6, 0, 20.90), (6, 3, 22.10),                              # Google Earth 02: to Sector 9
      (7, 0, 24.93),                                             # so what is the secret?
      (8, 0, 26.15), (8, 4, 27.60), (8, 7, 28.95), (8, 9, 30.02),      # the answer
      (9, 0, 31.62), (9, 7, 33.46)]
LEVEL = 'acompressor=threshold=0.05:ratio=2:attack=6:release=140:knee=6:makeup=2.6'      # as in v1: the quiet ends of the sentences stay clear on a phone
L = [l.rstrip('\n').split('|') for l in open(f'{H}/script_raaz.txt', encoding='utf-8') if l.strip() and l[0] != '#']
def silences(f):
    q = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'silencedetect=noise=-38dB:d=0.06', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st, en = [list(map(float, re.findall(rf'silence_{w}: ([\d.]+)', q))) for w in ('start', 'end')]; return list(zip(st, en + [1e9]))
A = json.load(open(f'{H}/alignment_{TAKE}.json')); ch, S, E = ''.join(A['characters']), A['character_start_times_seconds'], A['character_end_times_seconds']; SIL, i, T = silences(f'{H}/{TAKE}.mp3'), 0, []
for _, _, line in L:                                             # start and end of every spoken word, trimmed to the sound itself
    R = []
    for tok in line.split(' '):
        a = b = None
        for t in tok.split('_'):
            i = ch.index(t, i); s, e = S[i], E[i + len(t) - 1]; i += len(t)
            s = next((y - .02 for x, y in SIL if x - .02 <= s < y < e), s); e = next((max(s + .08, x + .04) for x, y in SIL if s < x < e <= y + .06), e); a = s if a is None else a; b = e
        R.append((a, b))
    T.append(R)
for n, k, _ in AT: q = L[n][2].split(' '); assert k == 0 or q[k - 1][-1] in ',।?!…' or T[n][k][0] - T[n][k - 1][1] >= .1, f'the cut before "{q[k]}" tears a phrase apart'
flat = [w for r in T for w in r]; placed, parts = {}, []
for j, (n, k, at) in enumerate(AT):
    end = AT[j + 1][1] if j + 1 < len(AT) and AT[j + 1][0] == n else len(T[n]); W = T[n][k:end]; q = flat.index(W[0]); before = flat[q - 1][1] if q else 0; z = flat.index(W[-1]); after = flat[z + 1][0] if z + 1 < len(flat) else W[-1][1] + 1
    room = AT[j + 1][2] - .05 - (at + W[-1][1] - W[0][0]) if j + 1 < len(AT) else 1; assert room >= .02, f'{L[n][1][:40]} (part {k}): no room before the next part ({room:.2f} s)'
    pre, post = min(.06, max(0, (W[0][0] - before) / 2)), min(.18, room, max(0, (after - W[-1][1]) / 2)); parts.append((W[0][0] - pre, W[-1][1] + post, at - pre))
    for m, (a, b) in enumerate(W): placed[(n, k + m)] = (round(a - W[0][0] + at, 3), round(b - W[0][0] + at, 3))
C, words = [], []
for n, (_, rom, _) in enumerate(L):
    k = 0; cc = [[r.split() for r in c.split(' / ')] for c in rom.split(' // ')]; assert sum(len(r) for c in cc for r in c) == len(T[n]), (rom, len(T[n]))
    for c in cc:
        R = []
        for r in c: R.append([{'w': w.replace('_', ' '), 's': placed[(n, k + m)][0], 'e': placed[(n, k + m)][1]} for m, w in enumerate(r)]); k += len(r)
        C.append({'s': R[0][0]['s'], 'e': R[-1][-1]['e'], 'rows': R}); words += [w for r in R for w in r]
for n, c in enumerate(C): c['s'] = round(max(0, c['s'] - .06, C[n - 1]['rows'][-1][-1]['e'] if n else 0), 3)
for n, c in enumerate(C): c['e'] = round(min(c['e'] + .6, C[n + 1]['s'] if n + 1 < len(C) else LEN), 3)
json.dump(words, open(f'{H}/words.json', 'w'), ensure_ascii=False, indent=0); json.dump(C, open(f'{H}/../captions.json', 'w'), ensure_ascii=False, indent=0)
tc = lambda s: f'{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s) % 60:02d},{int(round(s * 1000)) % 1000:03d}'
open(f'{H}/../captions.srt', 'w', encoding='utf-8').write('\n'.join(f"{n + 1}\n{tc(c['s'])} --> {tc(c['e'])}\n" + '\n'.join(' '.join(w['w'] for w in r) for r in c['rows']) + '\n' for n, c in enumerate(C)))
g = ''.join(f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b - a - .03:.4f}:d=0.03,adelay={round(at * 48000)}S:all=1[p{j}];' for j, (a, b, at) in enumerate(parts)) + ''.join(f'[p{j}]' for j in range(len(parts))) + f'amix=inputs={len(parts)}:normalize=0:duration=longest,{LEVEL},apad,atrim=0:{LEN}[o]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/{TAKE}.mp3', '-filter_complex', '[0:a]aresample=48000,asplit=1[x];' .replace('[0:a]aresample=48000,asplit=1[x];', '') + g.replace('[0:a]atrim', '[0:a]aresample=48000,atrim'), '-map', '[o]', '-ac', '1', '-ar', '48000', f'{H}/voice_raaz.wav'], check=True)
print(f'{LEN:.1f} s, {len(words)} words, {len(C)} captions'); print(' '.join(f"{w['w']}@{round(w['s'] * 30)}" for w in words))
