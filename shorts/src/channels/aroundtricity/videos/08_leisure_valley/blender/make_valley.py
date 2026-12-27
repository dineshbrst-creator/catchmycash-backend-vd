"""valley.npz + three ground pictures for the 3D scenes: the real corridor of Leisure Valley as an architect's model.
Sector roads, streets, parks, large buildings and the seasonal stream: OpenStreetMap contributors, ODbL. INVENTED: the depth of the valley (about ten times too deep, so that it can be seen), small houses, trees,
flower beds, paths, colours, and the look of the land before the city. Nothing comes from satellite pictures.
  python make_valley.py <folder with OpenStreetMap .xml tiles> <out folder> [nopix]        (needs numpy, scipy, shapely, triangle, pillow; nopix = keep the ground pictures)
Units: 1 = 100 m. +y = up the valley (55 degrees from north), +x = to its right, origin = the camera point of map 04 (30.743 N, 76.7665 E)."""
import sys, glob, math, random, os, numpy as np, shapely, triangle, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d, distance_transform_edt, map_coordinates
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
SRC, OUT = sys.argv[1], sys.argv[2]; LON0, LAT0, AZ = 76.7665, 30.743, math.radians(55); KX, KY = 111320 * math.cos(math.radians(30.743)), 110860; R = random.Random(8); G = np.random.default_rng(8)
X0, X1, Y0, Y1 = -16.5, 16.5, -41.5, 46.5; PX = .0125; NX, NY = round((X1 - X0) / PX), round((Y1 - Y0) / PX); AREA = box(X0, Y0, X1, Y1)
def ll(lon, lat): x, y = (lon - LON0) * KX / 100, (lat - LAT0) * KY / 100; return (x * math.cos(AZ) - y * math.sin(AZ), x * math.sin(AZ) + y * math.cos(AZ))
N, W = {}, {}
for f in sorted(glob.glob(SRC + '/7*.xml')):
    for e in ET.parse(f).getroot():
        if e.tag == 'node': N[e.get('id')] = ll(float(e.get('lon')), float(e.get('lat')))
        elif e.tag == 'way': W[e.get('id')] = ([n.get('ref') for n in e.findall('nd')], {t.get('k'): t.get('v') for t in e.findall('tag')})
P = lambda r: [N[n] for n in r if n in N]
def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g] if g.area > 1e-4 else []
    return [q for h in getattr(g, 'geoms', ()) for q in polys(h)]
# ---------------------------------------------------------------- number fields
def _hash(ix, iy, s): n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return (((n ^ (n >> 16)) & 0xffff) / 65535.0).astype(np.float32)
def vn(x, y, s=0): ix, iy = np.floor(x), np.floor(y); u, v = x - ix, y - iy; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); a, b, c, d = _hash(ix, iy, s), _hash(ix + 1, iy, s), _hash(ix, iy + 1, s), _hash(ix + 1, iy + 1, s); return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
def fbm(x, y, s=0, o=4, g=.5):
    t = k = 0.0; a = 1.0
    for i in range(o): t = t + a * vn(x * 2 ** i + 17.3 * i, y * 2 ** i - 9.1 * i, s + 31 * i); k += a; a *= g
    return t / k
