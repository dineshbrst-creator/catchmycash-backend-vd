#!/usr/bin/env python3
"""ENGINE tool: how far the voice stands above music + effects during every single word (K-weighted), and how loud the pauses are. Numbers instead of opinions for a mix.
usage: python3 voice_clear.py <stem prefix> <words.json> [floor in dB, default 7]
  <stem prefix>_stem_voice.wav, _stem_effects.wav and (optional) _stem_music.wav, as a video's audio/master_v1.py writes them; words.json = [{"w": word, "s": start, "e": end}, ...]
Exit code 1 when a word is less than the floor above the rest: then lower or move the sound that is named, or duck it under the words. Needs numpy, scipy, ffmpeg."""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import lfilter
SR = 48000

def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def k_weight(x): return lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0), axis=0)
def lev(x, a, b): return -0.691 + 10 * np.log10((x[int(a * SR):int(b * SR)] ** 2).mean(0).sum() + 1e-12)

def main():
    p, W = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8')); floor = float(sys.argv[3]) if len(sys.argv) > 3 else 7.0
    v, e = k_weight(rd(p + '_stem_voice.wav')), k_weight(rd(p + '_stem_effects.wav')); m = k_weight(rd(p + '_stem_music.wav')) if os.path.exists(p + '_stem_music.wav') else e * 0; n = min(map(len, (v, e, m))); rest = e[:n] + m[:n]
    R = sorted((lev(v, w['s'], w['e']) - lev(rest, w['s'], w['e']), lev(v, w['s'], w['e']) - lev(e, w['s'], w['e']), w['w'], w['s']) for w in W); r = np.array([q[0] for q in R])
    print(f'{len(W)} words, voice above music + effects: median {np.median(r):.1f} dB, lowest {r[0]:.1f} dB (floor {floor:.0f})'); print('closest: ' + ', '.join(f'"{q[2]}" {q[3]:.1f} s {q[0]:.0f} dB (effects alone {q[1]:.0f})' for q in R[:10]))
    gaps = [(a['e'], b['s']) for a, b in zip(W, W[1:]) if b['s'] - a['e'] > .5]; print('pauses, effects | music in LUFS: ' + ', '.join(f'{a:.1f}-{b:.1f} s {lev(e, a, b):.0f} | {lev(m, a, b):.0f}' for a, b in gaps)); sys.exit(1 if r[0] < floor else 0)

if __name__ == '__main__': main()
