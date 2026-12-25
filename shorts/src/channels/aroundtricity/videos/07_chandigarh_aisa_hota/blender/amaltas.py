"""A detailed Amaltas (golden shower) tree: hanging bunches of flowers, feathery leaves, crooked twigs. My own model from the flower reel (04), for this reel's scenes. Metres."""
import bpy, math, random
from mathutils import Vector, Matrix
import lib
from lib import Mesh, lerp, points
YEL, YEL2, YBUD = (1.0, .66, .004), (1.0, .82, .04), (.90, .52, .006)
def _petal(k, c, axis, spread, L, W, colour, tipc, rnd):
    side = axis.cross(spread).normalized(); i = len(k.v); p1 = c + spread * L * .55 + axis * L * .22; p2 = c + spread * L + axis * L * .12
    k.v += [tuple(c - side * W * .12), tuple(c + side * W * .12), tuple(p1 - side * W * .5), tuple(p1 + side * W * .5), tuple(p2 - side * W * .26), tuple(p2 + side * W * .26)]; j = 1 + rnd.uniform(-.12, .10); k.c += [tuple(v * j for v in colour)] * 4 + [tuple(v * j for v in tipc)] * 2; k.f += [(i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 5, i + 4)]; k.m += ['petal'] * 2
def flower(k, c, axis, size, rnd, colour=YEL, tipc=YEL2):
    axis = axis.normalized(); u = axis.orthogonal().normalized(); v = axis.cross(u); a0 = rnd.uniform(0, 6.28)
    for i in range(5): a = a0 + i * 2 * math.pi / 5; _petal(k, c, axis, u * math.cos(a) + v * math.sin(a), size * rnd.uniform(.85, 1.12), size * .72, colour, tipc, rnd)
