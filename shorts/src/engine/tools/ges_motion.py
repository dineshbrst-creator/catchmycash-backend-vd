#!/usr/bin/env python3
"""ENGINE tool: how much each Earth Studio frame changes into the next (C2.10), for the content-aware footage clock
(geo.ts contentClock): mean absolute luma difference (0-255) between frame f and f+1 at 108x192.
usage: python3 ges_motion.py <frames dir> <prefix> <digits> <ext> <out motion.json>"""
import json, os, sys
import numpy as np
from PIL import Image
d, prefix, digits, ext, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
fs = sorted(f for f in os.listdir(d) if f.startswith(prefix) and f.endswith('.' + ext))
L = lambda f: np.asarray(Image.open(os.path.join(d, f)).convert('L').reduce(10), np.float32)
prev, m = L(fs[0]), []
for f in fs[1:]:
    cur = L(f); m.append(round(float(np.abs(cur - prev).mean()), 2)); prev = cur
m.append(0.0)
json.dump(m, open(out, 'w'))
print(f'{out}: {len(m)} frames, median {np.median(m):.1f}, frames over 12: {sum(x > 12 for x in m)}')
