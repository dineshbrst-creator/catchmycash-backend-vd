#!/usr/bin/env python3
"""The final sound: three stems (voice, music, effects) and the master, for the whole reel or for one hook. Needs numpy and ffmpeg.
usage: python3 audio/master_v1.py <out folder> <hook1 | hook2 | story | full> [cues_v1 | cues_v1_nomusic]      story = the exact 50 s: the same sound without the 5 s of the follow card
Same graph as the engine's mix.py, but the master is the sum of the stems at ONE constant gain (-14 LUFS) with a true-peak limiter (-1.5 dBTP). mix.py's loudnorm goes into its
dynamic mode when a peak would pass the limit, and then the level drifts."""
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
    C = json.load(open(cues)); L = float(C['length']); n = len(C['sfx']); music = [i for i, s in enumerate(C['sfx']) if s['file'].startswith('notes')]; fx = [k for k in range(n) if k not in music]; M = bool(C.get('bed')); real = mix.run
    def run(a):                                                          # mix.py's own graph, with separate outputs instead of one
        i = a.index('-filter_complex'); g = a[i + 1].split(';')[:-1]; am = ':normalize=0:dropout_transition=0'; keep = [0, 1, 2] if M else [0, 2]
        g += [f'[vclean][vradio]amix=inputs=2{am},atrim=0:{L}[S0]', ''.join(f'[x{k}]' for k in fx) + f'amix=inputs={len(fx)}{am},atrim=0:{L}[S2]'] + (['[bed]' + ''.join(f'[x{k}]' for k in music) + f'amix=inputs={1 + len(music)}{am},atrim=0:{L}[S1]'] if M else [])
        real(a[:i] + ['-filter_complex', ';'.join(g)] + sum((['-map', f'[S{k}]', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', f'{T}/s{k}.wav'] for k in keep), [])); raise Done
    mix.run = run; sys.argv = ['mix', cues, f'{T}/x.wav']
    try: mix.main()
    except Done: pass
    finally: mix.run = real
    S = [rd(f'{T}/s{k}.wav') if k != 1 or M else None for k in range(3)]; S[1] = S[0] * 0 if S[1] is None else S[1]
    if 'until' in C['voice']: u = int(C['voice']['until'] * 48000); S[0][u - 480:u] *= np.linspace(1, 0, 480)[:, None]; S[0][u:] = 0      # the voice ends here (10 ms fade)
    return S, L, len(fx), M

PARTS = {'hook1': (0, 346 / 30), 'hook2': (772 / 30, 998 / 30), 'story': (0, None), '': (0, None)}                       # the drafts of the two hooks, cut out of the reel's sound; '' = the whole reel
def main():
    out, part = sys.argv[1], sys.argv[2]; only = sys.argv[3:]; os.makedirs(out, exist_ok=True); p0, p1 = PARTS[part if part != 'full' else '']
    for cues, name in (('cues_v1', 'dhanas_lake_v1'), ('cues_v1_nomusic', 'dhanas_lake_v1_nomusic')):
        if only and cues not in only: continue
        name = name.replace('_v1', '_v1_' + part) if part != 'full' else name
        with tempfile.TemporaryDirectory() as T:
            S, L, k, M = stems(os.path.join(HERE, cues + '.json'), T); L = p1 or L
            S = [s[int(p0 * 48000):int(L * 48000)].copy() for s in S]
            if part == 'story': a, b, k_ = int(49.6 * 48000), int(54.6 * 48000), 480; w = np.linspace(0, 1, k_)[:, None]; S = [np.concatenate([s[:a - k_], s[a - k_:a] * (1 - w) + s[b - k_:b] * w * (n > 0), s[b:]]) for n, s in enumerate(S)]; L = 50.0      # the card is cut out; the voice's follow line goes with it
            for s in S: s[-1440:] *= np.linspace(1, 0, 1440)[:, None]; (p0 and s[:240].__imul__(np.linspace(0, 1, 240)[:, None]))      # 30 ms at the end, 5 ms at the start of a part
            F = [f'{out}/{name}_stem_{s}.wav' for s in ('voice', 'music', 'effects')]; master = f'{out}/{name}_final_mix.wav'; g = 0.0; wr(f'{T}/sum.wav', sum(S) * 0.5)
            for _ in range(5):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{T}/sum.wav', '-af', f'volume={g + 6.0206:.3f}dB,aresample=192000,alimiter=limit={10 ** (-1.7 / 20):.5f}:attack=3:release=80:level=disabled:latency=1,aresample=48000', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', master], check=True)
                I, P = loud(master)
                if abs(I + 14) < 0.05: break
                g += -14 - I
            keep = [(f, s) for f, s, n in zip(F, S, 'vme') if M or n != 'm']; [wr(f, s * 10 ** (g / 20)) for f, s in keep]
            Q = rd(master); A = sum(rd(f) for f, _ in keep); n = min(len(Q), len(A)); print(f'{name}: {L - p0:.2f} s, {I} LUFS, true peak {P} dBFS, gain {g:+.2f} dB, stem peaks', [round(float(20 * np.log10(np.abs(rd(f)).max() + 1e-9)), 1) for f, _ in keep], 'dB; stems against the master: %.0f dB below it' % (-10 * np.log10(((Q[:n] - A[:n]) ** 2).sum() / (Q[:n] ** 2).sum())))
main()