def _stem(k, P, r, c=(.16, .26, .05)): k.tube(P, r, 4, 'leafA', c)
def kinds(home):                                                 # -> node groups that hang bunches / leaves / fallen petals on points
    BU, LF, FA = [bpy.data.collections.new(n) for n in ('Amaltas bunches', 'Amaltas leaves', 'Loose petals')]; [home.children.link(c) for c in (BU, LF, FA)]
    for n in range(4):
        rnd = random.Random(100 + n); k = Mesh(); L = 1.3; b = Vector((rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), 0)); _stem(k, [Vector((b.x * (i / 6) ** 2, b.y * (i / 6) ** 2, -L * i / 6)) for i in range(7)], [.012] * 6 + [.004]); N = 58
        for i in range(N):
            u = .05 + .95 * i / N; c0 = Vector((b.x * u * u, b.y * u * u, -L * u)); a = i * 2.39996 + rnd.uniform(-.3, .3); wide = .19 * (1 - .72 * max(0, u - .25) / .75) * rnd.uniform(.6, 1.15); out = Vector((math.cos(a), math.sin(a), 0)); c = c0 + out * wide + Vector((0, 0, -.03))
            if u < .78: flower(k, c, out + Vector((0, 0, rnd.uniform(-.55, .35))), rnd.uniform(.088, .118), rnd)
            else: k.ball(tuple(c), .032 * (1.35 - .6 * u), 'petal', 6, 4, YBUD, (1, 1, 1.45))
        k.build(f'Bunch {n}', BU)
    for n in range(3):
        rnd = random.Random(300 + n); k = Mesh(); L, dr, lw = .95, .45, .15; _stem(k, [Vector((L * u, 0, -dr * L * u * u)) for u in [i / 6 for i in range(7)]], [.012] * 6 + [.003])
        for i in range(6):
            u = .16 + .84 * i / 5; p = Vector((L * u, 0, -dr * L * u * u)); s = math.sin(math.pi * min(1, .25 + .72 * u)) * .5 + .5
            for sd in (-1, 1): l = lw * 2.5 * s; d = Vector((.42, sd * .9, -.18 + rnd.uniform(-.12, .12))).normalized(); w = Vector((1, 0, 0)) * lw * .5; j = len(k.v); q = rnd.uniform(.82, 1.15); k.v += [tuple(p), tuple(p + d * l * .5 - w), tuple(p + d * l), tuple(p + d * l * .5 + w)]; k.c += [tuple(lerp((.10, .25, .03)[z], (.22, .42, .05)[z], u) * q for z in range(3))] * 4; k.f.append((j, j + 1, j + 2, j + 3)); k.m.append('leafA')
        k.build(f'Leaf {n}', LF)
    for n in range(3): k = Mesh(); rnd = random.Random(7 + n); (flower(k, Vector((0, 0, 0)), Vector((0, 0, 1)), .055, rnd) if n < 1 else _petal(k, Vector((0, 0, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), .055, .045, YEL, YEL2, rnd)); k.build(f'Petal {n}', FA)
    return lib.scatter('Bunches', BU, .045), lib.scatter('Leaves', LF, .05), lib.scatter('Fallen petals', FA, 0.0), FA
def _toward(d, ang, rnd): ax = d.orthogonal().normalized(); ax.rotate(Matrix.Rotation(rnd.uniform(0, 6.283), 3, d)); v = d.copy(); v.rotate(Matrix.Rotation(ang, 3, ax)); return v.normalized()
def _limb(k, p, d, L, r, segs, rnd, wander, pull, end=.55):
    P, rad = [p.copy()], [r]
    for i in range(segs): d = (d + Vector((rnd.gauss(0, wander), rnd.gauss(0, wander), rnd.gauss(0, wander * .8))) + pull).normalized(); p = p + d * L / segs; P.append(p.copy()); rad.append(lerp(r, r * end, (i + 1) / segs))
    k.tube(P, rad, 8 if r > .05 else 5 if r > .02 else 4, 'barkA'); return P, d, rad[-1]
def tree(name, home, seed, ngb, ngl, more=1.0):                  # -> [wood, bunches, leaves], origin at the foot of the trunk, about 6.5 m tall
    rnd = random.Random(seed); k = Mesh(); fl, lf = [], []; T, d, r = _limb(k, Vector((0, 0, -.1)), Vector((rnd.uniform(-.06, .06), rnd.uniform(-.06, .06), 1)).normalized(), 2.5, .17, 6, rnd, .05, Vector((0, 0, .05)), .75)
    def hang(P, a, n0, sz):
        for i in range(max(1, round(n0 * more))): u = rnd.uniform(a, 1); j = min(len(P) - 2, int(u * (len(P) - 1))); fl.append((P[j].lerp(P[j + 1], u * (len(P) - 1) - j), (rnd.gauss(0, .10), rnd.gauss(0, .10), rnd.uniform(0, 6.28)), sz * rnd.uniform(.72, 1.18), rnd.random(), rnd.randrange(4)))
    n = 5; a0 = rnd.uniform(0, 6.28)
    for i in range(n):
        a = a0 + i * 2 * math.pi / n + rnd.uniform(-.25, .25); t = rnd.uniform(.50, .80); P1, e1, r1 = _limb(k, T[-1] - Vector((0, 0, rnd.uniform(0, .4))), Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))), rnd.uniform(1.6, 2.1), .085, 5, rnd, .12, Vector((0, 0, .05)))
        for j in range(3):
            P2, e2, r2 = _limb(k, P1[-1] if j < 2 else P1[3], _toward(e1, rnd.uniform(.35, .75), rnd), rnd.uniform(1.2, 1.7), r1 * .75, 5, rnd, .16, Vector((0, 0, .03))); hang(P2, .35, 2, .95)
            for q in range(3):
                P3, e3, r3 = _limb(k, P2[-1] if q < 2 else P2[2], _toward(e2, rnd.uniform(.4, .95), rnd), rnd.uniform(.7, 1.2), r2 * .7, 4, rnd, .2, Vector((0, 0, .02)), .35); hang(P3, .3, 3, 1.0)
                if rnd.random() < .8: lf.append((P3[-1], (0, rnd.uniform(-.3, .5), rnd.uniform(0, 6.28)), rnd.uniform(.6, .9), rnd.random(), rnd.randrange(3)))
                if rnd.random() < .6: lf.append((P3[2], (0, rnd.uniform(-.2, .5), rnd.uniform(0, 6.28)), rnd.uniform(.55, .85), rnd.random(), rnd.randrange(3)))
    return [k.build(name + ' wood', home, shade=True), points(name + ' bunches', fl, home, ngb), points(name + ' leaves', lf, home, ngl)]
def place(parts, home, at, rz, s, name):
    e = lib.empty(name, home, at); e.scale = (s,) * 3; e.rotation_euler = (0, 0, rz)
    for o in parts: q = o.copy(); q.parent = e; home.objects.link(q)
    return e
