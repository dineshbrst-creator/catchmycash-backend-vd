#!/usr/bin/env python3
"""Cut the chosen take at its pauses and put every sentence on the reel's 45 s timeline (no word is changed or stretched).
  python3 audio/place_voice.py      ->  audio/voice.wav · audio/words.json · captions.json · captions.srt
To use another voice (for example the owner's recording): change TAKE, WORDS and the cut times below, then run it again."""
import json, os, subprocess
H = os.path.dirname(os.path.abspath(__file__)); TAKE, WORDS, LEN = 'voice_rudra_v1b.mp3', 'words_rudra_v1b.json', 45.0
# (cut in, cut out, new start) in seconds; the comment gives what the time is tied to
SEG = [(0.00, 3.42, 0.00), (3.66, 5.08, 3.48),             # the question, then 0.6 s to guess
       (5.42, 6.72, 5.00),                                 # "Sector solah!": the plate turns gold on "solah" (5.47)
       (7.37, 12.16, 6.95), (12.36, 14.32, 13.10),         # the yellow street · "Aur Sector 27 ki market?" on shot 02
       (14.46, 17.25, 15.31),                              # "gulaabi" at 17.00 = the pink photograph
       (17.74, 20.12, 20.10), (20.30, 21.82, 23.00),       # "board hata ke" 21.2-21.8 = the plates go down · one beat
       (22.00, 26.80, 25.00), (27.21, 28.62, 30.10),       # the original plan · "zoom out" on shot 03
       (28.81, 32.45, 32.35),                              # "dividing road" · "Arjun" at 34.95 = the inset
       (32.85, 35.35, 37.20), (35.74, 38.20, 40.00), (38.27, 39.80, 42.75)]
CUTS = [390, 510, 604, 900, 1110, 1170, 1342]               # picture cuts (frames): a caption never hangs over one by less than 0.4 s
LINES = """Chandigarh waalo, / phool dekh ke|sector pehchaan loge?|16 ya 27?|Sector 16!|Ek waqt tha jab yahaan / ki market road|Amaltas ke in peele jhumkon / se bhar jaati thi.
Aur Sector 27 ki market?|Wahaan khilte the Pink Cassia / ke gulaabi phool.|Ab dono markets ke / board hata ke dekho.|Phir bhi farq / dikh raha hai na?|Chandigarh ke original plan / mein phoolon ke rang se
market roads ko / alag pehchaan deni thi.|Par zara zoom out karo.|27 aur 28 ki / dividing road par|lagaaye gaye the / Arjun ke ped.|Aaj ye colour code / har jagah nahi dikhta.
Aap apne sector ko / kis ped se pehchaante ho?|Sector number bhi batana!""".replace('\n', '|').split('|')
W = json.load(open(f'{H}/{WORDS}')); out, k = [], 0
for a, b, t in SEG:
    while k < len(W) and W[k]['s'] < b:
        w = W[k]; assert w['s'] >= a - 0.01, w; out.append({'w': w['w'], 's': round(w['s'] - a + t, 3), 'e': round(min(w['e'], b) - a + t, 3), 'spoken': w['spoken']}); k += 1
assert k == len(W); json.dump(out, open(f'{H}/words.json', 'w'), ensure_ascii=False, indent=0)
fl = [f"[0:a]asplit={len(SEG)}" + ''.join(f'[s{i}]' for i in range(len(SEG)))]
for i, (a, b, t) in enumerate(SEG): fl.append(f"[s{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b - a - 0.05:.3f}:d=0.05,adelay={round(t * 1000)}[p{i}]")
fl.append(''.join(f'[p{i}]' for i in range(len(SEG))) + f"amix=inputs={len(SEG)}:normalize=0:duration=longest,apad=whole_dur={LEN},atrim=0:{LEN}[o]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{H}/{TAKE}', '-filter_complex', ';'.join(fl), '-map', '[o]', '-ar', '48000', '-ac', '1', f'{H}/voice.wav'], check=True)
C, k = [], 0
for ln in LINES:
    rows = [r.split() for r in ln.split(' / ')]; n = sum(map(len, rows)); ws = out[k:k + n]; k += n
    assert [w['w'] for w in ws] == [x for r in rows for x in r], (ln, ws); q, rr = 0, []
    for r in rows: rr.append(ws[q:q + len(r)]); q += len(r)
    C.append({'s': ws[0]['s'], 'e': ws[-1]['e'], 'rows': [[{'w': w['w'], 's': w['s'], 'e': w['e']} for w in r] for r in rr]})
assert k == len(out)
ends = [c['e'] for c in C]
for i, c in enumerate(C):
    c['e'] = round(min(c['e'] + 0.45, C[i + 1]['s'] - 0.06 if i + 1 < len(C) else 44.6), 3); c['s'] = round(max(0, c['s'] - 0.04), 3)
    for q in CUTS:
        if ends[i] <= q / 30 + 0.02 and q / 30 < c['e'] < q / 30 + 0.4: c['e'] = round(q / 30, 3)
json.dump(C, open(f'{H}/../captions.json', 'w'), indent=0)
ts = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
open(f'{H}/../captions.srt', 'w').write('\n'.join(f"{i + 1}\n{ts(c['s'])} --> {ts(c['e'])}\n" + '\n'.join(' '.join(w['w'] for w in r) for r in c['rows']) + '\n' for i, c in enumerate(C)))
print(len(out), 'words', len(C), 'captions'); print(' '.join(f"{w['w']}@{w['s']:.2f}" for w in out))
