"""Data for build_area.py: the real land behind Sukhna Lake, 20 x 20 km. Run on a computer with internet (needs rasterio, numpy, scipy, Pillow):  python3 area_data.py <cache folder>
  -> area.npz (heights, forest, houses, the catchment, 190 marks) and area.jpg (satellite colours). Both are made again from public sources, so they are not in the repository.
Sources: terrain tiles (AWS "elevation-tiles-prod", Terrarium), Copernicus Sentinel-2 of 6 November 2025 (contains modified Copernicus Sentinel data 2025), the lake's outline (OpenStreetMap, lake.json).
The catchment is COMPUTED: every place from which water runs down into the lake (priority flood over the terrain; the stream bed that reaches the lake's eastern tip is read from the map render E1). Published: 42.07 sq km."""
import sys, os, json, math, heapq, subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); W = sys.argv[1]; os.makedirs(W, exist_ok=True); LO, LA, KX, KY = 76.8214, 30.7419, 956.87, 1108.60       # 1 unit = 100 m, origin = the middle of map E1
X0, X1, Y0, Y1, ST = -72.0, 126.0, -52.0, 146.0, .2; xs, ys = np.arange(X0, X1, ST), np.arange(Y0, Y1, ST); lon, lat = LO + xs / KX, LA + ys / KY
# ---- terrain
Z = 13; n = 2 ** Z; tx = lambda lo: (lo + 180) / 360 * n; ty = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / math.pi) / 2 * n; i0, i1, j0, j1 = int(tx(lon[0])), int(tx(lon[-1])), int(ty(lat[-1])), int(ty(lat[0]))
def tile(t):
    p = f'{W}/{Z}_{t[0]}_{t[1]}.png'
    if not os.path.exists(p): subprocess.run(['curl', '-sS', '--fail', '-m', '40', '-o', p, f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{t[0]}/{t[1]}.png'])
    a = np.asarray(Image.open(p).convert('RGB'), float); return t, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
T = np.zeros(((j1 - j0 + 1) * 256, (i1 - i0 + 1) * 256))
with ThreadPoolExecutor(8) as ex:
    for (i, j), a in ex.map(tile, [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]): T[(j - j0) * 256:(j - j0 + 1) * 256, (i - i0) * 256:(i - i0 + 1) * 256] = a
gx, gy = np.meshgrid((tx(lon) - i0) * 256 - .5, (ty(lat) - j0) * 256 - .5); H = nd.map_coordinates(nd.gaussian_filter(T, .8), [gy, gx], order=1)
# ---- satellite colours, forest, built-up land
if not os.path.exists(f'{W}/s2.npz'):
    import rasterio; from rasterio.warp import transform; from rasterio.windows import Window
    b = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/43/R/FQ/2025/11/S2A_43RFQ_20251106_0_L2A/'
    def band(k):
        with rasterio.open(b + k + '.tif') as d:
            (x,), (y,) = transform('EPSG:4326', d.crs, [float(lon[0]) - .004], [float(lat[-1]) + .004]); r, c = d.index(x, y); a = d.read(window=Window(c, r, 2080, 2080)); t = d.window_transform(Window(c, r, 2080, 2080)); return k, a, [t.a, t.b, t.c, t.d, t.e, t.f], d.crs.to_epsg()
    with ThreadPoolExecutor(3) as ex: o = {}; [o.update({k: a, 't': t, 'epsg': e}) for k, a, t, e in ex.map(band, ('TCI', 'B04', 'B08'))]
    np.savez_compressed(f'{W}/s2.npz', **o)
s = np.load(f'{W}/s2.npz'); from rasterio.warp import transform; ta, tb, tc, td, te, tf = s['t']
def grid(m, order, k=1): LX, LY = np.meshgrid(np.linspace(lon[0], lon[-1], len(xs) * k), np.linspace(lat[0], lat[-1], len(ys) * k)); u, v = transform('EPSG:4326', f'EPSG:{int(s["epsg"])}', LX.ravel(), LY.ravel()); c, r = (np.array(u) - tc) / ta - .5, (np.array(v) - tf) / te - .5; return nd.map_coordinates(m.astype(float), [r, c], order=order, mode='nearest').reshape(LX.shape)
rgb = np.stack([grid(s['TCI'][i], 1, 2) for i in range(3)], -1) / 255; g = np.clip(rgb, 0, 1) ** (1 / 1.42) * 1.10; gm = g.mean(-1, keepdims=True); g = np.clip(gm + (g - gm) * 1.32, 0, 1); Image.fromarray((g[::-1] * 255).astype(np.uint8)).save(f'{HERE}/area.jpg', quality=88)
R, N = grid(s['B04'][0], 1), grid(s['B08'][0], 1); ndvi = (N - R) / np.maximum(N + R, 1); t1 = np.stack([grid(s['TCI'][i], 1) for i in range(3)], -1)
# ---- the catchment
LK = np.array(json.load(open(f'{HERE}/lake.json'))['lake']); px = lambda P: [((p[0] - X0) / ST, (p[1] - Y0) / ST) for p in P]; im = Image.new('L', (len(xs), len(ys))); ImageDraw.Draw(im).polygon(px(LK), fill=1); lake = np.asarray(im) > 0
e1 = lambda x, y: ((x - 540) * .03462, -(y - 960) * .03462); ImageDraw.Draw(im).line(px([e1(*p) for p in ((660, 150), (665, 330), (740, 470), (830, 590), (870, 690), (866, 800), (880, 900), (865, 985))]), fill=1, width=3); seed = np.asarray(im) > 0
HH, WW = H.shape; lab = np.full((HH, WW), -1, np.int8); par = np.full(HH * WW, -1, np.int64); order = []; h = []; D = nd.gaussian_filter(H, .6)
for y, x in np.argwhere(seed): lab[y, x] = 1; h.append((D[y, x] - 30, int(y), int(x)))
for y in range(HH):
    for x in ((0, WW - 1) if 0 < y < HH - 1 else range(WW)):
        if lab[y, x] < 0: lab[y, x] = 0; h.append((D[y, x], y, x))
heapq.heapify(h)
while h:
    z, y, x = heapq.heappop(h); order.append(y * WW + x)
    for a, b in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1), (y - 1, x - 1), (y - 1, x + 1), (y + 1, x - 1), (y + 1, x + 1)):
        if 0 <= a < HH and 0 <= b < WW and lab[a, b] < 0: lab[a, b] = lab[y, x]; par[a * WW + b] = y * WW + x; heapq.heappush(h, (max(D[a, b], z + 1e-4), a, b))