sm = lambda x, a=0.0, b=1.0: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); S = lambda h: np.array([(lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)], np.float32)
# ---------------------------------------------------------------- the valley: the mapped stream from Sector 10 down, above it the middle of the parks up to Rajendra Park
A = P(W['129020014'][0]) + P(W['129779631'][0])[1:]; TOP = [(-4.6, 44.2), (-3.4, 42.4), (-1.9, 40.2), (-.2, 38.0), (1.2, 35.8), (2.1, 33.6), (2.5, 32.0), (3.1, 30.2), (4.1, 28.2)]; A = np.array(TOP + A)
def smooth_line(A, w, step=.05):
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; t = np.arange(0, L[-1], step); Q = np.stack([np.interp(t, L, A[:, i]) for i in (0, 1)], 1); return np.stack([gaussian_filter1d(Q[:, i], w / step, mode='nearest') for i in (0, 1)], 1)
AX, CH = smooth_line(A, .75), smooth_line(A, .22); AX, CH = [q[(q[:, 1] > Y0 - 1.5) & (np.arange(len(q)) < np.argmax(q[:, 1] < Y0 - 1.5) + 1)] for q in (AX, CH)]
print('valley line', len(AX), 'points, from', AX[0].round(1), 'to', AX[-1].round(1), 'length', round(np.linalg.norm(np.diff(AX, axis=0), axis=1).sum() / 10, 2), 'km')
KA, KC = cKDTree(AX), cKDTree(CH); TA = np.linspace(0, 1, len(AX)); YA = AX[:, 1]
DEEP = float(os.environ.get('VALLEY_DEPTH', .42))                # share of the depth of v1 (v1 = 1.0: 105 to 155 m in scale). The real valley is about 3 to 8 m deep (terrain data, facts.md), so .42 (45 to 65 m, the stream bed 10 m deeper) is still drawn 10 to 20 times too deep, on purpose: it has to be seen, and the picture says "Gehraai badha kar dikhayi"
def depth_at(y): return DEEP * np.interp(y, [-42, -30, -10, 8, 22, 30, 36, 44], [1.55, 1.45, 1.30, 1.20, 1.05, .80, .50, .12])
def half_width(y): return np.interp(y, [-42, -30, -10, 8, 22, 30, 36, 44], [2.75, 2.65, 2.6, 2.6, 2.7, 2.6, 2.4, 2.2])
def land(x, y):                                                # height of the ground, distance to the valley line over its half width, distance to the stream
    q = np.stack([x.ravel(), y.ravel()], 1); s, i = KA.query(q, workers=-1); c, j = KC.query(q, workers=-1); s, c = s.reshape(x.shape), c.reshape(x.shape); ya = YA[i].reshape(x.shape); yc = CH[j, 1].reshape(x.shape)
    w = half_width(ya) * (1 + .34 * (fbm(x * .42, y * .42, 3, 3) - .5)); gul = np.abs(2 * fbm(ya * .95 + 7, s * .22 + 40 * (x > AX[i, 0].reshape(x.shape)), 11, 3) - 1); u = s / w; u2 = u * (1 + .30 * (.5 - gul) * sm(u, .25, .6) * (1 - sm(u, .95, 1.3)))
    d = depth_at(ya) * (1 - sm(u2, .12, 1.0)) ** 1.15; ch = np.interp(yc, [-42, 10, 30, 32.6, 33.4], [.19, .16, .10, .05, 0.0]) * (.62 + .76 * fbm(yc * 1.35 + 3, 0 * yc, 51, 3)); ch = ch * (1 + 1.1 * (fbm(x * 2.6, y * 2.6, 52, 3) - .5)); tr = .10 * (1 - sm(c, ch * .55, ch * 1.35 + 1e-3)) * (ch > .01); z = -d - tr + .035 * (fbm(x * .8, y * .8, 21, 3) - .5) * (1 + 2 * (d > .05)); return z, u, np.where(ch > .01, c / np.maximum(ch, 1e-3), 99.0)
# ---------------------------------------------------------------- roads
line = lambda ks: [LineString(P(r)) for r, t in W.values() if t.get('highway') in ks and len(P(r)) > 1]
dual = [l for l in line(('secondary', 'trunk', 'primary', 'secondary_link', 'trunk_link')) if l.intersects(AREA)]; ter = [l for l in line(('tertiary', 'tertiary_link')) if l.intersects(AREA)]; res = [l for l in line(('residential', 'living_street', 'unclassified', 'service')) if l.intersects(AREA)]; foot = [l for l in line(('footway', 'path', 'pedestrian', 'cycleway')) if l.intersects(AREA)]
C2 = unary_union([l.buffer(.062, quad_segs=3) for l in dual]); CLOSED = C2.buffer(.11, quad_segs=5).buffer(-.11, quad_segs=5); BIG = C2.intersection(AREA).simplify(.004); MED = unary_union([q for q in polys(CLOSED.difference(C2.buffer(.004))) if .002 < q.area < 6]).intersection(AREA).simplify(.004)
TER = unary_union([l.buffer(.052, quad_segs=3) for l in ter]).difference(CLOSED).intersection(AREA).simplify(.004); ROAD3 = unary_union([CLOSED, TER]).intersection(AREA); print('main roads', round(BIG.area, 1), 'medians', round(MED.area, 1), 'inner roads', round(TER.area, 1), 'units2')
def tri(g, area=.03, seg=.22):
    V, F, n = [], [], 0
    for q in [r for h in polys(shapely.set_precision(g, .0005)) for r in polys(shapely.segmentize(h, seg).buffer(0))]:
        pts, sg, holes = [], [], []
        for ri, ring in enumerate([q.exterior, *q.interiors]):
            c = list(ring.coords)[:-1]; i = len(pts); pts += c; sg += [(i + a, i + (a + 1) % len(c)) for a in range(len(c))]
            if ri: h = Polygon(ring).representative_point(); holes.append((h.x, h.y))
        d = dict(vertices=np.array(pts), segments=np.array(sg))
        if holes: d['holes'] = np.array(holes)
        t = triangle.triangulate(d, f'pq12a{area}')
        if 'triangles' in t: V.append(t['vertices']); F.append(t['triangles'] + n); n += len(t['vertices'])
    return np.concatenate(V).astype(np.float32), np.concatenate(F).astype(np.int32)
