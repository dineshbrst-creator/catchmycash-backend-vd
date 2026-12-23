#!/usr/bin/env python3
"""The final sound: three stems (voice, music, effects) and the master, for both lengths. Needs numpy and ffmpeg.
usage: python3 audio/master_v1.py <out folder>
Same graph as the engine's mix.py, but the master is the sum of the stems at ONE constant gain (-14 LUFS) with a true-peak limiter (-1.5 dBTP). mix.py's loudnorm goes into its
dynamic mode when a peak would pass the limit, and then the level drifts (here the opening question was 1.3 dB too quiet)."""
import json, os, re, subprocess, sys, tempfile, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
for up in range(3, 8):
    t = os.path.join(HERE, *['..'] * up, 'engine', 'tools')
    if os.path.exists(os.path.join(t, 'mix.py')): sys.path.insert(0, t); break
import mix
class Done(Exception): pass

def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ar', '48000', '-ac', '2', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def wr(f, x):
    q = (np.clip(x, -1, 1) * 8388607).round().astype('<i4').reshape(-1); w = wave.open(f, 'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(48000); w.writeframes(q.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()); w.close()
def loud(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])

def stems(cues, T):
    C = json.load(open(cues)); L = float(C['length']); n = len(C['sfx']); music = [i for i, s in enumerate(C['sfx']) if s['file'].startswith('notes')]; fx = [k for k in range(n) if k not in music]; real = mix.run
    def run(a):                                                          # mix.py's own graph, with three outputs instead of one
        i = a.index('-filter_complex'); g = a[i + 1].split(';')[:-1]; am = ':normalize=0:dropout_transition=0'
        g += [f'[vclean][vradio]amix=inputs=2{am},atrim=0:{L}[S0]', '[bed]' + ''.join(f'[x{k}]' for k in music) + f'amix=inputs={1 + len(music)}{am},atrim=0:{L}[S1]', ''.join(f'[x{k}]' for k in fx) + f'amix=inputs={len(fx)}{am},atrim=0:{L}[S2]']
        real(a[:i] + ['-filter_complex', ';'.join(g)] + sum((['-map', f'[S{k}]', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', f'{T}/s{k}.wav'] for k in range(3)), [])); raise Done
    mix.run = run; sys.argv = ['mix', cues, f'{T}/x.wav']
    try: mix.main()
    except Done: pass
    finally: mix.run = real
    return [rd(f'{T}/s{k}.wav') for k in range(3)], L, len(fx)

def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for cues, name in (('cues_v1.json', 'morni_teesri_jheel_v1'), ('cues_v1_56.json', 'morni_teesri_jheel_v1_56s')):
        with tempfile.TemporaryDirectory() as T:
            S, L, k = stems(os.path.join(HERE, cues), T); F = [f'{out}/{name}_stem_{s}.wav' for s in ('voice', 'music', 'effects')]; master = f'{out}/{name}_final_mix.wav'; g = 0.0; wr(f'{T}/sum.wav', sum(S) * 0.5)
            for _ in range(5):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{T}/sum.wav', '-af', f'volume={g + 6.0206:.3f}dB,aresample=192000,alimiter=limit={10 ** (-1.7 / 20):.5f}:attack=3:release=80:level=disabled:latency=1,aresample=48000', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', master], check=True)
                I, P = loud(master)
                if abs(I + 14) < 0.05: break
                g += -14 - I
            for f, s in zip(F, S): wr(f, s * 10 ** (g / 20))
            M = rd(master); A = sum(rd(f) for f in F); n = min(len(M), len(A)); print(f'{name}: {L:.0f} s, {k} effects, {I} LUFS, true peak {P} dBFS, gain {g:+.2f} dB, stem peaks', [round(float(20 * np.log10(np.abs(rd(f)).max())), 1) for f in F], 'dB; stems against the master: %.0f dB below it' % (-10 * np.log10(((M[:n] - A[:n]) ** 2).sum() / (M[:n] ** 2).sum())))
main()
