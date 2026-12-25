"""H1, the hook from above (reel frames 44-158): the real streets of Matka Chowk in 3D, seen by the same camera as the map; it dives along Jan Marg,
then the whole neighbourhood bends into curves and the avenue blooms gold.   blender -b --python build_hook.py   ->  hook.blend
1 unit = 10 m; x along Jan Marg to the north-east, y to the north-west, origin = the middle of Matka Chowk. Data: city.npz (make_city.py, OpenStreetMap, ODbL)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts
from lib import mat, M, srgb, lerp, clamp, smooth, Mesh, TAU
from kit import *
from parts import *
H = lib.start(30, 44, 158); H.name = 'H Hook'; U = .1; Z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'city.npz')); rg = np.random.default_rng(3)
col = lambda n: (lambda c: (H.collection.children.link(c), c)[1])(bpy.data.collections.new(n)); CITY, GREEN, FAR = col('City'), col('Trees'), col('Far land'); PROTO = bpy.data.collections.new('Prototypes')
B0, B1 = 98.0, 150.0                                             # the bend starts and has settled

# ================================================================== the bend: every point (x, y) of the straight city -> its place in the curved one
LOBES = ((3, 112, 17.5), (108, 150, -23.0), (250, 210, 26.0))    # start, length, how far the avenue swings (units of 10 m; + = left)
AX = -.49                                                        # the middle of Jan Marg between its two carriageways
def bent(g, x, y):
    F = g.frame(); u = g.m('MINIMUM', g.m('MAXIMUM', g.m('DIVIDE', g.m('SUBTRACT', F, g.m('ADD', B0, g.m('MULTIPLY', g.m('MAXIMUM', x, 0.0), .055))), 34.0), 0.0), 1.0); T = g.m('SUBTRACT', 1.0, g.m('MULTIPLY', g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', u, -4.6)), g.m('COSINE', g.m('MULTIPLY', u, 5.4))), g.m('SUBTRACT', 1.0, u)))
    def Y(q):
        s = 0.0
        for a, L, h in LOBES: k = g.m('MINIMUM', g.m('MAXIMUM', g.m('DIVIDE', g.m('SUBTRACT', q, a), L), 0.0), 1.0); s = g.m('ADD', s, g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.m('COSINE', g.m('MULTIPLY', k, TAU))), h / 2))
        return g.m('MULTIPLY', s, T)
    th = g.m('ARCTANGENT', g.m('SUBTRACT', Y(g.m('ADD', x, .5)), Y(g.m('SUBTRACT', x, .5)))); d = g.m('SUBTRACT', y, AX); w = g.m('EXPONENT', g.m('MULTIPLY', g.m('MULTIPLY', d, d), -1 / 900.0))
    nx = g.m('ADD', g.m('SUBTRACT', x, g.m('MULTIPLY', g.m('SINE', th), g.m('MULTIPLY', d, w))), g.m('MULTIPLY', g.m('MULTIPLY', g.m('MULTIPLY', d, d), T), g.m('MULTIPLY', g.step(x, 2.0, 40.0), 1 / 420.0))); ny = g.m('ADD', g.m('ADD', AX, Y(x)), g.m('MULTIPLY', d, g.m('SUBTRACT', 1.0, g.m('MULTIPLY', w, g.m('SUBTRACT', 1.0, g.m('COSINE', th)))))); return nx, ny, th, T
def setpos(g, geo, p, sel=None): s = g.n('GeometryNodeSetPosition'); g.L.new(geo, s.inputs['Geometry']); g.L.new(p, s.inputs['Position']); return s.outputs[0]
FLAT = NG('Bend, streets and lawns'); x, y, z = FLAT.sep(FLAT.n('GeometryNodeInputPosition').outputs[0]); nx, ny, th, T = bent(FLAT, x, y); FLAT.L.new(setpos(FLAT, FLAT.i.outputs[0], FLAT.xyz(nx, ny, z)), FLAT.o.inputs[0])
HOUSE = NG('Bend, houses stay stiff'); g = HOUSE; p = g.n('GeometryNodeInputPosition').outputs[0]; cen = g.attr('cen', 'FLOAT_VECTOR'); cx, cy, _ = g.sep(cen); nx, ny, th, T = bent(g, cx, cy); r = g.n('ShaderNodeVectorRotate', {'Vector': g.v('SUBTRACT', p, cen), 'Angle': g.m('MULTIPLY', th, .85)}, rotation_type='Z_AXIS'); g.L.new(setpos(g, g.i.outputs[0], g.v('ADD', r.outputs[0], g.xyz(nx, ny, 0.0))), g.o.inputs[0])
def on_points(name, coll_, bloom):                               # trees and cars: the points bend, the things on them turn; bloom runs along the avenue like a wave
    g = NG(name); x, y, z = g.sep(g.n('GeometryNodeInputPosition').outputs[0]); F = g.frame(); x = g.m('ADD', x, g.m('MULTIPLY', g.attr('vx'), g.m('SUBTRACT', F, 44.0))); y = g.m('ADD', y, g.m('MULTIPLY', g.attr('vy'), g.m('SUBTRACT', F, 44.0))); nx, ny, th, T = bent(g, x, y); s = setpos(g, g.i.outputs[0], g.xyz(nx, ny, z)); st = g.n('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='POINT'); g.L.new(s, st.inputs['Geometry']); st.inputs['Name'].default_value = 'gold'; g.L.new(g.m('MULTIPLY', g.attr('bloom'), g.step(F, g.m('ADD', B0 + 4.0, g.m('MULTIPLY', x, .10)), g.m('ADD', B0 + 18.0, g.m('MULTIPLY', x, .10)))), st.inputs['Value'])
    g.L.new(g.m('ADD', g.attr('rz'), th), (an := g.n('ShaderNodeCombineXYZ')).inputs[2]); ci = g.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll_; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; ip = g.n('GeometryNodeInstanceOnPoints'); g.L.new(st.outputs[0], ip.inputs['Points']); g.L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; fi = g.n('FunctionNodeFloatToInt'); g.L.new(g.attr('pick'), fi.inputs[0]); g.L.new(fi.outputs[0], ip.inputs['Instance Index']); er = g.n('FunctionNodeEulerToRotation'); g.L.new(an.outputs[0], er.inputs[0]); g.L.new(er.outputs[0], ip.inputs['Rotation']); g.L.new(g.attr('size'), ip.inputs['Scale']); g.L.new(ip.outputs[0], g.o.inputs[0]); return g

# ================================================================== materials (all of them fade into the haze with distance)
haze_group(); M.update({'ground': mat('Garden green', S('#548038'), .95, .42, .35, .0, detail=9), 'park': mat('Lawn', S('#76AC4B'), .95, .22, .5, .0, detail=8), 'pitch': mat('Playing field', S('#A4BC70'), .95, .15, .6, detail=6), 'median': mat('Median grass', S('#6E9A3E'), .95, .2, .8, detail=6), 'road': mat('Asphalt', S('#56585C'), .86, .16, .9, detail=9), 'kerb': mat('Footpath', S('#C9BDA6'), .9, .12, 2.0), 'path': mat('Garden path', S('#DCCBA4'), .92, .1, 2.0), 'plot': mat('Forecourt', S('#BDB29C'), .92, .16, 1.4, detail=7), 'paint': mat('Road paint', S('#F6F2E6'), .7), 'water': mat('Pond', S('#2E6A6E'), .12, coat=.3), 'roof': mat('Roof', (1, 1, 1), .88, .16, 2.2, attr=True), 'trim': mat('Concrete edge', (1, 1, 1), .8, .08, 2.0, attr=True), 'bark': mat('Bark', (1, 1, 1), .9, attr=True), 'tank': mat('Water tank', S('#17191B'), .45), 'car': mat('Car paint', (1, 1, 1), .25, attr=True, coat=.5), 'glass': mat('Car glass', S('#1A2830'), .08), 'tyre': mat('Tyre', S('#1B1C1E'), .9), 'lamp': mat('Head lamp', S('#FFF6DC'), .2), 'tail': mat('Tail lamp', S('#B02A1C'), .3), 'far': mat('Hill forest', (1, 1, 1), .95, .25, .06, attr=True, detail=8), 'field': mat('Fields', (1, 1, 1), .95, .15, .2, attr=True, detail=6)})
M['leaf'] = leaf_material(); M['wall'] = wall_material('House wall', (.24, .76, .28, .74)); M['wallbig'] = wall_material('Office wall', (.10, .90, .24, .80)); [hazed(m) for m in M.values()]
rib, g, b, o = node_mat('Gold ribbon'); em = g.n('ShaderNodeEmission', {0: (*srgb('#FFC21A'), 1), 1: 1.25}); g.L.new(em.outputs[0], o.inputs['Surface']); M['ribbon'] = rib

# ================================================================== streets, lawns, buildings
def flat(name, key, m, z): v = Z[key + '_v'] * U; return modifier(mesh_from(name, np.c_[v, np.full(len(v), z)], Z[key + '_f'], CITY, m, shade=False), FLAT, 'Bend')
for n, k, m, z in (('Parks', 'park', 'park', .002), ('Playing fields', 'pitch', 'pitch', .004), ('Ponds', 'water', 'water', .004), ('Forecourts', 'plot', 'plot', .006), ('Garden paths', 'path', 'path', .007), ('Footpaths', 'kerb', 'kerb', .012), ('Median', 'median', 'median', .016), ('Roads', 'road', 'road', .010), ('Roundabout garden', 'island', 'park', .022)): flat(n, k, m, z)
for n, k, z in (('Lane marks', 'dash', .013), ('Edge lines', 'edge', .013)): q = Z[k].reshape(-1, 2) * U; modifier(mesh_from(n, np.c_[q, np.full(len(q), z)], np.arange(len(q)).reshape(-1, 4), CITY, 'paint', shade=False), FLAT, 'Bend')
bv, bc, bu = Z['bv'] * U, Z['bc'] * U, Z['bu']; L_ = bu[:, 2]; W_ = mesh_from('Walls', bv, Z['bf'], CITY, None, Z['bt'] ** 1.5, shade=False); me = W_.data; [me.materials.append(M[m]) for m in ('wall', 'wallbig', 'trim')]; me.polygons.foreach_set('material_index', Z['bm']); fm = np.repeat(Z['bm'], 4); nb = np.maximum(1, np.round(L_ / np.where(fm == 1, 3.0, 3.4))); nb = np.where(L_ < 2.2, 0, nb); vattr(W_, 'win', np.c_[bu[:, 0] / np.maximum(L_, .01) * np.maximum(nb, 1), bu[:, 1], nb]); vattr(W_, 'cen', np.c_[bc, np.zeros(len(bc))]); modifier(W_, HOUSE, 'Bend')
R_ = mesh_from('Roofs and floor slabs', Z['rv'] * U, Z['rf'], CITY, 'roof', Z['rt'] ** 1.5, shade=False); vattr(R_, 'cen', np.c_[Z['rc'] * U, np.zeros(len(Z['rc']))]); modifier(R_, HOUSE, 'Bend')
k = Mesh(); k.lathe([(.55, 0), (.56, .05), (.56, .85), (.42, 1.05), (.16, 1.16), (.02, 1.17)], 12, 'tank'); TK = bpy.data.collections.new('Tank'); k.build('Tank', TK, shade=True); PROTO.children.link(TK)
def instances(name, P, coll_, attrs, home):
    o = mesh_points(name, P, home, {'vx': 0 * P[:, 0], 'vy': 0 * P[:, 0], 'bloom': 0 * P[:, 0], **attrs}); modifier(o, on_points(name, coll_, 1), 'Scatter'); return o
t = Z['tanks']; instances('Water tanks', np.c_[t[:, 0], t[:, 1], t[:, 2]] * U, TK, {'rz': 0 * t[:, 0], 'pick': 0 * t[:, 0], 'size': np.full(len(t), U)}, CITY)

# ================================================================== trees: 12 kinds; the avenue trees (6-11) are the ones that will bloom
TR = bpy.data.collections.new('Tree kinds'); PROTO.children.link(TR); G = [('#2A5223', '#5F9640'), ('#24491F', '#4F8436'), ('#33602A', '#76A748'), ('#22462C', '#4C7D45'), ('#3B682C', '#86B350'), ('#2D5829', '#69993F')]
for i, (a, b_) in enumerate(G): tree_mesh(f'Tree {i:02d}', TR, 10 + i, (10.5, 11.5, 9, 12, 8.5, 10)[i], (4.6, 5.0, 4.3, 4.4, 4.0, 5.2)[i], 760, 1.05, S(a), S(b_))
for i in range(6): tree_mesh(f'Tree {6 + i:02d}', TR, 40 + i, (8.5, 9.2, 8.0, 9.6, 8.8, 7.6)[i], (4.0, 4.3, 3.9, 4.5, 4.2, 3.7)[i], 1500, .85, S(G[i][0]) * 1.15, S(G[i][1]) * 1.15, .84, .72, 8)
t = Z['trees']; n = len(t); ave = (np.abs(t[:, 1] - AX * 10) < 46) & (t[:, 0] > 45) & (t[:, 3] == 0); pick = np.where(ave, 6 + rg.integers(0, 6, n), rg.integers(0, 6, n)); bl = np.where(ave, 1.0, 0.0); print('avenue trees', int(ave.sum()))
instances('Trees', np.c_[t[:, :2] * U, np.zeros(n)], TR, {'rz': rg.uniform(0, TAU, n), 'pick': pick, 'size': t[:, 2] * U * np.where(ave, 1.0, .98), 'bloom': bl}, GREEN)
# ------------------------------------------------------------------ cars
CARS = bpy.data.collections.new('Car kinds'); PROTO.children.link(CARS); [car_mesh(f'Car {i}', CARS, c) for i, c in enumerate(('#E9E6DF', '#C9CDD0', '#2B3A42', '#B4332A', '#D9D4C6', '#2F6C74'))]
q = Z['cars']; q = q[(np.abs(q[:, 0]) > 55) | (np.abs(q[:, 1]) > 55)]; v = q[:, 4] / 30 * U; instances('Cars', np.c_[q[:, :2] * U, np.full(len(q), .011)], CARS, {'rz': q[:, 2], 'pick': q[:, 3], 'size': np.full(len(q), U * 1.12), 'vx': np.cos(q[:, 2]) * v, 'vy': np.sin(q[:, 2]) * v}, CITY)
# ------------------------------------------------------------------ garden shrubs, and the flower rings of the roundabout (a plain round garden: nothing invented stands on it)
SHR = bpy.data.collections.new('Shrub kinds'); PROTO.children.link(SHR); [shrub_mesh(f'Shrub {i}', SHR, 80 + i, 90, S(a) * j, S(b_) * j) for i, (a, b_, j) in enumerate((('#33531D', '#6F9436', 1.1), ('#456626', '#A0B64C', 1.1), ('#2B4A1C', '#5C8430', 1.0), ('#C2361F', '#E8672F', 1.0), ('#D9A300', '#FFD93B', 1.0), ('#C8407A', '#F08DB4', 1.0), ('#D8D2C0', '#FFFFFF', 1.0)))]
q = Z['shrubs']; q = q[(q[:, 0] > -800) & (q[:, 0] < 1700) & (np.abs(q[:, 1]) < 800)]; n = len(q); R0 = []
for r0, kd, st in ((38.5, 0, 1.5), (35.6, 3, 1.5), (33.6, 4, 1.5), (31.6, 6, 1.5), (18, 5, 1.6), (16, 4, 1.6), (13.5, 3, 1.6), (10.5, 6, 1.6), (7, 4, 1.6), (3.4, 3, 1.6)):
    m = int(TAU * r0 / st); R0 += [(r0 * math.cos(TAU * i / m), r0 * math.sin(TAU * i / m), 1.15 if kd else 1.35, kd) for i in range(m)]
R0 = np.array(R0); pk = np.r_[np.where(rg.random(n) < .10, rg.integers(3, 7, n), rg.integers(0, 3, n)), R0[:, 3]]; q = np.r_[q[:, :3], R0[:, :3]]; n = len(q); print('shrubs', n); instances('Shrubs', np.c_[q[:, :2] * U, np.zeros(n)], SHR, {'rz': rg.uniform(0, TAU, n), 'pick': pk, 'size': q[:, 2] * U}, GREEN)
# ------------------------------------------------------------------ the gold lines on the medians of both avenues: thick on the map, thin at street height; only Jan Marg stays
RIB = NG('Gold lines'); g = RIB; p = g.v('ADD', g.attr('mid', 'FLOAT_VECTOR'), g.v('SCALE', g.attr('nor', 'FLOAT_VECTOR'), g.m('MULTIPLY', g.attr('side'), g.m('ADD', g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.attr('arm')), .085), g.m('MULTIPLY', .42, g.m('SUBTRACT', 1.0, g.step(g.frame(), g.m('SUBTRACT', 52.0, g.m('MULTIPLY', g.attr('arm'), 2.0)), g.m('SUBTRACT', 94.0, g.m('MULTIPLY', g.attr('arm'), 16.0))))))))); x, y, z = g.sep(p); nx, ny, th, T = bent(g, x, y); g.L.new(setpos(g, g.i.outputs[0], g.xyz(nx, ny, .07)), g.o.inputs[0])
def line_(P, arm): P = np.array(P); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return P, np.c_[-t[:, 1], t[:, 0]], arm
jm, mm = Z['jm'] * U, Z['mm'] * U; xs = np.arange(5.4, 293, .5); LN = [line_(np.c_[xs, np.interp(xs, jm[:, 0], jm[:, 1])], 0), line_([(a, np.interp(a, jm[:, 0], jm[:, 1])) for a in np.arange(-121, -5.3, 1)], 1), line_([(np.interp(a, mm[:, 0], mm[:, 1]), a) for a in np.arange(5.4, 113, 1)], 1), line_([(np.interp(a, mm[:, 0], mm[:, 1]), a) for a in np.arange(-121, -5.3, 1)], 1)]
MID, NOR, SD, AR, F_ = [], [], [], [], []
for P, n_, arm in LN:
    i0 = len(SD); m_ = len(P); MID += [(*p, 0) for p in P for _ in (0, 1)]; NOR += [(*p, 0) for p in n_ for _ in (0, 1)]; SD += [-1, 1] * m_; AR += [arm] * (2 * m_); F_ += [(i0 + 2 * i, i0 + 2 * i + 2, i0 + 2 * i + 3, i0 + 2 * i + 1) for i in range(m_ - 1)]
o = mesh_from('Gold lines', MID, F_, CITY, 'ribbon', attrs={'side': SD, 'arm': AR}, shade=False); vattr(o, 'mid', MID); vattr(o, 'nor', NOR); modifier(o, RIB, 'Lines')

# ================================================================== the land around: gardens and groves, fields, the hills (heights raised for the picture)
def disc(xx, yy): return ((xx > -133) & (xx < 295) & (np.abs(yy) < 134))
a, b_ = np.meshgrid(np.linspace(-700, 1500, 221), np.linspace(-1500, 1500, 301)); cc = mixc(S('#6F8B3E'), S('#A3A552'), sm((fbm(a / 34, b_ / 34, 5) - .38) / .3)); cc = mixc(cc, S('#C2B268'), sm((fbm(a / 21 + 9, b_ / 21, 8) - .60) / .08) * .8); near = np.clip(1 - np.maximum(np.maximum(-133 - a, a - 295), np.abs(b_) - 134) / 60, 0, 1); cc = mixc(cc, S('#548038') * 1.0, near)
mesh_from('Land', np.stack([a, b_, 0 * a - .004], -1).reshape(-1, 3), grid_faces(301, 221), FAR, 'field', cc.reshape(-1, 3), shade=False)
v = Z['park_v']; P = []; N = 52000; px, py = 560 * rg.random(N) ** 1.0 + 40, rg.uniform(-560, 560, N); px[:14000] = rg.uniform(-190, 300, 14000); keep = ~disc(px, py) & (fbm(px / 26, py / 26, 21) + .25 * rg.random(N) > .60 - .10 * (px < 420)); px, py = px[keep], py[keep]; n = len(px); print('far trees', n)
instances('Far groves', np.c_[px, py, 0 * px], TR, {'rz': rg.uniform(0, TAU, n), 'pick': rg.integers(0, 6, n), 'size': U * rg.uniform(.9, 1.9, n)}, FAR)
for i, (x0, h, w, c0, c1) in enumerate(((560, 30, .0085, '#40602F', '#6F8745'), (740, 58, .0062, '#3E6038', '#6A8349'), (980, 98, .0047, '#466A4C', '#6B8762'), (1330, 150, .0036, '#547A6C', '#76938A'))):
    yy = np.linspace(-1700, 1700, 1300); uu = np.linspace(0, 1, 80); YY, UU = np.meshgrid(yy, uu); hh = h * (.34 + .95 * np.clip(fbm(YY * w, 0 * YY + 3.1 * i, 60 + i, 5, .46) * 1.5 - .30, 0, 1)); sp = fbm(YY * w * 5.5 + UU * 1.3, UU * 1.1 + 7 * i, 70 + i, 4, .5); gull = np.abs(2 * sp - 1); zz = hh * UU ** .85 * (1 - .42 * np.clip(1 - 2.6 * gull, 0, 1) * np.sin(np.pi * UU) ** .8) - .5; xx = x0 + UU * h * 2.6 + 60 * (vn(YY * w * .8, 0 * YY, 95 + i) - .5) - 46 * np.clip(gull * 1.4, 0, 1) * np.sin(np.pi * UU); cc = mixc(S(c0), S(c1), sm((fbm(YY * .05, UU * 6, 75 + i) - .35) / .3)) * (.62 + .55 * np.clip(gull * 2.2, 0, 1))[..., None]; mesh_from(f'Hills {i + 1}', np.stack([xx, YY, zz], -1).reshape(-1, 3), grid_faces(80, 1300, True), FAR, 'far', cc.reshape(-1, 3))

# ================================================================== light: a clear summer evening, the sun from the left behind the camera
H.world = sky('Clear evening', '#F7DDA6', '#3E8F97', '#0B3C49', '#FFD48A', (1, -.25, .05), 7, .45, .0, 1.05, '#4A5A48'); SUN = Vector((-.63, .776, .62)); light('Sun', H, 'SUN', tuple(SUN * 900), (0, 0, 0), 4.6, colour='#FFE9C9', angle=.6)
haze_keys([(44, 54, '#9CC4C2', 1100, 4000, .80), (90, 158, '#9CC4C2', 130, 1500, .78)])
PATH = json.load(open('camera01.json')); az0 = math.degrees(math.atan2(-math.cos(math.radians(54.11)), math.sin(math.radians(54.11)))); HF0 = math.degrees(2 * math.atan(math.tan(math.radians(10)) * 9 / 16)); print('start azimuth', round(az0, 2), 'lens', round(HF0, 3))
# until frame 50 this is exactly the Earth Studio camera of 01_Straight; then it tilts and dives
drv_ = kit.pchip
KEYS = [(50, 30.0, 0, 6.0, 46.0, 60.0), (92, 30.0, 0, 6.5, 13.0, 44.0), (112, 31.0, 0, 6.8, 13.5, 44.0), (146, 33.0, 1.0, 7.0, 14.5, 44.0), (158, 34.0, 1.2, 7.0, 15.0, 44.0)]
X_ = [k[0] for k in KEYS]; tx = drv_(X_, [22, 24, 28, 36, 38]); GT = Vector((23.65, 2.66, .85))      # a tall golden tree on the bend: the camera swoops into its crown, and the ride (build_ride.py) starts behind the flowers
def cam0(f):
    u = smooth((f - 49) / 43.0); D0 = PATH[str(min(f, 89))] * U; q = [drv_(X_, [k[i] for k in KEYS])(f) for i in range(1, 6)]; T = Vector((tx(f), q[1], q[2])) * u; D = math.exp(lerp(math.log(D0), math.log(q[0]), u)); u2 = smooth((f - 47) / 42.0); el = lerp(90.0, q[3] if f > 92 else 13.0, u2 ** 1.15); az = lerp(az0, -90.0, smooth((f - 47) / 36.0)); h = lerp(HF0, 44.0, smooth((f - 52) / 40.0)); return T, D, az, el, h, None
def cam(f):
    T, D, az, el, h, _ = cam0(f)
    if f <= 137: return T, D, az, el, h, None
    r, up, back = basis(az, el); C, u = Vector(T) + back * D, (f - 137) / 18.0; ex, ez = min(1.12, max(0, u) ** 2.3), min(1.0, math.sin(min(1, u) * math.pi / 2) ** 1.7); P_ = Vector((lerp(C.x, GT.x, ex), lerp(C.y, GT.y, ex), lerp(C.z, GT.z, ez))); d = (GT + Vector((2.2, .35, -.05)) - P_).normalized(); w = smooth((f - 137) / 9.0); fw = ((-back).lerp(d, w)).normalized(); az2, el2 = math.degrees(math.atan2(-fw.x, fw.y)), math.degrees(math.asin(-fw.z)); r, up, back = basis(az2, el2); return P_ - back * 6.0, 6.0, az2, el2, lerp(h, 52.0, smooth((f - 140) / 15)), None
bake('Camera H', H, CITY, cam, 44, 158, clip=(.3, 6000)); H['blur'] = '56-158'
finish([H], 'hook.blend', exposure=.45)
