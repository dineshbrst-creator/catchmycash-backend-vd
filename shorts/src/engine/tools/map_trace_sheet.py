#!/usr/bin/env python3
"""Draw map.ts overlay anchors and outlines on Earth Studio frames, side by side, to check and re-trace places.
usage: python3 src/engine/tools/map_trace_sheet.py <video id> <out.jpg> <frame> [<frame> ...] [--all] [--grid]
  Runs scripts/map_trace.ts for each frame; draws every item visible at that frame (--all: every item), in red with its
  index, on the frame from public/<ges.dir>/. --grid adds a 100 px grid with labels for reading pixel positions."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
vid, out, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
frames = [int(x) for x in rest if not x.startswith('--')]
ALL, GRID = '--all' in rest, '--grid' in rest
src = open(subprocess.check_output(['npx', 'tsx', 'scripts/video_dir.ts', vid], text=True).strip() + '/map.ts').read()
g = src[src.index("ges: {"):]
d = g.split("dir: '")[1].split("'")[0]; pre = g.split("prefix: '")[1].split("'")[0]; dig = int(g.split('digits: ')[1].split(',')[0]); ext = g.split("ext: '")[1].split("'")[0]
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34); small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
except OSError: font = small = ImageFont.load_default()
tiles = []
for f in frames:
    r = subprocess.run(['npx', 'tsx', 'scripts/map_trace.ts', str(f)], env={**os.environ, 'VIDEO': vid}, capture_output=True, text=True)
    info = json.loads(r.stdout.strip().split('\n')[-1])
    im = Image.open(f'public/{d}/{pre}{str(info["src"]).zfill(dig)}.{ext}').convert('RGB')
    if info.get('push'):   # the Retime push-in: x' = tx + x*z
        q = info['push']; z = q['z']; im = im.resize((round(1080 * z), round(1920 * z)), Image.LANCZOS)
        im = im.crop((round(-q['tx']), round(-q['ty']), round(-q['tx']) + 1080, round(-q['ty']) + 1920))
    dr = ImageDraw.Draw(im)
    if GRID:
        for x in range(0, 1080, 100): dr.line([(x, 0), (x, 1920)], fill=(255, 255, 0), width=1); dr.text((x + 3, 3), str(x), fill=(255, 255, 0), font=small)
        for y in range(0, 1920, 100): dr.line([(0, y), (1080, y)], fill=(255, 255, 0), width=1); dr.text((3, y + 3), str(y), fill=(255, 255, 0), font=small)
    for p in info['pts']:
        if not (p['on'] or ALL): continue
        if p.get('poly') and len(p['poly']) > 1:
            pts = [tuple(q) for q in p['poly']]
            dr.line(pts + ([pts[0]] if p['k'] == 'region' else []), fill=(255, 40, 40), width=5)
        x, y = p['x'], p['y']; dr.ellipse([x - 12, y - 12, x + 12, y + 12], outline=(255, 40, 40), width=5)
        dr.text((x + 16, y - 40), f"{p['i']} {p['name'][:18]}", fill=(255, 255, 255), font=font, stroke_width=3, stroke_fill=(0, 0, 0))
    dr.rectangle([0, 0, 420, 50], fill=(0, 0, 0)); dr.text((8, 6), f"f{f} {info['t']:.2f}s src {info['src']} alt {info['alt']}", fill=(255, 255, 0), font=font)
    tiles.append(im)
n = len(tiles); sheet = Image.new('RGB', (1080 * n, 1920))
for i, im in enumerate(tiles): sheet.paste(im, (1080 * i, 0))
sheet.thumbnail((1080 * n // (1 if n == 1 else 2), 1920)); sheet.save(out, quality=88); print(out, sheet.size)
