# soften.py <folder with fNNNN.png> <folder with fNNNN.jpg>: two single-frame pops of the pond scene become short fades (C3.19). Run it after the full render.
# In the 3D scene the park's path is switched off in one frame (reel frame 2385) and the water breaks through the ground in one frame (2397).
# Path: frames 2378-2384 fade to the grass of 2385. Water: frames 2397-2402 fade in over the hollow of 2396. Only the changed pixels are touched; the PNGs stay as rendered.
import sys, numpy as np
from PIL import Image, ImageFilter
P, D = sys.argv[1:3]
def rd(f): return np.asarray(Image.open(f'{P}/f{f:04d}.png').convert('RGB')).astype(np.float32)
def mask(a, b, box, t):                      # soft mask of the pixels that differ inside box = x0, y0, x1, y1
    d = np.abs(a - b).max(2); m = np.zeros(d.shape, np.uint8); x0, y0, x1, y1 = box; m[y0:y1, x0:x1] = (d[y0:y1, x0:x1] > t) * 255
    i = Image.fromarray(m).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3)); return np.asarray(i).astype(np.float32)[..., None] / 255
def wr(f, x): Image.fromarray(x.round().clip(0, 255).astype(np.uint8)).save(f'{D}/f{f:04d}.jpg', quality=96, subsampling=0)
grass, hollow = rd(2385), rd(2396)
for f in range(2378, 2385): x = rd(f); k = (f - 2377) / 8; m = mask(x, grass, (0, 1090, 1080, 1230), 40) * k; wr(f, x * (1 - m) + grass * m)
for f in range(2397, 2403): x = rd(f); k = (f - 2396) / 7; m = mask(x, hollow, (235, 1130, 860, 1330), 22) * (1 - k); wr(f, x * (1 - m) + hollow * m)
print('softened 13 frames')
