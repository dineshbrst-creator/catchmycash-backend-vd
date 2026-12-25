"""city.npz for build_hook.py: the real neighbourhood of Matka Chowk as flat 3D parts (streets, parks, buildings, tree positions).
Streets, parks and building outlines: OpenStreetMap contributors, ODbL. Where the map has streets but no houses, plain houses are put along them.
Heights, colours, trees and roof details are invented. Nothing comes from satellite pictures.
  python make_city.py <folder with OpenStreetMap .xml tiles> city.npz        (needs numpy, shapely, triangle)
Axes in metres: x along Jan Marg to the north-east (54.11 degrees), y to its left (north-west), origin = the middle of Matka Chowk."""
import sys, glob, math, random, numpy as np, shapely, triangle, xml.etree.ElementTree as ET
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
SRC, OUT = sys.argv[1], sys.argv[2]; LON0, LAT0, AZ = 76.78562, 30.74669, math.radians(54.11); KX, KY = 111320 * math.cos(math.radians(30.74)), 110860; R = random.Random(5)
N, W = {}, {}
for f in glob.glob(SRC + '/*.xml'):
    for e in ET.parse(f).getroot():
        if e.tag == 'node': E, H = (float(e.get('lon')) - LON0) * KX, (float(e.get('lat')) - LAT0) * KY; N[e.get('id')] = (E * math.sin(AZ) + H * math.cos(AZ), -E * math.cos(AZ) + H * math.sin(AZ))
        elif e.tag == 'way': W[e.get('id')] = ([n.get('ref') for n in e.findall('nd')], {t.get('k'): t.get('v') for t in e.findall('tag')})
P = lambda r: [N[n] for n in r if n in N]
AREA = box(-1330, -1340, 2950, 1340); NEAR = box(-1330, -1340, 1330, 1340)
def polys(g):                                                   # every single polygon inside any geometry
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g] if g.area > .5 else []
    return [q for h in getattr(g, 'geoms', ()) for q in polys(h)]
# ---------------------------------------------------------------- roads
WIDE = {'secondary': 9.6, 'secondary_link': 6.5, 'primary': 9.6, 'trunk': 9.6, 'tertiary': 7.4, 'tertiary_link': 5.5, 'residential': 5.6, 'living_street': 5.0, 'unclassified': 5.6, 'service': 3.9}
big, mid, path, lines = [], [], [], []
for r, t in W.values():
    k = t.get('highway'); p = P(r)
    if len(p) < 2: continue
    L = LineString(p)
    if not L.intersects(AREA): continue
    if k in ('secondary', 'secondary_link', 'primary', 'trunk'): big.append(L.buffer(WIDE[k] / 2, cap_style='round', join_style='round', quad_segs=4)); lines.append((L, k))
    elif k in WIDE:
        if k == 'service' and L.length < 25: continue
        mid.append(L.buffer(WIDE[k] / 2, quad_segs=3)); lines.append((L, k))
    elif k in ('footway', 'path', 'pedestrian', 'cycleway') and L.length > 20: path.append(L.buffer(1.3 if k != 'pedestrian' else 2.4, quad_segs=2)); lines.append((L, 'path'))
BIG = unary_union(big).intersection(AREA).simplify(.15); MID = unary_union(mid).intersection(AREA).simplify(.15).difference(BIG)
# a closed look: fill hairline gaps, then the green strips between two carriageways and the round islands
CLOSED = BIG.buffer(9, quad_segs=6).buffer(-9, quad_segs=6); ISLAND = Point(0, 0).buffer(43, quad_segs=24)
MEDIAN = unary_union([q for q in polys(CLOSED.difference(BIG.buffer(.6))) if 25 < q.area < 60000]).difference(MID.buffer(.6)).intersection(AREA).simplify(.25)
ROADS = unary_union([BIG, MID]).buffer(.05).simplify(.12)
KERB = BIG.buffer(2.6, quad_segs=3).difference(ROADS.buffer(.02)).difference(MEDIAN.buffer(.3)).intersection(AREA).simplify(.15)
# ---------------------------------------------------------------- green land
LEIS = {'park': 0, 'garden': 0, 'pitch': 1, 'playground': 1, 'sports_centre': 2, 'golf_course': 0, 'stadium': 2, 'track': 1}
park, pitch, water = [], [], []
for r, t in W.values():
    p = P(r)
    if len(p) < 4 or r[0] != r[-1]: continue
    k = t.get('leisure'); g = Polygon(p).buffer(0)
    if not g.intersects(AREA): continue
    if t.get('natural') == 'water' or t.get('landuse') == 'reservoir': water.append(g)
    elif k in LEIS and LEIS[k] == 0 or t.get('landuse') in ('grass', 'recreation_ground', 'village_green', 'forest') or t.get('natural') == 'wood': park.append(g)
    elif k in LEIS and LEIS[k] == 1: pitch.append(g)
