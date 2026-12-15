#!/usr/bin/env python3
"""ENGINE tool: mix a short's sound (voice + music bed + sound effects) and mux it onto a silent render.
usage: python3 mix.py <cues.json> <out.wav> [--mux <video.mp4> <out.mp4>]
cues.json (paths relative to the cues file):
  {"length": 58.8, "lufs": -14,
   "voice": {"file": "voice.wav", "gain": 0, "radio": [[25.85, 27.7]]},          # radio: time ranges given a band-passed radio sound
   "bed":   {"file": "music.mp3", "gain": -12, "offset": 0, "duck": true, "fade_out": 1.2},   # ducked under the voice (sidechain)
   "sfx":   [{"file": "sfx_idle.mp3", "at": 0.0, "gain": -12, "dur": 5.3, "fade_in": 0.05, "fade_out": 0.4, "loop": false}, ...]}
The mix is loudness-normalised (two-pass loudnorm) to `lufs` (default -14, the platforms' target) with true peak <= -1.5 dBTP.
Renders are silent (cloud_render.sh joins parts with -c copy); sound is added here, once, on the joined video."""
import json, os, re, subprocess, sys

def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-3000:])
    return r.stderr

def main():
    cues_path, out = sys.argv[1], sys.argv[2]
    C = json.load(open(cues_path)); base = os.path.dirname(os.path.abspath(cues_path)); P = lambda f: os.path.join(base, f)
    L, lufs = float(C['length']), float(C.get('lufs', -14))
    fl, mixes, files = [], [], []
    def add(f, loop=False):
        files.append((f, loop)); return len(files) - 1
    # voice: clean outside the radio ranges, band-passed + light grit inside them
    v = C['voice']; vi = add(v['file']); rad = v.get('radio', [])
    off = '+'.join(f"between(t,{a},{b})" for a, b in rad) or '0'
    fl.append(f"[{vi}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v.get('gain', 0)}dB,apad=whole_dur={L},atrim=0:{L},asplit=3[vc][vr][vs]")
    fl.append(f"[vc]volume=0:enable='{off}'[vclean]")
    fl.append(f"[vr]highpass=f=380,lowpass=f=2900,acrusher=bits=10:mix=0.25,volume=3dB,volume=0:enable='not({off})'[vradio]")
    mixes += ['[vclean]', '[vradio]']
    # music bed, ducked by the voice
    if C.get('bed'):
        b = C['bed']; bi = add(b['file']); fo = float(b.get('fade_out', 1.0))
        fl.append(f"[{bi}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={b.get('offset', 0)},asetpts=PTS-STARTPTS,apad=whole_dur={L},atrim=0:{L},"
                  f"volume={b.get('gain', -12)}dB,afade=t=out:st={L - fo}:d={fo}[bedraw]")
        if b.get('duck', True):
            fl.append("[vs]volume=0dB[side]"); fl.append("[bedraw][side]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350:makeup=1[bed]")
        else: fl.append("[vs]anullsink"); fl.append("[bedraw]anull[bed]")
        mixes.append('[bed]')
    else: fl.append("[vs]anullsink")
    for k, s in enumerate(C.get('sfx', [])):
        si = add(s['file'], s.get('loop', False)); at = float(s['at']); d = float(s.get('dur', 0)) or None
        chain = f"[{si}:a]aformat=sample_rates=48000:channel_layouts=stereo"
        if d: chain += f",atrim=0:{d},asetpts=PTS-STARTPTS"
        if s.get('fade_in'): chain += f",afade=t=in:st=0:d={s['fade_in']}"
        if s.get('fade_out') and d: chain += f",afade=t=out:st={max(0, d - s['fade_out'])}:d={s['fade_out']}"
        chain += f",volume={s.get('gain', -10)}dB,adelay={int(at * 1000)}|{int(at * 1000)},apad=whole_dur={L},atrim=0:{L}[x{k}]"
        fl.append(chain); mixes.append(f'[x{k}]')
    fl.append(f"{''.join(mixes)}amix=inputs={len(mixes)}:normalize=0:dropout_transition=0,atrim=0:{L}[mix]")
    args = ['ffmpeg', '-hide_banner', '-y']
    for f, loop in files: args += (['-stream_loop', '-1'] if loop else []) + ['-i', P(f)]
    tmp = out + '.pre.wav'
    run(args + ['-filter_complex', ';'.join(fl), '-map', '[mix]', '-ar', '48000', '-ac', '2', tmp])
    # two-pass loudness normalisation
    m = run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', f'loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'])
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    run(['ffmpeg', '-hide_banner', '-y', '-i', tmp, '-af', f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
         f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000", '-ar', '48000', out])
    os.remove(tmp)
    s = run(['ffmpeg', '-hide_banner', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', s)[-1]; TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', s)[-1]
    print(f'mix {out}: {I} LUFS integrated, true peak {TP} dBFS, {L:.2f} s, {len(files)} inputs')
    if '--mux' in sys.argv:
        k = sys.argv.index('--mux'); vid, dst = sys.argv[k + 1], sys.argv[k + 2]
        run(['ffmpeg', '-hide_banner', '-y', '-i', vid, '-i', out, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', dst])
        print('muxed', dst)

if __name__ == '__main__':
    main()