out = {}
for nm, g in (('road', BIG), ('median', MED), ('inner', TER)): out[nm + '_v'], out[nm + '_f'] = tri(g); print(nm, len(out[nm + '_v']), 'points')
# outer walls of the road decks (for the bridges over the valley)
rim = [];  [rim.extend(zip(list(r.coords)[:-1], list(r.coords)[1:])) for q in polys(shapely.segmentize(ROAD3, .25)) for r in (q.exterior, *q.interiors)]; out['rim'] = np.array(rim, np.float32)
# ---------------------------------------------------------------- parks
park, pitch = [], []; IDS = {'rose': '129720601', 'shanti': '129720606', 'fragrance': '129473468', 'rajendra': '129779632', 'bougainvillea': '129779630', 'spring53': '785088196'}; NAMED = {k: Polygon(P(W[v][0])).buffer(0) for k, v in IDS.items()}
for r, t in W.values():
    p = P(r)
    if len(p) < 4 or r[0] != r[-1]: continue
    g = Polygon(p).buffer(0)
    if not g.intersects(AREA): continue
    if t.get('leisure') in ('park', 'garden', 'common') or t.get('landuse') in ('grass', 'recreation_ground', 'forest') or t.get('natural') in ('wood', 'grassland'): park.append(g)
    elif t.get('leisure') in ('pitch', 'stadium', 'playground', 'track'): pitch.append(g)
PARK = unary_union(park).intersection(AREA); PITCH = unary_union(pitch).intersection(AREA); LINE = LineString(AX); BELT = unary_union([q for q in polys(PARK.buffer(.03)) if q.intersects(LINE.buffer(.7)) and q.area > .15]).union(unary_union(list(NAMED.values()))).intersection(AREA)
print('parks', round(PARK.area), 'of them along the valley', round(BELT.area), 'units2 =', round(BELT.area), 'ha; named', {k: round(v.area, 1) for k, v in NAMED.items()})
# ---------------------------------------------------------------- pixel masks
def mask(gs, w=None):
    im = Image.new('L', (NX, NY), 0); d = ImageDraw.Draw(im); q = lambda c: [((x - X0) / PX, (Y1 - y) / PX) for x, y in c]
    for g in gs:
        if w: d.line(q(g.coords), fill=255, width=max(1, round(w / PX)), joint='curve')
        else:
            for p in polys(g):
                d.polygon(q(p.exterior.coords), fill=255)
                for h in p.interiors: d.polygon(q(h.coords), fill=0)
    return np.asarray(im, np.float32) / 255