HARD = ROADS.union(KERB); PITCH = unary_union(pitch).difference(HARD).intersection(AREA) if pitch else Polygon(); WATER = unary_union(water).difference(HARD).intersection(AREA) if water else Polygon()
PARK = unary_union(park).difference(HARD).difference(PITCH.buffer(.1)).intersection(AREA).simplify(.4); PATH = unary_union(path).difference(ROADS).intersection(AREA).simplify(.15)
# ---------------------------------------------------------------- buildings: outlines from the map, then plain houses along the streets that have none
B = []
for r, t in W.values():
    p = P(r)
    if 'building' in t and len(p) > 3 and r[0] == r[-1]:
        g = Polygon(p).buffer(0)
        if g.geom_type == 'Polygon' and g.area > 25 and AREA.contains(g.centroid): B.append((Polygon(g.exterior).simplify(.5), t, 1))
print('mapped buildings', len(B)); done = [b[0] for b in B]; tree = STRtree(done)
block = unary_union([PARK, PITCH, WATER, HARD.buffer(1.0), ISLAND.buffer(30)]); shapely.prepare(block); new = []; grid = {}
S17 = box(-1210, -850, -20, 0)
def free(g):
    if block.intersects(g) or not AREA.contains(g): return False
    if S17.contains(g.centroid): return False                      # Sector 17 is fully mapped: nothing is invented there
    if len(tree.query(g, predicate='dwithin', distance=2.5)): return False
    c = g.centroid; key = (int(c.x // 40), int(c.y // 40))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if any(h.distance(g) < 1.2 for h in grid.get((key[0] + i, key[1] + j), ())): return False
    grid.setdefault(key, []).append(g); return True
for L, k in lines:
    if k not in ('residential', 'service', 'living_street', 'tertiary') or L.length < 35: continue
    ds = 13.5 if k != 'tertiary' else 17; n = int(L.length // ds)
    for i in range(n):
        for side in (-1, 1):
            if R.random() < .10: continue
            a, b = L.interpolate((i + .5) * ds - .5), L.interpolate((i + .5) * ds + .5); ux, uy = b.x - a.x, b.y - a.y; q = math.hypot(ux, uy) or 1; ux, uy = ux / q, uy / q
            w, dp, off = ds - R.uniform(1.6, 3.4), R.uniform(12, 17), (WIDE[k] / 2 + R.uniform(5.0, 7.5)); cx, cy = a.x - uy * side * (off + dp / 2), a.y + ux * side * (off + dp / 2)
            c = [(cx + ux * x * w / 2 - uy * y * dp / 2, cy + uy * x * w / 2 + ux * y * dp / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if R.random() < .55: e = R.uniform(.35, .6); m = [(cx + ux * x * w / 2 - uy * y * dp / 2, cy + uy * x * w / 2 + ux * y * dp / 2) for x, y in ((-1, -1), (1, -1), (1, 1 - e), (R.uniform(-.1, .25), 1 - e), (0, 1), (-1, 1))]; c = m
            g = Polygon(c).buffer(0)
            if g.geom_type == 'Polygon' and g.area > 40 and free(g): new.append((g, {}, 0))
print('added houses', len(new)); B += new
# ---------------------------------------------------------------- flat parts -> triangles small enough to bend
def tri(g, area, seg):
    V, F, n = [], [], 0
    for q in [r for h in polys(shapely.set_precision(g, .05)) for r in polys(shapely.segmentize(h, seg).buffer(0))]:
        pts, sg, holes = [], [], []
        for ri, ring in enumerate([q.exterior, *q.interiors]):
            c = list(ring.coords)[:-1]; i = len(pts); pts += c; sg += [(i + a, i + (a + 1) % len(c)) for a in range(len(c))]
            if ri: h = Polygon(ring).representative_point(); holes.append((h.x, h.y))
        d = dict(vertices=np.array(pts), segments=np.array(sg)); 
        if holes: d['holes'] = np.array(holes)
        t = triangle.triangulate(d, f'pq15a{area}')
        if 'triangles' not in t: continue
        V.append(t['vertices']); F.append(t['triangles'] + n); n += len(t['vertices'])
    return (np.concatenate(V).astype(np.float32), np.concatenate(F).astype(np.int32)) if V else (np.zeros((0, 2), np.float32), np.zeros((0, 3), np.int32))
PLOT = unary_union([b[0].buffer(5.5 if b[0].area > 380 else 1.7, join_style='mitre', mitre_limit=2) for b in B]).difference(HARD.buffer(.3)).difference(PITCH).difference(WATER).intersection(AREA).simplify(.2)
out = {}
for name, g, a, s in (('road', ROADS, 160, 14), ('kerb', KERB, 160, 14), ('median', MEDIAN.difference(ISLAND.buffer(-1)), 160, 14), ('park', PARK, 500, 22), ('pitch', PITCH, 400, 20), ('water', WATER, 400, 20), ('path', PATH.difference(PITCH), 160, 14), ('island', ISLAND, 60, 7), ('plot', PLOT, 400, 20)):
    v, f = tri(g, a, s); out[name + '_v'], out[name + '_f'] = v, f; print(name, len(v), 'points', len(f), 'triangles')
# lane marks: dashes along the middle of every avenue carriageway, solid lines near both edges
dash, edge = [], []
def strip(L, o, w, a, b):
    p, q = L.interpolate(a), L.interpolate(b); ux, uy = q.x - p.x, q.y - p.y; h = math.hypot(ux, uy)
    if h < .3: return None
    ux, uy = ux / h, uy / h; return [(p.x - uy * (o - w), p.y + ux * (o - w)), (q.x - uy * (o - w), q.y + ux * (o - w)), (q.x - uy * (o + w), q.y + ux * (o + w)), (p.x - uy * (o + w), p.y + ux * (o + w))]
for L, k in lines:
    if k != 'secondary' or L.length < 12: continue
    x = 2.0
    while x + 4 < L.length:
        for o in (-1.55, 1.55): s = strip(L, o, .11, x, x + 4); s and dash.append(s)
        x += 11
    x = 0
    while x < L.length - 1:
        for o in (-4.35, 4.35): s = strip(L, o, .10, x, min(L.length, x + 10)); s and edge.append(s)
        x += 10
out['dash'] = np.array(dash, np.float32); out['edge'] = np.array([e for e in edge], np.float32); print('dashes', len(dash), 'edge lines', len(edge))
AXIS = {}                                                      # the middle line between the two carriageways of both avenues, for the gold lines
for i, nm in ((0, 'jm'), (1, 'mm')):
    q = [(L.interpolate(x).coords[0]) for L, k in lines if k == 'secondary' for x in np.arange(0, L.length, 4)]; q = np.array([p for p in q if abs(p[1 - i]) < 26 and abs(p[i]) < 1300]); e = np.arange(-1230, 1231, 30); o = []
    for a in e:
        w = q[np.abs(q[:, i] - a) < 28][:, 1 - i]
        if len(w) > 3 and w.max() - w.min() > 6: o.append((a, (w.max() + w.min()) / 2))
    o = np.array(o); c = np.poly1d(np.polyfit(o[:, 0], o[:, 1], 5)); out[nm] = np.array([(a, c(a)) for a in np.arange(o[0, 0], o[-1, 0] + 1, 10)], np.float32); print(nm, 'centre line', len(o), 'samples, spread', np.round(np.abs(c(o[:, 0]) - o[:, 1]).max(), 1), 'm, from', o[0], 'to', o[-1])
cars = []                                                      # cars: position and heading, along every avenue, on the lanes of the mapped direction
for L, k in lines:
    if k != 'secondary' or L.length < 45: continue
    x = R.uniform(5, 40)
    while x < L.length - 8:
        a, b = L.interpolate(x), L.interpolate(x + 1); h = math.atan2(b.y - a.y, b.x - a.x); o = R.choice((-3.1, 0, 3.1)); cars.append((a.x - math.sin(h) * o, a.y + math.cos(h) * o, h, R.randrange(6), R.uniform(9, 14))); x += R.uniform(22, 95)
out['cars'] = np.array(cars, np.float32); print('cars', len(cars))
# ---------------------------------------------------------------- buildings -> walls, slabs, parapets, roofs
BV, BC, BU, BT, BF, BM = [], [], [], [], [], []        # vertices, centre of the house, (u, v) on the wall, tone, faces (quads), material
RV, RC, RT, RF, tanks = [], [], [], [], []
def ring(P0, z0, z1, m, c, tone, flip=False, hh=3.3):
    u = 0.0
    for a, b in zip(P0, P0[1:] + P0[:1]):
        l = math.dist(a, b)
        if l < .05: continue
        i = len(BV); BV.extend([(*a, z0), (*b, z0), (*b, z1), (*a, z1)]); BC.extend([c] * 4); BU.extend([(u, z0 / hh, l), (u + l, z0 / hh, l), (u + l, z1 / hh, l), (u, z1 / hh, l)]); BT.extend([tone] * 4); BF.append((i + 3, i + 2, i + 1, i) if flip else (i, i + 1, i + 2, i + 3)); BM.append(m); u += l
def cap(g, z, c, tone, up=True):
    q = Polygon(g); t = triangle.triangulate(dict(vertices=np.array(q.exterior.coords[:-1]), segments=np.array([(i, (i + 1) % (len(q.exterior.coords) - 1)) for i in range(len(q.exterior.coords) - 1)])), 'p'); i = len(RV)
    if 'triangles' not in t: return
    RV.extend([(x, y, z) for x, y in t['vertices']]); RC.extend([c] * len(t['vertices'])); RT.extend([tone] * len(t['vertices'])); RF.extend([tuple(i + k for k in (f if up else f[::-1])) for f in t['triangles']])
ccw = lambda g: [tuple(p) for p in shapely.geometry.polygon.orient(g).exterior.coords[:-1]]
TONE = {'cream': (.86, .80, .68), 'white': (.90, .88, .83), 'grey': (.62, .60, .56), 'brick': (.52, .20, .115), 'sand': (.78, .66, .48), 'rose': (.70, .42, .30)}
nb = 0
for g, t, mapped in B:
    g = shapely.set_precision(g, .02)
    if g.geom_type != 'Polygon' or g.area < 25: continue
    c0 = g.centroid; c = (c0.x, c0.y); s17 = -1230 < c0.x < 0 and -850 < c0.y < 0; a = g.area; lv = t.get('building:levels')
    if a > 380: fl, hh = (4, 3.9) if s17 or a > 900 else (3, 3.8)
    elif a > 150: fl, hh = (3 if R.random() < .45 else 2), 3.4
    else: fl, hh = (2 if R.random() < .8 else 3), 3.3
    if lv and lv.isdigit(): fl = int(lv)
    if t.get('building') in ('garage', 'garages', 'roof'): fl = 1
    big_ = a > 380; tone = TONE[R.choices(['grey', 'cream', 'white', 'brick'], [3.4, 3, 1, 4])[0]] if big_ else TONE[R.choices(['white', 'cream', 'brick', 'sand', 'rose', 'grey'], [2.6, 4, 8, 2.6, 2.4, 1])[0]]; j = R.uniform(.9, 1.08); tone = tuple(min(1, x * j) for x in tone); H = fl * hh; p = ccw(g); nb += 1
    ring(p, 0, H, 0 if not big_ else 1, c, tone, hh=hh)                                                           # walls with windows (0 = house, 1 = large block)
    trim = (.86, .82, .74) if tone[0] < .6 or R.random() < .4 else tuple(x * .90 for x in tone); o = 1.15 if big_ else .62
    for f in range(1, fl + 1):                                                                            # a thin slab over every floor: real shadow lines
        e = Polygon(p).buffer(o if f < fl else o * .55, join_style='mitre', mitre_limit=2.5)
        if e.geom_type != 'Polygon': continue
        q = ccw(e); z = f * hh; ring(q, z - .16, z + .1, 2, c, trim); cap(e, z + .1, c, trim); cap(e, z - .16, c, trim, up=False)
    ins = Polygon(p).buffer(-.24, join_style='mitre')                                                     # parapet and roof
    rt = R.choices([(.80, .76, .69), (.66, .62, .57), (.74, .60, .45), (.60, .34, .24), (.88, .86, .82)], [5, 3, 2.4, 2.2, 1.2])[0]; jr = R.uniform(.86, 1.1); rt = (rt[0] * jr, rt[1] * jr * R.uniform(.98, 1.01), rt[2] * jr * R.uniform(.94, 1.02))
    if ins.geom_type == 'Polygon' and ins.area > 8:
        ring(p, H, H + .95, 2, c, trim); ring(ccw(ins), H + .1, H + .95, 2, c, trim, flip=True); rim = Polygon(p); i = 0
        q0, q1 = ccw(rim), ccw(ins)
        if len(q0) == len(q1):
            for a0, b0, a1, b1 in zip(q0, q0[1:] + q0[:1], q1, q1[1:] + q1[:1]): i = len(BV); BV.extend([(*a0, H + .95), (*b0, H + .95), (*b1, H + .95), (*a1, H + .95)]); BC.extend([c] * 4); BU.extend([(0, 0, 0)] * 4); BT.extend([trim] * 4); BF.append((i, i + 1, i + 2, i + 3)); BM.append(2)
        cap(ins, H + .12, c, rt)
        mr = g.minimum_rotated_rectangle; mc = ccw(mr); e = max(range(4), key=lambda i: math.dist(mc[i], mc[(i + 1) % 4])); ux, uy = (mc[(e + 1) % 4][0] - mc[e][0]), (mc[(e + 1) % 4][1] - mc[e][1]); l = math.hypot(ux, uy); ux, uy = ux / l, uy / l; sh = Polygon(p).buffer(-2.4)
        if sh.area > 20:                                                                                   # stair head and black water tanks
            for k in range(1 if a < 600 else 3):
                for _ in range(12):
                    x0, y0, x1, y1 = sh.bounds; x, y = R.uniform(x0, x1), R.uniform(y0, y1); w, d = R.uniform(1.4, 2.0), R.uniform(1.8, 2.6); q = [(x + ux * i * d - uy * j * w, y + uy * i * d + ux * j * w) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    if Polygon(q).within(ins): ring(q, H, H + 2.5, 2, c, trim); cap(Polygon(q).buffer(.3, join_style='mitre'), H + 2.5, c, trim); ring(ccw(Polygon(q).buffer(.3, join_style='mitre')), H + 2.38, H + 2.5, 2, c, trim); tanks.append((x + ux * d * .2, y + uy * d * .2, H + 2.5, c[0], c[1])); break
            for k in range(R.randint(0, 2)):
                x0, y0, x1, y1 = sh.bounds; x, y = R.uniform(x0, x1), R.uniform(y0, y1)
                if sh.contains(Point(x, y)): tanks.append((x, y, H + .12, c[0], c[1]))
for k, v, ty in (('bv', BV, np.float32), ('bc', BC, np.float32), ('bu', BU, np.float32), ('bt', BT, np.float32), ('bf', BF, np.int32), ('bm', BM, np.int32), ('rv', RV, np.float32), ('rc', RC, np.float32), ('rt', RT, np.float32), ('rf', RF, np.int32), ('tanks', tanks, np.float32)): out[k] = np.array(v, ty)
print('buildings', nb, 'wall points', len(BV), 'roof points', len(RV), 'tanks', len(tanks))
# ---------------------------------------------------------------- trees: rows along the streets, groves in the parks, gardens round the houses
FOOT = unary_union([g for g, *_ in B]); NO = unary_union([ROADS.buffer(.9), FOOT.buffer(1.6), PITCH, WATER, PATH.buffer(.4), ISLAND.buffer(2)]); shapely.prepare(NO); T = []; cell = {}
def put(x, y, s, kind, dmin):
    if not (-1330 < x < 2950 and -1340 < y < 1340): return
    k = (int(x // 12), int(y // 12))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for u, v, m in cell.get((k[0] + i, k[1] + j), ()):
                if (u - x) ** 2 + (v - y) ** 2 < max(dmin, m) ** 2: return
    if NO.intersects(Point(x, y)): return
    cell.setdefault(k, []).append((x, y, dmin)); T.append((x, y, s, kind))
for L, k in lines:
    if k in ('secondary', 'primary', 'trunk'): rows, step = ((8.5, 1.0, 9.0), (16, 1.1, 9.5), (24.5, 1.15, 10.5), (33, 1.0, 12)), 9.5
    elif k == 'tertiary': rows, step = ((6.2, .9, 9.0), (13.5, 1.0, 11)), 10
    elif k in ('residential', 'living_street'): rows, step = ((5.0, .72, 8.0),), 13
    else: continue
    for o, s, dm in rows:
        for side in (-1, 1):
            x = R.uniform(0, step)
            while x < L.length:
                p, q = L.interpolate(x), L.interpolate(min(L.length, x + .5)); h = math.hypot(q.x - p.x, q.y - p.y) or 1; ux, uy = (q.x - p.x) / h, (q.y - p.y) / h; oo = side * (o + R.uniform(-1.2, 1.2)); put(p.x - uy * oo, p.y + ux * oo, s * R.uniform(.8, 1.25), 0, dm * .72); x += step * R.uniform(.8, 1.3)
for g in polys(MEDIAN):
    if g.area < 60: continue
    x0, y0, x1, y1 = g.bounds
    for _ in range(int(g.area / 70)):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        if g.contains(Point(x, y)): put(x, y, R.uniform(.45, .7), 1, 6.5)
for g in polys(PARK):
    x0, y0, x1, y1 = g.bounds; shapely.prepare(g); edgy = g.boundary
    for _ in range(int((x1 - x0) * (y1 - y0) / 95)):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); p = Point(x, y)
        if g.contains(p) and (edgy.distance(p) < 16 or R.random() < (.30 + .45 * (math.sin(x / 47) * math.sin(y / 39 + 1) > .15))): put(x, y, R.uniform(.75, 1.35), 2, 7.5)
for _ in range(60000):
    x, y = R.uniform(-1330, 2950), R.uniform(-1340, 1340)
    if R.random() < .8: put(x, y, R.uniform(.55, 1.15), 3, 8.2)
SH = []; sc_ = {}                                             # low garden shrubs and hedges
for g_, *_ in B:
    ring_ = g_.buffer(R.uniform(3.2, 5.0), join_style='mitre').exterior; n = int(ring_.length / 3.2)
    for i in range(n):
        if R.random() < .42: continue
        p = ring_.interpolate((i + R.random() * .6) * 3.2)
        if AREA.contains(p) and not NO.intersects(p): SH.append((p.x, p.y, R.uniform(.7, 1.25), 0))
for _ in range(26000):
    x, y = R.uniform(-1330, 2950), R.uniform(-1340, 1340)
    if not NO.intersects(Point(x, y)): SH.append((x, y, R.uniform(.7, 1.5), 1))
out['shrubs'] = np.array(SH, np.float32); print('shrubs', len(SH))
out['trees'] = np.array(T, np.float32); print('trees', len(T)); np.savez_compressed(OUT, **out)
import os; print(OUT, os.path.getsize(OUT) // 1024, 'KB')
