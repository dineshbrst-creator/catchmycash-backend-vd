"""C, follow and subscribe (the owner, 2026-12-31: "show the follow and subscribe CTA in a very creative way (with very creative animation)"). The misty lake of the ending: the camera dives down to the water, a floating sign bursts out of the lake, and the fish of the story do it first: one rohu
leaps and slaps FOLLOW with its tail, one slaps SUBSCRIBE, a small one rings the bell; every hit turns the button over and sends fountains up. Then the buttons turn back - "ab aapki baari" - and the fish look out of the water and wait.
Everything here is play, not a claim. No platform's logo or button is copied.
Time: the card has 160 frames. File number = card frame + 14 for 0-145 (Blender frames -12 .. 133, so the first picture is the reel's picture before the card), file numbers 0-14 = the last 14 frames of the card: the flight back into the picture that comes after the card (Blender frames -26 .. -12).
  blender -b --python build_follow.py  ->  follow.blend, follow_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector, Quaternion
import lib, kit, parts, land, wet, real, lake, spray, rohu, town, props
from lib import settle
from land import *
from real import *
SHIFT = -26; F0, F1 = -26, 136; SC, C = land.scene('C Call', F0, F1); FR = range(F0, F1 + 1); setup(); ground_mat(); DAY = lambda f: 0.0; water_mat(film=DAY, ior=1.62, calm=.30); SUN = (116.0, 6.5); t_ = lambda card: card - 12      # card frame -> Blender frame
lake.world(C, F0, F1, SUN); town.materials(); props.materials(); rohu.materials(); spray.spray_mat(); foam_mat(); spray.spray_mat('Near spray', '#FFFFFF', .55, .10); props.drop_mat(); 
def lit_spray(name, low_, high_, h, k0, k1):                     # water lit by a coloured lamp under it: full colour at the foot, almost clear at the top
    m = spray.spray_mat(name, high_, .72, 1.0); g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; e = [q for q in g.N if q.type == 'EMISSION'][0]; x, y, z = g.sep(pos(g)); u = g.step(z, .1, h * .86); g.L.new(mix(g, u, S(low_), S(high_)), e.inputs['Color']); g.L.new(g.m('ADD', g.m('MULTIPLY', g.m('POWER', g.m('SUBTRACT', 1.0, u), 1.6), k0 - k1), k1), e.inputs['Strength'])
lit_spray('Gold spray', '#FF8A00', '#FFC24A', 4.4, .60, .26); lit_spray('Rose spray', '#FF1238', '#FF7E74', 7.0, .60, .28); lit_spray('Aqua spray', '#00C8B8', '#7FF0E4', 8.6, .60, .30)
# the voice in card frames: "follow" 37-45, "subscribe" 67-80, "ab aapki baari!" 105-128
UP, HIT1, HIT2, DING, BACK, DOWN = t_(8), t_(40), t_(70), t_(90), t_(105), t_(137)
# ------------------------------------------------------------------ where: the bay between the footbridge and the plant; the sign has the rising sun behind it. local: x = towards the camera, y = to the right in the picture, z = up
AT = Vector((-52.0, 12.0, 0)); BACKW = Vector((-math.sin(math.radians(116)), -math.cos(math.radians(116)), 0)); YAW = math.atan2(BACKW.y, BACKW.x) + math.radians(8.0); FX, FY = Vector((math.cos(YAW), math.sin(YAW), 0)), Vector((-math.sin(YAW), math.cos(YAW), 0)); W = lambda x, y, z=0.0: AT + FX * x + FY * y + Vector((0, 0, z))
sign = lib.empty('Sign', C['Things'], AT); sign.rotation_euler[2] = YAW; TOPZ = 4.42
def height(f):                                                   # bursts out of the water, bobs, and at the end drops back
    if f <= UP: return -TOPZ - .6
    if f < DOWN: return lerp(-TOPZ - .6, 0.0, settle((f - UP) / 24)) + .035 * math.sin((f - UP) * .17)
    return -(TOPZ + .9) * clamp((f - DOWN) / 9.0) ** 2
# ------------------------------------------------------------------ the sign: white floats, two posts, a board, two buttons that turn over, a bell
k = Mesh(); town.raft(k, 8, 3); o = k.build('Sign raft', C['Things'], bevel=.03); o.scale = (.5,) * 3; o.location = (-.12, 0, .0); o.parent = sign
k = Mesh()
for s in (-1, 1): k.tube([Vector((-.20, s * 1.72, .1)), Vector((-.20, s * 1.72, 3.30))], [.050, .050], 16, 'alu')
for z in (.92, 1.86): k.tube([Vector((-.20, -1.72, z)), Vector((-.20, 1.72, z))], [.030, .030], 12, 'alu')
k.tube([Vector((-.10, .56 * math.cos(a), 3.42 + .84 * math.sin(a))) for a in np.linspace(0, math.pi, 22)], [.036] * 22, 12, 'brass'); o = k.build('Sign frame', C['Things'], shade=True); o.parent = sign
props.plate('Board rim', C['Things'], sign, 3.78, 1.14, .07, .22, 'b_letgold', (-.06, 0, 2.89)); props.plate('Board', C['Things'], sign, 3.66, 1.02, .09, .17, 'b_board', (0, 0, 2.89)); props.words('@aroundtricity', .64, 'b_white', (.10, 0, 3.07), C['Things'], sign, .012, .002); props.words('Tricity ke facts + updates', .335, 'b_letgold', (.10, 0, 2.575), C['Things'], sign, .008)
def tick(home, parent, at, s, m='b_white'): k = Mesh(); P = [Vector((0, -.42, .02)) * s, Vector((0, -.10, -.32)) * s, Vector((0, .46, .40)) * s]; k.tube(P, [.105 * s] * 3, 14, m); [k.ball(p, .105 * s, m, 14, 9) for p in P]; o = k.build('Tick', home, shade=True); o.location = at; o.parent = parent; return o
def button(name, z, front, back, m, ink, s1, s2):
    e = lib.empty(name, C['Things'], (0, 0, z), sign); b_ = lib.empty(name + ' done', C['Things'], (0, 0, 0), e); b_.rotation_euler[1] = math.pi; L = [props.plate(name + ' rim', C['Things'], e, 3.18, .84, .08, .42, 'b_rim', (-.04, 0, 0)), props.plate(name + ' front', C['Things'], e, 3.06, .72, .13, .36, m, (0, 0, 0), .03), props.plate(name + ' back', C['Things'], b_, 3.06, .72, .13, .36, 'b_done', (0, 0, 0), .03)]
    props.words(front, s1, ink, (.14, 0, .012), C['Things'], e, .014, .002); props.words(back, s2, 'b_white', (.14, -.24, .012), C['Things'], b_, .014, .002); tick(C['Things'], b_, (.15, 1.17, .02), .44); return e, L
B1, L1 = button('Follow', 1.86, '+ FOLLOW', 'FOLLOWING', 'b_gold', 'b_ink', .66, .475); B2, L2 = button('Subscribe', .92, 'SUBSCRIBE', 'SUBSCRIBED', 'b_red', 'b_white', .60, .435)
bell = lib.empty('Bell', C['Things'], (-.10, 0, 4.22), sign); bell.scale = (1.36,) * 3; k = Mesh(); k.lathe([(.001, .0), (.045, -.005), (.085, -.035), (.115, -.10), (.130, -.20), (.158, -.29), (.205, -.355), (.222, -.375), (.205, -.385), (.150, -.33), (.001, -.30)], 40, 'brass'); o = k.build('Bell body', C['Things'], shade=True); o.parent = bell; clap = lib.empty('Clapper', C['Things'], (0, 0, -.05), bell); k = Mesh(); k.tube([Vector((0, 0, 0)), Vector((0, 0, -.33))], [.012, .012], 8, 'brass'); k.ball((0, 0, -.36), .052, 'brass', 16, 10); o = k.build('Clapper ball', C['Things'], shade=True); o.parent = clap
def turn(f, hit): u = lambda a, n: 1 - math.exp(-5.0 * clamp((f - a) / n)) * math.cos(8.5 * clamp((f - a) / n)) * (1 - clamp((f - a) / n)); return math.pi * ((u(hit, 17) if f > hit else 0.0) + (u(BACK + (4 if hit == HIT2 else 0), 17) if f > BACK + (4 if hit == HIT2 else 0) else 0.0))
beat = lambda f, a: sum(math.exp(-((f - q) / 3.2) ** 2) for q in range(int(a), F1 + 1, 10))
for f in FR:
    sign.location.z = height(f); wob = math.exp(-(f - UP) / 14.0) if f > UP else 0.0; hits = sum(.030 * math.exp(-(f - h) / 9.0) * math.cos((f - h) * .8) for h in (HIT1, HIT2, DING) if f >= h); sign.rotation_euler = (math.radians(3.0) * wob * math.sin((f - UP) * .42), math.radians(5.0) * wob * math.cos((f - UP) * .50) - hits, YAW); [sign.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]
    for e, hit, L in ((B1, HIT1, L1), (B2, HIT2, L2)):
        g_ = f - hit; push = -.26 * math.exp(-g_ / 4.0) * math.cos(g_ * .55) if g_ >= 0 else 0.0; p_ = beat(f, BACK + 15 + (5 if hit == HIT2 else 0)) if f > BACK + 8 else 0.0; k_ = 1 + .055 * p_; e.location.x = push; e.rotation_euler[1] = turn(f, hit); e.scale = (1, k_, k_); [e.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler', 'scale')]
        on = smooth((f - UP - 9) / 6) * (.80 + .20 * ((f * 5 + hit) % 7 > 1)) if f < UP + 18 else 1.0; fl = .9 * math.exp(-g_ / 5.0) if g_ >= 0 else 0.0
        for o in L[1:]: o.color = (.24 * on + fl + .16 * p_, 0, 0, 1); o.keyframe_insert('color', frame=f)
    g_ = f - DING; bell.rotation_euler[0] = (math.radians(46) * math.exp(-g_ / 21.0) * math.sin(g_ * .52) if g_ > 0 else 0.0) + math.radians(5) * wob * math.sin(f * .6); clap.rotation_euler[0] = -.9 * bell.rotation_euler[0]; bell.keyframe_insert('rotation_euler', frame=f); clap.keyframe_insert('rotation_euler', frame=f)
for o in sign.children_recursive:
    if o.type != 'EMPTY':
        for f, h in ((F0, True), (UP, False), (DOWN + 10, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
# ------------------------------------------------------------------ the fish: three leaps, then three heads that look at you. Path in local places, times from the height alone (free fall)
def world_path(p): return lambda f: tuple(W(*p(f)))
WAVES = [(AT.x, AT.y, UP + 1, 1.5), (AT.x, AT.y, DOWN + 5, 1.6)]
def fish(name, size, p0, top, hit, p1, side, seed):
    """side = +1: it flies to the right, -1: to the left; the tail strikes back towards the sign at the frame `hit`"""
    path, a, b = props.leap(p0, top, hit, p1); w = world_path(path); e = rohu.rohu(name, C['Things'], size, 1.0, freq=5.0, phase=seed, amp=.8, bend=lambda f: side * (.62 * math.exp(-((f - hit) / 2.6) ** 2) - .42 * math.exp(-((f - hit + 7) / 3.6) ** 2) - .30 * math.exp(-((f - hit - 8) / 4.0) ** 2))); fr = range(int(a) - 6, int(b) + 9); rohu.swim(e, fr, w, roll=lambda f: side * (14 * math.sin((f - hit) * .10)))
    for c_ in e.children:
        for f, h in ((F0, True), (int(a) - 6, False), (int(b) + 8, True)): c_.hide_render = h; c_.keyframe_insert('hide_render', frame=f)
    SC.frame_set(F0); x0, x1 = W(*p0), W(*p1); d0, d1 = (Vector(w(a + 2)) - Vector(w(a))) * 15, (Vector(w(b)) - Vector(w(b - 2))) * 15; big = .80 + .32 * size; l0, l1 = (d0.x * .55, d0.y * .55), (d1.x * .35, d1.y * .35)
    for tag, n, sz, mt in (('fine', 5200, .0021, 'Near spray'), ('drops', 1300, .0040, 'Drop')): props.crown(f'{name} out {tag}', C['Water'], x0.x, x0.y, a - 1, n, big, .08 + .13 * size, lean=l0, seed=seed, size=sz, material=mt); props.crown(f'{name} in {tag}', C['Water'], x1.x, x1.y, b - 1, int(n * 1.5), big * 1.3, .10 + .16 * size, lean=l1, seed=seed + 1, size=sz, material=mt); props.trail(f'{name} trail {tag}', C['Water'], w, a, b - 3, n // 3, .04 + .04 * size, seed=seed + 2, size=sz * .9, material=mt)
    WAVES.extend([(x0.x, x0.y, a, .9), (x1.x, x1.y, b, 1.2)])
    n = 3200; q = np.random.default_rng(seed + 3); at = W(top[0] - .20, top[1] - side * .42 * size, top[2]); an = q.uniform(0, TAU, n); v = q.uniform(.5, 4.6, n); fx, fy = np.array(FX), np.array(FY); V = fx * q.uniform(.3, 2.2, n)[:, None] + fy * (np.cos(an) * v)[:, None] + np.array((0, 0, 1.0)) * (np.sin(an) * v + .6)[:, None]; p = np.array(at) + fy * q.normal(0, .10, n)[:, None] + np.array((0, 0, 1.0)) * q.normal(0, .07, n)[:, None]; kk = np.full(n, .5); tr = np.full(n, 9.0); Lf, _ = spray.life(p, V, kk, tr, kk); L_ = np.minimum(Lf, .35 + .35 * q.random(n)); t0 = hit + q.uniform(0, 1.2, n)
    for tag, sl, sz, mt in (('fine', slice(0, 2500), .0019, 'Near spray'), ('drops', slice(2500, n), .0036, 'Drop')): m_ = len(p[sl]); spray.cloud(f'{name} slap {tag}', C['Water'], dict(p=p[sl], v=V[sl], k1=kk[sl], tr=tr[sl], k2=kk[sl], L=L_[sl], ph=0 * kk[sl], t0=t0[sl], r=sz * np.exp(q.uniform(0, 1.2, m_))), mt, once=True)
    return e, w, a, b
E1 = fish('Rohu follow', 1.55, (1.20, -2.35), (.46, .46, 1.92), HIT1, (1.35, 2.25), 1, 11); E2 = fish('Rohu subscribe', 1.50, (1.35, 2.35), (.46, -.44, .98), HIT2, (1.45, -2.20), -1, 23); E3 = fish('Rohu bell', .98, (.95, 1.50), (.20, -.34, 3.82), DING, (.90, -2.28), -1, 37)
HEADS = []
for i, (x, y, s, t0, tilt, sd) in enumerate(((1.02, -1.46, 1.90, BACK + 1, 36, 1), (1.08, 1.22, 1.84, BACK + 5, 34, -1))):                   # in the corners left and right of the sign, turned so that one sees an eye
    e = rohu.rohu(f'Head {i + 1}', C['Things'], s, 1.0, freq=1.5, phase=i * 2.0, amp=.35); e.rotation_mode = 'QUATERNION'; last = None; at = W(x, y)
    for f in range(t0 - 1, F1 + 1): u = settle((f - t0) / 15) if f > t0 else 0.0; pt = math.radians(tilt + 5 * math.sin((f - t0) * .28 + i)); tw = math.radians(56 + 9 * math.sin((f - t0) * .19 + 1.7 * i)); z = lerp(-1.0, -.06, u) + .022 * math.sin((f - t0) * .33 + i) - 1.3 * clamp((f - DOWN - 2) / 7.0) ** 2; v = (FX * math.cos(tw) + FY * sd * math.sin(tw)) * math.cos(pt) + Vector((0, 0, math.sin(pt))); q = v.to_track_quat('X', 'Z'); q = -q if last and last.dot(q) < 0 else q; last = q.copy(); e.location = at + Vector((0, 0, z)); e.rotation_quaternion = q; [e.keyframe_insert(n_, frame=f) for n_ in ('location', 'rotation_quaternion')]
    for c_ in e.children:
        for f, h in ((F0, True), (t0, False)): c_.hide_render = h; c_.keyframe_insert('hide_render', frame=f)
    tip = at + (FX * math.cos(math.radians(56)) + FY * sd * math.sin(math.radians(56))) * .36 * s; props.crown(f'Head {i + 1} splash', C['Water'], tip.x, tip.y, t0 + 3, 2600, .62, .26, seed=60 + i, size=.0020, material='Near spray'); props.crown(f'Head {i + 1} drops', C['Water'], tip.x, tip.y, t0 + 3, 500, .62, .26, seed=62 + i, size=.0036, material='Drop'); WAVES.append((tip.x, tip.y, t0 + 4, .8)); HEADS.append((e, at, s))
# ------------------------------------------------------------------ water: the sign breaks through, water runs off it, it drops back
fx, fy, uz = np.array(FX), np.array(FY), np.array((0, 0, 1.0))
def burst(name, n, size, mt, seed, u, x, up_, fwd, t0, last, hi=1.2):
    """drops thrown up along the foot of the sign: u = where along it, x = how far in front, up_ and fwd = speeds"""
    p = np.array(AT) + fy * u[:, None] + fx * x[:, None] + uz * .02; V = fx * fwd[:, None] + fy * (u * .5 + seed.normal(0, .35, n))[:, None] + uz * up_[:, None]; kk = np.full(n, .5); tr = np.full(n, 9.0); L_, _ = spray.life(p, V, kk, tr, kk); return spray.cloud(name, C['Water'], dict(p=p, v=V, k1=kk, tr=tr, k2=kk, L=np.minimum(L_, last), ph=0 * kk, t0=t0, r=size * np.exp(seed.uniform(0, hi, n))), mt, once=True)
r = np.random.default_rng(3)
for tag, n, sz, mt in (('fine', 52000, .0020, 'Near spray'), ('drops', 5200, .0042, 'Drop')):
    u = r.uniform(-2.05, 2.05, n); sd = r.choice((-1, 1), n); lump = .45 + .55 * np.sin(u * 3.1 + 1) * np.sin(u * 7.7); up_ = np.maximum(.3, (1.2 + 7.4 * r.random(n) ** 2.4) * lump); burst(f'Sign comes up {tag}', n, sz, mt, r, u, np.where(sd > 0, .80, -.95) + r.normal(0, .06, n), up_, sd * up_ * r.uniform(.05, .36, n), UP + r.uniform(-1, 6, n), .85)
lines = [((-.02, -1.8, 2.36), (-.02, 1.8, 2.36)), ((.06, -1.5, 1.46), (.06, 1.5, 1.46)), ((.06, -1.5, .52), (.06, 1.5, .52)), ((-.06, -1.85, 3.32), (-.06, 1.85, 3.32))]; props.drip('Runs off', C['Water'], [(tuple(W(*a)), tuple(W(*b))) for a, b in lines], None, UP + 5, UP + 26, 7000, 9, size=.0026, material='Drop')
for tag, n, sz, mt in (('fine', 120000, .0024, 'Near spray'), ('drops', 14000, .0044, 'Drop')):      # the end: a wall of water comes at the camera and hides the cut
    x = .2 + 4.6 * r.random(n) ** .8; u = r.uniform(-1, 1, n) * (6.4 - x) * .52; burst(f'Last splash {tag}', n, sz, mt, r, u, x, 2.5 + 11.0 * r.random(n) ** 1.3, r.uniform(.4, 4.0, n), DOWN - 1 + .9 * x + r.uniform(0, 3.5, n), 1.6, 1.5)
h_ = lib.empty('Foam home', C['Water']); foam_patch('Foam', C['Water'], h_, AT.x, AT.y, 2.7, 2.7, z=.02, n=60)
for f, z in ((F0, -.3), (UP, -.3), (UP + 1, 0.0), (UP + 24, 0.0), (UP + 40, -.12)): h_.location.z = z; h_.keyframe_insert('location', frame=f)
props.waves([(x, y, t, .42 * q) for x, y, t, q in WAVES])
# ------------------------------------------------------------------ the fountains: a pair for each button, the tall one for the bell; a coloured lamp in the foot of each
WIND = Vector((.77, -.64)) * 1.1; JET = [('J1', -3.6, -2.75, 4.4, HIT1 + 1, 1.5, '#FF9A1E', 90.0), ('J2', -3.9, 3.75, 4.4, HIT1 + 3, 1.5, '#FF9A1E', 90.0), ('J3', -5.6, -2.55, 7.0, HIT2 + 1, 1.6, '#FF2A3E', 170.0), ('J4', -5.9, 4.15, 7.0, HIT2 + 3, 1.6, '#FF2A3E', 170.0), ('J5', -8.4, 1.18, 8.6, DING + 1, 1.8, '#10E8D4', 420.0)]
for i, (n_, x, y, h, t0, rate, col, e_) in enumerate(JET):
    mt = ('Gold spray', 'Gold spray', 'Rose spray', 'Rose spray', 'Aqua spray')[i]; at = W(x, y); lean = [(0, 0)] * 2 + [(8.5, math.degrees(YAW) + 18 + 36 * j) for j in range(10)] if i == 4 else None; spray.jet(n_, C['Water'], (at.x, at.y), h, 90000 if i < 4 else 230000, t0, 50 + i, material=mt, wind=tuple(WIND), rate=rate, spread=.013 if i < 4 else .0075, nozzle=.05 if i < 4 else .07, r=(.0032, .0135) if i < 4 else (.0036, .0150), lean=lean, tear=(.62, 1.10)); spray.splashes(f'{n_} lands', C['Water'], (at.x, at.y), 1.1 + .10 * h, 5000, t0 + 16 + 1.6 * h, 80 + i, material=mt, rate=rate, r=(.004, .012)); WAVES.append((at.x, at.y, t0, .8))
    l = bpy.data.lights.new(f'{n_} lamp', 'POINT'); l.color = lib.srgb(col); l.shadow_soft_size = .12; o = bpy.data.objects.new(l.name, l); SC.collection.objects.link(o); o.location = at + FX * .8 + Vector((0, 0, .45)); o.visible_camera = False
    for f in FR: l.energy = e_ * smooth((f - t0) / 5) * (1 + .8 * math.exp(-max(0, f - t0) / 6.0)) if f >= t0 else 0.0; l.keyframe_insert('energy', frame=f)
# ------------------------------------------------------------------ mist, sky, light, camera
MIST = lambda f: lerp(.085, .017, smooth((f + 11) / 17)) + .05 * smooth((f - DOWN) / 9)
mist(C['Studio'], density=MIST, near=((-.896, .443), 40, 72, .30)); haze(('leaf', 'bark', 'ground'), lambda f: 1.0, SUN[0], 5.0, 2300.0); morning(SC, SUN[0], lambda f: 5.2 + 3.0 * smooth(12 / 70) * smooth((f + 12) / 12), sky=.078, sun=5.6, colour='#FFA052', disc=260, day=DAY, amb=(1.7, 2.1, 3.0), sky_el=5.2 + 3.0 * smooth(52 / 70))      # sun and sky as in the opening and the ending (their sky belongs to frame 40, their lamp to frame 0 or later), or the light would jump at the cut
CX = bpy.data.collections.new('Lit from the front'); [CX.objects.link(o) for o in list(sign.children_recursive) + [c_ for o in C['Things'].objects if o.name.startswith(('Rohu', 'Head')) for c_ in o.children] + [o for o in C['Water'].objects if o.name.startswith(('Rohu', 'Head', 'Sign comes', 'Runs off', 'Last splash'))] if o.type != 'EMPTY' and o.name not in CX.objects]
for n_, at, to, e_, s_, c_ in (('Front light', W(6.5, -2.6, 4.6), W(0, 0, 1.9), 400.0, 3.0, '#FFE7C8'), ('Water light', W(4.4, 2.4, .5), W(.4, 0, 1.2), 90.0, 1.6, '#BFE9FF')): u_ = parts.light(n_, SC, 'AREA', at, to, e_, s_, c_, glossy=False); u_.visible_camera = False; u_.visible_volume_scatter = False; u_.light_linking.receiver_collection = CX
C0, D0 = Vector((-1, -5, 4.0)) + kit.basis(-117.0, 7.6)[2] * 98, -kit.basis(-117.0, 7.6)[2]; NEAR = AT + BACKW * 6.7 + Vector((0, 0, 1.18)); LOOK = AT + Vector((0, 0, 1.36)); P1, P2 = C0 + D0 * 20 + Vector((3.0, -7.0, -1.0)), NEAR + BACKW * 11 + Vector((0, 0, 3.2)); bez = lambda u, a: a[0] * (1 - u) ** 3 + a[1] * 3 * u * (1 - u) ** 2 + a[2] * 3 * u * u * (1 - u) + a[3] * u ** 3
def shot(f):
    u = smooth((f + 12) / 17.0) if f >= -12 else (1 - clamp((f + 26) / 14.0)) ** 2.6; q = (f - t_(14)) / (DOWN - t_(14)); near = NEAR - BACKW * (.75 * clamp(q, 0, 1.1)) if f > -12 else NEAR + BACKW * 1.5 + Vector((0, 0, .6)); p = bez(u, (C0, P1, P2, near)); d = (LOOK - p).normalized(); w = smooth(clamp(u * 1.15)); v = (D0 * (1 - w) + d * w).normalized()
    j = sum(math.exp(-(f - h) / 4.0) * math.sin((f - h) * 2.2) * a for h, a in ((UP + 2, .5), (HIT1, .28), (HIT2, .28), (DING, .16)) if f >= h) if f > -12 else 0.0; D = lerp(98.0, max(3.0, (LOOK - p).length), w); return tuple(p + v * D), D, math.degrees(math.atan2(-v.x, v.y)), math.degrees(math.asin(-v.z)) + j, lerp(54.0, 42.0, w), D
parts.bake('Camera C', SC, C['Studio'], shot, F0, F1, 1.6, (.2, 5000))
SC.cycles.film_exposure = 1.08
pts = {'follow': (B1, None), 'subscribe': (B2, None), 'bell': (bell, None)}; OUT = {k_: {} for k_ in ('follow', 'subscribe', 'bell', 'top', 'foot', 'h1', 'h2')}
for f in FR:
    z = height(f); n_ = f - SHIFT
    for k_, p in (('follow', W(.1, 0, 1.86 + z)), ('subscribe', W(.1, 0, .92 + z)), ('bell', W(-.1, 0, 3.90 + z)), ('top', W(0, 0, 4.28 + z)), ('foot', W(.6, 0, 0)), ('h1', HEADS[0][1]), ('h2', HEADS[1][1])): OUT[k_][n_] = [round(v) for v in kit.pixel('Camera C', f, p)]
json.dump(OUT, open(os.path.join(HERE, 'follow_points.json'), 'w'), separators=(',', ':'))
for c in (0, 6, 12, 16, 30, 60, 100, 136): f = t_(c); print('card', c, 'camera', [round(v, 1) for v in kit.CAMF['Camera C', f][0]], 'follow at', OUT['follow'][f - SHIFT], 'foot', OUT['foot'][f - SHIFT], 'top', OUT['top'][f - SHIFT])
key_values(FR); wet.bloom(SC, 2.2, .22, .6); SC['blur'] = f'0-162'; SC['shift'] = SHIFT; SC.cycles.volume_bounces = 1; SC.cycles.volume_step_rate = 1.0; parts.finish([SC], 'follow.blend', view='AgX', look='AgX - Medium High Contrast')
