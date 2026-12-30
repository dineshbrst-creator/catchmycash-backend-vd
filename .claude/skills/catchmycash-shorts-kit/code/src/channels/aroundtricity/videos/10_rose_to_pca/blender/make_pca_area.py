"""Draws the ground picture and the positions of houses, trees and cars round the PCA ground from OpenStreetMap data (streets, parks, stream; (c) OpenStreetMap contributors, ODbL). Houses are filled in along the mapped streets, trees along avenues, parks and the stream: an illustration of the area, not a survey. No satellite picture is used.
python3 make_pca_area.py <pca_osm.json>  ->  pca_ground.jpg, pca_area.npz          metres round the middle of the ground (76.73743 E, 30.690816 N), x = east, y = north"""
import sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = json.load(open(sys.argv[1])); X0, X1, Y0, Y1, PX = -1000, 1000, -2700, 800, 1.5; W, H = int((X1 - X0) * PX), int((Y1 - Y0) * PX); q = random.Random(3)
P = lambda L: [((x - X0) * PX, (Y1 - y) * PX) for x, y in L]
RW = {'primary': 10, 'secondary': 10, 'tertiary': 9, 'secondary_link': 7, 'residential': 6.5, 'living_street': 6, 'service': 4.5, 'footway': 2, 'path': 1.6, 'track': 3, 'pedestrian': 4, 'tertiary_link': 6, 'primary_link': 7}
def layer(fn): im = Image.new('L', (W, H), 0); fn(ImageDraw.Draw(im)); return im
def lines(d, L, w): d.line(P(L), fill=255, width=max(1, round(w * PX)), joint='curve'); [d.ellipse([x - w * PX / 2, y - w * PX / 2, x + w * PX / 2, y + w * PX / 2], fill=255) for x, y in P(L)]
choe = [L for t, n, L in D['w']]; WAYS = [(t, L) for t, L in D['r']]
roads = layer(lambda d: [lines(d, L, RW.get(t, 4)) for t, L in WAYS]); big = layer(lambda d: [lines(d, L, RW[t]) for t, L in WAYS if t in ('primary', 'secondary', 'tertiary')])
parks = layer(lambda d: [d.polygon(P(L), fill=255) for t, n, L in D['a'] if t in ('park', 'garden', 'grassland', 'playground') and len(L) > 3]); st = lambda r: (lambda d: d.ellipse([(0 - r - X0) * PX, (Y1 - r) * PX, (r - X0) * PX, (Y1 + r) * PX], fill=255))
stad = layer(st(128)); near = layer(lambda d: [lines(d, L, 150) for L in choe]); bank = layer(lambda d: [lines(d, L, 46) for L in choe]); bed = layer(lambda d: [lines(d, L, 24) for L in choe])
HO = [(-216.5, -206.9), (-213.4, -178), (-206, -138), (-197.6, -111), (-191, -104.5), (-182, -96), (-160, -84), (-120, -84), (-98, -92), (-88, -110), (-86, -190), (-92, -226), (-120, -268), (-180, -270), (-212, -252)]; hock = layer(lambda d: d.polygon(P(HO), fill=255))
A = lambda im: np.asarray(im) > 90
base = np.zeros((H, W, 3), np.float32); base[:] = (124, 132, 94); n = np.asarray(Image.fromarray((np.random.default_rng(1).random((H // 12, W // 12)) * 255).astype(np.uint8)).resize((W, H), 3), np.float32) / 255; n2 = np.asarray(Image.fromarray((np.random.default_rng(2).random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), 3), np.float32) / 255
def put(mask, c, soft=2): m = np.asarray(mask.filter(ImageFilter.GaussianBlur(soft)), np.float32)[..., None] / 255; base[:] = base * (1 - m) + np.array(c, np.float32) * m
put(near.filter(ImageFilter.GaussianBlur(10)), (74, 104, 58), 6); put(parks, (96, 134, 66)); put(bank, (112, 126, 74), 5); put(bed, (138, 124, 92), 3); put(layer(st(150)), (112, 124, 84), 6); put(hock.filter(ImageFilter.MaxFilter(21)), (140, 128, 106), 3); base *= (.88 + .22 * n[..., None]) * (.90 + .20 * n2[..., None]); put(roads, (98, 99, 98), .8)
mid = layer(lambda d: [d.line(P(L), fill=255, width=1) for t, L in WAYS if t in ('primary', 'secondary', 'tertiary')]); put(mid, (190, 186, 172), .4); Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save('pca_ground.jpg', quality=90)
taken = A(roads.filter(ImageFilter.MaxFilter(5))) | A(parks) | A(stad) | A(hock.filter(ImageFilter.MaxFilter(25))) | A(near); taken[:, :] |= False
def free(x, y, r): i, j, k = int((Y1 - y) * PX), int((x - X0) * PX), max(1, int(r * PX)); return 0 <= i - k and i + k < H and 0 <= j - k and j + k < W and not taken[i - k:i + k + 1, j - k:j + k + 1].any()
def take(x, y, r): i, j, k = int((Y1 - y) * PX), int((x - X0) * PX), max(1, int(r * PX)); taken[max(0, i - k):i + k + 1, max(0, j - k):j + k + 1] = True
def along(L, step):
    d = 0.0
    for (x0, y0), (x1, y1) in zip(L, L[1:]):
        s = math.hypot(x1 - x0, y1 - y0)
        while d < s: t = d / s; yield x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, math.atan2(y1 - y0, x1 - x0); d += step
        d -= s
houses, trees, cars = [], [], []; NE, BA, RO, PA, ST_, HK = A(near), A(bank), A(roads), A(parks), A(layer(st(140))), A(hock)
# the block that stands on the aerial beside the ground: practice hall and club house, left free. Rows of houses along the residential streets
for t, L in WAYS:
    if t not in ('residential', 'living_street', 'service'): continue
    for x, y, a in along(L, 9.4):
        for e in (-1, 1):
            o = RW[t] / 2 + 10.0; hx, hy = x - math.sin(a) * o * e, y + math.cos(a) * o * e
            if free(hx, hy, 4.0): houses.append((hx, hy, a + (0 if e < 0 else math.pi), q.uniform(.86, 1.05), q.uniform(.75, 1.35), q.randrange(6))); take(hx, hy, 3.4)
for t, L in WAYS:
    if t in ('primary', 'secondary', 'tertiary'):
        for x, y, a in along(L, 10.5):
            for e in (-1, 1):
                o = q.uniform(8, 11); tx, ty = x - math.sin(a) * o * e, y + math.cos(a) * o * e
                if math.hypot(tx, ty) > 128 and not RO[min(H - 1, max(0, int((Y1 - ty) * PX))), min(W - 1, max(0, int((tx - X0) * PX)))]: trees.append((tx, ty, q.uniform(0, 6), q.uniform(.75, 1.15), q.randrange(6)))
        for x, y, a in along(L, 34):
            if q.random() < .55: cars.append((x + q.uniform(-1.5, 1.5) , y, a + (math.pi if q.random() < .5 else 0), 1.0, q.randrange(5)))
for _ in range(100000):
    x, y = q.uniform(X0 + 5, X1 - 5), q.uniform(Y0 + 5, Y1 - 5); i, j = int((Y1 - y) * PX), int((x - X0) * PX)
    if RO[i, j] or ST_[i, j] or HK[i, j]: continue
    wood = NE[i, j] and not BA[i, j]; dens = .62 if wood and y > -60 else .34 if wood else .10 if PA[i, j] else .13 if not taken[i, j] else 0
    if q.random() < dens: trees.append((x, y, q.uniform(0, 6), q.uniform(.7, 1.2), q.randrange(6)))
line = [p for L in choe for p in L]                              # the stream as one line from north to south
S0 = [L for L in choe]; # trees round the ground, the practice field to the north-east
for _ in range(260):
    a, r_ = q.uniform(0, math.tau), q.uniform(134, 172); x, y = r_ * math.cos(a), r_ * math.sin(a); i, j = int((Y1 - y) * PX), int((x - X0) * PX)
    if not RO[i, j] and not (1.35 < a < 2.4 and r_ < 150) and not HK[i, j]: trees.append((x, y, q.uniform(0, 6), q.uniform(.6, 1.0), q.randrange(6)))
print('stream parts', [(len(L), L[0], L[-1]) for L in S0]); print('houses', len(houses), 'trees', len(trees), 'cars', len(cars), 'picture', W, H)
jj, ii = np.meshgrid(np.clip(((np.linspace(X0, X1, 401) - X0) * PX).astype(int), 0, W - 1), np.clip(((Y1 - np.linspace(Y0, Y1, 701)) * PX).astype(int), 0, H - 1)); BIG = A(big.filter(ImageFilter.MaxFilter(9)))[ii, jj]
np.savez_compressed('pca_area.npz', road=BIG, houses=np.array(houses, np.float32), trees=np.array(trees, np.float32), cars=np.array(cars, np.float32), hockey=np.array(HO, np.float32), ext=np.array([X0, X1, Y0, Y1], np.float32), **{f'choe{i}': np.array(L, np.float32) for i, L in enumerate(S0)})
