#!/usr/bin/env python3
"""ENGINE tool: one thumbnail per camera take (from the middle of each take), labelled, in one grid.
usage: python3 shotsheet.py <video.mp4> <video folder or its timeline.ts> <out.jpg> [cols=7]
Takes = the shots of timeline.ts (SHOT_REAL) plus any extra takes in takes.ts whose first key has a literal time
(e.g. {name: 'land_b', keys: [K(31.3, ...)]}), so in-line hard cuts get their own thumbnail."""
import sys, re, json, subprocess, io, os
from PIL import Image, ImageDraw
src, where, out = sys.argv[1], sys.argv[2], sys.argv[3]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 7
folder = where if os.path.isdir(where) else os.path.dirname(where)
txt = open(os.path.join(folder, 'timeline.ts')).read()
real = json.loads(re.search(r'SHOT_REAL[^=]*=\s*(\{.*?\});', txt).group(1))
end = float(re.search(r'END_REAL\s*=\s*([\d.]+)', txt).group(1))
tk = os.path.join(folder, 'takes.ts')
if os.path.exists(tk):   # extra takes: name not in SHOT_REAL, first key at a literal number
    for n, t in re.findall(r"name:\s*'([^']+)'[^\n]*?keys:\s*\[\s*K\(\s*([\d.]+)\s*,", open(tk).read().replace('\n    K(', ' K(')):
        if n not in real: real[n] = float(t)
names = sorted(real, key=lambda k: real[k]); ts = [real[k] for k in names] + [end]
W, H = 180, 320; rows = (len(names) + cols - 1) // cols
im = Image.new('RGB', (cols * W, rows * H), 'black'); d = ImageDraw.Draw(im)
for i, n in enumerate(names):
    t = (ts[i] + ts[i + 1]) / 2
    b = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'image2pipe', '-vcodec', 'png', '-'])
    x, y = (i % cols) * W, (i // cols) * H; im.paste(Image.open(io.BytesIO(b)).convert('RGB'), (x, y))
    lab = f'{i + 1:02d} {n} {t:.1f}s'; d.rectangle([x, y, x + 7 * len(lab) + 4, y + 14], fill='black'); d.text((x + 2, y + 1), lab, fill='yellow')
im.save(out, quality=88); print(out, im.size, len(names), 'takes')