acc = np.ones(HH * WW)
for i in reversed(order):
    if par[i] >= 0: acc[par[i]] += acc[i]
acc = acc.reshape(HH, WW) * ST * ST / 100; B = nd.binary_opening((lab == 1) & ~lake, iterations=2); print(f'catchment without the lake {B.sum() * ST * ST / 100:.1f} sq km (published 42.07)')
U = nd.binary_fill_holes(nd.binary_closing(B | lake, iterations=4)); q, k = nd.label(U); U = q == np.argmax(np.bincount(q.ravel())[1:]) + 1; rel = nd.gaussian_filter(nd.maximum_filter(H, 11) - nd.minimum_filter(H, 11), 4); hill = U & (rel > 22); print(f'its hills {hill.sum() * ST * ST / 100:.1f} sq km (published 33.12)')
from rasterio import features; from shapely.geometry import shape, Point
P = max((shape(g_) for g_, v in features.shapes((nd.gaussian_filter(U.astype(float), 2.2) > .5).astype(np.uint8)) if v == 1), key=lambda a: a.area).simplify(1.1); C = np.array(P.exterior.coords)[:-1] * ST + (X0, Y0); print('outline', len(C), 'points')
# ---- 190 marks: only a COUNT, spread over the small streams of the hills (that is where such dams are built); these are not surveyed places
r = np.random.default_rng(190); cand = np.argwhere(hill & (acc > .04) & (acc < 2.5) & (nd.distance_transform_edt(hill) > 4))[:, ::-1] * ST + (X0, Y0); gap, M = 4.4, []; print('stream cells', len(cand), 'accumulation up to', acc[hill].max().round(2), flush=True)
while len(M) < 190 and gap > .5:                                 # the widest even spread that still gives 190
    gap *= .96; Q = cand[r.permutation(len(cand))]; M = []
    while len(Q) and len(M) < 190: M.append(Q[0]); Q = Q[np.hypot(*(Q - Q[0]).T) > gap]
print('marks', len(M), 'closest pair', round(gap * 100), 'm')
np.savez_compressed(f'{HERE}/area.npz', x=xs, y=ys, h=H.astype(np.float32), forest=(ndvi > .52), park=(ndvi > .40) & (ndvi <= .52) & ~lake, built=(ndvi < .34) & (np.abs(t1[..., 0] - t1[..., 2]) < 34) & (t1.mean(-1) > 62) & (rel < 30), inside=U, hill=hill, lake=lake, outline=C.round(2), marks=np.array(M).round(2)); print('area.npz', os.path.getsize(f'{HERE}/area.npz') // 1000, 'kB, area.jpg', os.path.getsize(f'{HERE}/area.jpg') // 1000, 'kB')
json.dump([[round(LO + x / KX, 5), round(LA + y / KY, 5)] for x, y in C], open(f'{W}/catchment.json', 'w'))
