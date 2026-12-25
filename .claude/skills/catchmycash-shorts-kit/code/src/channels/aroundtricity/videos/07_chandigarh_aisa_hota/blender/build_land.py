"""L, the land of 1950 (reel frames 240-330): fields, mango groves, small villages and two seasonal streams below the hills, before the city. "Ab socho, upar se poora shehar kaisa dikhta?"
blender -b --python build_land.py   ->  land.blend     An illustration, not a map: field shapes and villages are invented. 1 unit = 10 m, +y = towards the hills."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector
import lib, kit, parts
from lib import mat, M, srgb, lerp, clamp, smooth, Mesh, TAU, points
from kit import *
from parts import *
FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Poppins-Bold.ttf'); L_ = lib.start(30, 240, 330); L_.name = 'L Land 1950'; rnd = random.Random(9); rg = np.random.default_rng(9)
col = lambda n: (lambda c: (L_.collection.children.link(c), c)[1])(bpy.data.collections.new(n)); LAND, TREES, VILL, FARL, NUM = col('Land'), col('Trees'), col('Villages'), col('Far land'), col('1950'); PROTO = bpy.data.collections.new('Prototypes')
haze_group(); M.update({'field': None, 'bund': mat('Field edges', S('#7E9A4A'), .95, .2, .8), 'track': mat('Dust track', S('#E2C893'), .95, .15, .6), 'sand': mat('Stream bed', S('#E8D6AE'), .95, .2, .5), 'stream': mat('Stream water', S('#3FA9BC'), .08, coat=.6), 'mud': mat('Mud walls', (1, 1, 1), .95, .15, 6.0, .3, attr=True), 'thatch': mat('Thatch', S('#C79A55'), .95, .35, 12.0, .6), 'bark': mat('Bark', (1, 1, 1), .9, attr=True), 'far': mat('Hill forest', (1, 1, 1), .95, .25, .06, attr=True, detail=8), 'landf': mat('Plain', S('#8FA956'), .95, .25, .06, detail=8), 'ivory': mat('Ivory numbers', S('#FFF6E2'), .45, coat=.3), 'goldn': mat('Gold edge', S('#FFC72E'), .28, metal=.5, emit=.2)}); M.pop('field')
m, g, b, o = node_mat('Fields with rows'); c = sattr(g, 'Col')[0]; st = sattr(g, 'row')[1]; x, y, z = g.sep(st); w = g.m('SINE', g.m('MULTIPLY', x, 26.0)); n = g.n('ShaderNodeTexNoise', {'Vector': g.n('ShaderNodeTexCoord').outputs['Object'], 'Scale': 1.6, 'Detail': 8.0}); k = g.v('SCALE', c, g.m('ADD', g.m('ADD', .84, g.m('MULTIPLY', w, .13)), g.m('MULTIPLY', g.m('SUBTRACT', n.outputs[0], .5), .55))); g.L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; M['field'] = m; M['leaf'] = leaf_material(); [hazed(M[k]) for k in M]
SX = lambda y, sd: sd * (62 + 26 * smooth((40 - y) / 260)) + 9 * math.sin(y * .035 + sd) + 4 * math.sin(y * .09 + 2 * sd)      # the two streams run on both sides
# ------------------------------------------------------------------ fields: a jittered grid, every field its own crop
NX, NY, CX, CY = 46, 62, 11.5, 9.0; P = np.zeros((NY + 1, NX + 1, 2)); 
for j in range(NY + 1):
    for i in range(NX + 1): P[j, i] = ((i - NX / 2) * CX + rnd.uniform(-2.8, 2.8) + 3.0 * math.sin(j * .5), -95 + j * CY + rnd.uniform(-2.2, 2.2) + 2.6 * math.sin(i * .45))
CROP = [('#7FB04A', 5), ('#9CC25A', 4), ('#5F9440', 3), ('#F0C22A', 3.4), ('#D9B65C', 3), ('#B98A55', 2.2), ('#C9CF7A', 2.4), ('#6E9E3F', 2.4)]; V, F, C, RW = [], [], [], []
for j in range(NY):
    for i in range(NX):
        q = [P[j, i], P[j, i + 1], P[j + 1, i + 1], P[j + 1, i]]; ce = sum(q) / 4
        if min(abs(ce[0] - SX(ce[1], s)) for s in (-1, 1)) < 7.5: continue
        cuts = [(0, 1)] if rnd.random() < .45 else [(0, .5), (.5, 1)] if rnd.random() < .6 else [(0, .33), (.33, .66), (.66, 1)]
        for a, b_ in cuts:
            A_, B_ = [q[0] + (q[1] - q[0]) * t for t in (a, b_)]; D_, C_ = [q[3] + (q[2] - q[3]) * t for t in (a, b_)]; R = [A_, B_, C_, D_]; m_ = sum(R) / 4; R = [m_ + (p - m_) * (1 - .55 / max(.8, np.linalg.norm(p - m_))) for p in R]; h = S(rnd.choices([c for c, _ in CROP], [w for _, w in CROP])[0]) * rnd.uniform(.88, 1.12); k = len(V); V += [(*p, .02) for p in R]; F.append((k, k + 1, k + 2, k + 3)); C += [h] * 4; an = math.atan2(*(R[1] - R[0])[::-1]) + (math.pi / 2 if rnd.random() < .4 else 0); RW += [(p[0] * math.cos(an) + p[1] * math.sin(an), 0, 0) for p in R]
o = mesh_from('Fields', V, F, LAND, 'field', C, shade=False); vattr(o, 'row', RW)
a, b_ = np.meshgrid(np.linspace(-700, 700, 50), np.linspace(-160, 900, 50)); mesh_from('Plain', np.stack([a, b_, 0 * a - .02], -1).reshape(-1, 3), grid_faces(50, 50), LAND, 'bund', shade=False)
def strip(name, L, w, m, z): L = np.array(L, float); t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.stack([-t[:, 1], t[:, 0]], 1); w = np.broadcast_to(np.asarray(w, float), (len(L),)); V = np.stack([np.c_[L + N * w[:, None], np.full(len(L), z)], np.c_[L - N * w[:, None], np.full(len(L), z)]], 1).reshape(-1, 3); mesh_from(name, V, grid_faces(len(L), 2), LAND, m, shade=False)
for s in (-1, 1):
    ys = np.linspace(-110, 470, 400); X_ = np.array([SX(y, s) for y in ys]); wb = 4.2 + 1.5 * np.sin(ys * .06 + s) + 1.0 * np.sin(ys * .17); strip(f'Stream bed {s}', np.c_[X_, ys], wb, 'sand', .05); strip(f'Stream {s}', np.c_[X_ + 1.6 * np.sin(ys * .11 + s), ys], .75 + .3 * np.sin(ys * .13), 'stream', .08)
# ------------------------------------------------------------------ villages, tracks, mango groves
TR = bpy.data.collections.new('Tree kinds'); PROTO.children.link(TR); G = [('#2A5223', '#5F9640'), ('#24491F', '#4F8436'), ('#33602A', '#76A748'), ('#2D5829', '#69993F')]; [tree_mesh(f'Mango {i}', TR, 10 + i, (10, 11.5, 9, 10.5)[i], (5.4, 6.0, 5.0, 5.6)[i], 1000, 1.05, S(a), S(b_)) for i, (a, b_) in enumerate(G)]
VC = [(-27, -34, 15), (31, -4, 17), (-34, 62, 16), (22, 108, 18), (-8, 190, 18), (52, 176, 14), (-56, 150, 15), (6, 286, 18), (-44, 330, 16), (60, 300, 15)]; k = Mesh(); T = []; MU = [S(h) for h in ('#C99A6B', '#B9855A', '#DDB88A', '#E9D9BC', '#A8754E')]
for vx, vy, n in VC:
    put_ = []
    for _ in range(n * 9):
        x, y = vx + rnd.gauss(0, 4.2), vy + rnd.gauss(0, 3.6)
        if any(abs(x - a) < 1.9 and abs(y - b_) < 1.7 for a, b_ in put_): continue
        put_.append((x, y)); w, d, h = rnd.uniform(.45, .85), rnd.uniform(.4, .65), rnd.uniform(.34, .55); c = MU[rnd.randrange(5)] * rnd.uniform(.9, 1.1); k.box((x - w, y - d, 0), (x + w, y + d, h), 'mud', c); (k.box((x - w - .06, y - d - .06, h), (x + w + .06, y + d + .06, h + .07), 'mud', c * .92))
        if rnd.random() < .5: T.append((x + w + .9, y + rnd.uniform(-.8, .8), rnd.uniform(.06, .10)))
        if len(put_) >= n * 2: break
k.build('Village houses', VILL)
for (x0, y0, _), (x1, y1, _) in ((VC[0], VC[1]), (VC[1], VC[3]), (VC[0], VC[2]), (VC[2], VC[3]), (VC[2], VC[6]), (VC[3], VC[4]), (VC[3], VC[5]), (VC[4], VC[7]), (VC[4], VC[8]), (VC[7], VC[9]), (VC[4], VC[2])): t = np.linspace(0, 1, 60); wob = 6 * np.sin(t * math.pi) * np.sin(t * 7 + x0); strip('Track', np.c_[lerp(x0, x1, t) + wob * .6, lerp(y0, y1, t) + wob], .32, 'track', .06)
for gx, gy, w, h, n in ((-12, -8, 9, 6, 46), (44, 36, 9, 8, 52), (-46, 22, 8, 8, 44), (4, 66, 10, 6, 48), (-20, 128, 12, 8, 62), (40, 142, 10, 7, 50), (-70, 96, 9, 10, 50), (18, 232, 14, 9, 80), (-36, 256, 13, 9, 70), (70, 240, 10, 12, 60)): T += [(gx + rnd.gauss(0, w * .5), gy + rnd.gauss(0, h * .5), rnd.uniform(.09, .15)) for _ in range(n)]
T += [(P[j, i][0] + rnd.uniform(-1, 1), P[j, i][1] + rnd.uniform(-1, 1), rnd.uniform(.07, .12)) for j in range(NY) for i in range(NX) if rnd.random() < .22]
for s in (-1, 1): T += [(SX(y, s) + rnd.choice((-1, 1)) * rnd.uniform(6, 9), y, rnd.uniform(.07, .13)) for y in np.linspace(-100, 460, 330)]
def scat(name, L, home): return points(name, L, home, lib.scatter(name, TR, 0.0))
scat('Trees', [((x, y, 0), (0, 0, rnd.uniform(0, TAU)), s, rnd.random(), rnd.randrange(4)) for x, y, s in T if not (abs(x) < 33 and 11 < y < 29)], TREES); scat('Forest at the foot of the hills', [((rnd.uniform(-520, 520), 430 + 130 * rnd.random() ** .8, 0), (0, 0, rnd.uniform(0, TAU)), rnd.uniform(.12, .24), rnd.random(), rnd.randrange(4)) for _ in range(6500)], FARL)
for i, (y0, h, w, c0, c1) in enumerate(((540, 34, .0085, '#40602F', '#6F8745'), (700, 66, .0062, '#3E6038', '#6A8349'), (930, 112, .0047, '#466A4C', '#6B8762'), (1270, 172, .0036, '#547A6C', '#76938A'))):
    xx_ = np.linspace(-1700, 1700, 1300); uu = np.linspace(0, 1, 80); XX, UU = np.meshgrid(xx_, uu); hh = h * (.34 + .95 * np.clip(fbm(XX * w, 0 * XX + 3.1 * i, 20 + i, 5, .46) * 1.5 - .30, 0, 1)); gull = np.abs(2 * fbm(XX * w * 5.5 + UU * 1.3, UU * 1.1 + 7 * i, 70 + i, 4, .5) - 1); zz = hh * UU ** .85 * (1 - .42 * np.clip(1 - 2.6 * gull, 0, 1) * np.sin(np.pi * UU) ** .8) - .5; yy = y0 + UU * h * 2.6 - 46 * np.clip(gull * 1.4, 0, 1) * np.sin(np.pi * UU); cc = mixc(S(c0), S(c1), sm((fbm(XX * .05, UU * 6, 75 + i) - .35) / .3)) * (.62 + .55 * np.clip(gull * 2.2, 0, 1))[..., None]; mesh_from(f'Hills {i + 1}', np.stack([XX, yy, zz], -1).reshape(-1, 3), grid_faces(80, 1300), FARL, 'far', cc.reshape(-1, 3))
# ------------------------------------------------------------------ the year, standing in the fields
for i, ch in enumerate('1950'):
    cu = bpy.data.curves.new('Digit ' + ch, 'FONT'); cu.body = ch; cu.size = 26; cu.extrude = 1.8; cu.bevel_depth = .34; cu.bevel_resolution = 3; cu.align_x = 'CENTER'; cu.align_y = 'BOTTOM_BASELINE'; cu.font = bpy.data.fonts.load(FT, check_existing=True); cu.materials.append(M['ivory']); o = bpy.data.objects.new('Digit ' + ch, cu); NUM.objects.link(o); x = (-24.0, -7.6, 8.8, 25.2)[i]; o.rotation_euler = (math.pi / 2, 0, 0)
    for f in range(252, 272): u = lib.settle((f - 252 - i * 2.5) / 15); o.location = (x, 20, -21.5 * (1 - u) + .1); o.keyframe_insert('location', frame=f)
    k = Mesh(); k.box((-7.4, -2.8, 0), (7.4, 2.8, .5), 'goldn'); q = k.build('Foot of ' + ch, NUM, .08); q.location = (x, 20, -.45); q.hide_render = True; q.keyframe_insert('hide_render', frame=255); q.hide_render = False; q.keyframe_insert('hide_render', frame=256 + i * 2)
KY = [(240, (0, -40, 3), 46, 0, 9, 46), (262, (0, 8, 7), 72, -4, 17, 44), (296, (0, 24, 8), 96, 3, 25, 42), (316, (0, 34, 4), 150, 3, 46, 40), (330, (0, 48, 0), 232, 0, 80, 40)]; X = [k_[0] for k_ in KY]; fn = [pchip(X, v) for v in ([k_[1][0] for k_ in KY], [k_[1][1] for k_ in KY], [k_[1][2] for k_ in KY], [math.log(k_[2]) for k_ in KY], [k_[3] for k_ in KY], [k_[4] for k_ in KY], [k_[5] for k_ in KY])]
bake('Camera L', L_, LAND, lambda f: ((fn[0](f), fn[1](f), fn[2](f)), math.exp(fn[3](f)), fn[4](f), fn[5](f), fn[6](f), None), 240, 330, clip=(.3, 6000)); L_['blur'] = '240-330'
for f in (262, 285, 300, 318): print(f, [[int(v) for v in pixel('Camera L', f, p)] for p in ((-26, 20, 0), (26, 20, 0), (-26, 20, 15), (0, 540, 20))])
L_.world = sky('Clear morning', '#F7DDA6', '#3E8F97', '#0B3C49', '#FFD48A', (-.1, 1, .05), 7, .45, .0, 1.05, '#4A5A48'); light('Sun', L_, 'SUN', (-820, -330, 420), (0, 0, 0), 4.8, colour='#FFE5BE', angle=.6); haze_keys([(240, 330, '#9CC4C2', 120, 1500, .78)])
finish([L_], 'land.blend', exposure=.40)
