#!/usr/bin/env python3
"""ENGINE tool: numbers at fixed moments, to compare versions at the SAME moments (owner's rule: numbers, not opinions).
usage: python3 moments.py <video.mp4> <t1> <t2> ...     (seconds)
Measured on the picture ABOVE the caption band (top 60 % of the frame):
  detail   = mean luma gradient (an empty sky reads about 1; a full picture 3 or more)
  contrast = luma standard deviation;  bright = mean luma (0-255; a washed-out frame reads high with low detail)"""
import sys, subprocess, io, numpy as np
from PIL import Image
src = sys.argv[1]
for t in map(float, sys.argv[2:]):
    b = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'])
    y = np.asarray(Image.open(io.BytesIO(b)).convert('L'), np.float32); y = y[: int(y.shape[0] * 0.6)]
    gx = np.abs(y[1:-1, 2:] - y[1:-1, :-2]); gy = np.abs(y[2:, 1:-1] - y[:-2, 1:-1])
    print(f'{t:6.2f}s  detail {np.hypot(gx, gy).mean():5.1f}  contrast {y.std():5.1f}  bright {y.mean():5.1f}')
