"""captions.json before the voice exists: the kit's captions (story/04_Captions.srt) with estimated word times (by length, 90 % of each caption's time).
The voice replaces them later (same format). Run in this folder:  python3 estimate.py"""
import re, json
T = open('../story/04_Captions.srt', encoding='utf-8-sig').read().replace('\r', ''); sec = lambda s: sum(float(x) * k for x, k in zip(s.replace(',', '.').split(':'), (3600, 60, 1))); out = []
for b in re.split(r'\n\s*\n', T.strip()):
    L = b.split('\n'); a, e = [sec(x) for x in L[1].split(' --> ')]; rows = [r.split() for r in L[2:]]; W = [w for r in rows for w in r]; lead = .22 if W[0].startswith('Pehchaana') else .06; n = [len(re.sub(r'\W', '', w)) + 1.6 for w in W]; k = (e - a - lead) * .90 / sum(n); t = a + lead; R = []
    for r in rows:
        q = []
        for w in r: d = (len(re.sub(r'\W', '', w)) + 1.6) * k; q.append({'w': w, 's': round(t, 3), 'e': round(t + d * .92, 3)}); t += d
        R.append(q)
    out.append({'s': round(a, 3), 'e': round(e, 3), 'rows': R})
json.dump(out, open('../captions.json', 'w'), ensure_ascii=False, indent=0); print(len(out), 'captions,', sum(len(r) for c in out for r in c['rows']), 'words, longest line', max(len(' '.join(w['w'] for w in r)) for c in out for r in c['rows']))
