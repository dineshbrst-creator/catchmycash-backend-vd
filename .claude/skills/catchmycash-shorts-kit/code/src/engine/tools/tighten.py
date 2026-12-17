#!/usr/bin/env python3
"""ENGINE tool: tighten a voice take's pauses and polish its sound, keeping the word timings true (C2.10).
A natural-speed take (e.g. ElevenLabs speed 1.1-1.15) sounds better than a fast one (1.2) but runs long, mostly in its
pauses. This shortens every pause longer than a cap (cut out of the middle of the silence, 10 ms cross-fades), moves
the word times with it, then runs a voice chain (high-pass, de-mud, de-ess) and
loudnorm (-16 LUFS, -1.5 dBTP), and pads `pad` s of silence at the end.
usage: python3 tighten.py <voice.mp3> <words.json> <script.txt> <out voice.wav> <out words.json> [pad=0.75]
  words.json : [{"w","s","e",...}] in script order (hinglish.py words / Whisper); script.txt: [beat] markers
Caps (s): between beats 0.55, after . ! ? 0.40, after , : ; ... 0.26, between other words 0.16."""
import json, re, subprocess, sys
import numpy as np

CAP = {'beat': 0.55, 'stop': 0.40, 'comma': 0.26, 'word': 0.16}
SR = 48000

def decode(f):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def main():
    src, wj, scr, out, outw = sys.argv[1:6]; pad = float(sys.argv[6]) if len(sys.argv) > 6 else 0.75
    W = json.load(open(wj, encoding='utf8'))
    toks, beats = [], set()
    for t in open(scr, encoding='utf8').read().split():
        if re.fullmatch(r'\[\w+\]', t): beats.add(len(toks))
        else: toks.append(t)
    if len(toks) != len(W): sys.exit(f'script has {len(toks)} words, words.json {len(W)}')
    x = decode(src)
    cuts = []                                   # (start, end) seconds removed
    for i in range(len(W) - 1):
        g0, g1 = W[i]['e'], W[i + 1]['s']; w = W[i]['w']
        kind = 'beat' if i + 1 in beats else 'stop' if re.search(r'[.!?।]$', w) and not w.endswith('...') else 'comma' if re.search(r'([,:;]|\.\.\.)$', w) else 'word'
        if g1 - g0 > CAP[kind] + 0.02:
            extra = (g1 - g0) - CAP[kind]; m = (g0 + g1) / 2
            cuts.append((m - extra / 2, m + extra / 2))
    # build the new signal with 10 ms cross-fades at each join
    fade = int(0.010 * SR); parts, prev = [], 0
    for a, b in cuts:
        parts.append(x[prev:int(a * SR)]); prev = int(b * SR)
    parts.append(x[prev:])
    y = parts[0]
    for p in parts[1:]:
        if len(y) > fade and len(p) > fade:
            r = np.linspace(0, 1, fade, dtype=np.float32)
            y = np.concatenate([y[:-fade], y[-fade:] * (1 - r) + p[:fade] * r, p[fade:]])
        else: y = np.concatenate([y, p])
    def shift(t):                               # old time -> new time
        s = 0.0
        for a, b in cuts:
            if t >= b: s += b - a
            elif t > a: s += t - a
        return t - s
    NW = [dict(o, s=round(shift(o['s']), 3), e=round(shift(o['e']), 3)) for o in W]
    json.dump(NW, open(outw, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    tmp = out + '.raw.wav'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', tmp], input=y.tobytes(), check=True)
    # measured on Rudra (C2.10): sibilance 12.5 -> 9.1 % of 80-9000 Hz energy, HNR 10.1 -> 10.8 dB; a presence boost or a
    # compressor raised the sibilance / lowered the HNR, so neither is used (loudnorm's LRA 9 evens the level)
    chain = 'highpass=f=70,equalizer=f=260:t=o:w=1.2:g=-2,deesser=i=0.5:m=0.5:f=0.5'
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', chain + ',loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    ln = (f"loudnorm=I=-16:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-af', f'{chain},{ln},aresample={SR},apad=pad_dur={pad}', '-ac', '1', '-ar', str(SR), out], check=True)
    subprocess.run(['rm', '-f', tmp])
    print(f'{out}: {len(cuts)} pauses shortened, {len(x) / SR:.2f} s -> {len(y) / SR:.2f} s (+{pad} s pad); voice ends {NW[-1]["e"]:.2f} s')

if __name__ == '__main__':
    main()
