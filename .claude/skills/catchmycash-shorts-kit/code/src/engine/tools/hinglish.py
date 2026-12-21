#!/usr/bin/env python3
"""ENGINE tool: Hinglish voice-over with Roman captions (C2.8).
The voice reads Hindi words in Devanagari and English words in Latin (more accurate than Roman Hinglish: measured with
ElevenLabs speech-to-text in C2.8); the captions show Roman Hinglish. script_pairs.txt holds both, token for token.
usage:
  python3 hinglish.py build <script_pairs.txt> <video dir>
      -> <dir>/audio/tts_text.txt (what the voice reads) and <dir>/script.txt (Roman, with [beat] markers, for timeline.py)
  python3 hinglish.py words <script_pairs.txt> <alignment.json> <words.json>
      -> Roman caption words with the times of the spoken words (ElevenLabs /with-timestamps character alignment)
script_pairs.txt: blocks of 3 lines: [beat] / Roman caption line / spoken line; '#' lines are comments; '_' joins several
spoken words into one caption token (1951 <-> nineteen_fifty-one).
Indian names (places, people) go in Devanagari in the spoken line too: the Roman "Chandigarh" was read the English way
(C2.11, D61); the caption line keeps the Roman spelling. Spellings that gave the owner's pronunciation:
चंडीगढ़ (Chandigarh, C2.11), ट्राई-सिटी (Tricity = "trai-si-tee", like try + city; C3.8, D71)."""
import json, sys, os

def pairs(fn):
    L = [l.rstrip() for l in open(fn, encoding='utf8') if l.strip() and not l.startswith('#')]
    beats = []
    for i in range(0, len(L), 3):
        cap, spk = L[i + 1].split(), L[i + 2].split()
        if len(cap) != len(spk): sys.exit(f'{L[i]}: {len(cap)} caption tokens vs {len(spk)} spoken tokens')
        beats.append((L[i].strip('[]'), cap, spk))
    return beats

cmd = sys.argv[1]
B = pairs(sys.argv[2])
if cmd == 'build':
    d = sys.argv[3]; os.makedirs(os.path.join(d, 'audio'), exist_ok=True)
    open(os.path.join(d, 'audio', 'tts_text.txt'), 'w', encoding='utf8').write(' '.join(' '.join(s.replace('_', ' ') for s in spk) for _, _, spk in B) + '\n')
    open(os.path.join(d, 'script.txt'), 'w', encoding='utf8').write('\n'.join(f'[{b}] ' + ' '.join(cap) for b, cap, _ in B) + '\n')
    print('tts_text.txt + script.txt:', sum(len(c) for _, c, _ in B), 'tokens')
elif cmd == 'words':
    al = json.load(open(sys.argv[3], encoding='utf8')); al = al.get('alignment', al)
    ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    spoken, cur = [], None   # spoken words with times, split on whitespace
    for c, s, e in zip(ch, st, en):
        if c.isspace(): cur = None; continue
        if cur is None: cur = [c, s, e]; spoken.append(cur)
        else: cur[0] += c; cur[2] = e
    caps = [(c, s) for _, cap, spk in B for c, s in zip(cap, spk)]
    need = sum(len(s.split('_')) for _, s in caps)
    if need != len(spoken): sys.exit(f'alignment has {len(spoken)} spoken words, the pairs expect {need}')
    out, k = [], 0
    for c, s in caps:
        n = len(s.split('_')); grp = spoken[k:k + n]; k += n
        out.append({'w': c, 's': round(grp[0][1], 3), 'e': round(grp[-1][2], 3), 'spoken': ' '.join(g[0] for g in grp)})
    json.dump(out, open(sys.argv[4], 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print(f'{sys.argv[4]}: {len(out)} caption words, voice ends {out[-1]["e"]:.2f} s')
