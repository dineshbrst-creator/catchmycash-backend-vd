#!/usr/bin/env python3
"""v2: one natural take, no word changed or stretched; only the silences between captions are set (GAP, seconds) so the reel is 86 s.
python3 audio/place_voice_v2.py  ->  audio/voice_v2.wav · audio/words_v2.json · captions_v2.json · captions_v2.srt"""
import json, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); TAKE, LEN, START = 'voice_rudra_v2a', 86.0, 0.10
GAP = [.32, None, .36, None, .44, .26, .50, .28, .40, .40, .42, .48, .28, .46, .40, None, .46, .32, None, .48, .32, .50, .32, .42, .42, .32, .46, .85, .62, .34]
L = [l.rstrip('\n').split('|') for l in open(f'{H}/script_pairs_v2.txt', encoding='utf-8') if l.strip() and l[0] != '#']; assert len(GAP) == len(L) - 1
A = json.load(open(f'{H}/alignment_{TAKE}.json')); ch, S, E = ''.join(A['characters']), A['character_start_times_seconds'], A['character_end_times_seconds']
q = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{H}/{TAKE}.mp3', '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
st, en = [list(map(float, re.findall(rf'silence_{w}: ([\d.]+)', q))) for w in ('start', 'end')]; SIL = list(zip(st, en + [1e9])); lines, i = [], 0
for rom, sp in L:
    toks = []
    for t in sp.split(' '):
        i = ch.index(t, i); s, e = S[i], E[i + len(t) - 1]; i += len(t)
        s = next((y - 0.02 for x, y in SIL if x - 0.02 <= s < y < e), s); e = next((max(s + 0.08, x + 0.04) for x, y in SIL if s < x < e <= y + 0.06), e); toks.append((s, e))
    R = [r.split() for r in rom.split(' / ')]; T, k = [], 0
    for w in [w for r in R for w in r]: m = 2 if re.fullmatch(r'\d+[A-D]', w) else 1; T.append((toks[k][0], toks[k + m - 1][1])); k += m
    assert k == len(toks), rom; lines.append((R, T))
t, P, words, C = START, [], [], []
for n, (R, T) in enumerate(lines):
    a, b = T[0][0], T[-1][1]; prev = lines[n - 1][1][-1][1] if n else 0; nxt = lines[n + 1][1][0][0] if n + 1 < len(lines) else b + 1
    pre, post = min(0.05, max(0, (a - prev) / 2)), min(0.14, max(0.0, (nxt - b) / 2)); g = (nxt - b) if n + 1 < len(lines) and GAP[n] is None else GAP[n] if n < len(GAP) else 0
    post = min(post, max(0.02, g - 0.03)) if n < len(GAP) else post; P.append((a - pre, b + post, t - pre)); o = [{'w': w, 's': round(x - a + t, 3), 'e': round(y - a + t, 3)} for w, (x, y) in zip([w for r in R for w in r], T)]
    words += o; k, rows = 0, []
    for r in R: rows.append(o[k:k + len(r)]); k += len(r)
    C.append({'s': o[0]['s'], 'e': o[-1]['e'], 'rows': rows}); t += b - a + g
for n, c in enumerate(C): c['e'] = round(min(c['e'] + 0.5, C[n + 1]['s'] - 0.02 if n + 1 < len(C) else LEN - 0.3), 3)
end = words[-1]['e']; print('speech ends', end); assert end < LEN - 0.4
fl = [f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b - a - 0.03:.3f}:d=0.03,adelay={round(x * 1000)}[p{i}]" for i, (a, b, x) in enumerate(P)]
fl.append(''.join(f'[p{i}]' for i in range(len(P))) + f"amix=inputs={len(P)}:normalize=0:duration=longest,aresample=48000:resampler=soxr,apad=whole_dur={LEN},atrim=0:{LEN}[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/{TAKE}.mp3', '-filter_complex', ';'.join(fl), '-map', '[o]', '-ar', '48000', '-ac', '1', f'{H}/voice_v2.wav'], check=True)
json.dump(words, open(f'{H}/words_v2.json', 'w'), ensure_ascii=False, indent=0); json.dump(C, open(f'{H}/../captions_v2.json', 'w'), ensure_ascii=False, indent=0)
ts = lambda x: f'{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(round(x % 1 * 1000)) % 1000:03}'
open(f'{H}/../captions_v2.srt', 'w', encoding='utf-8').write('\n'.join(f"{i + 1}\n{ts(c['s'])} --> {ts(c['e'])}\n" + '\n'.join(' '.join(w['w'] for w in r) for r in c['rows']) + '\n' for i, c in enumerate(C)))
for c in C: print(f"{c['s']:6.2f} f{c['s'] * 30:6.0f}  " + ' '.join(f"{w['w']}@{w['s'] * 30:.0f}" for r in c['rows'] for w in r))
