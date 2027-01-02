"""The answer stays hidden until it is said. The dawn scene (v1's finished pictures h0000–h0090, reel frames 743–833) shows the plant from its first frame on; this lays a bank of morning mist over it, which tears open on "poora solar plant!".
  python mist.py <folder with h0000.jpg …> [only these frames …]   ->  m0000.jpg … m0090.jpg in the same folder (any size; at frame 88 the mist is gone and m = h)
The colour and light of the mist are the scene's own: its first, thickest picture, blurred. Where the plant is in each picture comes from Blender (hook_points.json)."""
import sys, os, json
import cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); N = 90; CLEAR = (62, 88)      # the mist opens between these frames of the scene; "poora" is frame 85
PT = json.load(open(os.path.join(HERE, '..', 'blender', 'hook_points.json'))); smooth = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))
def octave(seed, w, h): q = np.random.default_rng(seed).random((h, w)).astype(np.float32); return np.hstack([q, q[:, :2]])
OCT = [(octave(3, 9, 30), 9, 1.0, .10), (octave(5, 21, 64), 21, .55, .22), (octave(8, 50, 150), 50, .30, .42), (octave(13, 120, 360), 120, .16, .70)]      # cells across the picture, weight, drift in cells per second
def noise(x, y, f):
    """soft cloud noise 0..1, flat like mist over water. x, y = place in the picture (1 = its width)"""
    s = 0; t = 0
    for q, n, k, v in OCT: u = np.mod(x * n * .55 + v * f / 30 + 50 * n, n); z = np.mod(y * n * 2.1 - .35 * v * f / 30 + 9, q.shape[0] - 2); s = s + k * cv2.remap(q, u.astype(np.float32), z.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); t += k
    return np.clip((s / t - .5) * 1.5 + .5, 0, 1)
def main(folder, only):
    first = cv2.imread(f'{folder}/h0001.jpg').astype(np.float32); H, W = first.shape[:2]; k = W / 1080; glow = cv2.GaussianBlur(cv2.resize(first, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 14 * k); glow = cv2.resize(glow, (W, H), interpolation=cv2.INTER_CUBIC); X, Y = np.meshgrid((np.arange(W) + .5) / k, (np.arange(H) + .5) / k)
    def one(h):
        im = cv2.imread(f'{folder}/h{h:04d}.jpg').astype(np.float32); p = {n: PT[n][str(h)][:2] for n in PT}; xs, ys = [q[0] for q in p.values()], [q[1] for q in p.values()]; top, low = min(ys), max(ys); T = float(smooth((h - CLEAR[0]) / (CLEAR[1] - CLEAR[0]))); g = 1 + .55 * T * T; mx, my = p['mid']
        up = smooth((Y - (top - 150)) / 130); down = 1 - smooth((Y - (low + 15)) / (110 + .35 * (low - top)))                                                          # from the far shore down to just in front of the plant
        n = noise(((X - mx) / g + mx) / 1080, ((Y - my) / g + my) / 1080, h); edge = np.clip(up * down * 1.0 + (n - .5) * .55 * (up * down > 0), 0, 1) * smooth(up * down * 4)
        open_ = smooth(((1 - T) * 1.55 - .28 + (n - .5) * .95) / .55) * (1 - smooth((T - .82) / .18)); a = (.965 * smooth(edge * 1.5) * open_)[..., None]
        cv2.imwrite(f'{folder}/m{h:04d}.jpg', np.clip(im * (1 - a) + glow * (.955 + .09 * n[..., None]) * a + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96]); return h
    with ThreadPoolExecutor(4) as ex: done = list(ex.map(one, only or range(N + 1)))
    print('mist over', len(done), 'pictures')
if __name__ == '__main__': main(sys.argv[1], [int(x) for x in sys.argv[2:]])
