"""Light in the air for the hook (O frames): soft bloom round everything bright, and rays that run out of the gap. Done on the finished frames, so it needs no render time.
  python glow.py <folder of raw frames> <out folder> <lid_points.json> [from-to ...]        file frame = reel frame + 100; frames without light in the gap only get the bloom"""
import sys, os, json, re
import numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1); src, dst, pts = sys.argv[1:4]; G = json.load(open(pts))['gap']; want = [tuple(map(int, a.split('-'))) for a in sys.argv[4:]]
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); enc = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055); st = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
E = json.load(open(pts)).get('edge', {})
def one(n):
    f = int(re.search(r'(\d+)', n).group(1)) - 100; im = lin(cv2.imread(f'{src}/{n}', cv2.IMREAD_COLOR).astype(np.float32) / 255); h, w = im.shape[:2]; s = w / 1080; lum = im @ np.array([.0722, .7152, .2126], np.float32); out = im.copy()
    hot = im * st(lum, .42, .95)[..., None]; small = cv2.resize(hot, (270, 480), interpolation=cv2.INTER_AREA)
    for sg, k in ((2.2, .16), (7, .13), (22, .11)): out += k * cv2.resize(cv2.GaussianBlur(small, (0, 0), sg), (w, h), interpolation=cv2.INTER_CUBIC)
    x, y, rise = G.get(str(f), (540, 1000, 0))
    if rise > .05:                                                # rays: the bright parts of the gap, pulled away from a point inside it
        cx, cy = x / 4, (y - 22 * min(1, rise / 5)) / 4; warm = cv2.resize(im * (st(lum, .30, .80) * st(im[..., 2] - im[..., 0], .12, .42))[..., None], (270, 480), interpolation=cv2.INTER_AREA); warm = cv2.GaussianBlur(warm, (0, 0), 1.2); Y, X = np.mgrid[0:480, 0:270].astype(np.float32); acc = np.zeros_like(warm); tot = 0.0
        for i in range(56): t = i / 55; z = 1 - .74 * t; wt = (1 - t) ** 1.25; acc += wt * cv2.remap(warm, cx + (X - cx) * z, cy + (Y - cy) * z, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); tot += wt
        ang = np.arctan2(Y - cy, X - cx); streak = 1 + .55 * np.sin(ang * 23 + f * .021) * np.sin(ang * 9 - f * .013) + .25 * np.sin(ang * 51 - f * .03); far = np.clip(1 - np.hypot(X - cx, Y - cy) / 330, 0, 1); ray = acc / tot * (np.maximum(streak, .15) * far)[..., None]; out += 1.15 * min(1, rise / 4) * cv2.resize(ray, (w, h), interpolation=cv2.INTER_CUBIC)
    if str(f) in E and rise > .05:                                # inside the gap (above the table's edge) dark figures stay dark
        (xa, ya), (xb, yb) = E[str(f)]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); line = (ya + (X / s - xa) * (yb - ya) / (xb - xa)) * s; inside = np.clip((line - Y) / (6 * s), 0, 1); keep = 1 - inside * (1 - st(cv2.GaussianBlur(lum, (0, 0), 1.0 * s), .012, .07)) * .86; out = im + (out - im) * keep[..., None]
    m = out.max(2, keepdims=True); k = np.where(m > .80, .80 + .20 * (1 - np.exp(-(m - .80) / .20)), m) / np.maximum(m, 1e-6); out = out * k   # a soft shoulder keeps the gold golden
    cv2.imwrite(f'{dst}/{n}', np.clip(enc(out) * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); return n
if __name__ == '__main__':
    os.makedirs(dst, exist_ok=True); L = sorted(n for n in os.listdir(src) if n.endswith('.jpg') and n[0] == 'o' and (not want or any(a <= int(n[1:5]) <= b for a, b in want)))
    with ProcessPoolExecutor(4) as ex: k = sum(1 for _ in ex.map(one, L, chunksize=4))
    print(k, 'frames ->', dst)
