#!/usr/bin/env python3
"""v3 = v2's placed voice, unchanged, plus the follow line (take voice_rudra_v3_follow_a) after "comment karo!"; the reel is 90 s.
python3 audio/place_voice_v3.py  ->  audio/voice_v3.wav, audio/words_v3.json, captions_v3.json, captions_v3.srt"""
import json, os, subprocess
H = os.path.dirname(os.path.abspath(__file__)); TAKE, LEN, GAP = 'voice_rudra_v3_follow_a', 90.0, 0.42
L = [('Aur apne Tricity ke aise hi / interesting facts aur updates', 'और अपने ट्राई-सिटी के ऐसे ही interesting facts और updates'), ('ke liye, follow karo!', 'के लिए, follow करो!')]
A = json.load(open(f'{H}/alignment_{TAKE}.json')); ch, S, E = ''.join(A['characters']), A['character_start_times_seconds'], A['character_end_times_seconds']
W, C = json.load(open(f'{H}/words_v2.json')), json.load(open(f'{H}/../captions_v2.json')); t0 = W[-1]['e'] + GAP; off = t0 - S[0]; i = 0
for rom, sp in L:
    T = []
    for t in sp.split(' '): i = ch.index(t, i); T.append((S[i] + off, E[i + len(t) - 1] + off)); i += len(t)
    R = [r.split() for r in rom.split(' / ')]; assert sum(map(len, R)) == len(T); o = [{'w': w, 's': round(a, 3), 'e': round(b, 3)} for w, (a, b) in zip([w for r in R for w in r], T)]; W += o; k, rows = 0, []
    for r in R: rows.append(o[k:k + len(r)]); k += len(r)
    C.append({'s': o[0]['s'], 'e': o[-1]['e'], 'rows': rows})
C[-3]['e'] = round(min(C[-3]['e'], C[-2]['s'] - 0.02), 3); C[-2]['e'] = round(C[-1]['s'] - 0.02, 3); C[-1]['e'] = round(min(C[-1]['e'] + 0.5, LEN - 0.25), 3); print('follow line', round(t0, 3), '-', W[-1]['e']); assert W[-1]['e'] < LEN - 0.4
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/voice_v2.wav', '-i', f'{H}/{TAKE}.mp3', '-filter_complex', f'[1:a]afade=t=in:d=0.012,volume=0.2dB,aresample=48000:resampler=soxr,adelay={round(off * 1000)}[b];[0:a]atrim=0:{t0 - 0.05:.3f},apad=whole_dur={LEN}[a];[a][b]amix=inputs=2:normalize=0:duration=longest,atrim=0:{LEN}[o]', '-map', '[o]', '-ar', '48000', '-ac', '1', f'{H}/voice_v3.wav'], check=True)
json.dump(W, open(f'{H}/words_v3.json', 'w'), ensure_ascii=False, indent=0); json.dump(C, open(f'{H}/../captions_v3.json', 'w'), ensure_ascii=False, indent=0)
ts = lambda x: f'{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(round(x % 1 * 1000)) % 1000:03}'
open(f'{H}/../captions_v3.srt', 'w', encoding='utf-8').write('\n'.join(f"{n + 1}\n{ts(c['s'])} --> {ts(c['e'])}\n" + '\n'.join(' '.join(w['w'] for w in r) for r in c['rows']) + '\n' for n, c in enumerate(C)))
for c in C[-3:]: print(f"{c['s']:6.2f}-{c['e']:5.2f}  " + ' '.join(f"{w['w']}@{w['s'] * 30:.0f}" for r in c['rows'] for w in r))
