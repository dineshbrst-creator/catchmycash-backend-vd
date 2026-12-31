"""E, the last words (reel frames 1360-1500): what did you think it was? The misty lake of the opening once more. At "UFO?" the plant lifts out of the water with running lights, at "helipad?" it drops back and an H and a helicopter appear; then the mist closes and the picture is exactly the one before frame 0: the reel starts again without a jump.
This world is built in frames before 0 (Blender frame = reel frame - 1500), with the same functions as the opening (build_hook.py). Everything in it is play, not a claim.
  blender -b --python build_end.py  ->  end.blend, end_points.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector, Quaternion
import lib, kit, parts, land, wet, real, lake, spray, craft
from lib import settle
from land import *
from real import *
SHIFT = -1500; F0, F1 = 1354 + SHIFT, 3; SC, C = land.scene('E Ending', F0, F1); FR = range(F0, F1 + 1); setup(); ground_mat(); DAY = lambda f: smooth((f - 76) / 30); water_mat(film=DAY, ior=1.62, calm=.30); SUN = (116.0, 6.5); RISE = lambda f: 5.2 + 3.0 * smooth((f + 12) / 70)
lake.world(C, F0, F1, SUN)
# ------------------------------------------------------------------ the plant becomes a ship
UP, HOLD, HIT, PAD, END = -87, -63, -52, -50, -13; LIFT = 27.0; ship = lib.empty('Ship', C['Things']); own = [o for o in C['Things'].objects if o.name in ('Plant floats', 'Solar modules', 'Under the panels', 'Things on the plant')]; assert len(own) == 4, [o.name for o in own]
for o in own + [o for o in C['Things'].objects if o.name.startswith('Visitor')]: o.parent = ship      # the two visitors fly with it
def height(f):
    if f < UP: return 0.0
    if f <= HOLD: return LIFT * settle((f - UP) / 26) + .5 * math.sin((f - UP) * .23) * smooth((f - UP - 14) / 8)
    if f <= HIT: return height(HOLD) * (1 - ((f - HOLD) / (HIT - HOLD)) ** 2.3)
    t = f - HIT; return -1.1 * math.exp(-t / 5.0) * math.cos(t * .55) * (1 - math.exp(-t * 1.5)) if t < 34 else 0.0
ON = lambda f: smooth((f - UP + 9) / 8) * (1 - smooth((f - HIT + 5) / 5))
for f in FR:
    h = height(f); a = min(1.0, h / LIFT) if h > 0 else 0.0; ship.location = (0, 0, h); ship.rotation_mode = 'QUATERNION'; tilt = Quaternion((.454, .891, 0), math.radians(8.5 + 2.6 * math.sin((f - UP) * .19)) * a) @ Quaternion((.891, -.454, 0), math.radians(3.4) * a * math.sin((f - UP) * .15 + 1)); ship.rotation_quaternion = tilt @ Quaternion((0, 0, 1), math.radians(26) * a); [ship.keyframe_insert(k, frame=f) for k in ('location', 'rotation_quaternion')]      # the near edge a little higher: you see its underside
S_ = craft.saucer(C['Things'], ship, ON); ring(lambda f: 41.0 + 2.2 * math.sin(f * .5) + 16 * smooth((f - UP) / 24), lambda f: 1.5 * ON(f), width=3.5, tail=15.0, colour='#5CF0EA')
r = np.random.default_rng(3); n = 46000; an = r.uniform(0, TAU, n); rad = 37.3 * r.uniform(.90, 1.0, n); p = np.c_[rad * np.cos(an), rad * .955 * np.sin(an), np.full(n, -.7)]; V = np.c_[r.normal(0, .35, n), r.normal(0, .35, n), r.uniform(-1.4, 0, n)]; k = np.full(n, .22); tr = np.full(n, 9.0); L, _ = spray.life(p, V, k, tr, k, floor=-27.0); spray.spray_mat(); drip = spray.cloud('Dripping water', C['Water'], dict(p=p, v=V, k1=k, tr=tr, k2=k, L=L, ph=np.zeros(n), t0=UP + 2 + r.uniform(0, 22, n) * r.random(n) ** .5, r=.030 * np.exp(r.uniform(0, 1.1, n))), 'Spray', once=True); drip.parent = ship
# the drops of the big splash thin out in the mist after half a second to 1.15 s: none may be left in the last 12 frames, or they would vanish when the reel starts again
n = 90000; an = r.uniform(0, TAU, n); lump = .55 + .45 * np.sin(an * 9 + 1) * np.sin(an * 23); v = 3.0 + 21.0 * r.random(n) ** 2.0 * lump; out = r.uniform(.05, .62, n); V = np.c_[np.cos(an) * v * out, np.sin(an) * v * out, v]; p = np.c_[37.6 * np.cos(an), 36.0 * np.sin(an), np.full(n, .02)]; k = np.full(n, .30); tr = np.full(n, 9.0); L, _ = spray.life(p, V, k, tr, k); L = np.minimum(L, np.random.default_rng(77).uniform(.55, 1.15, n)); spray.cloud('Big splash', C['Water'], dict(p=p, v=V, k1=k, tr=tr, k2=k, L=L, ph=np.zeros(n), t0=HIT - 1 + r.uniform(0, 5, n), r=.026 * np.exp(r.uniform(0, 1.5, n))), 'Spray', once=True)
def shown(objs, a, b):
    for o in objs:
        for f, h in ((F0, True), (a, False), (b, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
shown(S_, UP - 9, HIT); shown([drip], UP, HIT + 2); lamps = [o for o in C['Things'].objects if o.name == 'Lamps']
for f, h in ((F0, False), (-104, True), (-30, False)): lamps[0].hide_render = h; lamps[0].keyframe_insert('hide_render', frame=f)      # a lamp post right in front of the camera would only be a blurred stripe
# ------------------------------------------------------------------ a landing place and somebody who wants to land
PON = lambda f: smooth((f - PAD + 2) / 3) * (1 - smooth((f - END + 14) / 12)); sign, P_ = craft.pad(C['Things'], ship, PON); shown(P_, PAD, END)
for f in range(PAD - 1, END + 1): k = max(.001, settle((f - PAD + 1) / 12)); sign.scale = (k, k, 1); sign.rotation_euler[2] = math.radians(-117 + 90 + lerp(-40, 0, smooth((f - PAD) / 8))); [sign.keyframe_insert(q_, frame=f) for q_ in ('scale', 'rotation_euler')]
heli, rot, tail = craft.helicopter(C['Things']); rv, uv, bv = kit.basis(-117.0, 25.0); A_, B_, D_ = Vector((0, 0, 11)) + rv * 58 + uv * 44 - bv * 24, Vector((0, 0, 10.5)), Vector((0, 0, 12)) - rv * 60 + uv * 74 - bv * 30; SZ = 1.9; T0, T1, T2 = -57, -37, -28
def fly(f):
    if f <= T1: u = 1 - (1 - clamp((f - T0) / (T1 - T0), 0, 1)) ** 2.0; return A_.lerp(B_, u) + Vector((0, 0, 9 * math.sin(math.pi * u) * .4))
    if f <= T2: return B_ + Vector((.5 * math.sin(f * .5), .5 * math.cos(f * .41), .5 * math.sin(f * .33)))
    u = clamp((f - T2) / 16, 0, 1) ** 1.9; return fly(T2).lerp(D_, u)
yaw = math.atan2(-(A_ - B_).y, -(A_ - B_).x)
for f in range(T0 - 1, END + 1):
    p0, p1 = fly(f - 1), fly(f + 1); v_ = (p1 - p0) / 2; heli.location = fly(f); w = smooth((f - T2) / 14); heli.rotation_euler = (math.radians(-9 * w), math.radians(clamp(v_.length * 5.0, 0, 16) * (1 if f > T2 else -1 if f > T1 - 12 else 1)), yaw + math.radians(24) * w); heli.scale = (SZ,) * 3; [heli.keyframe_insert(q_, frame=f) for q_ in ('location', 'rotation_euler', 'scale')]
    rot.rotation_euler[2] = f * math.radians(63); rot.keyframe_insert('rotation_euler', frame=f); tail.rotation_euler[1] = f * math.radians(101); tail.keyframe_insert('rotation_euler', frame=f)
shown([o for o in heli.children_recursive if o.type == 'MESH'], T0, END)
# ------------------------------------------------------------------ mist, sky, camera: from f = -12 on exactly the opening
MIST = lambda f: lerp(lerp(.085, .0215, smooth((f + 6) / 66)), .0022, smooth((f - 66) / 38)) if f > -13 else lerp(lerp(.034, .020, smooth((f - F0) / 36)), .085, smooth((f + 36) / 23))
mist(C['Studio'], density=MIST, near=((-.896, .443), 40, 72, .30)); haze(('leaf', 'bark', 'ground'), lambda f: 1 - DAY(f), SUN[0], 5.0, 2300.0)
morning(SC, SUN[0], RISE, sky=.078, sun=5.6, colour='#FFA052', disc=260, day=DAY, amb=(1.7, 2.1, 3.0))
K = [(F0, (-1, -5, 3.4), 90, -121.0, 9.0, 54.0), (-98, (-1, -5, 5.0), 97, -119.0, 6.4, 54.0), (-84, (-1, -4, 12.5), 101, -118.0, .5, 55.0), (-66, (0, -2, 23.0), 102, -117.0, -6.4, 56.0), (-62, (0, -2, 23.0), 102, -117.0, -6.0, 56.0), (-54, (0, 0, 9.0), 101, -117.0, 8.0, 55.0), (-44, (0, 0, 2.5), 104, -117.0, 29.0, 53.0), (-31, (0, 0, 3.0), 106, -117.0, 31.0, 53.0), (-13, (-1, -5, 4.0), 98, -117.0, 7.6, 54.0), (F1 + 1, (-1, -5, 4.0), 98, -117.0, 7.6, 54.0)]
Xk = [k[0] for k in K]; Zk = [kit.pchip(Xk, v) for v in ([k[1][0] for k in K], [k[1][1] for k in K], [k[1][2] for k in K], [math.log(k[2]) for k in K], [k[3] for k in K], [k[4] for k in K], [k[5] for k in K])]
parts.bake('Camera E', SC, C['Studio'], lambda f: ((Zk[0](f), Zk[1](f), Zk[2](f)), math.exp(Zk[3](f)), Zk[4](f), Zk[5](f), Zk[6](f), math.exp(Zk[3](f))), F0, F1, 1.6, (.5, 5000))
SC.cycles.film_exposure = 1.08
json.dump({n: {f - SHIFT: kit.pixel('Camera E', f, p) for f in FR} for n, p in {'mid': (0, 0, .5), 'ship': (0, 0, LIFT), 'heli': tuple(B_)}.items()}, open(os.path.join(HERE, 'end_points.json'), 'w'))
key_values(FR); wet.bloom(SC, 2.2, .22, .6); SC['blur'] = f'{UP - SHIFT}-{END - SHIFT}'; SC['shift'] = SHIFT; SC.cycles.volume_bounces = 1; SC.cycles.volume_step_rate = 1.0; parts.finish([SC], 'end.blend', view='AgX', look='AgX - Medium High Contrast')
