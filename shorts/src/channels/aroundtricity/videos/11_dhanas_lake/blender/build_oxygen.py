"""O, the hint is paid off (reel frames 530-776): what happened to the fish, and what the fountains do. The camera lies on the bottom of the lake and looks up.
536-705: brown water after the heavy rain, a grey sky. Exactly 200 rohu hang at the surface and gasp for air; then their shapes fade, and the last big bubble of oxygen shrinks and bursts.
705-772: the drops of the fountains break through the surface and drive curtains of air into the water; light comes back.
Real: about 200 fish died here in August 2019, the laboratory found a lack of oxygen after heavy rain had washed in mud (Tribune); fish do gasp at the surface when oxygen runs low; the fountains are there to mix air into the water (government newsletters). Illustration: the bubble with O2, how clear the water is, everything else. No dead fish is shown, and nothing says that fish were saved.
  blender -b --python build_oxygen.py  ->  oxygen.blend, oxygen_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector
import lib, kit, parts, land, wet, rohu, under, lake
from lib import Mesh, smooth, lerp, clamp, TAU, M
from land import *
from kit import pchip
from parts import node_mat, sattr, mix
F0, F1 = 530, 777; SC, C = land.scene('O Oxygen', F0, F1); FR = range(F0, F1 + 1); rohu.materials(); q = random.Random(9); r = np.random.default_rng(9); HIT = 706; CLEAN = lambda f: smooth((f - HIT) / 16); SUN = (-.34, .62, .72); BED = -2.5
# ------------------------------------------------------------------ the surface from below, the water, the bed
under.ceiling('ceiling', SUN, wave=lambda f: lerp(.16, .50, smooth((f - HIT) / 8)), chop=lambda f: lerp(.05, .34, smooth((f - HIT) / 8)), day=CLEAN, spray=lambda f: .55 * smooth((f - HIT) / 6), light=lambda f: 1.0, deep=CLEAN); mesh_from('Surface', [(-16, -7, 0), (16, -7, 0), (16, 30, 0), (-16, 30, 0)], [(0, 1, 2, 3)], C['Water'], 'ceiling', shade=False); under.water('Lake inside', C['Water'], ((-13, -4, -3.2), (13, 24, -.02)), CLEAN)
x, y = np.linspace(-13, 13, 260), np.linspace(-4, 24, 280); X, Y = np.meshgrid(x, y); n = fbm(X * .5, Y * .5, 3, 6); Z = BED + .42 * (n - .5) + .10 * (fbm(X * 3, Y * 3, 9, 4) - .5); m, g, b, o = node_mat('Mud'); no = noise(g, pos(g), 2.2, 9.0, .68); g.L.new(g.v('SCALE', sattr(g, 'Col')[0], g.m('ADD', .5, no)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; M['mud'] = m; height_mesh('Bed', C['Land'], x, y, Z, 'mud', kit.mixc(S('#5A5236'), S('#8A7A50'), n))
P = np.array([(a, b_) for a, b_ in [(q.uniform(-3.6, 3.6), q.uniform(.9, 6.5)) for _ in range(260)] if abs(a) > .55 + .16 * b_]); under.weeds(C['Plants'], P, [float(Z[np.abs(y - p[1]).argmin(), np.abs(x - p[0]).argmin()]) for p in P])
# ------------------------------------------------------------------ camera: on the bottom, looking up
aim = lambda p, a, e, d=2.4: tuple(Vector(p) + d * Vector((math.sin(math.radians(a)) * math.cos(math.radians(e)), math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e)))))
K = [(F0, (.0, .0, -2.12), -9, 57, 1.5), (600, (.0, .02, -2.08), -2, 54, 2.0), (664, (.02, .05, -2.04), 5, 50, 1.9), (700, (.02, .08, -2.02), 6, 49, 1.8), (716, (.0, .06, -2.04), 5, 47, 1.7), (F1, (-.10, .22, -1.90), -3, 41, 1.6)]
CAM = parts.bake('Camera O', SC, C['Studio'], lake.path([(f, p, aim(p, a, e), 64.0, fo) for f, p, a, e, fo in K]), F0, F1, 5.6, (.03, 200))
# ------------------------------------------------------------------ exactly 200 rohu, spread evenly over the picture; more than half of them hang at the surface with the mouth up
T = rohu.school_types(); L, seen = [], []; TT = 612 / 30.0
C_, r_, u_, b_c, kk = [kit.CAMF['Camera O', 612][i] for i in range(5)]; gasp = []
while len(L) < 200:
    best = None
    for _ in range(40):                                          # of several places on the picture the one that is furthest from the fish before it
        X_, Y_ = q.uniform(50, 1030), q.uniform(300, 1500); d = (r_ * ((X_ - 540) / kk) + u_ * ((960 - Y_) / kk) - b_c).normalized()
        if d.z < .24: continue
        w_ = min([math.hypot(X_ - a2, Y_ - e2) for a2, e2 in seen] or [9]) * (1.25 - .55 * d.z)      # near the top of the picture the fish are closer and bigger: more room between them
        if best is None or w_ > best[0]: best = (w_, X_, Y_, d)
    if best is None: continue
    _, X_, Y_, d = best; seen.append((X_, Y_)); hang = q.random() < .60; z = -q.uniform(.05, .13) if hang else -q.uniform(.20, .80); p = C_ + d * ((z - C_.z) / d.z); ra = .02 if hang else q.uniform(.15, .45); w = q.choice((-1, 1)) * q.uniform(.035, .075); ph = q.uniform(0, TAU); th = w * TT * TAU + ph; yaw, pit, size = q.uniform(0, TAU), q.uniform(28, 50) if hang else q.uniform(-4, 12), q.uniform(.17, .27)
    L.append(dict(p=(p.x - ra * math.cos(th), p.y - ra * math.sin(th), p.z), a=ra, w=w, ph=ph, yaw=yaw, pitch=pit, size=size, beat=q.uniform(.7, 1.1) if hang else q.uniform(1.1, 1.6), far=(p - C_).length))
    if hang: c_p = math.cos(math.radians(pit)); gasp.append((p.x + .35 * size * c_p * math.cos(yaw), p.y + .35 * size * c_p * math.sin(yaw)))
order = sorted(range(200), key=lambda i: L[i]['far'] + q.gauss(0, .8), reverse=True)
for k, i in enumerate(order): L[i]['gone'] = 630 + 26 * k / 199; L[i]['over'] = 9
rohu.school('School', C['Things'], T, L); print('fish', len(L), 'gone from', min(l['gone'] for l in L), 'to', max(l['gone'] + l['over'] for l in L))
gs = [(a_ + q.gauss(0, .01), b_ + q.gauss(0, .01), t_ + q.uniform(-9, 9)) for a_, b_ in gasp for t_ in (538, 562, 586, 610)]; under.rings('Gasps', C['Water'], np.array([g_[:2] for g_ in gs]), [g_[2] for g_ in gs], [q.uniform(.06, .13) for _ in gs], 20.0)      # every mouth at the surface makes small circles
# one of them close to the camera at the start: this is the fish of the hint; it leaves before the count. After the drops others come
A = pchip_ = None; way = lambda KE: (lambda Z_: (lambda f: tuple(z(f) for z in Z_)))([pchip([k[0] for k in KE], [k[i] for k in KE]) for i in (1, 2, 3)])
h1 = rohu.rohu('Rohu close', C['Things'], .56, 1.0, freq=1.15, phase=.4, amp=.9); rohu.swim(h1, FR, way([(520, -1.30, .62, -1.42), (540, -.52, .74, -1.28), (562, .08, .90, -1.10), (590, .62, 1.10, -.86), (622, 1.45, 1.35, -.62), (660, 2.9, 1.9, -.6), (800, 9, 9, -.6)]), roll=lambda f: 14)
h2 = rohu.rohu('Rohu after', C['Things'], .58, 1.0, freq=2.7, phase=2.0, amp=1.1, bend=lambda f: .20 * math.exp(-((f - 742) / 8.0) ** 2)); rohu.swim(h2, FR, way([(520, 7, 5, -1.6), (704, 3.2, 1.3, -1.70), (718, 1.30, .95, -1.55), (732, .42, .92, -1.30), (746, -.24, 1.12, -1.10), (760, -.78, 1.62, -.96), (790, -1.7, 3.2, -.9)]), roll=lambda f: -10)
for i, (sx, y0, z0, t0) in enumerate(((1, 2.6, -1.25, 706), (-1, 3.1, -1.5, 712), (1, 3.8, -1.0, 720), (-1, 2.4, -.95, 726), (1, 4.6, -1.35, 714))):
    e = rohu.rohu(f'Rohu later {i}', C['Things'], q.uniform(.34, .46), .34, freq=q.uniform(2.1, 2.6), phase=q.uniform(0, 6)); rohu.swim(e, FR, way([(520, sx * 9, y0 + 2, z0), (t0, sx * (1.5 + .52 * y0), y0, z0), (t0 + 34, sx * (.1 + .1 * i), y0 + .3, z0 + .12), (t0 + 70, -sx * 1.5, y0 + 1.0, z0 + .1), (820, -sx * 6, y0 + 4, z0)]))
# ------------------------------------------------------------------ the last bubble of oxygen: it shrinks on its way up and bursts
under.bubble_mat(); under.bubble_mat('Oxygen skin', '#BFFFF0', .05); font = bpy.data.fonts.load(os.path.join(HERE, 'Poppins-Bold.ttf'), check_existing=True); M['sign'] = lib.mat('Sign', S('#FFFFFF'), .4, emit=1.15); PTS = {}
def oxygen(name, path, size, frames):
    """a bubble with O2 in it. path(f), size(f): place and radius; the letters always face the camera"""
    e = lib.empty(name, C['Things']); k = Mesh(); k.ball((0, 0, 0), 1.0, 'Oxygen skin', 64, 36); o = k.build(name + ' skin', C['Things'], shade=True); o.parent = e; pts = {}
    for s, sz, at in (('O', 1.62, (-.20, .03, 0)), ('2', .84, (.44, -.34, 0))): cu = bpy.data.curves.new(name + s, 'FONT'); cu.body = s; cu.size = sz; cu.extrude = .05; cu.bevel_depth = .012; cu.align_x = cu.align_y = 'CENTER'; cu.font = font; cu.materials.append(M['sign']); t = bpy.data.objects.new(name + s, cu); C['Things'].objects.link(t); t.location = at; t.parent = e
    e.rotation_mode = 'QUATERNION'; last = None; ch = [c_ for c_ in e.children]
    for f in frames:
        p, s = Vector(path(f)), size(f); c_, r_, u_, b_, _ = kit.CAMF['Camera O', f]; qn = __import__('mathutils').Matrix((r_, u_, b_)).transposed().to_quaternion()
        if last and last.dot(qn) < 0: qn.negate()
        last = qn.copy(); wob = .035 * math.sin(f * .55); e.location = p; e.rotation_quaternion = qn; e.scale = (max(1e-4, s * (1 + wob)), max(1e-4, s * (1 - wob)), max(1e-4, s)); [e.keyframe_insert(k_, frame=f) for k_ in ('location', 'rotation_quaternion', 'scale')]; pts[f] = [*kit.pixel('Camera O', f, p), s]
    for f, h in ((frames[0] - 1, True), (frames[0], False), (frames[-1] + 1, True)):
        for c__ in ch: c__.hide_render = h; c__.keyframe_insert('hide_render', frame=f)
    PTS[name] = pts; return e
POP = 699; big = way([(655, .10, .86, -1.78), (664, .10, .98, -1.52), (680, .14, 1.12, -1.22), (POP, .20, 1.34, -.82)]); oxygen('Last oxygen', big, lambda f: .30 * smooth((f - 655) / 8) * lerp(1.0, .30, smooth((f - 668) / 30)), range(655, POP + 1))
n = 260; a = r.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; c0 = np.array(big(POP)); under.bubbles('Burst', C['Things'], dict(p=np.tile(c0, (n, 1)), t0=np.full(n, POP), D=-a[:, 2] * .22 * r.random(n) + .02, s=a * r.uniform(.05, .34, n)[:, None] * (1, 1, 0), rise=r.uniform(.05, .22, n), r=r.uniform(.003, .010, n)))
# ------------------------------------------------------------------ the fountains rain on the lake: big hits first, then everywhere
hits = [(.15, 1.25, HIT, 1.25), (-.62, 1.75, 710, 1.05), (.85, 1.95, 713, 1.1), (-.05, 2.7, 717, 1.0), (-.95, 1.05, 721, .95), (.55, 1.15, 726, 1.15), (-.35, 1.55, 732, 1.05), (1.15, 2.9, 730, 1.0), (.10, 1.95, 739, 1.1), (-1.15, 2.4, 736, .95), (.75, 1.45, 746, 1.0), (-.50, 1.10, 751, 1.05), (.25, 1.35, 758, 1.1), (-.85, 1.9, 763, .95), (.95, 1.75, 766, 1.0)]
pp, t0, D_, s_, ri, ra = [], [], [], [], [], []
for hx, hy, ht, k in hits:
    n = 2200; d = np.abs(r.normal(0, 1, n)); an = r.uniform(0, TAU, n); w = np.exp(-.42 * d * d) * r.uniform(.55, 1.0, n); pp.append(np.c_[hx + .05 * d * np.cos(an), hy + .05 * d * np.sin(an), np.zeros(n)]); t0.append(ht + r.uniform(0, 7, n) * r.random(n)); D_.append(k * (.10 + .95 * r.random(n) ** .8 * w)); s_.append(np.c_[.15 * d * np.cos(an) + r.normal(0, .045, n), .15 * d * np.sin(an) + r.normal(0, .045, n), 0 * d]); ri.append(r.uniform(.10, .42, n)); ra.append(.0050 * np.exp(r.uniform(0, 1.65, n)))
n = 900; hx, hy = r.normal(0, 1.7, n), 1.9 + r.normal(0, 1.5, n); ht = HIT + (F1 + 4 - HIT) * r.random(n) ** .92; under.rings('Rings', C['Water'], np.c_[hx, hy], ht, r.uniform(.10, .34, n)); under.rings('Big rings', C['Water'], np.array([h[:2] for h in hits]), [h[2] for h in hits], [.62] * len(hits), 22.0)
for k in range(12): d = np.abs(r.normal(0, 1, n)); an = r.uniform(0, TAU, n); pp.append(np.c_[hx + .02 * d * np.cos(an), hy + .02 * d * np.sin(an), np.zeros(n)]); t0.append(ht + r.uniform(0, 3, n)); D_.append(.05 + .34 * r.random(n) ** 1.6); s_.append(np.c_[.05 * d * np.cos(an), .05 * d * np.sin(an), 0 * d]); ri.append(r.uniform(.08, .30, n)); ra.append(.0040 * np.exp(r.uniform(0, 1.2, n)))
under.bubbles('Curtains of air', C['Things'], dict(p=np.concatenate(pp), t0=np.concatenate(t0), D=np.concatenate(D_), s=np.concatenate(s_), rise=np.concatenate(ri), r=np.concatenate(ra))); print('bubbles', sum(len(v) for v in t0))
for i, (hx, hy, ht, dz, s) in enumerate(((.15, 1.15, 708, .95, .165), (-.62, 1.65, 713, .75, .135), (.70, 1.55, 719, .85, .150), (-.35, 1.10, 727, .90, .155), (.42, 1.95, 734, .80, .130), (-.80, 1.40, 742, .70, .120), (.28, 1.05, 750, .75, .145))):
    oxygen(f'New oxygen {i}', lambda f, hx=hx, hy=hy, ht=ht, dz=dz: (hx + .10 * math.sin(f * .07 + hx * 9), hy - .10 * smooth((f - ht) / 20), -dz * (1 - math.exp(-max(0, f - ht) / 6.0)) + .0042 * max(0, f - ht - 6)), lambda f, ht=ht, s=s: s * smooth((f - ht) / 5), range(ht, F1 + 1))
# ------------------------------------------------------------------ silt, light
under.dust('Silt near', C['Things'], FR, 700, ((-.9, .9), (.15, 1.4), (-2.1, -.6)), .0007, .0021, '#C9B07A'); under.dust('Silt', C['Things'], FR, 4200, ((-4.5, 4.5), (.3, 7), (-2.4, -.1)), .0012, .0040, '#B9A06C', seed=4)
D = Vector(SUN).normalized(); l = bpy.data.lights.new('Sun', 'SUN'); l.color = lib.srgb('#FFF1CF'); l.angle = math.radians(.8); o = bpy.data.objects.new('Sun', l); SC.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (-D).to_track_quat('-Z', 'Y')
w = bpy.data.worlds.new('Sky over the lake'); w.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = w.node_tree, w.node_tree.nodes, w.node_tree.links; z_ = g.sep(g.n('ShaderNodeTexCoord').outputs['Generated'])[2]; cl = value(g, 'Clean', CLEAN); g.L.new(mix(g, g.step(z_, .0, .5), (.030, .030, .012), mix(g, cl, (.74, .74, .58), (.62, .90, .84))), g.N['Background'].inputs[0]); g.L.new(value(g, 'Strength', lambda f: lerp(.80, .72, CLEAN(f)) * (1 - .42 * smooth((f - 660) / 30) * (1 - CLEAN(f)))), g.N['Background'].inputs[1]); SC.world = w
f_ = parts.light('Fill', SC, 'AREA', (-.5, -.6, -1.9), (.1, 1.2, -1.2), 10.0, .9, '#E6F2D8', glossy=False); f_.visible_volume_scatter = False; f_.visible_camera = False
for f in FR: l.energy = lerp(7.0, 17.0, CLEAN(f)) * (1 - .5 * smooth((f - 660) / 30) * (1 - CLEAN(f))); l.keyframe_insert('energy', frame=f); f_.data.energy = lerp(lerp(13.0, 5.0, smooth((f - 580) / 40)), 46.0, CLEAN(f)); f_.data.keyframe_insert('energy', frame=f)
for f, e in ((F0, 1.0), (640, .95), (690, .80), (703, .75), (714, .98), (F1, 1.0)): SC.cycles.film_exposure = e; SC.cycles.keyframe_insert('film_exposure', frame=f)
json.dump(PTS, open(os.path.join(HERE, 'oxygen_points.json'), 'w'))
key_values(FR); wet.bloom(SC, 1.4, .26, .6); SC['blur'] = f'{F0}-{F1}'; SC.cycles.volume_bounces = 1; parts.finish([SC], 'oxygen.blend', view='AgX', look='AgX - Medium High Contrast', clear=32)
