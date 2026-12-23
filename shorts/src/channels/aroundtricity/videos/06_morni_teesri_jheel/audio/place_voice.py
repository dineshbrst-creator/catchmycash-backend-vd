#!/usr/bin/env python3
"""One natural take (voice_rudra_v1b, speed 1.0). No word is changed or stretched: every line is moved to its own time in the brief, only the silences differ.
python3 audio/place_voice.py  ->  audio/voice.wav (61 s), audio/words.json, captions.json, captions.srt; the first 1,680 frames are the 56 s story"""
import json, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); TAKE, FOLLOW, LEN, T_FOLLOW = 'voice_rudra_v1b', 'voice_follow', 61.0, 56.05
# seconds at which each line starts (the brief's times; a line moves by 0.36 s at most, so that a pause falls where the brief asks for one)
AT = [0.10, 3.0, 5.8, 10.0, 12.8, 15.5, 18.3, 21.5, 24.3, 27.5, 31.3, 35.1, 38.7, 43.3, 45.15, 49.36, 51.55]
SQUEEZE = {14: (2, 0.10)}                                     # line 15: the breath after its 2nd word ("paraton ne | kareeb") becomes 0.10 s, or the line runs into the next one
L = [l.rstrip('\n').split('|') for l in open(f'{H}/script_pairs.txt', encoding='utf-8') if l.strip() and l[0] != '#']; assert len(L) == len(AT)
def silences(f):
    q = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'silencedetect=noise=-38dB:d=0.08', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st, en = [list(map(float, re.findall(rf'silence_{w}: ([\d.]+)', q))) for w in ('start', 'end')]; return list(zip(st, en + [1e9]))
def times(take, spoken):                                      # (start, end) of every spoken word, trimmed to the sound itself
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
CAPS = [[[r.split() for r in c.split(' / ')] for c in rom.split(' // ')] for _, rom, _ in L]      # ' / ' = a new line, ' // ' = a new caption: no line may reach the buttons at the right edge
rows = [[r for c in cc for r in c] for cc in CAPS]; T = times(TAKE, [s for _, _, s in L]); words, C, parts = [], [], []
def cut(a, b, at, src=0): parts.append((src, a, b, at))
for n, (R, W) in enumerate(zip(rows, T)):
    assert sum(map(len, R)) == len(W), R; prev = T[n - 1][-1][1] if n else 0; nxt = T[n + 1][0][0] if n + 1 < len(T) else W[-1][1] + 1; pre, post = min(0.06, max(0, (W[0][0] - prev) / 2)), min(0.16, max(0, (nxt - W[-1][1]) / 2)); off = AT[n] - W[0][0]; sh = [0.0] * len(W)
    if n in SQUEEZE:
        k, g = SQUEEZE[n]; d = (W[k][0] - W[k - 1][1]) - g; sh = [0.0] * k + [-d] * (len(W) - k); cut(W[0][0] - pre, W[k - 1][1] + g / 2, AT[n] - pre); cut(W[k][0] - g / 2, W[-1][1] + post, W[k][0] - g / 2 + off - d)
    else: cut(W[0][0] - pre, W[-1][1] + post, AT[n] - pre)
    o = [{'w': w, 's': round(a + off + q, 3), 'e': round(b + off + q, 3)} for w, (a, b), q in zip([w for r in R for w in r], W, sh)]; words += o; k, q = 0, []
    for r in R: q.append(o[k:k + len(r)]); k += len(r)
    if len(CAPS[n]) > 1:
        j = 0
        for c in CAPS[n]: d = q[j:j + len(c)]; j += len(c); C.append({'s': d[0][0]['s'], 'e': d[-1][-1]['e'], 'rows': d})
    elif 'Sherla' in L[n][1]:                                   # the name is not on the screen before it is spoken: "Ye hai…" first
        C.append({'s': o[0]['s'], 'e': 0, 'rows': [[{**o[0]}, {**o[1], 'w': 'hai\u2026'}]]}); C.append({'s': o[2]['s'], 'e': o[-1]['e'], 'rows': q})
    else: C.append({'s': o[0]['s'], 'e': o[-1]['e'], 'rows': q})
FL = [('Aur apne Tricity ke aise hi / interesting facts aur updates', 'और अपने ट्राई-सिटी के ऐसे ही interesting facts और updates'), ('ke liye, follow karo!', 'के लिए, follow करो!')]; F = times(FOLLOW, [s for _, s in FL]); off = T_FOLLOW - F[0][0][0]
cut(max(0, F[0][0][0] - 0.05), F[-1][-1][1] + 0.15, T_FOLLOW - min(0.05, F[0][0][0]), 1)
for (rom, _), W in zip(FL, F):
    R = [r.split() for r in rom.split(' / ')]; o = [{'w': w, 's': round(a + off, 3), 'e': round(b + off, 3)} for w, (a, b) in zip([w for r in R for w in r], W)]; assert len(o) == len(W); words += o; k, q = 0, []
    for r in R: q.append(o[k:k + len(r)]); k += len(r)
    C.append({'s': o[0]['s'], 'e': o[-1]['e'], 'rows': q})
for n, c in enumerate(C): c['e'] = round(min((c['e'] or 0) + 0.55 if c['e'] else 9e9, C[n + 1]['s'] - 0.02 if n + 1 < len(C) else LEN - 0.35, 55.76 if c['s'] < 56 else 9e9), 3)
fl = [f"[{s}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.010,afade=t=out:st={b - a - 0.03:.3f}:d=0.03,adelay={round(x * 1000)}[p{i}]" for i, (s, a, b, x) in enumerate(parts)]
fl.append(''.join(f'[p{i}]' for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,aresample=48000:resampler=soxr,apad=whole_dur={LEN},atrim=0:{LEN}[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/{TAKE}.mp3', '-i', f'{H}/{FOLLOW}.mp3', '-filter_complex', ';'.join(fl), '-map', '[o]', '-ar', '48000', '-ac', '1', f'{H}/voice.wav'], check=True)
json.dump(words, open(f'{H}/words.json', 'w'), ensure_ascii=False, indent=0); json.dump(C, open(f'{H}/../captions.json', 'w'), ensure_ascii=False, indent=0)
ts = lambda x: f'{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(round(x % 1 * 1000)) % 1000:03}'
open(f'{H}/../captions.srt', 'w', encoding='utf-8').write('\n'.join(f"{i + 1}\n{ts(c['s'])} --> {ts(c['e'])}\n" + '\n'.join(' '.join(w['w'] for w in r) for r in c['rows']) + '\n' for i, c in enumerate(C)))
for n, c in enumerate(C): w = [x for r in c['rows'] for x in r]; g = C[n + 1]['s'] - w[-1]['e'] if n + 1 < len(C) else 0; print(f"{c['s']:6.2f}-{w[-1]['e']:5.2f} then {g:4.2f}  " + ' '.join(f"{x['w']}@{x['s'] * 30:.0f}" for x in w))