xx, yy = np.meshgrid(X0 + (np.arange(NX) + .5) * PX, Y1 - (np.arange(NY) + .5) * PX); xx, yy = xx.astype(np.float32), yy.astype(np.float32)
# the land at a quarter of the resolution is fine enough for colours
zq, uq, cq = land(xx[::4, ::4], yy[::4, ::4]); up = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((NX, NY), Image.BICUBIC)); Z, U, C = up(zq), up(uq), up(np.minimum(cq, 9))
mR, mP, mB, mPi, mS, mF = mask([ROAD3]), mask(polys(PARK)), mask(polys(BELT)), mask(polys(PITCH)), mask(res, .055), mask(foot, .045)
inval = 1 - sm(U, .92, 1.08); mB = np.maximum(mB * (U < 2.4), 0); BELTM = np.clip(np.maximum(gaussian_filter(mB, 2.0), inval), 0, 1)
# invented garden paths: two gentle lines that wander along the valley
W1 = []
for sd, amp, ph in ((-1, .30, .4), (1, .34, 2.1)):
    T_ = np.gradient(AX, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; Nn = np.stack([-T_[:, 1], T_[:, 0]], 1); s = np.arange(len(AX)) * .05; o = sd * (.95 + amp * np.sin(s * .55 + ph) + .22 * np.sin(s * 1.27 + 2 * ph)); W1.append(LineString((AX + Nn * o[:, None])[::3]))
wander = mask(W1, .058) * (yy > -41.5) * (yy < 43); PATHS = np.clip(gaussian_filter(np.maximum(wander, mF * (BELTM > .4)), .8) * 1.15, 0, 1)
# ---------------------------------------------------------------- colours (linear light)
def blend(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
n1, n2, n3 = fbm(xx * .5, yy * .5, 5, 4), fbm(xx * 3.1, yy * 3.1, 6, 4), fbm(xx * 14, yy * 14, 7, 3); base = np.ones((NY, NX, 3), np.float32)
stripe = (.5 + .5 * np.sin((xx * .8 + yy * .6) * 34)) ** .8                                                  # mown stripes in the garden lawns
lawn = blend(base * S('#3C8F3C'), base * S('#69B54A'), np.clip(.25 + .55 * n1 + .30 * (stripe - .5), 0, 1)); lawn = blend(lawn, base * S('#2F7A38'), sm(n2, .55, .8) * .45); slope = np.hypot(*np.gradient(gaussian_filter(Z, 3), PX)); slope = np.clip(slope / DEEP, 0, 2)                                       # the colours of the banks do not depend on the drawn depth
sand = blend(base * S('#D9C08C'), base * S('#F0E0B8'), np.clip(n2 * .7 + n3 * .5, 0, 1)); sand = blend(sand, base * S('#8F7A58'), sm(n3, .60, .78) * .55); grav = blend(base * S('#9A8B70'), base * S('#C4B28C'), np.clip(1.5 * n3 - .1, 0, 1)); damp = 1 - sm(np.abs(C - .30 - .55 * (fbm(yy * .9, xx * .9, 44, 2) - .5)), .10, .42); sand = blend(sand, grav, sm(fbm(xx * 1.7, yy * 1.7, 43, 3), .44, .60) * .8); sand = blend(sand, base * S('#7D6748'), damp * .42)
bed = (1 - sm(C, .80, 1.20)); wetline = (1 - sm(C, .14, .36)) * sm(fbm(xx * .9, yy * .9, 41, 2), .54, .60)       # a dry, sandy stream bed; only here and there a shallow pool
plot = blend(base * S('#CDBE98'), base * S('#BDB488'), np.clip(1.6 * n1 - .3, 0, 1)); plot = blend(plot, base * S('#DDCFAA'), sm(n2, .5, .75) * .6); cellx, celly = np.floor((xx + 9.2) / 8.05), np.floor((yy + 9.0) / 12.9); plot *= (1 + .10 * (_hash(cellx, celly, 77) - .5))[..., None]
city = blend(plot, base * S('#8FB36B') * (.85 + .3 * n2[..., None]), gaussian_filter(np.maximum(mP, mPi), 1.2) * .9); city = blend(city, base * S('#E4D9BA'), gaussian_filter(mS, .7) * .95); city = blend(city, lawn, BELTM); city = blend(city, base * S('#4E8B3A') * (.75 + .5 * n2[..., None]), BELTM * sm(slope, .55, 1.1) * .55)
city = blend(city, base * S('#F1E3BE'), PATHS * (BELTM > .05)); city = blend(city, sand, bed); city = blend(city, base * S('#5F8E83'), wetline * bed * .85)
cells = G.uniform(size=(900, 2)) * (X1 - X0 + 4, Y1 - Y0 + 4) + (X0 - 2, Y0 - 2); an = .35; co, si = math.cos(an), math.sin(an); wx, wy = xx[::4, ::4] + .35 * (fbm(xx[::4, ::4] * .6, yy[::4, ::4] * .6, 61, 2) - .5), yy[::4, ::4] + .35 * (fbm(xx[::4, ::4] * .6, yy[::4, ::4] * .6, 62, 2) - .5)
rotq = lambda x, y: np.stack([(x * co - y * si) * 1.0, (x * si + y * co) * .62], -1); KT = cKDTree(rotq(cells[:, 0], cells[:, 1])); dd, ii = KT.query(rotq(wx, wy).reshape(-1, 2), k=2, workers=-1); fi = ii[:, 0].reshape(wx.shape); edge = (dd[:, 1] - dd[:, 0]).reshape(wx.shape)
CROP = np.stack([S(h) for h in ('#A5A755', '#B3AF60', '#98A44F', '#BAB168', '#92A14A', '#ABA95A', '#BDB26A', '#9EA953')]); field = CROP[G.integers(0, 8, len(cells))][fi]; bund = (1 - sm(edge, .01, .09)) * .45; field = field * (1 - bund[..., None]) + S('#6E7F3A') * bund[..., None]; field = np.stack([up(field[..., i]) for i in range(3)], -1)
wild = blend(field * (.82 + .36 * n2[..., None]), base * S('#97A152') * (.86 + .28 * n1[..., None]), .35 + .60 * sm(n1, .42, .60)); green = blend(base * S('#587F35'), base * S('#86A84B'), np.clip(.2 + .8 * n2, 0, 1)); nature = blend(wild, green, np.clip(1 - sm(U, .85, 1.35), 0, 1)); soil = blend(base * S('#8A5A34'), base * S('#B98552'), np.clip(1.3 * n3, 0, 1)); nature = blend(nature, soil, sm(slope, .62, 1.15) * sm(n2, .30, .62) * .85 * inval); nature = blend(nature, sand, 1 - sm(C, .95, 1.75)); nature = blend(nature, base * S('#5F8E83'), wetline * bed * .8)
def save(a, name, q=93): a = np.clip(a, 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(f'{OUT}/{name}.jpg', quality=q, subsampling=0); print(name, os.path.getsize(f'{OUT}/{name}.jpg') // 1000, 'kB')
'nopix' in sys.argv or (save(city, 'ground_city'), save(nature, 'ground_nature'))
# ---------------------------------------------------------------- the ground mesh: finer near the valley and near the cut edge
gx = np.unique(np.r_[np.arange(X0, -5.0, .11), np.arange(-5.0, 9.0, .055), np.arange(9.0, X1, .11), X1].round(5)); gy = np.unique(np.r_[np.arange(Y0, -30, .05), np.arange(-30, Y1, .10), Y1].round(5)); gX, gY = np.meshgrid(gx, gy); z, u, c = land(gX, gY); out.update(gx=gx.astype(np.float32), gy=gy.astype(np.float32), gz=z.astype(np.float32), gu=np.minimum(u, 9).astype(np.float32), gc=np.minimum(c, 9).astype(np.float32)); print('ground', z.shape, 'lowest', z.min().round(2))
from scipy.interpolate import RegularGridInterpolator
hz, hu, hc = [RegularGridInterpolator((gy, gx), a, bounds_error=False, fill_value=None) for a in (z, np.minimum(u, 9), np.minimum(c, 9))]; at = lambda f, x, y: f(np.stack([np.asarray(y, float).ravel(), np.asarray(x, float).ravel()], 1))
# ---------------------------------------------------------------- buildings
OCC = np.maximum.reduce([gaussian_filter(mR, 1.5) > .02, mP > .5, mPi > .5, mS > .5, inval > .03, BELTM > .5]).astype(np.uint8); BIGB, H = [], []
def pix(x, y): return (np.asarray(x) - X0) / PX, (Y1 - np.asarray(y)) / PX
def put_poly(c, val):                                          # a building claims its ground; False if something is already there
    a, b = pix(*np.array(c).T); x0, x1, y0, y1 = int(a.min()) - 1, int(a.max()) + 2, int(b.min()) - 1, int(b.max()) + 2
    if x0 < 2 or y0 < 2 or x1 >= NX - 2 or y1 >= NY - 2: return False
    im = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(im).polygon([(p - x0, q - y0) for p, q in zip(a, b)], fill=1); m = np.asarray(im) > 0; w = OCC[y0:y1, x0:x1]
    if (w[m] > 0).any(): return False
    w[m] = val; return True
for r, t in W.values():                                        # large mapped buildings keep their real outline
    p = P(r)
    if 'building' in t and len(p) > 3 and r[0] == r[-1]:
        g = Polygon(p).buffer(0).simplify(.012)
        if g.geom_type == 'Polygon' and g.area > .045 and AREA.buffer(-.15).contains(g):
            a, b = pix(*np.array(g.exterior.coords).T); cx, cy = g.centroid.x, g.centroid.y
            if at(hu, [cx], [cy])[0] < 1.12: continue
            im = Image.new('L', (NX, NY), 0) if False else None; put_poly(list(g.exterior.coords), 2); BIGB.append((g, R.uniform(.28, .46) if g.area < .2 else R.uniform(.34, .56)))
for l in res + ter:
    if l.length < .45: continue
    ds = .43; hw = .052 if l in ter else .032; n = max(1, int(l.length // ds)); ds = l.length / n if n < 3 else ds
    for i in range(n):
        for sd in (-1, 1):
            if R.random() < .06: continue
            a, b = l.interpolate((i + .5) * ds - .01), l.interpolate((i + .5) * ds + .01); ux, uy = b.x - a.x, b.y - a.y; q = math.hypot(ux, uy) or 1; ux, uy = ux / q, uy / q; w, d = ds - R.uniform(.055, .11), R.uniform(.215, .265); o = hw + .035 + d / 2; cx, cy = a.x - uy * sd * o, a.y + ux * sd * o
            c = [(cx + ux * x * w / 2 - uy * y * d / 2, cy + uy * x * w / 2 + ux * y * d / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if X0 + .1 < cx < X1 - .1 and Y0 + .1 < cy < Y1 - .1 and put_poly(c, 3): H.append((cx, cy, w / 2, d / 2, math.atan2(uy, ux), R.choice((.17, .20, .20, .24, .29)) * R.uniform(.94, 1.08), R.randrange(8), R.random(), sd))
n_street = len(H)                                               # the blocks between the mapped streets: more rows, parallel to the sector roads
for y in np.arange(Y0 + .22, Y1 - .2, .39):
    for x in np.arange(X0 + .25, X1 - .2, .45):
        if R.random() < .20: continue
        w, d, t = R.uniform(.31, .37), R.uniform(.215, .255), math.radians(-1.0) + (math.pi / 2 if R.random() < .12 else 0); cx, cy = x + R.uniform(-.02, .02), y + R.uniform(-.015, .015); c = [(cx + i * w / 2 * math.cos(t) - j * d / 2 * math.sin(t), cy + i * w / 2 * math.sin(t) + j * d / 2 * math.cos(t)) for i, j in ((-1.12, -1.14), (1.12, -1.14), (1.12, 1.14), (-1.12, 1.14))]
        if put_poly(c, 3): H.append((cx, cy, w / 2, d / 2, t, R.choice((.17, .20, .20, .24, .29)) * R.uniform(.94, 1.08), R.randrange(8), R.random(), R.choice((-1, 1))))
print('houses along streets', n_street, 'in the blocks', len(H) - n_street)
out['house'] = np.array(H, np.float32); print('small houses', len(H), 'large buildings', len(BIGB))
BV, BF, BO, RV, RF, RO = [], [], [], [], [], []                 # walls (quads) and roofs of the large buildings; BO/RO = (building, height share, u, v)
for bi, (g, h) in enumerate(BIGB):
    g = shapely.geometry.polygon.orient(shapely.set_precision(g, .001)); 
    if g.geom_type != 'Polygon' or g.is_empty: continue
    e = list(g.exterior.coords)[:-1]; s = 0
    for a, b in zip(e, e[1:] + e[:1]): l = math.dist(a, b); i = len(BV); BV += [(*a, 0), (*b, 0), (*b, h), (*a, h)]; BO += [(bi, l, 0, 0), (bi, l, 1, 0), (bi, l, 1, 1), (bi, l, 0, 1)]; BF.append((i, i + 1, i + 2, i + 3)); s += l
    t = triangle.triangulate(dict(vertices=np.array(e), segments=np.array([(i, (i + 1) % len(e)) for i in range(len(e))])), 'p'); i = len(RV); RV += [(x, y, h) for x, y in t['vertices']]; RO += [bi] * len(t['vertices']); RF += [tuple(k + i for k in f) for f in t['triangles']]
out.update(bigv=np.array(BV, np.float32), bigf=np.array(BF, np.int32), bigo=np.array(BO, np.float32), roofv=np.array(RV, np.float32), rooff=np.array(RF, np.int32), roofo=np.array(RO, np.int32), bigc=np.array([(g.centroid.x, g.centroid.y, h) for g, h in BIGB], np.float32))
# ---------------------------------------------------------------- trees: (x, y, z, size, kind, group)   group 0 = leaves with the city, 1 = always there, 2 = only before the city, 3 = comes with the gardens
T, cell = [], {}; NOB = np.maximum.reduce([gaussian_filter(mR, 1.0) > .05, OCC > 1, mPi > .5]); NOP = np.maximum(PATHS > .25, C < 1.35)
def tree(x, y, s, kind, grp, dmin, soft=False):
    if not (X0 + .08 < x < X1 - .08 and Y0 + .06 < y < Y1 - .08): return False
    a, b = pix(x, y); a, b = int(a), int(b)
    if NOB[b, a] or (not soft and NOP[b, a]): return False
    k = (int(x // .4), int(y // .4))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for u_, v_, m in cell.get((k[0] + i, k[1] + j), ()):
                if (u_ - x) ** 2 + (v_ - y) ** 2 < (.5 * (dmin + m)) ** 2: return False
    cell.setdefault(k, []).append((x, y, dmin)); T.append((x, y, 0, s, kind, grp)); return True
for l in dual:                                                 # two rows on both sides of the sector roads
    for i in range(int(l.length // .215)):
        a, b = l.interpolate(i * .215), l.interpolate(i * .215 + .02); ux, uy = b.x - a.x, b.y - a.y; q = math.hypot(ux, uy) or 1
        for o in (-.185, .185):
            if R.random() < .86: tree(a.x - uy / q * o + R.gauss(0, .014), a.y + ux / q * o + R.gauss(0, .014), R.uniform(.95, 1.30), R.choice((0, 1, 2, 3, 0, 1, 4)), 0, .205)
for l in ter:
    for i in range(int(l.length // .26)):
        a, b = l.interpolate(i * .26), l.interpolate(i * .26 + .02); ux, uy = b.x - a.x, b.y - a.y; q = math.hypot(ux, uy) or 1
        for o in (-.10, .10):
            if R.random() < .75: tree(a.x - uy / q * o, a.y + ux / q * o, R.uniform(.75, 1.05), R.choice((0, 1, 2, 3)), 0, .18)
n0 = len(T)
for l in res:
    for i in range(int(l.length // .62)):
        a = l.interpolate((i + R.random()) * .62); o = R.choice((-1, 1)) * R.uniform(.05, .08); tree(a.x + o, a.y + R.uniform(-.05, .05), R.uniform(.55, .82), R.choice((0, 1, 2, 3, 5)), 0, .17)
n1_ = len(T)
for q in polys(PARK.difference(BELT)):                         # small parks inside the sectors
    x0, y0, x1, y1 = q.bounds; k = int(q.area * 9); shapely.prepare(q)
    for _ in range(k):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        if q.contains(Point(x, y)): tree(x, y, R.uniform(.8, 1.25), R.choice((0, 1, 2, 3)), 0, .22)
n2_ = len(T); clump = lambda x, y, s: float(fbm(np.array([x * .62]), np.array([y * .62]), s, 2)[0]); shapely.prepare(BELT); by = AX[:, 1]
for _ in range(60000):                                         # the valley: loose groves, open lawns between them
    i = R.randrange(len(AX)); a = R.uniform(0, TAU := 2 * math.pi); r = R.uniform(0, 4.6) ** 1.0; x, y = AX[i, 0] + r * math.cos(a), AX[i, 1] + r * math.sin(a)
    if not (X0 < x < X1 and Y0 < y < Y1): continue
    u_ = float(at(hu, [x], [y])[0]); inside_ = BELT.contains(Point(x, y)) if u_ > .98 else True
    if u_ > 2.3 or not inside_: continue
    c_ = clump(x, y, 91); pr = (.16 + 1.5 * max(0, c_ - .47)) * (1.25 if u_ > .62 else .62)
    if R.random() > pr: continue
    kind = R.choices((0, 1, 2, 3, 6, 7, 8, 9), (5, 5, 5, 4, .8, .7, .8, .6))[0]; tree(x, y, R.uniform(1.05, 1.95) * (1.12 if u_ > .5 else .85), kind, 1 if kind < 4 and R.random() < .42 else 3, R.uniform(.25, .38))
    if len(T) - n2_ > 6200: break
n3_ = len(T); keep = [t for t in T]; T, NOB_, cell2 = [], NOB, cell; cell = {}; NOB = np.zeros_like(NOB)      # trees of the open land: they may stand where a road or a house will be
for _ in range(9000):
    x, y = R.uniform(X0, X1), R.uniform(Y0, Y1); u_ = float(at(hu, [x], [y])[0])
    if u_ < 1.05: continue
    c_ = clump(x * .8, y * .8, 131)
    if R.random() < (.06 + 3.2 * max(0, c_ - .60)) * (1.8 if u_ < 1.8 else 1): tree(x, y, R.uniform(1.1, 2.0), R.choice((0, 1, 2, 3)), 2, .32)
T = keep + T; T = np.array(T); T[:, 2] = at(hz, T[:, 0], T[:, 1]); out['tree'] = T.astype(np.float32); print('trees: sector roads', n0, 'streets', n1_ - n0, 'small parks', n2_ - n1_, 'valley', n3_ - n2_, 'open land', len(T) - n3_)
# ---------------------------------------------------------------- flower beds: (x, y, z, size, kind)   kind 0 red, 1 pink, 2 yellow, 3 white, 4 magenta, 5 orange, 6 lilac
B = []; NOB = np.maximum(NOB_, C < 1.5)
def bed_at(x, y, r, kinds, n, g=None):
    if g is not None and not g.contains(Point(x, y)): return False
    a, b = pix(x, y)
    if not (4 < a < NX - 4 and 4 < b < NY - 4) or NOB[int(b), int(a)] or PATHS[int(b), int(a)] > .3: return False
    k = R.choice(kinds)
    for i in range(n): q = r * math.sqrt((i + .5) / n); w = i * 2.39996; B.append((x + q * math.cos(w), y + q * math.sin(w), 0, R.uniform(.8, 1.2), k if R.random() < .88 else R.choice(kinds)))
    return True
def rows(name, kinds, step, r, n, keep=.9):                    # rows of round beds that follow the valley
    g = NAMED[name].buffer(-.10); shapely.prepare(g); x0, y0, x1, y1 = g.bounds; k = 0
    for i in range(int((x1 - x0) / step) + 1):
        for j in range(int((y1 - y0) / step) + 1):
            x, y = x0 + (i + .5 * (j % 2)) * step + R.gauss(0, .02), y0 + j * step * .87 + R.gauss(0, .02)
            if R.random() < keep and any((x - t[0]) ** 2 + (y - t[1]) ** 2 < .035 for t in near.get((int(x), int(y)), ())): continue
            if R.random() < keep: k += bed_at(x, y, r * R.uniform(.85, 1.15), kinds, n, g)
    return k
near = {}; [near.setdefault((int(t[0]), int(t[1])), []).append(t) for t in T if t[5] in (1, 3)]
nb = {'rose': rows('rose', (0, 0, 1, 1, 2, 3, 5), .50, .165, 16), 'bougainvillea': rows('bougainvillea', (4, 4, 4, 1, 5), .46, .14, 11, .85), 'fragrance': rows('fragrance', (3, 3, 3, 2, 6), .48, .155, 14, .85), 'rajendra': rows('rajendra', (2, 5, 1), 1.05, .17, 14, .55), 'spring53': rows('spring53', (4, 1, 2, 5, 0), .50, .155, 13, .8), 'shanti': rows('shanti', (3, 6, 1), .60, .12, 9, .7)}
for i in range(0, len(AX), 9):                                 # and a few along the paths everywhere
    for w in W1:
        if R.random() < .20: a = w.interpolate(min(.999, i / len(AX) + R.uniform(-.002, .002)), normalized=True); bed_at(a.x + R.choice((-1, 1)) * .15, a.y, .085, (0, 1, 2, 4, 5), 7)
B = np.array(B); B[:, 2] = at(hz, B[:, 0], B[:, 1]); out['bed'] = B.astype(np.float32); print('flower beds', nb, 'flowers', len(B))
# ---------------------------------------------------------------- lines and places for cameras and signs
RING = unary_union([BELT.intersection(LINE.buffer(5.5)), LINE.buffer(2.45)]).buffer(.35).buffer(-.35).intersection(box(X0 + .3, Y0, X1 - .3, Y1)); RING = max(polys(RING), key=lambda q: q.area); rr = np.array(shapely.segmentize(RING.exterior, .05).coords)[:-1]; L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([rr, rr[:1]]), axis=0), axis=1))]; t_ = np.arange(0, L_[-1], .06); rr = np.stack([gaussian_filter1d(np.interp(t_, L_, np.r_[rr[:, i], rr[0, i]]), 3.5, mode='wrap') for i in (0, 1)], 1); out['ring'] = np.c_[rr, at(hz, rr[:, 0], np.clip(rr[:, 1], Y0, Y1))].astype(np.float32); print('outline of the parkland', len(rr), 'points', round(RING.area), 'ha')
out['axis'], out['chan'] = np.c_[AX, at(hz, AX[:, 0], AX[:, 1])].astype(np.float32), np.c_[CH, at(hz, CH[:, 0], CH[:, 1])].astype(np.float32)
PL = {'rajendra': (76.79986, 30.76618), 'bougainvillea': (76.79596, 30.75831), 'rose': (76.78168, 30.74607), 'shanti': (76.77727, 30.74332), 'fragrance': (76.75721, 30.73267), 'edge53': (76.731728, 30.721836)}
for k, v in PL.items(): x, y = ll(*v); out['pt_' + k] = np.array((x, y, at(hz, [x], [min(max(y, Y0), Y1)])[0]), np.float32); print(k, out['pt_' + k].round(2), 'valley', at(hu, [x], [y])[0].round(2))
for k, g in NAMED.items(): out['out_' + k] = np.array(g.exterior.coords if g.geom_type == 'Polygon' else max(g.geoms, key=lambda q: q.area).exterior.coords, np.float32)
np.savez_compressed(f'{OUT}/valley.npz', **out); print('valley.npz', os.path.getsize(f'{OUT}/valley.npz') // 1000, 'kB')
