#!/usr/bin/env python3
"""Cut the chosen take into its sentences and put each one at the start time of the owner's timing sheet (story/Edit.csv, 86 s).
No word is changed or stretched.   python3 audio/place_voice.py  ->  audio/voice.wav · audio/words.json · captions.json · captions.srt
Another voice (for example the owner's own recording): change TAKE and ALIGN, or replace voice.wav by a recording that follows the sheet."""
import json, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); TAKE, ALIGN, LEN = 'voice_rudra_v1b.mp3', 'alignment_voice_rudra_v1b.json', 86.0
REDO = {11: ('voice_rudra_v1b_kanthala1', -0.5)}              # one line said again (the village name as in story/Hindi_recording.txt), gain in dB
L = [l.rstrip('\n').split('|') for l in open(f'{H}/script_pairs.txt', encoding='utf-8') if l.strip() and l[0] != '#']
# a sentence may be split once inside its window: (line, word index that starts the second part, its time on the sheet)
SPLIT = {17: (4, 51.40), 22: (2, 67.95)}                    # "Naam hai Chukrasia" at 51.40 · "Sector 9C ..." a little after "Aakhri sawaal."
def source(mp3, align):
    """characters and times of one take, and its real pauses (the alignment counts the silence after a sentence as part of its last word)"""
    A = json.load(open(f'{H}/{align}')); q = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{H}/{mp3}', '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st, en = [list(map(float, re.findall(rf'silence_{w}: ([\d.]+)', q))) for w in ('start', 'end')]
    return ''.join(A['characters']), A['character_start_times_seconds'], A['character_end_times_seconds'], list(zip(st, en + [1e9]))
SRC = [(TAKE, 0.0, *source(TAKE, ALIGN))]; parts, words = [], []
for n, (a, b, rom, sp) in enumerate(L):
    src = 0
    if n in REDO: f, g = REDO[n]; src = len(SRC); SRC.append((f'{f}.mp3', g, *source(f'{f}.mp3', f'alignment_{f}.json')))
    _, _, ch, S, E, SIL = SRC[src]; i = ch.index(sp); toks = []
    for t in sp.split(' '):
        s, e = S[i], E[i + len(t) - 1]; i += len(t) + 1
        s = next((y - 0.02 for x, y in SIL if x - 0.02 <= s < y < e), s); e = next((max(s + 0.08, x + 0.04) for x, y in SIL if s < x < e <= y + 0.06), e); toks.append((s, e))
    R = [r.split() for r in rom.split(' / ')]; flat = [w for r in R for w in r]; T, q = [], 0
    for w in flat:                                           # "29D" is written as one word and spoken as two
        m = 2 if re.fullmatch(r'\d+[A-D]', w) else 1; T.append((toks[q][0], toks[q + m - 1][1])); q += m
    assert q == len(toks), (rom, sp); cuts = [(0, float(a))] + ([SPLIT[n]] if n in SPLIT else []); out = []
    for c, (i0, t0) in enumerate(cuts):
        i1 = cuts[c + 1][0] if c + 1 < len(cuts) else len(T); s0, s1 = T[i0][0], T[i1 - 1][1]; parts.append([s0, s1, t0, src])
        out += [{'w': flat[j], 's': round(T[j][0] - s0 + t0, 3), 'e': round(T[j][1] - s0 + t0, 3)} for j in range(i0, i1)]
    words.append((float(a), float(b), R, out)); end = out[-1]['e']; assert end <= float(b) - 0.03, (rom, end, b)
P = []                                                       # keep the breath around each cut, never the neighbour's word
for i, (s0, s1, t0, src) in enumerate(parts):
    near = [q for q in parts if q[3] == src]; j = near.index(parts[i])
    pre = min(0.05, max(0, (s0 - near[j - 1][1]) / 2)) if j else min(0.05, s0); post = min(0.14, max(0.02, (near[j + 1][0] - s1) / 2)) if j + 1 < len(near) else 0.14
    pre = min(pre, t0); P.append((s0 - pre, s1 + post, t0 - pre, src))
fl = []
for i, (a, b, t, src) in enumerate(P): fl.append(f"[{src}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,volume={SRC[src][1]}dB,afade=t=in:d=0.012,afade=t=out:st={b - a - 0.05:.3f}:d=0.05,adelay={round(t * 1000)}[p{i}]")
fl.append(''.join(f'[p{i}]' for i in range(len(P))) + f"amix=inputs={len(P)}:normalize=0:duration=longest,apad=whole_dur={LEN},atrim=0:{LEN}[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + [x for s in SRC for x in ('-i', f'{H}/{s[0]}')] + ['-filter_complex', ';'.join(fl), '-map', '[o]', '-ar', '48000', '-ac', '1', f'{H}/voice.wav'], check=True)
json.dump([w for x in words for w in x[3]], open(f'{H}/words.json', 'w'), ensure_ascii=False, indent=0)
C = []
for n, (a, b, R, o) in enumerate(words):
    nxt = words[n + 1][0] if n + 1 < len(words) else LEN; q, rows = 0, []
    for r in R: rows.append(o[q:q + len(r)]); q += len(r)
    C.append({'s': round(a, 3), 'e': round(min(o[-1]['e'] + 0.6, nxt - 0.06, 85.7), 3), 'rows': rows})
json.dump(C, open(f'{H}/../captions.json', 'w'), indent=0)
ts = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
open(f'{H}/../captions.srt', 'w', encoding='utf-8').write('\n'.join(f"{i + 1}\n{ts(c['s'])} --> {ts(c['e'])}\n" + '\n'.join(' '.join(w['w'] for w in r) for r in c['rows']) + '\n' for i, c in enumerate(C)))
print(len(words), 'captions'); print(' | '.join(' '.join(f"{w['w']}@{w['s']:.2f}" for w in x[3]) for x in words))
