"""Chandigarh ke 8 ped: the 3D inserts of the reel (Blender 5.x, original geometry, no downloaded models, no photograph as a texture).

  blender -b --python build_trees.py -- trees.blend

Scene frame = reel frame (30 fps, 0-2579). One numbered collection per insert, each with its own orthographic camera and marker:
  01 MARKET 16 Amaltas 254-308 · 02 MARKET 27 Pink Cassia 418-459 · 03 ARJUN fruit 460-632 · 04 BARGAD Kanthala 866-1073 ·
  05 AAM 62 feet 1179-1419 · 06 CHUKRASIA capsule 1580-1718 · 07 PILKHAN twig 1809-2003 · 08 PEEPAL Kalibard pond 2126-2381
Every scene is an ILLUSTRATION. The village and the pond show the idea of the heritage guide, not a surveyed place."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from lib import *
import json
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'trees.blend'; HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, 'Poppins-Bold.ttf')
sc = lib.start(30, 0, 2579)
LIB = coll('LIBRARY (instanced, not rendered)'); CAM = coll('CAMERAS'); LIGHT = coll('LIGHT')
W = [coll(n) for n in ('01 MARKET 16 Amaltas', '02 MARKET 27 Pink Cassia', '03 ARJUN fruit', '04 BARGAD Kanthala', '05 AAM 62 feet', '06 CHUKRASIA capsule', '07 PILKHAN twig', '08 PEEPAL Kalibard pond')]
OFF = [Vector((400 * i, 0, 0)) for i in range(8)]; AN = {}
GREEN, CREAMC, GOLDC = srgb('#1D4A38'), srgb('#F1E6CF'), srgb('#E3A51F')
M.update({
    'cream': mat('Concrete cream', (.78, .70, .58), .85, .10, 1.4, .25), 'slab': mat('Concrete light', (.84, .78, .68), .85, .08, 2.0, .2), 'grey': mat('Concrete grey', (.46, .43, .38), .9, .12, 2.0, .3),
    'brick': brickify(mat('Brick', (.46, .19, .11), .9), (.50, .20, .115), (.40, .155, .09), (.55, .44, .34), 2.2, True), 'pave': brickify(mat('Pavement', (.6, .53, .44), .9), (.66, .585, .48), (.58, .51, .42), (.44, .38, .31), .95),
    'glass': mat('Shop glass', (.05, .07, .075), .12), 'warm': mat('Shop inside', (.95, .56, .22), .8, emit=.9), 'shut': mat('Shutter green', srgb('#2C5B4A'), .5), 'char': mat('Charcoal metal', (.045, .05, .055), .45, metal=.3),
    'road': mat('Asphalt', (.13, .13, .135), .95, .18, 6.0, .35), 'line': mat('Road paint', (.80, .77, .70), .7), 'soil': mat('Soil', (.20, .125, .07), 1.0, .25, 5.0, .5), 'base': mat('Model base green', GREEN, .45, .08, 1.2),
    'studio': mat('Studio cream', (.80, .725, .60), .95), 'dark': mat('Studio forest green', tuple(x * 1.15 for x in GREEN), .92), 'gold': mat('Warm gold', GOLDC, .32, metal=.35), 'white': mat('Cream paint', CREAMC, .55), 'ink': mat('Ink', (.02, .028, .024), .5),
    'barkA': mat('Bark Amaltas', (.23, .155, .10), .95, .3, 5.0, .6), 'barkP': mat('Bark Pink Cassia', (.29, .24, .19), .95, .3, 5.0, .6), 'barkB': mat('Bark Bargad', (.33, .265, .205), .95, .35, 2.6, .8), 'root': mat('Aerial root', (.40, .285, .185), .95, .35, 7.0, .7), 'rootnew': mat('Young root tip', (.62, .40, .20), .8, .2, 6.0, .3),
    'barkM': mat('Bark Aam', (.20, .15, .115), .95, .35, 3.0, .8), 'barkF': mat('Bark Peepal', (.42, .36, .29), .95, .28, 2.2, .7), 'leaf': mat('Leaves', (.1, .3, .05), .5, translucent=.32, attr=True), 'petal': mat('Petals', (1, .7, .05), .6, translucent=.38, attr=True), 'paint': mat('Vertex paint', (1, 1, 1), .55, attr=True),
    'figure': mat('Scale figure', (.88, .84, .78), .7), 'grass': mat('Grass', (.17, .30, .065), .95, .22, 2.4, .5), 'mud': mat('Mud wall', (.50, .345, .205), 1.0, .16, 3.0, .5), 'thatch': mat('Thatch', (.60, .43, .19), 1.0, .3, 9.0, .8), 'clay': mat('Clay pot', (.55, .22, .10), .7, .1, 4.0), 'wood': mat('Old wood', (.24, .15, .085), .85, .25, 5.0, .4),
})
def studio(c, off, m='studio', z=0.0):                          # an endless floor that curves up into a wall behind the model
    k = Mesh(); prof = [(-600, 0), (20, 0)] + [(20 + 30 * math.sin(a), 30 - 30 * math.cos(a)) for a in [math.pi / 2 * i / 12 for i in range(1, 13)]] + [(50, 160)]
    k.grid([[Vector((x, y, q)) for y, q in prof] for x in (-150, 150)], m); o = k.build('Studio ' + c.name[:2], c, shade=True); o.location = off + Vector((0, 0, z)); return o
def figure(k, x, y, z, rz, s=1.0, m='figure'):                   # a plain architect's scale figure, 1.72 m
    dx, dy = math.cos(rz) * .13, math.sin(rz) * .13; V = lambda a, b, c: Vector((x + a * s, y + b * s, z + c * s))
    for sd in (-1, 1): k.tube([V(sd * dx - .10 * sd * math.sin(rz), sd * dy + .10 * sd * math.cos(rz), 0), V(sd * dx * .7, sd * dy * .7, .82)], [.055 * s, .085 * s], 8, m); k.tube([V(sd * dx * 1.7, sd * dy * 1.7, 1.34), V(sd * dx * 2, sd * dy * 2, 1.04), V(sd * dx * 1.8, sd * dy * 1.8 + .06, .79)], [.05 * s, .045 * s, .035 * s], 6, m)
    k.tube([V(0, 0, q) for q in (.76, .99, 1.26, 1.38)], [.15 * s, .16 * s, .18 * s, .06 * s], 12, m); k.ball(tuple(V(0, 0, 1.52)), .115 * s, m, 14, 10, sq=(1, 1, 1.15))
def plate(text, c, off, y, z, size, at=0.0, mat_name='white', name='Name plate', R=None):   # letters on the front of a straight (R=None) or round base
    return letters(text, c, FONT, size, mat_name, (lambda d: (off + Vector((at + d, y - .01, z)), 0)) if R is None else (lambda d: (off + Vector((R * math.sin(d / R), -R * math.cos(d / R), z)), d / R)), name)
def swap(old, new, f):                                          # one name gives way to an older one
    for i, o in enumerate(old): pop(o, 0, 1, out=f + i, m=8)
    for i, o in enumerate(new): pop(o, f + 10 + 2 * i, 14)
def bench(k, x, y, z, sx=1.0): k.box((x - sx, y - .27, z + .39), (x + sx, y + .27, z + .5), 'slab'); [k.box((x + q * sx * .8 - .1, y - .18, z), (x + q * sx * .8 + .1, y + .18, z + .39), 'grey') for q in (-1, 1)]

# ================================================================== leaves and flowers (small meshes, instanced on the trees)
def lcoll(n): return coll(n, LIB)
AMA, PNK, LFA, LFP, LMA, LBA, LPE, GRS = [lcoll(n) for n in ('Amaltas bunches', 'Pink Cassia clusters', 'Amaltas leaves', 'Pink Cassia leaves', 'Aam leaves', 'Bargad leaves', 'Peepal leaves', 'Grass tufts')]
YEL, YEL2, YBUD = (1.0, .66, .006), (1.0, .82, .05), (.92, .55, .01); PK1, PK2, PKD = (.88, .15, .33), (.97, .50, .62), (.72, .05, .18)
def stem(k, P, r, c=(.16, .26, .05)): k.tube(P, r, 4, 'leaf', c)
for n in range(4):                                              # Amaltas: a long hanging bunch, open flowers above, round buds at the tip
    r = random.Random(100 + n); k = Mesh(); L = 1.45; b = Vector((r.uniform(-.12, .12), r.uniform(-.12, .12), 0)); P = [Vector((b.x * (i / 6) ** 2, b.y * (i / 6) ** 2, -L * i / 6)) for i in range(7)]; stem(k, P, [.012] * 6 + [.004]); N = 58
    for i in range(N):
        u = .05 + .95 * i / N; c0 = Vector((b.x * u * u, b.y * u * u, -L * u)); a = i * 2.39996 + r.uniform(-.3, .3); wide = .20 * (1 - .72 * max(0, u - .25) / .75) * r.uniform(.6, 1.15); out = Vector((math.cos(a), math.sin(a), 0)); c = c0 + out * wide + Vector((0, 0, -.03))
        if u < .76: flower_petals(k, c, out + Vector((0, 0, r.uniform(-.55, .35))), r.uniform(.088, .115), YEL, YEL2, r, (.55, .22, .01))
        else: k.ball(tuple(c), .032 * (1.35 - .6 * u), 'petal', 6, 4, YBUD, (1, 1, 1.45)); stem(k, [c0, c], [.004, .003])
    k.build(f'Amaltas bunch {n}', AMA)
for n in range(4):                                              # Pink Cassia: a rounded cluster that sits along a branch (local x)
    r = random.Random(200 + n); k = Mesh()
    for i in range(46):
        a = i * 2.39996; h = 1 - 2 * (i + .5) / 46; q = math.sqrt(1 - h * h); d = Vector((h, q * math.cos(a), q * math.sin(a))); c = Vector((d.x * .42, d.y * .24, d.z * .24 + .05)) * r.uniform(.75, 1.1); w = r.random()
        if w < .86: flower_petals(k, c, d + Vector((0, 0, .25)), r.uniform(.10, .13), PK1 if w < .42 else PK2, PK2 if w < .42 else (1.0, .80, .84), r, (.95, .42, .02))
        else: k.ball(tuple(c * 1.08), .034, 'petal', 6, 4, PKD, (1, 1, 1.25))
    k.build(f'Pink Cassia cluster {n}', PNK)
def frond(name, c, L, pairs, lw, base, tip, seed, droop):       # a feathery (pinnate) leaf along local x
    r = random.Random(seed); k = Mesh(); stem(k, [Vector((L * u, 0, -droop * L * u * u)) for u in [i / 6 for i in range(7)]], [.012] * 6 + [.003])
    for i in range(pairs):
        u = .16 + .84 * i / (pairs - 1); p = Vector((L * u, 0, -droop * L * u * u)); s = math.sin(math.pi * min(1, .25 + .72 * u)) * .5 + .5
        for sd in (-1, 1): l = lw * 2.5 * s; d = Vector((.42, sd * .9, -.18 + r.uniform(-.12, .12))).normalized(); w = Vector((1, 0, 0)) * lw * .5; j = len(k.v); q = r.uniform(.82, 1.15); k.v += [tuple(p), tuple(p + d * l * .5 - w), tuple(p + d * l), tuple(p + d * l * .5 + w)]; k.c += [tuple(lerp(base[z], tip[z], u) * q for z in range(3))] * 4; k.f.append((j, j + 1, j + 2, j + 3)); k.m.append('leaf')
    k.build(name, c)
for n in range(3): frond(f'Amaltas leaf {n}', LFA, .95, 6, .15, (.13, .27, .035), (.24, .40, .05), 300 + n, .45); frond(f'Pink Cassia leaf {n}', LFP, 1.0, 11, .095, (.07, .22, .03), (.16, .36, .045), 400 + n, .55)
for n in range(4):
    tuft(f'Aam leaves {n}', LMA, 'mango', 11, .62, (.030, .105, .018), (.065, .19, .030), 500 + n, 1.25, .55, (.30, .22, .04) if n == 0 else None)
    tuft(f'Bargad leaves {n}', LBA, 'banyan', 9, .42, (.055, .17, .025), (.115, .29, .045), 520 + n, 1.2, .3, (.30, .34, .05) if n < 2 else None)
    tuft(f'Peepal leaves {n}', LPE, 'peepal', 9, .50, (.085, .24, .035), (.17, .37, .055), 540 + n, 1.2, .5, (.42, .30, .08) if n == 0 else None)
    tuft(f'Grass {n}', GRS, 'grass', 9, .26, (.10, .20, .035), (.24, .38, .075), 560 + n, .8, .4)
FY, FP = lcoll('Fallen yellow'), lcoll('Fallen pink')
for c, a, b in ((FY, YEL, YEL2), (FP, PK1, PK2)): k = Mesh(); flower_petals(k, Vector(), Vector((0, 0, 1)), .1, a, b, random.Random(5), a); k.build(c.name + ' flower', c)
NG = {k: scatter(n, c, s) for k, n, c, s in (('ama', 'Amaltas flowers', AMA, .055), ('pnk', 'Pink Cassia flowers', PNK, .03), ('lfa', 'Amaltas foliage', LFA, .05), ('lfp', 'Pink Cassia foliage', LFP, .05), ('lma', 'Aam foliage', LMA, .05), ('lba', 'Bargad foliage', LBA, .05), ('lpe', 'Peepal foliage', LPE, .10), ('grs', 'Grass', GRS, .06), ('fy', 'Fallen yellow petals', FY, 0), ('fp', 'Fallen pink petals', FP, 0))}

# ================================================================== 01 / 02: the two markets share one arcade: deep verandah, plain concrete, one broad tree
ARC = coll('ARCADE', LIB); BAY, NB = 3.5, 3; X0 = -BAY * NB / 2; k = Mesh()
k.box((-6.6, -6.2, -.9), (6.6, 9.4, -.14), 'base'); k.box((-6.5, -6.1, -.14), (6.5, 9.3, 0), 'grey'); k.box((-6.5, -6.1, 0), (6.5, -3.0, .03), 'road'); k.box((-6.5, -2.9, 0), (6.5, 9.3, .16), 'pave'); k.box((-6.5, -3.05, 0), (6.5, -2.85, .2), 'slab')
for x in (-5.4, -2.6, .2, 3.0): k.box((x, -5.0, .03), (x + 1.5, -4.86, .036), 'line')
k.build('Ground', ARC, .025); k = Mesh(); Y = 1.7
k.box((X0 - .25, Y + 3.2, .16), (-X0 + .25, 9.0, .3), 'grey'); q = random.Random(7)
for i in range(NB + 1): x = X0 + i * BAY; k.box((x - .2, Y, .16), (x + .2, Y + .45, 3.3), 'cream'); k.box((x - .1, Y + 3.2, .16), (x + .1, 9.0, 6.3), 'cream'); k.box((x - .1, Y + .8, 3.6), (x + .1, Y + 3.2, 6.3), 'cream')
k.box((X0 - .5, Y - .45, 3.3), (-X0 + .5, 9.1, 3.6), 'slab'); k.box((X0 - .5, Y - .45, 3.6), (-X0 + .5, Y - .31, 4.25), 'cream'); k.box((X0 - .5, Y + .1, 6.3), (-X0 + .5, 9.1, 6.55), 'slab'); k.box((X0 - .5, Y + .1, 6.55), (-X0 + .5, Y + .26, 7.25), 'cream'); k.box((X0 - .25, 8.9, .16), (-X0 + .25, 9.05, 6.3), 'cream')
for i in range(NB):
    a, c = X0 + i * BAY + .1, X0 + (i + 1) * BAY - .1; k.box((a, Y + .02, 2.72), (c, Y + .12, 3.3), ('shut', 'char', 'shut')[i])                                          # blank name boards, no text
    k.box((a, 8.6, .3), (c, 8.7, 3.3), 'warm' if i != 2 else 'char'); k.box((a, Y + 3.3, .3), (a + .12, Y + 3.42, 3.3), 'char'); k.box((c - .12, Y + 3.3, .3), (c, Y + 3.42, 3.3), 'char')
    if i == 2: [k.box((a + .1, Y + 3.3, .32 + z * .14), (c - .1, Y + 3.36 + .05 * (z % 2), .45 + z * .14), 'shut') for z in range(17)]
    else:
        for s in range(3): k.box((a + .3, 7.2, .7 + s * .75), (c - .3, 7.6, .77 + s * .75), 'wood'); [k.box((a + .4 + j * .4, 7.22, .77 + s * .75), (a + .4 + j * .4 + q.uniform(.18, .32), 7.5, .77 + s * .75 + q.uniform(.2, .5)), q.choice(['slab', 'cream', 'shut', 'brick', 'gold'])) for j in range(6)]
        k.box((a + .5, Y + 3.7, .3), (c - .5, Y + 4.3, 1.15), 'wood')
    if i == 1: k.box((a, Y + 1.0, 3.6), (c, Y + 1.12, 6.3), 'glass'); [k.box((lerp(a, c, j / 6) - .05, Y + .45, 4.25), (lerp(a, c, j / 6) + .05, Y + 1.0, 6.3), 'cream') for j in range(1, 6)]; k.box((a, Y + .45, 5.2), (c, Y + 1.0, 5.28), 'cream')
    else: k.box((a, Y + .9, 3.6), (c, Y + 1.05, 6.3), 'brick'); k.box((a + .9, Y + .82, 4.4), (c - .9, Y + .92, 5.7), 'glass'); k.box((a + .75, Y + .6, 5.7), (c - .75, Y + 1.05, 5.82), 'slab'); k.box((a + .75, Y + .65, 4.28), (c - .75, Y + 1.05, 4.4), 'slab')
bench(k, 3.6, -.6, .16); k.box((-2.85, -1.95, .12), (-.95, -.05, .24), 'soil'); [k.box(a, b, 'slab') for a, b in (((-3.0, -2.1, .16), (-.8, -1.95, .34)), ((-3.0, -.05, .16), (-.8, .1, .34)), ((-3.0, -2.0, .16), (-2.85, 0, .34)), ((-.95, -2.0, .16), (-.8, 0, .34)))]
k.build('Arcade', ARC, .03); k = Mesh(); k.tube([Vector((-3.6, 6.4, z)) for z in (6.55, 6.6, 7.6, 7.85, 7.9)], [.72, .78, .78, .45, .02], 20, 'char'); figure(k, 1.6, .3, .16, .4); figure(k, 2.3, .15, .16, 2.8); figure(k, -.4, 3.2, .16, 1.2); k.build('Tank and scale figures', ARC, shade=True)
k = Mesh(); WR = .34                                             # a parked cycle
def wheel(cx): k.tube([Vector((cx + WR * math.cos(a), 0, WR + WR * math.sin(a))) for a in [TAU * i / 28 for i in range(29)]], [.022] * 29, 6, 'char'); [k.tube([Vector((cx, 0, WR)), Vector((cx + WR * math.cos(TAU * i / 10), 0, WR + WR * math.sin(TAU * i / 10)))], [.005, .005], 4, 'slab') for i in range(10)]
wheel(-.52); wheel(.53)
for P in (((-.52, 0, WR), (-.06, 0, .3)), ((-.52, 0, WR), (-.17, 0, .8)), ((-.06, 0, .3), (-.2, 0, .92)), ((-.06, 0, .3), (.38, 0, .72)), ((-.17, 0, .8), (.36, 0, .86)), ((.53, 0, WR), (.36, 0, .86), (.34, 0, 1.02)), ((.3, -.27, 1.04), (.36, -.1, 1.04), (.36, .1, 1.04), (.3, .27, 1.04)), ((-.34, 0, .94), (-.08, 0, .95))): k.tube([Vector(p) for p in P], [.02] * len(P), 8, 'gold' if P[0] in ((-.17, 0, .8), (-.06, 0, .3)) else 'char')
cy = k.build('Parked cycle', ARC, shade=True); cy.location = (4.6, -1.6, .16); cy.rotation_euler = (.09, 0, .35)
def rot_towards(d, ang, r): ax = d.orthogonal().normalized(); ax.rotate(Matrix.Rotation(r.uniform(0, 6.283), 3, d)); v = d.copy(); v.rotate(Matrix.Rotation(ang, 3, ax)); return v.normalized()
def limb(k, p, d, L, r, segs, rnd, wander, pull, m, end=.55):
    P, rad = [p.copy()], [r]
    for i in range(segs): d = (d + Vector((rnd.gauss(0, wander), rnd.gauss(0, wander), rnd.gauss(0, wander * .8))) + pull).normalized(); p = p + d * L / segs; P.append(p.copy()); rad.append(lerp(r, r * end, (i + 1) / segs))
    k.tube(P, rad, 7 if r > .05 else 5 if r > .02 else 4, m); return P, d, rad[-1]
def amaltas(seed):                                              # an open vase: rising limbs, thin crooked twigs, clear gaps; long bunches hang from the outer twigs
    r = random.Random(seed); k = Mesh(); fl, lf = [], []; T, d, _ = limb(k, Vector(), Vector((.05, -.03, 1)).normalized(), 2.2, .19, 5, r, .05, Vector((0, 0, .05)), 'barkA', .75)
    def hang(P, a, n0, sz):
        for i in range(n0): u = r.uniform(a, 1); j = min(len(P) - 2, int(u * (len(P) - 1))); fl.append((P[j].lerp(P[j + 1], u * (len(P) - 1) - j), (r.gauss(0, .10), r.gauss(0, .10), r.uniform(0, 6.28)), sz * r.uniform(.72, 1.18), r.random(), r.randrange(4)))
    a0 = r.uniform(0, 6.28)
    for i in range(6):
        a = a0 + i * TAU / 6 + r.uniform(-.25, .25); t = r.uniform(.55, .88); P1, e1, r1 = limb(k, T[-1] - Vector((0, 0, r.uniform(0, .4))), Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))), r.uniform(1.7, 2.2), .09, 5, r, .12, Vector((0, 0, .05)), 'barkA')
        for j in range(3):
            P2, e2, r2 = limb(k, P1[-1] if j < 2 else P1[3], rot_towards(e1, r.uniform(.35, .75), r), r.uniform(1.2, 1.7), r1 * .75, 5, r, .16, Vector((0, 0, .03)), 'barkA'); hang(P2, .3, 3, .95)
            for q in range(3):
                P3, e3, r3 = limb(k, P2[-1] if q < 2 else P2[2], rot_towards(e2, r.uniform(.4, .95), r), r.uniform(.7, 1.2), r2 * .7, 4, r, .2, Vector((0, 0, .02)), 'barkA', .35); hang(P3, .3, 2, 1.0)
                for w in range(2): limb(k, P3[r.randrange(1, 4)], rot_towards(e3, r.uniform(.5, 1.0), r), r.uniform(.35, .7), r3 * .8, 3, r, .2, Vector((0, 0, .05)), 'barkA', .3)
                for w in (3, 2): lf.append((P3[w + (w == 3)], (0, r.uniform(-.3, .5), r.uniform(0, 6.28)), r.uniform(.55, .85), r.random(), r.randrange(3)))
    return k, fl, lf
def cassia(seed):                                               # a wide umbrella: limbs spread low and flat, tips droop; clusters sit on the branches, feathery leaves all along
    r = random.Random(seed); k = Mesh(); fl, lf = [], []; T, d, _ = limb(k, Vector(), Vector((-.06, .02, 1)).normalized(), 2.5, .21, 5, r, .07, Vector((0, 0, .05)), 'barkP', .75)
    def along(P, step, a, fsz, lsz):
        n = max(1, int(sum((P[i + 1] - P[i]).length for i in range(len(P) - 1)) / step))
        for i in range(n):
            u = lerp(a, 1, (i + r.random()) / n); j = min(len(P) - 2, int(u * (len(P) - 1))); p = P[j].lerp(P[j + 1], u * (len(P) - 1) - j); t = (P[j + 1] - P[j]).normalized(); yaw = math.atan2(t.y, t.x)
            fl.append((p + Vector((0, 0, .10)), (r.gauss(0, .3), -math.asin(clamp(t.z, -1, 1)), yaw), fsz * r.uniform(.75, 1.2), r.random(), r.randrange(4)))
            for s in (-1, 1): lf.append((p, (0, r.uniform(-.25, .35), yaw + s * r.uniform(.5, 1.25)), lsz * r.uniform(.75, 1.15), r.random(), r.randrange(3)))
    a0 = r.uniform(0, 6.28)
    for i in range(6):
        a = a0 + i * TAU / 6 + r.uniform(-.2, .2); t = r.uniform(.85, 1.1); d1 = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))); P1, e1, r1 = limb(k, T[-1] - Vector((0, 0, r.uniform(0, .35))), d1, r.uniform(1.7, 2.2), .1, 5, r, .07, Vector((0, 0, -.03)), 'barkP'); along(P1, .7, .45, .85, .9)
        for j in range(3):
            e = e1.copy(); e.rotate(Matrix.Rotation((j - 1) * r.uniform(.45, .7), 3, 'Z')); P2, e2, r2 = limb(k, P1[-1], e, r.uniform(1.2, 1.7), r1 * .7, 5, r, .10, Vector(), 'barkP'); along(P2, .40, .15, 1.0, .95)
            for q in range(2): e = e2.copy(); e.rotate(Matrix.Rotation((q - .5) * r.uniform(.7, 1.1), 3, 'Z')); P3, _, _ = limb(k, P2[-1] if q else P2[3], e, r.uniform(.7, 1.1), r2 * .6, 4, r, .14, Vector((0, 0, -.07)), 'barkP', .35); along(P3, .40, .2, .95, .9)
        P2, _, _ = limb(k, P1[2], rot_towards(Vector((.3 * d1.x, .3 * d1.y, 1)).normalized(), .35, r), r.uniform(1.0, 1.5), .05, 5, r, .12, Vector(), 'barkP', .4); along(P2, .38, .25, .95, .9)
    return k, fl, lf
TREE = Vector((-1.9, -1.0, .2)); MARKET = []
for i, (grow, seed, gf, gl, gd, nm) in enumerate(((amaltas, 31, 'ama', 'lfa', 'fy', 'Amaltas'), (cassia, 88, 'pnk', 'lfp', 'fp', 'Pink Cassia'))):
    c, off = W[i], OFF[i]; studio(c, off, z=-.9); e = empty(f'Arcade {nm}', c, off); e.instance_type = 'COLLECTION'; e.instance_collection = ARC; k, fl, lf = grow(seed); root = empty(f'{nm} tree', c, off + TREE); root.scale = (1.42,) * 3
    print(nm, 'bunches', len(fl), 'leaves', len(lf), 'crown width %.1f height %.1f' % (max(v[0] for v in k.v) - min(v[0] for v in k.v), max(v[2] for v in k.v)))
    for o in (k.build(f'{nm} wood', c, shade=True), points(f'{nm} flowers', fl, c, NG[gf]), points(f'{nm} foliage', lf, c, NG[gl])): o.parent = root
    plate('SECTOR ' + ('16', '27')[i], c, off, -6.2, -.51, .72, -3.75)
    r = random.Random(60 + i); P = []
    for _ in range(420): a, d = r.uniform(0, TAU), abs(r.gauss(0, 2.3)); x, y = TREE.x + d * math.cos(a), TREE.y + d * math.sin(a); P.append((Vector((clamp(x, -6.3, 6.3), clamp(y, -5.8, 1.5), .19 if y > -2.85 else .05)), (r.gauss(0, .2), r.gauss(0, .2), r.uniform(0, 6.28)), r.uniform(.6, 1.1), r.random(), 0))
    o = points(f'{nm} fallen petals', P, c, NG[gd]); o.location = off
    fa, fb = ((254, 309), (418, 460))[i]
    for j in range(16):                                         # a few petals drift down
        o = bpy.data.objects.new(f'{nm} drifting petal {j}', bpy.data.objects[('Fallen yellow', 'Fallen pink')[i] + ' flower'].data); c.objects.link(o); p = TREE + Vector((r.uniform(-3.2, 3.2), r.uniform(-2.6, 1.2), r.uniform(2.6, 5.6))); s0 = r.uniform(0, 6)
        for f in range(fa - 4, fb + 5, 4): t = (f - fa) / 30; o.location = off + p + Vector((.35 * math.sin(2.4 * t + s0) + .25 * t, .2 * math.cos(2 * t + s0), -.95 * t)); o.rotation_euler = (s0 + 2.2 * t, s0 * 2 + 1.7 * t, 3 * t); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
top = lambda o, off: off + o
camera('CAM 01 market 16', CAM, OFF[0], [(250, (-4.2, -3.2, 5.3), 5.0, -66, 7, .0), (257, (-4.1, -3.1, 5.25), 5.1, -66, 7, .0), (301, (-.75, -.6, 3.1), 14.6, -66, 19, .03), (312, (-.75, -.6, 3.1), 14.4, -65.6, 19, .03)])
camera('CAM 02 market 27', CAM, OFF[1], [(414, (-3.6, -3.2, 5.2), 5.4, -66, 9, .0), (420, (-3.5, -3.1, 5.2), 5.6, -66, 9, .0), (453, (-.75, -.6, 3.1), 14.6, -66, 19, .03), (463, (-.75, -.6, 3.1), 14.4, -65.6, 19, .03)])

# ================================================================== 03: the Arjun fruit: a woody body and five long wings
def wood_fruit(m):                                              # veins curve up along the wings: noise stretched in (across, along) coordinates kept in 'Vein'
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Vein'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.2, 34, 1.7); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1.0; t.inputs['Detail'].default_value = 6; t.inputs['Roughness'].default_value = .62
    L.new(a.outputs['Vector'], mp.inputs['Vector']); L.new(mp.outputs[0], t.inputs['Vector']); cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .30, (.080, .036, .016, 1); e[1].position, e[1].color = .72, (.44, .245, .115, 1); e2 = cr.color_ramp.elements.new(.5); e2.color = (.215, .105, .045, 1); L.new(t.outputs['Fac'], cr.inputs[0])
    col = N.new('ShaderNodeAttribute'); col.attribute_name = 'Col'; mx = N.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; L.new(cr.outputs[0], mx.inputs[0]); L.new(col.outputs['Color'], mx.inputs[1]); L.new(mx.outputs[0], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .02; L.new(t.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m
M['fruit'] = wood_fruit(mat('Arjun fruit, dry wood', (.25, .12, .05), .72)); LENF, RW, NW = 2.5, .86, 5
def arjun_fruit(name, c, seed):
    r = random.Random(seed); k = Mesh(); NT, NS = 150, 16; rows, cols, vein = [], [], []; ph = [r.uniform(0, 6) for _ in range(NW)]
    for i in range(NT + 1):
        t = i / NT; z = (t - .5) * LENF; core = .34 * math.sin(math.pi * lerp(.045, .965, t)) ** .55 + .015; g = (math.sin(math.pi * (.03 + .94 * t ** .9))) ** .52; row = []
        for w in range(NW):
            a = TAU * w / NW + .05 * (t - .5) + .018 * math.sin(5 * t + ph[w]); R = RW * g * (1 + .02 * math.sin(17 * t + ph[w]) + .012 * math.sin(41 * t + 2 * ph[w])); er = Vector((math.cos(a), math.sin(a), 0)); et = Vector((-math.sin(a), math.cos(a), 0)); hb = core * math.tan(math.pi / NW) * .98
            sway = .020 * math.sin(6.5 * t + ph[w])
            for sd in (-1, 1):
                for j in (range(NS + 1) if sd < 0 else range(NS - 1, -1, -1)):
                    s = j / NS; rho = lerp(core * .93, R, s); h = hb * (1 - s) ** 3.4 + .040 * (1 - s) * s ** .2 + .015 + .010 * math.sin(math.pi * s) * math.sin(TAU * (13 * t - 2.4 * s + .13 * w)); row.append(er * rho + et * (sd * h + sway * s * s) + Vector((0, 0, z))); q = .66 + .80 * s ** 1.7; cols.append((q, q * .99, q * .97)); vein.append((s * .9 + w * 3.1 + sd * .7, t - .34 * s ** 1.4 * .5, w * 1.3 + sd))
        rows.append(row)
    k.grid(rows, 'fruit', cols, close=True); n = len(rows[0]); k.f += [tuple(range(n))[::-1], tuple(range(NT * n, NT * n + n))]; k.m += ['fruit'] * 2
    P = [Vector((0, 0, -LENF / 2 + .05)), Vector((.01, .02, -LENF / 2 - .12)), Vector((.04, .03, -LENF / 2 - .30))]; k.tube(P, [.085, .06, .05], 10, 'fruit', (.9, .85, .8)); k.ball((0, 0, LENF / 2 - .02), .07, 'fruit', 10, 6, (.55, .5, .45), (1, 1, .7)); vein += [(0, 0, 0)] * (len(k.v) - len(vein))
    o = k.build(name, c, shade=True); at = o.data.attributes.new('Vein', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [x for v in vein for x in v]); return o
c, off = W[2], OFF[2]; k = Mesh(); k.box((-60, 1.55, -60), (60, 1.7, 60), 'dark'); k.build('Studio 03 wall', c).location = off
piv = empty('Arjun fruit: turn', c, off); fr = arjun_fruit('Arjun fruit', c, 3); fr.parent = piv; piv.rotation_mode = 'QUATERNION'; fr.rotation_mode = 'XYZ'
from mathutils import Quaternion
q_end = Vector((.0, -1, .16)).to_track_quat('Z', 'X'); q_side = Vector((.40, -.62, .80)).to_track_quat('Z', 'Y')     # the axis points at the viewer, then stands up a little tilted
for f in range(456, 637):
    piv.rotation_quaternion = q_end.slerp(q_side, ramp(f, 546, 582)); fr.rotation_euler = (0, 0, math.radians(-128 + (f - 460) * .30 + 62 * ramp(f, 548, 636))); piv.location = off + Vector((0, 0, .03 * math.sin(f / 17))); s = settle((f - 455) / 18) if f < 473 else 1; piv.scale = (s,) * 3
    for o, p in ((piv, 'rotation_quaternion'), (piv, 'location'), (piv, 'scale'), (fr, 'rotation_euler')): o.keyframe_insert(p, frame=f)
for j, (x, y, z, s, ax, t0) in enumerate(((-1.02, .50, 1.22, .46, (-.55, -.65, .5), 580), (1.02, .45, -1.10, .50, (.7, -.55, .5), 588))):       # two smaller fruits come in beside it
    o = arjun_fruit(f'Arjun fruit small {j + 1}', c, 20 + j); o.location = off + Vector((x, y, z)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(ax).to_track_quat('Z', 'Y'); pop(o, t0, 18, s)
def rim(name, off, at, to, size, watts, col):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = watts; l.size = size; l.color = col; o = bpy.data.objects.new(name, l); LIGHT.objects.link(o); o.location = off + Vector(at); o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); RIMS.append((o, c))
RIMS = []
rim('Rim light 03 (warm)', off, (2.6, .9, 3.0), (0, 0, 0), 1.4, 260, (1.0, .74, .38))
camera('CAM 03 Arjun fruit', CAM, off, [(456, (0, 0, 0), 2.5, -90, 0, .10), (460, (0, 0, 0), 2.45, -90, 0, .10), (544, (0, 0, 0), 2.28, -90, 0, .10), (590, (0, 0, .02), 3.35, -90, 0, .06), (636, (0, 0, .02), 3.2, -90, 0, .06)])

# ================================================================== 04: the Bargad in the market parking; then the village of Kanthala around the same tree
c, off = W[3], OFF[3]; studio(c, off, z=-1.0); r = random.Random(29); k = Mesh(); k.box((-10.6, -8.1, -1.0), (10.6, 9.1, -.12), 'base'); g0 = k.build('Plinth', c, .05); g0.location = off
def two(name, a, b):                                            # a ground that changes from today's surface to the village's; the value 'Village' is keyed
    m = mat(name, a, .95, .16, 1.6, .4); N, L = m.node_tree.nodes, m.node_tree.links; v = N.new('ShaderNodeValue'); v.name = v.label = 'Village'; mx = N.new('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs[4].default_value = a; mx.inputs[5].default_value = b
    tx = N.new('ShaderNodeTexCoord'); gr = N.new('ShaderNodeVectorMath'); gr.operation = 'LENGTH'; L.new(tx.outputs['Object'], gr.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; ms = N.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; ms.inputs[1].default_value = 18; L.new(v.outputs[0], ms.inputs[0])
    s2 = N.new('ShaderNodeMath'); s2.operation = 'SUBTRACT'; L.new(ms.outputs[0], s2.inputs[0]); L.new(gr.outputs['Value'], s2.inputs[1]); mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = 2.5; L.new(s2.outputs[0], mr.inputs['Value']); L.new(mr.outputs[0], mx.inputs[0]); sc2 = next(n for n in N if n.type == 'VECT_MATH' and n.operation == 'SCALE'); L.new(mx.outputs[1], sc2.inputs[0]); return m, v.outputs[0]
M['lot'], VIL = two('Parking / village earth', (.150, .150, .152), (.50, .355, .215)); k = Mesh(); k.box((-10.5, -8.0, -.12), (10.5, 9.0, .02), 'lot'); k.build('Ground', c).location = off
for f, v in ((900, 0), (994, 0), (1034, 1)): VIL.default_value = v; VIL.keyframe_insert('default_value', frame=f)
T0 = Vector((0, .6, 0)); k = Mesh()                              # platform (chabutra) round the trunk
k.lathe([(2.75, 0), (2.75, .42), (2.6, .5), (2.55, .5)], 40, 'slab', (T0.x, T0.y, 0)); k.lathe([(2.5, .3), (2.5, .52)], 40, 'soil', (T0.x, T0.y, 0)); k.build('Platform', c, .02).location = off
k = Mesh(); fl = lambda a, u: 1 + .13 * math.sin(5 * a + 2 * u) + .08 * math.sin(9 * a - 3 * u)
for a, d, h in ((0, 0, 4.6), (1.1, .55, 4.4), (2.9, .6, 4.5), (4.6, .6, 4.3), (5.6, .45, 4.6)): x, y = T0.x + d * math.cos(a), T0.y + d * math.sin(a); k.tube([Vector((x * (1 + .9 * max(0, .25 - u)), T0.y + (y - T0.y) * (1 + .9 * max(0, .25 - u)), .45 + h * u)) for u in [i / 10 for i in range(11)]], [lerp(.62, .36, u ** .5) * (1.55 if i == 0 else 1.2 if i == 1 else 1) for i, u in enumerate([i / 10 for i in range(11)])], 22, 'barkB', flute=fl)
blobs, limbs = [], []
for a, d, h, q in ((.15, 5.7, 7.0, 2.35), (.8, 5.2, 7.4, 2.3), (1.6, 3.8, 7.6, 2.2), (2.4, 5.0, 7.3, 2.3), (3.05, 5.9, 6.9, 2.35), (3.75, 5.0, 6.8, 2.2), (4.35, 4.3, 7.0, 2.1), (5.0, 4.2, 6.9, 2.1), (5.6, 5.1, 6.8, 2.25), (.4, 2.6, 8.6, 2.4), (1.9, 2.2, 8.8, 2.3), (3.3, 2.7, 8.7, 2.4), (4.7, 2.4, 8.5, 2.3), (0, .2, 9.3, 2.3), (.45, 7.0, 6.5, 1.6), (2.75, 7.1, 6.5, 1.6), (3.4, 6.9, 6.3, 1.5), (5.95, 7.0, 6.3, 1.5)):
    p = T0 + Vector((d * math.cos(a) * 1.12, d * math.sin(a) * .82, h)); blobs.append((p, q))
    if d > 3: P = bend(T0 + Vector((.3 * math.cos(a), .3 * math.sin(a), 4.3)), p + Vector((0, 0, -.9)), Vector((0, 0, .1)), r, 10, .06); k.tube(P, taper(.30, .09, 10), 9, 'barkB'); limbs.append(P)
    else: k.tube(bend(T0 + Vector((0, 0, 4.4)), p, Vector((0, 0, .2)), r, 6, .05), taper(.3, .12, 6), 8, 'barkB')
def hang(k, p, z1, r0, rnd, fr=.0):                               # one aerial root from the limb down to z1; loose ends split into a brush
    n = 14; w = rnd.uniform(.05, .13); s0 = rnd.uniform(0, 6); P = [Vector((p.x + w * math.sin(s0 + 3.1 * u) * u, p.y + w * math.cos(s0 + 2.3 * u) * u, lerp(p.z, z1, u))) for u in [i / n for i in range(n + 1)]]; k.tube(P, [r0 * (1 + .15 * math.sin(9 * u + s0)) * (1 if z1 < .6 else lerp(1, .6, u)) for u in [i / n for i in range(n + 1)]], 7 if r0 > .03 else 5, 'root')
    if z1 > .6: [k.tube([P[-1], P[-1] + Vector((rnd.gauss(0, .035), rnd.gauss(0, .035), -rnd.uniform(.12, .22))), P[-1] + Vector((rnd.gauss(0, .065), rnd.gauss(0, .065), -rnd.uniform(.24, .42)))], [r0 * .42, r0 * .26, r0 * .07], 4, 'rootnew') for _ in range(11)]
    elif r0 > .05: [k.tube([Vector((P[-1].x, P[-1].y, z1 + .3)), Vector((P[-1].x + .18 * math.cos(a), P[-1].y + .18 * math.sin(a), z1 + .02)), Vector((P[-1].x + .4 * math.cos(a), P[-1].y + .4 * math.sin(a), z1 - .06))], [r0 * .7, r0 * .5, r0 * .2], 6, 'root') for a in [s0 + i * TAU / 5 for i in range(5)]]
    return P
for i, P in enumerate(limbs):
    for u in (.5, .62, .74, .86, .97): p = P[int(u * 10)] + Vector((r.gauss(0, .18), r.gauss(0, .12), 0)); hang(k, p, .03 if (i % 3 == 0 and .6 < u < .9 and p.y > -3.2) else r.uniform(1.7, 4.0), r.uniform(.05, .10) if (i % 3 == 0 and .6 < u < .9) else r.uniform(.018, .034), r)
    for _ in range(7): p = P[r.randrange(3, 10)] + Vector((r.gauss(0, .35), r.gauss(0, .3), .1)); hang(k, p, r.uniform(2.6, 5.0), r.uniform(.008, .016), r)
HERO = Vector((-3.0, -2.6, 6.25)); k.tube(bend(T0 + Vector((-.4, -.3, 4.5)), HERO + Vector((-1.3, -.5, .55)), Vector((0, 0, .25)), r, 10, .03), taper(.27, .13, 10), 10, 'barkB'); HP = hang(k, HERO, .02, .085, r)
for dx, dy, z1, q in ((-.55, .2, 2.4, .035), (.5, .12, 1.8, .03), (.95, .3, 3.1, .024), (-1.1, .25, 3.3, .026), (.25, .35, 3.6, .018), (-.25, .3, 2.9, .02), (1.35, .2, 2.2, .03)): hang(k, HERO + Vector((dx, dy, .1)), z1, q, r)
k.build('Bargad wood and aerial roots', c, shade=True).location = off; lp = crown(blobs, 3.1, 1.12, r, 4); o = points('Bargad foliage', lp, c, NG['lba']); o.location = off; print('Bargad leaves', len(lp), 'crown x', round(min(p[0].x for p in lp), 1), round(max(p[0].x for p in lp), 1))
def car(name, x, y, rz, body, t):                                 # a plain toy car, no real model
    k = Mesh(); prof = [(-1.95, .34), (-1.98, .72), (-1.75, .92), (-1.15, 1.0), (-.72, 1.42), (.55, 1.45), (1.12, .98), (1.82, .86), (1.98, .66), (1.95, .34)]
    k.grid([[Vector((a, s * w, b if abs(s) > .8 or b < 1.1 else b)) for a, b in prof + [prof[0]]] for s, w in ((-1, .62), (-1, .80), (-.98, .84), (.98, .84), (1, .80), (1, .62))], body); n = len(prof) + 1; q = len(k.v) - n; k.f += [tuple(range(n - 1))[::-1], tuple(range(q, q + n - 1))]; k.m += [body] * 2
    k.box((-.98, -.855, 1.02), (.78, .855, 1.36), 'glass'); k.box((-1.0, -.6, 1.06), (-.9, .6, 1.34), 'glass')
    for a in (-1.18, 1.2):
        for s in (-1, 1): k.tube([Vector((a, s * .68, .33)), Vector((a, s * .87, .33))], [.33, .33], 18, 'char'); k.tube([Vector((a, s * .868, .33)), Vector((a, s * .885, .33))], [.18, .17], 12, 'slab')
    o = k.build(name, c, .05); o.location = off + Vector((x, y, .02)); o.rotation_euler = (0, 0, rz); sink(o, t, t + 18, 1.7); return o
M['carA'], M['carB'], M['carC'], M['carD'] = [mat('Car ' + n, srgb(h), .28, coat=.6) for n, h in (('green', '#2F6B52'), ('gold', '#D9A02B'), ('cream', '#E9DEC6'), ('brick', '#A9482F'))]
for i, (x, y, rz, b) in enumerate(((-7.6, -5.4, 1.45, 'carA'), (-4.9, -5.5, 1.62, 'carC'), (2.2, -5.45, 1.55, 'carB'), (7.7, -5.3, 1.66, 'carD'), (8.6, 3.2, .05, 'carC'))): car(f'Car {i + 1}', x, y, rz, b, 992 + 3 * i)
k = Mesh()                                                       # today: bay lines, kerbs, a low shop row behind
for x in (-8.95, -6.25, -3.55, .85, 3.55, 6.35, 9.05): k.box((x - .05, -7.4, .02), (x + .05, -3.6, .028), 'line')
o = k.build('Bay lines', c); o.location = off; sink(o, 992, 1004, .06); k = Mesh()
k.box((-9.6, 6.3, .02), (9.6, 9.0, 3.2), 'cream'); k.box((-9.8, 4.9, 3.2), (9.8, 9.05, 3.45), 'slab'); k.box((-9.8, 4.9, 3.45), (9.8, 5.05, 4.0), 'cream')
for i in range(7): x = -9.4 + i * 3.13; k.box((x - .14, 4.95, .02), (x + .14, 5.3, 3.2), 'cream')
for i in range(6): x = -9.4 + i * 3.13; k.box((x + .3, 6.2, .1), (x + 2.8, 6.35, 2.6), 'warm' if i % 3 == 0 else 'shut'); k.box((x + .14, 4.98, 2.6), (x + 2.99, 5.1, 3.2), 'char' if i % 2 else 'shut')
o = k.build('Shop row', c, .03); o.location = off; sink(o, 996, 1022, 4.6)
def rise(o, t): o.location = o.location; pop(o, t, 20)
def hut(name, x, y, rz, w, d, h, kind, t):
    k = Mesh(); k.box((-w / 2, -d / 2, 0), (w / 2, d / 2, h), 'mud'); k.box((-.42, -d / 2 - .03, 0), (.42, -d / 2 + .02, h * .72), 'wood'); k.box((w * .24, -d / 2 - .03, h * .45), (w * .38, -d / 2 + .02, h * .68), 'ink')
    if kind == 'flat': k.box((-w / 2 - .12, -d / 2 - .12, h), (w / 2 + .12, d / 2 + .12, h + .16), 'mud'); k.box((-w / 2 - .12, -d / 2 - .12, h + .16), (w / 2 + .12, -d / 2 + .06, h + .42), 'mud'); [k.tube([Vector((x2, -d / 2 - .35, h - .06)), Vector((x2, -d / 2 + .1, h - .06))], [.05, .05], 6, 'wood') for x2 in [lerp(-w / 2 + .25, w / 2 - .25, i / 5) for i in range(6)]]
    else: k.grid([[Vector((x2, -d / 2 - .5, h - .22)), Vector((x2 * .93, 0, h + d * .46)), Vector((x2, d / 2 + .5, h - .22))] for x2 in (-w / 2 - .35, 0, w / 2 + .35)], 'thatch'); k.grid([[Vector((x2, -d / 2 - .52, h - .34)), Vector((x2 * .93, 0, h + d * .46 - .16)), Vector((x2, d / 2 + .52, h - .34))] for x2 in (-w / 2 - .35, 0, w / 2 + .35)], 'thatch'); k.f += []
    o = k.build(name, c, .05); o.location = off + Vector((x, y, .02)); o.rotation_euler = (0, 0, rz); pop(o, t, 20)
hut('Mud house 1', -7.6, 5.6, .18, 4.0, 3.2, 2.3, 'flat', 1008); hut('Thatched hut 1', -2.9, 7.1, .02, 3.3, 2.8, 2.0, 'gable', 1013); hut('Mud house 2', 6.9, 6.0, -.2, 4.4, 3.2, 2.4, 'flat', 1016); hut('Thatched hut 2', 2.6, 7.3, -.05, 2.9, 2.6, 1.9, 'gable', 1020); hut('Thatched hut 3', -8.4, -4.4, .55, 3.0, 2.6, 1.9, 'gable', 1012)
def prop(name, at, t, fn, bevel=0, shade=True): k = Mesh(); fn(k); o = k.build(name, c, bevel, shade); o.location = off + Vector(at); pop(o, t, 18); return o
prop('Hay stack', (8.3, -4.6, .02), 1015, lambda k: k.lathe([(1.25, 0), (1.45, .9), (1.35, 1.7), (.8, 2.7), (.12, 3.3), (.02, 3.35)], 28, 'thatch'))
def well(k): k.lathe([(1.05, 0), (1.05, .75), (.98, .8), (.8, .8), (.76, .7), (.76, .1)], 28, 'brick'); k.lathe([(.76, .1), (.76, .12)], 28, 'ink'); [k.tube([Vector((s * 1.0, 0, 0)), Vector((s * .95, 0, 2.0))], [.07, .06], 8, 'wood') for s in (-1, 1)]; k.tube([Vector((-1.1, 0, 1.95)), Vector((1.1, 0, 1.95))], [.06, .06], 8, 'wood'); k.tube([Vector((0, 0, 1.9)), Vector((0, 0, .5))], [.015, .015], 5, 'thatch')
prop('Well', (4.6, -5.0, .02), 1018, well)
def pots(k): [k.lathe([(.10 * s, 0), (.25 * s, .12 * s), (.29 * s, .28 * s), (.18 * s, .44 * s), (.12 * s, .48 * s), (.16 * s, .55 * s)], 18, 'clay', (x, y, 0)) for x, y, s in ((0, 0, 1.15), (.62, .15, .95), (.3, -.45, .8))]
prop('Clay pots', (2.7, -5.6, .02), 1022, pots)
def charpai(k): [k.tube([Vector((x, y, 0)), Vector((x, y, .55))], [.05, .05], 8, 'wood') for x in (-.95, .95) for y in (-.45, .45)]; [k.tube([Vector((-.95, y, .45)), Vector((.95, y, .45))], [.045, .045], 8, 'wood') for y in (-.45, .45)]; [k.tube([Vector((x, -.45, .45)), Vector((x, .45, .45))], [.045, .045], 8, 'wood') for x in (-.95, .95)]; k.box((-.92, -.42, .44), (.92, .42, .47), 'thatch')
o = prop('Charpai', (-3.4, -5.4, .02), 1020, charpai); o.rotation_euler = (0, 0, .3)
def folk(k): figure(k, 0, 0, 0, .5); figure(k, .75, .3, 0, 2.4, .94)
prop('Village figures', (.6, -4.9, .02), 1024, folk); k = Mesh(); figure(k, .1, -6.4, .02, .3); figure(k, 5.0, -4.7, .02, 2.0); o = k.build('Parking figures', c, shade=True); o.location = off; sink(o, 994, 1008, 1.9)
swap(plate('SECTOR 29-D', c, off, -8.1, -.55, .85, -4.4), plate('KANTHALA', c, off, -8.1, -.55, .85, -4.4, 'gold', 'Village name'), 1000)
camera('CAM 04 Bargad', CAM, off, [(860, (-3.0, -2.6, 5.9), 3.7, -78, 4, .0), (868, (-3.0, -2.6, 5.7), 3.7, -78, 4, .0), (938, (-3.0, -2.6, 1.3), 3.5, -78, 7, .0), (948, (-3.0, -2.6, 1.15), 3.6, -78, 8, .0), (984, (.15, .2, 4.3), 23.6, -72, 17, .02), (1078, (.15, .2, 4.3), 22.2, -69, 18, .02)])

# ================================================================== 05: the old Aam: a crown drawn 62 feet (18.9 m) wide and a measuring line across it
c, off = W[4], OFF[4]; studio(c, off, z=-1.0); r = random.Random(62); FT = .3048; SPAN = 62 * FT; k = Mesh(); k.lathe([(11.6, -1.0), (11.6, -.12), (11.5, -.1)], 96, 'base'); k.lathe([(11.5, -.12), (11.5, .02)], 96, 'grass'); k.build('Round plinth', c, .03).location = off
k = Mesh(); T0 = Vector((0, .8, 0)); fl = lambda a, u: 1 + .10 * math.sin(4 * a + 1.5 * u) + .06 * math.sin(7 * a - 2 * u); k.tube([T0 + Vector((.12 * math.sin(3 * u), 0, 3.1 * u)) for u in [i / 10 for i in range(11)]], [.95 * (1.45 if i == 0 else 1.15 if i == 1 else 1) * lerp(1, .86, i / 10) for i in range(11)], 24, 'barkM', flute=fl); blobs = []
ring = lambda n, d, h, q, a0, jit=.25: [(T0 + Vector((d * math.cos(a0 + i * TAU / n), d * .86 * math.sin(a0 + i * TAU / n), h + r.uniform(-jit, jit))), q * r.uniform(.93, 1.07)) for i in range(n)]
blobs = ring(12, 7.0, 5.3, 2.25, .0) + ring(9, 5.0, 7.6, 2.5, .3) + ring(6, 2.6, 9.4, 2.4, .1) + [(T0 + Vector((0, 0, 10.4)), 2.2)]
for i, (p, q) in enumerate(blobs): k.tube(bend(T0 + Vector((.35 * math.cos(i), .35 * math.sin(i), 2.8)), p + Vector((0, 0, -.5)), Vector((0, 0, -.35)), r, 9, .07), taper(.42 if i < 12 else .34, .09, 9), 10, 'barkM')
lp = crown(blobs, 3.0, 1.0, r, 4, .84, .5); w0, w1 = min(p[0].x for p in lp), max(p[0].x for p in lp); LEAFR = .55; sx = SPAN / ((w1 - w0) + 2 * LEAFR); cx = (w0 + w1) / 2     # leaves reach about 0.55 m past their points
root = empty('Aam tree', c, off); root.scale = (sx, sx, sx); root.location = off + Vector((-cx * sx, 0, 0)); o = points('Aam foliage', lp, c, NG['lma']); o.parent = root; k.build('Aam wood', c, shade=True).parent = root; print('Aam leaves', len(lp), 'scale', round(sx, 3))
M['aam'] = mat('Mango fruit', (1, 1, 1), .38, attr=True); k = Mesh(); cnt = 0                                 # ripening mangoes on long stalks
for p, rt, s, dl, pk in r.sample(lp, 900):
    if p.y > 1.5 or p.z > 9.5 or cnt >= 74 or any((p - Vector(q)).length < 1.0 for q in [v for v in getattr(k, 'at', [])]): continue
    k.at = getattr(k, 'at', []) + [tuple(p)]; cnt += 1; o2 = p + Vector((r.gauss(0, .1), -.42, -.35 - r.uniform(0, .35))); k.tube([p, o2], [.018, .012], 4, 'aam', (.2, .3, .06)); g = r.random(); k.ball(tuple(o2 - Vector((0, 0, .2))), .165, 'aam', 12, 8, (.95, lerp(.36, .62, g), lerp(.02, .06, g)), (.86, .86, 1.28))
k.build('Mangoes', c, shade=True).parent = root
k = Mesh(); k.box((-9.2, 6.2, .02), (9.2, 6.45, 1.15), 'brick'); k.box((-9.3, 6.12, 1.15), (9.3, 6.53, 1.27), 'slab'); bench(k, 4.7, -2.2, .02, 1.1); k.build('Low park wall and bench', c, .02).location = off; k = Mesh(); figure(k, -3.6, -3.4, .02, .4); figure(k, -2.9, -3.1, .02, 2.7); figure(k, 1.7, -2.4, .02, 1.0, .72); k.build('Scale figures', c, shade=True).location = off
g = [(Vector((d * math.cos(a), d * math.sin(a), .02)), (0, 0, r.uniform(0, 6.28)), r.uniform(.6, 1.2), r.random(), r.randrange(4)) for a, d in [(r.uniform(0, TAU), 11.2 * math.sqrt(r.random())) for _ in range(1500)]]; points('Grass', g, c, NG['grs']).location = off
ZT, YT = 6.4, -9.6; tape = empty('Measuring line (62 one-foot divisions)', c, off + Vector((-SPAN / 2, YT, ZT))); k = Mesh(); k.box((0, -.02, -.23), (SPAN, .02, .23), 'gold')
for i in range(63): x = i * FT; h = .23 if i % 10 == 0 else .13; k.box((x - .016 if i else 0, -.03, .23 - 2 * h * (1 if i % 10 == 0 else .75)), (x + .016 if i < 62 else SPAN, -.021, .23), 'ink')
t2 = k.build('Tape', c); t2.parent = tape
for f in range(1310, 1424): t2.scale = (max(1e-4, ramp(f, 1318, 1366)), 1, 1); t2.keyframe_insert('scale', frame=f); t2.hide_render = f < 1318; t2.keyframe_insert('hide_render', frame=f)
for nme, x, t in (('left', -SPAN / 2, 1262), ('right', SPAN / 2, 1270)):                                       # two plumb lines mark the edges of the crown
    k = Mesh(); k.tube([Vector((0, 0, .5)), Vector((0, 0, -ZT + .1))], [.055, .055], 8, 'gold'); k.ball((0, 0, -ZT + .3), .17, 'gold', 14, 10, sq=(1, 1, 1.5)); k.ball((0, 0, .55), .16, 'gold', 14, 10); o = k.build(f'Plumb line {nme}', c, shade=True); o.location = off + Vector((x, YT, ZT))
    for f in range(t - 1, t + 22): o.scale = (1, 1, max(1e-3, settle((f - t) / 20))); o.keyframe_insert('scale', frame=f); o.hide_render = f < t; o.keyframe_insert('hide_render', frame=f)
plate('SECTOR 35-A', c, off, 0, -.57, .82, R=11.61)
camera('CAM 05 Aam', CAM, off, [(1174, (0, 0, 5.2), 14.5, -84, 6, .06), (1180, (0, 0, 5.3), 14.8, -84, 6, .06), (1262, (0, 0, 5.6), 22.6, -90, 11, .02), (1318, (0, 0, 5.6), 22.0, -90, 11, .02), (1424, (0, 0, 5.6), 21.3, -90, 11, .02)])

# ================================================================== 06: Chukrasia: a woody shell opens from the top, paper-thin winged seeds fly out
c, off = W[5], OFF[5]; k = Mesh(); k.box((-90, 2.6, -90), (90, 2.8, 90), 'dark'); k.build('Studio 06 wall', c).location = off; r = random.Random(11)
M['shell'] = mat('Capsule shell', (.21, .115, .062), .85, .45, 5.0, .8, detail=8); M['inner'] = mat('Capsule inside', (.58, .37, .18), .7, .25, 5.0, .4); M['column'] = mat('Capsule centre', (.42, .25, .12), .8, .3, 5.0, .4)
CL, CR = 2.5, .92; prof = lambda t: CR * math.sin(math.pi * lerp(.055, .985, t)) ** .72
def valve(name, a0, thick, r_in, m_out, m_in, gap):                # one of three valves; local origin at its hinge (the base of the capsule)
    k = Mesh(); NT, NA = 40, 22; O, I = [], []
    for i in range(NT + 1):
        t = i / NT; z = t * CL; R = prof(t) * r_in; ro, ri = [], []; half = (math.pi / 3 - gap) * (1 - .12 * t ** 4)
        for j in range(NA + 1): a = a0 + lerp(-half, half, j / NA); u = Vector((math.cos(a), math.sin(a), 0)); ro.append(u * R + Vector((0, 0, z))); ri.append(u * max(.01, R - thick) + Vector((0, 0, lerp(z, CL * .5, .03))))
        O.append(ro); I.append(ri)
    k.grid(O, m_out); k.grid([list(reversed(q)) for q in I], m_in)
    edge = [O[i][0] for i in range(NT + 1)] + O[NT][1:] + [O[i][NA] for i in range(NT - 1, -1, -1)] + list(reversed(O[0]))[1:]; ied = [I[i][0] for i in range(NT + 1)] + I[NT][1:] + [I[i][NA] for i in range(NT - 1, -1, -1)] + list(reversed(I[0]))[1:]; k.grid([ied, edge], m_in); return k.build(name, c, shade=True)
stand = empty('Chukrasia capsule', c, off + Vector((-.55, 0, -1.9))); stand.rotation_euler = (0, math.radians(-7), 0); OPEN = 1606
for i in range(3):
    a = math.radians(-90 + 60) + i * TAU / 3; ax = Vector((-math.sin(a), math.cos(a), 0))
    for nm, th, ri, mo, mi, g, amt, dly in (('Outer valve', .15, 1.0, 'shell', 'inner', .012, 58, 0), ('Inner layer', .05, .80, 'inner', 'inner', .03, 34, 5)):
        o = valve(f'{nm} {i + 1}', a, th, ri, mo, mi, g); o.parent = stand; o.rotation_mode = 'QUATERNION'; o.location = Vector((math.cos(a), math.sin(a), 0)) * .02
        for f in range(1576, 1724): u = settle((f - OPEN - dly) / 34) if f > OPEN + dly else 0; w = .012 * math.sin(f * 1.7) * ramp(f, 1590, OPEN) * (f < OPEN); o.rotation_quaternion = Quaternion(ax, math.radians(amt) * u + w); o.keyframe_insert('rotation_quaternion', frame=f)
k = Mesh(); k.tube([Vector((0, 0, .1)), Vector((0, 0, .8)), Vector((0, 0, 1.6)), Vector((0, 0, 2.15))], [.22, .30, .26, .10], 3 * 6, 'column', flute=lambda a, u: 1 + .28 * math.cos(3 * a)); k.tube([Vector((0, 0, .06)), Vector((.02, 0, -.35)), Vector((.12, .05, -1.4)), Vector((.30, .1, -3.2))], [.20, .13, .11, .13], 12, 'shell'); k.build('Centre and stalk', c, shade=True).parent = stand
M['wing'] = mat('Seed wing, paper thin', (.93, .66, .30), .5, translucent=.62, attr=True); k = Mesh(); rows, cols = [], []     # one flat seed: a brown seed at one end, a thin veined wing
for i in range(19):
    t = i / 18; hw = (.17 + .13 * math.sin(math.pi * min(1, t * .95 + .08))) * (1 - .9 * max(0, t - .86) / .14) * (1 if t > .06 else .6 + 6 * t); row = []
    for j in range(9): s = j / 4 - 1; row.append(Vector((t * 1.15 - .22, s * hw, .035 * math.sin(3 * t + s) + .012 * math.sin(26 * (t * .6 + .3 * s))))); body = math.exp(-(((t - .17) / .13) ** 2 + (s / .62) ** 2)); g = .80 + .24 * math.sin(38 * (s * .32 + t * .22)); cols.append(tuple(lerp(a * g, b, clamp(body * 1.2)) for a, b in zip((.95, .70, .34), (.23, .11, .045))))
    rows.append(row)
k.grid(rows, 'wing', cols); k.ball((0, 0, .015), .12, 'wing', 12, 8, (.20, .09, .035), (1.15, .85, .32)); seedm = k.build('Seed', LIB, shade=True).data
hero = None; N = 45; base = Vector((-.55, 0, -1.9))
for i in range(N):
    o = bpy.data.objects.new(f'Winged seed {i + 1}' + (' (followed)' if i == 0 else ''), seedm); c.objects.link(o); o.rotation_mode = 'QUATERNION'; lay = i // 6; a = (i % 6) * TAU / 6 + lay * .35 + math.radians(-30); h = .55 + lay * .20; p0 = base + Vector((.10 * math.cos(a), .10 * math.sin(a), h)); q0 = Euler((r.gauss(0, .08), r.gauss(0, .08), a)).to_quaternion()
    t0 = OPEN + 9 + (N - 1 - i) * .75 + r.uniform(0, 5) if i else OPEN + 8; v = Vector((r.uniform(.25, 2.3), r.uniform(-.9, .6), r.uniform(.2, 1.75))); ph, tw, am = r.uniform(0, 6), r.uniform(4.5, 7.5), r.uniform(.15, .4); axr = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1.6))).normalized()
    if i == 0: hero = o; p0 = base + Vector((.05, -.30, 1.9)); v = Vector((1.05, -.9, 2.35)); am = .22; ph = 1.0; tw = 2.3; axr = Vector((.25, .35, 1)).normalized()
    for f in range(1576, 1724, 1 if i == 0 else 2):
        t = max(0, (f - t0) / 30); e = 1 - math.exp(-2.2 * t); lift = v.z * e * 1.15 - (.17 if i else .015) * t * t; o.location = off + p0 + Vector((v.x * (e * .7 + t * .75) + am * math.sin(2.2 * t + ph) * e, v.y * e + am * .6 * math.cos(1.9 * t + ph) * e, lift + .12 * math.sin(3.1 * t + ph) * e)); o.rotation_quaternion = q0 @ Quaternion(axr, tw * t * (1 if i else .8)) @ Quaternion((1, 0, 0), .5 * math.sin(3 * t + ph) * e); o.rotation_quaternion = o.rotation_quaternion.slerp(Vector((.12 * math.sin(f / 9), -1, .22)).to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), 2.2 + f / 60), ramp(f, 1668, 1704)) if i == 0 else o.rotation_quaternion; s = (.80 if i else 1.05) * lerp(.52, 1, ramp(f, t0 - 10, t0 + 10)); o.scale = (s,) * 3; o.hide_render = f < OPEN + 2; o.keyframe_insert('hide_render', frame=f)
        for p in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(p, frame=f)
hp = {}
for f in range(1576, 1724): sc.frame_set(f); hp[f] = hero.location - off
rim('Rim light 06 (warm)', off, (3.2, 1.9, 3.4), (.4, 0, .2), 1.6, 620, (1.0, .74, .38))
camera('CAM 06 Chukrasia', CAM, off, [(1576, (-.4, 0, -.55), 4.3, -90, 2, .06), (1606, (-.4, 0, -.45), 4.6, -90, 3, .06), (1648, (.02, 0, .30), 5.7, -90, 5, .06), (1700, tuple(hp[1700]), 3.2, -90, 5, .04), (1723, tuple(hp[1723]), 2.8, -90, 5, .04)])

# ================================================================== 07: the Pilkhan twig: coppery new leaves open, then turn green
c, off = W[6], OFF[6]; k = Mesh(); k.box((-60, .80, -60), (60, .95, 60), 'studio'); k.build('Studio 07 wall', c).location = off; r = random.Random(15)
m = bpy.data.materials.new('Pilkhan leaf: copper to green (object colour alpha)'); m.use_nodes = True; nt = m.node_tree; Nn, Ln = nt.nodes, nt.links; b = Nn['Principled BSDF']; b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .25; M['pilk'] = m
oi = Nn.new('ShaderNodeObjectInfo'); at = Nn.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; sp = Nn.new('ShaderNodeSeparateColor'); Ln.new(at.outputs['Color'], sp.inputs[0])     # Col: g = along the leaf, b = distance from the midrib (0..1); the veins are drawn here from the two
def cmix(fac, a, b): x = Nn.new('ShaderNodeMix'); x.data_type = 'RGBA'; [Ln.new(v, x.inputs[i]) if hasattr(v, 'node') else setattr(x.inputs[i], 'default_value', v if not isinstance(v, tuple) else (*v, 1)) for i, v in ((0, fac), (6, a), (7, b))]; return x.outputs[2]
def fmath(op, a, b, cl=False): x = Nn.new('ShaderNodeMath'); x.operation = op; x.use_clamp = cl; [Ln.new(v, x.inputs[i]) if hasattr(v, 'node') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return x.outputs[0]
g = fmath('SUBTRACT', fmath('MULTIPLY', oi.outputs['Alpha'], 1.9), fmath('MULTIPLY', sp.outputs[1], .9), True)                                                     # green creeps from the stalk to the tip
ed, al = sp.outputs[2], sp.outputs[1]; ph = fmath('MULTIPLY', fmath('SUBTRACT', al, fmath('MULTIPLY', fmath('MULTIPLY', ed, .30), fmath('SUBTRACT', 1.0, fmath('MULTIPLY', al, .4)))), 9.0); tri = fmath('MULTIPLY', fmath('ABSOLUTE', fmath('SUBTRACT', fmath('FRACT', ph, 0), .5), 0), 2.0)
lat = fmath('MULTIPLY', fmath('MULTIPLY', fmath('SUBTRACT', tri, .86), 7.1, True), fmath('SUBTRACT', 1.0, fmath('POWER', ed, 5.0), True)); midr = fmath('MULTIPLY', fmath('SUBTRACT', .075, ed), 16.0, True); veins = fmath('MAXIMUM', lat, midr)
cop = cmix(sp.outputs[1], (.36, .085, .035), (.62, .20, .065)); grn = cmix(sp.outputs[1], (.045, .19, .030), (.095, .30, .048)); body = cmix(g, cop, grn); vein = cmix(g, (.90, .46, .22), (.42, .58, .20)); colr = cmix(fmath('MULTIPLY', veins, .62), body, vein); Ln.new(colr, b.inputs['Base Color'])
tr = Nn.new('ShaderNodeBsdfTranslucent'); Ln.new(colr, tr.inputs['Color']); ms = Nn.new('ShaderNodeMixShader'); ms.inputs[0].default_value = .34; Ln.new(b.outputs[0], ms.inputs[1]); Ln.new(tr.outputs[0], ms.inputs[2]); Ln.new(ms.outputs[0], Nn['Material Output'].inputs['Surface'])
M['twig'] = mat('Pilkhan twig', (.33, .26, .175), .9, .3, 9.0, .6); M['sheath'] = mat('Bud sheath', (.72, .40, .20), .5, translucent=.4)
PS = lambda u: (.02 + 1.0 * (math.sin(math.pi * min(1, u ** .80 * .985)) ** .85) * (1 - .62 * u) + .0) if u < .86 else (.02 + 1.0 * (math.sin(math.pi * min(1, .86 ** .80 * .985)) ** .85) * (1 - .62 * .86)) * (1 - (u - .86) / .14) ** 1.5
def pil_leaf(name, L, seed):
    q = random.Random(seed); NU, NV = 72, 33; wmax = max(PS(i / 60) for i in range(61)); k = Mesh(); rows, cols, furl = [], [], []; nv = 9
    for i in range(NU + 1):
        u = i / NU; w = PS(u) / wmax * .235 * L; row = []
        for j in range(NV):
            s = 2 * j / (NV - 1) - 1; ph = (u - .30 * abs(s) * (1 - u * .4)) * nv; v = abs((ph % 1) - .5) * 2; vein = clamp((v - .80) / .2) ** 1.5 * (1 - abs(s) ** 5) if 0 < u < .97 else 0; mid = clamp(1 - abs(s) * w / (.012 * L)); x = L * u; z = .16 * w * abs(s) ** 1.3 - .30 * L * u * u * .55 + .012 * L * math.sin(5 * u + 3 * s + seed) + .010 * L * (.5 - v) * abs(s) ** .5 * (1 - abs(s) ** 4)
            row.append(Vector((x, s * w, z))); cols.append((max(vein, mid), u, abs(s)))
            R = .055 * L + .02 * L * u; th = s * w / R; furl.append(Vector((x * .82, R * math.sin(th) * (1 - .5 * u), R * (1 - math.cos(th)) * (1 - .5 * u) - .62 * L * u * u)))        # young: rolled up and hanging
        rows.append(row)
    k.grid(rows, 'pilk', cols); o = k.build(name, c, shade=True); o.shape_key_add(name='Open'); s = o.shape_key_add(name='Young, rolled'); s.data.foreach_set('co', [x for p in furl for x in p]); return o, s
TW = bend(Vector((-1.55, 0, -2.55)), Vector((.75, -.1, 2.0)), Vector((-.35, 0, .55)), r, 26, .012); k = Mesh(); k.tube(TW, [lerp(.085, .030, (i / 26) ** .8) * (1.16 if i % 4 == 2 else 1) for i in range(27)], 14, 'twig'); LV = []
for i in range(11):
    j = 3 + int(i * 2.2); p = TW[min(26, j)]; tdir = (TW[min(26, j + 1)] - TW[min(26, j + 1) - 1]).normalized(); sd = 1 if i % 2 else -1; L = lerp(1.70, .95, i / 10) * r.uniform(.95, 1.05); side = Vector((tdir.z, 0, -tdir.x)) * sd; d = (tdir * lerp(.42, 1.0, i / 10) + side * lerp(1.0, .62, i / 10) + Vector((0, (-.30, .05, -.52)[i % 3], 0))).normalized(); pe = p + d * .42 * L * .62 + Vector((0, -.05, .04))
    k.tube(bend(p, pe, d.orthogonal() * .015, r, 6, 0), [.026, .021, .019, .018, .018, .019, .021], 8, 'twig'); LV.append((i, p, pe, d, L))
k.build('Twig and stalks', c, shade=True).location = off
for i, p, pe, d, L in LV:
    o, s = pil_leaf(f'Pilkhan leaf {i + 1}', L, 40 + i); o.location = off + pe; o.rotation_mode = 'QUATERNION'; nrm = (Vector((0, -1, .25 + r.gauss(0, .12))) + Vector((r.gauss(0, .34), 0, 0))); X = d; Z = (nrm - X * nrm.dot(X)).normalized(); Yv = Z.cross(X); q0 = Matrix((X, Yv, Z)).transposed().to_quaternion(); t0 = 1806 + i * 2.4; ph = r.uniform(0, 6)
    for f in range(1802, 2010):
        u = ramp(f, t0, t0 + 34); s.value = 1 - u; s.keyframe_insert('value', frame=f); g = lerp(.42, 1, ramp(f, t0 - 6, t0 + 38)); o.scale = (g,) * 3; o.keyframe_insert('scale', frame=f); o.rotation_quaternion = q0 @ Quaternion((0, 1, 0), .035 * math.sin(f / 13 + ph)) @ Quaternion((1, 0, 0), .05 * math.sin(f / 17 + 2 * ph)); o.keyframe_insert('rotation_quaternion', frame=f)
        o.color = (1, 1, 1, ramp(f, 1924 + i * 2.6, 1960 + i * 2.6)); o.keyframe_insert('color', frame=f)
k = Mesh(); e = TW[-1]; dt = (TW[-1] - TW[-2]).normalized(); k.tube([e - dt * .02, e + dt * .14, e + dt * .30, e + dt * .46], [.034, .050, .030, .004], 12, 'sheath'); k.build('Bud', c, shade=True).location = off
camera('CAM 07 Pilkhan', CAM, off, [(1802, (-.58, 0, .02), 4.25, -90, 0, .02), (1809, (-.58, 0, .02), 4.3, -90, 0, .02), (1880, (-.72, 0, .08), 5.3, -90, 0, .02), (2008, (-.72, 0, .08), 5.12, -90, 0, .02)])

# ================================================================== 08: three Peepals; a park today, the pond of Kalibard before it
c, off = W[7], OFF[7]; studio(c, off, z=-1.6); r = random.Random(9); RP = 11.0; PC, PRX, PRY = Vector((.1, -4.4, 0)), 6.3, 3.9; k = Mesh(); k.lathe([(RP + .1, -1.6), (RP + .1, -.03), (RP, 0)], 110, 'base'); k.f.pop(); k.m.pop(); k.build('Round plinth', c, shade=False).location = off
g = mat('Lawn, bank and pond bed', (.17, .30, .065), .95, .22, 2.0, .5); Nn, Ln = g.node_tree.nodes, g.node_tree.links; M['lawn'] = g; v = Nn.new('ShaderNodeValue'); v.name = v.label = 'Pond'; at = Nn.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; mu = Nn.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; Ln.new(v.outputs[0], mu.inputs[0]); sp = Nn.new('ShaderNodeSeparateColor'); Ln.new(at.outputs['Color'], sp.inputs[0]); Ln.new(sp.outputs[0], mu.inputs[1])
mx = Nn.new('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs[4].default_value = (.17, .30, .065); mx.inputs[5].default_value = (.33, .225, .125); Ln.new(mu.outputs[0], mx.inputs[0]); Ln.new(mx.outputs[1], next(n for n in Nn if n.type == 'VECT_MATH' and n.operation == 'SCALE').inputs[0]); T1, T2 = 2259, 2300
for f, q in ((2200, 0), (T1, 0), (T2 - 6, 1)): v.outputs[0].default_value = q; v.outputs[0].keyframe_insert('default_value', frame=f)
def pond_d(x, y): a = math.atan2((y - PC.y) / PRY, (x - PC.x) / PRX); return math.hypot((x - PC.x) / PRX, (y - PC.y) / PRY) / (1 + .05 * math.sin(3 * a + 1) + .035 * math.sin(5 * a))
rows, cols, dug = [], [], []; k = Mesh(); NR, NA = 90, 150                 # polar grid centred on the pond so that its bank is smooth
for i in range(NR + 1):
    row = []
    for j in range(NA):
        a = TAU * j / NA; dx, dy = math.cos(a), math.sin(a); B = PC.x * dx + PC.y * dy; far = -B + math.sqrt(max(0, B * B - PC.length_squared + RP * RP)); t = (i / NR) ** 1.15; x, y = PC.x + dx * far * t, PC.y + dy * far * t; q = pond_d(x, y); row.append(Vector((x, y, 0))); cols.append((clamp((1.13 - q) / .13), 0, 0)); dug.append((x, y, -.95 * smooth((1.0 - q) / .30) - .05 * smooth((1.1 - q) / .2)))
    rows.append(row)
k.grid(rows, 'lawn', cols, close=True); lawn = k.build('Lawn', c, shade=True); lawn.location = off; lawn.shape_key_add(name='Park'); s = lawn.shape_key_add(name='Pond'); s.data.foreach_set('co', [x for p in dug for x in p])
for f in range(T1 - 2, T2 + 1): s.value = ramp(f, T1, T2 - 4); s.keyframe_insert('value', frame=f)
m = mat('Pond water', (.030, .085, .070), .045); M['water'] = m; Nn, Ln = m.node_tree.nodes, m.node_tree.links; t = Nn.new('ShaderNodeTexNoise'); t.noise_dimensions = '4D'; t.inputs['Scale'].default_value = 2.4; t.inputs['Detail'].default_value = 2; bp = Nn.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .05; Ln.new(t.outputs['Fac'], bp.inputs['Height']); Ln.new(bp.outputs[0], Nn['Principled BSDF'].inputs['Normal'])
for f, q in ((2250, 0), (2390, 2.4)): t.inputs['W'].default_value = q; t.inputs['W'].keyframe_insert('default_value', frame=f)
k = Mesh(); k.grid([[PC + Vector((PRX * 1.04 * u * math.cos(a), PRY * 1.04 * u * math.sin(a), 0)) for a in [TAU * j / 90 for j in range(90)]] for u in (0.001, .5, 1)], 'water', close=True); wt = k.build('Water', c, shade=True); wt.location = off + Vector((0, 0, -.30)); wt.hide_render = True; wt.keyframe_insert('hide_render', frame=2100); wt.hide_render = False; wt.keyframe_insert('hide_render', frame=T1)
def peepal(name, at, s, seed, t0):
    r = random.Random(seed); root = empty(name, c, off + Vector(at)); k = Mesh(); fl = lambda a, u: 1 + .12 * math.sin(5 * a + 2 * u) + .07 * math.sin(8 * a - u); lean = r.uniform(-.2, .2)
    k.lathe([(1.45, 0), (1.45, .38), (1.35, .45), (1.3, .45)], 32, 'slab'); k.lathe([(1.28, .3), (1.28, .47)], 32, 'soil'); k.tube([Vector((lean * u, 0, .4 + 3.0 * u)) for u in [i / 9 for i in range(10)]], [.74 * (1.5 if i == 0 else 1.18 if i == 1 else 1) * lerp(1, .74, i / 9) for i in range(10)], 20, 'barkF', flute=fl); top = Vector((lean, 0, 3.2)); B = []
    for n, d, h, q in ((6, 2.75, 5.3, 1.30), (4, 1.9, 7.2, 1.35), (2, .7, 8.7, 1.2)): a0 = r.uniform(0, 6); B += [(top + Vector((d * math.cos(a0 + i * TAU / n), d * math.sin(a0 + i * TAU / n), h - 3.2 + r.uniform(-.6, .6))), q * r.uniform(.82, 1.18)) for i in range(n)]
    B.append((top + Vector((.3, 0, 3.4)), 1.5)); [k.tube(bend(top + Vector((0, 0, -.2)), p + Vector((0, 0, -.2)), Vector((0, 0, -.2)), r, 7, .05), taper(.34, .07, 7), 9, 'barkF') for p, _ in B]
    lp = crown(B, 4.4, 1.0, r, 4, .9, .5); o = points(f'{name} foliage', lp, c, NG['lpe']); o.parent = root; w = k.build(f'{name} trunk', c, shade=True); w.parent = root
    for f in range(t0 - 2, t0 + 27): u = settle((f - t0) / 26); root.scale = (max(1e-4, u ** .8 * s if u > 0 else 0), max(1e-4, u ** .8 * s if u > 0 else 0), max(1e-4, u * s)); root.keyframe_insert('scale', frame=f)
    return at[0], at[1], 9.6 * s
PEE = [peepal('Peepal 1', (-6.3, 2.0, 0), .98, 71, 2126), peepal('Peepal 2', (.1, 5.4, 0), 1.12, 72, 2136), peepal('Peepal 3', (6.4, 1.8, 0), .96, 73, 2146)]
k = Mesh(); P = [Vector((-10.6, -2.2, .015)), Vector((-6, -2.9, .015)), Vector((0, -2.7, .015)), Vector((6, -3.4, .015)), Vector((10.5, -2.4, .015))]; cv = [P[0].lerp(P[1], u).lerp(P[1].lerp(P[2], u), u) for u in [i / 12 for i in range(13)]]
path = lambda x: -2.9 + .35 * math.sin(x * .45) + .9 * (abs(x) / 11) ** 2; k.grid([[Vector((x, path(x) - .75, .02)), Vector((x, path(x) + .75, .02))] for x in [lerp(-10.55, 10.55, i / 60) for i in range(61)]], 'pave'); k.build('Park path', c).location = off; sink(bpy.data.objects['Park path'], T1 - 2, T1 + 8, .25)
def pk(name, fn, at, dz=1.4, bevel=0, shade=False): k = Mesh(); fn(k); o = k.build(name, c, bevel, shade); o.location = off + Vector(at); sink(o, T1 - 2, T1 + 14, dz)
pk('Bench 1', lambda k: bench(k, 0, 0, 0, 1.0), (-3.4, -5.0, 0), .8, .02); pk('Bench 2', lambda k: bench(k, 0, 0, 0, 1.0), (3.6, -5.6, 0), .8, .02)
def lamp(k): k.tube([Vector((0, 0, 0)), Vector((0, 0, 2.7))], [.07, .05], 10, 'char'); k.ball((0, 0, 2.85), .2, 'white', 14, 10)
pk('Park lamp', lamp, (0, -5.6, 0), 3.3, 0, True); pk('Park figures', lambda k: (figure(k, 0, 0, 0, .4), figure(k, .7, .2, 0, 2.8), figure(k, 3.9, 1.0, 0, 1.2, .7)), (-1.6, -3.4, .02), 1.9, 0, True)
def later(name, fn, at, t, bevel=0, shade=True, rz=0): k = Mesh(); fn(k); o = k.build(name, c, bevel, shade); o.location = off + Vector(at); o.rotation_euler = (0, 0, rz); pop(o, t, 20)
def pads(k):
    q = random.Random(3)
    for i, (x, y) in enumerate(((-3.6, -5.0), (-3.0, -5.6), (-3.9, -5.8), (3.4, -4.0), (4.1, -4.5), (3.0, -4.7), (-1.0, -6.4), (-.4, -6.8))): R = q.uniform(.24, .40); k.grid([[Vector((x + R * u * math.cos(a), y + R * u * math.sin(a), 0)) for a in [.35 + (TAU - .5) * j / 16 + i for j in range(17)]] for u in (.02, 1)], 'leaf', [(.09, .26, .06)] * 17 + [(.16, .36, .08)] * 17)
    for x, y in ((-3.35, -5.25), (3.55, -4.3), (-.75, -6.5)):
        for ring, n, s in ((0, 8, .30), (1, 6, .22)): [leaf(k, Vector((x, y, .03)), Vector((math.cos(a) * (1 - .45 * ring), math.sin(a) * (1 - .45 * ring), .45 + .7 * ring)), Vector((0, 0, 1)), s, 'banyan', (.85, .30, .42), (.97, .62, .68), -.3) for a in [i * TAU / n + ring * .4 for i in range(n)]]
later('Lotus', pads, (0, 0, -.285), T2 - 8)
def ghat(k): [(k.box((-1.7, i * .40, -.80), (1.7, .40 + i * .40, -.40 + .105 * i), 'brick'), k.box((-1.74, i * .40 - .03, -.40 + .105 * i), (1.74, .40 + i * .40, -.375 + .105 * i), 'clay')) for i in range(5)]
later('Brick steps', ghat, (-.1, -2.5, 0), T1 + 24, .02, False)
later('Clay pots', lambda k: pots(k), (1.9, -.35, 0), T1 + 34); later('Village figure with pot', lambda k: (figure(k, 0, 0, 0, .3), k.lathe([(.06, 1.62), (.2, 1.72), (.22, 1.85), (.12, 1.98), (.15, 2.05)], 16, 'clay')), (.7, -.75, 0), T1 + 30)
def hut8(k): k.box((-1.4, -1.1, 0), (1.4, 1.1, 1.6), 'mud'); k.box((-.35, -1.13, 0), (.35, -1.08, 1.2), 'wood'); k.grid([[Vector((x, -1.55, 1.42)), Vector((x * .93, 0, 2.75)), Vector((x, 1.55, 1.42))] for x in (-1.7, 0, 1.7)], 'thatch'); k.grid([[Vector((x, -1.57, 1.3)), Vector((x * .93, 0, 2.6)), Vector((x, 1.57, 1.3))] for x in (-1.7, 0, 1.7)], 'thatch')
later('Thatched hut 1', hut8, (-8.75, -2.6, 0), T1 + 14, .03, False, .5); later('Thatched hut 2', hut8, (8.8, -3.0, 0), T1 + 18, .03, False, -.55)
def duck(k): k.ball((0, 0, .06), .24, 'white', 14, 8, sq=(1.35, .8, .62)); k.tube([Vector((.24, 0, .1)), Vector((.33, 0, .27)), Vector((.36, 0, .36))], [.07, .05, .06], 8, 'white'); k.ball((.37, 0, .39), .075, 'white', 10, 7); k.tube([Vector((.42, 0, .38)), Vector((.53, 0, .36))], [.03, .012], 6, 'gold')
for i, (x, y, rz) in enumerate(((.9, -4.6, .3), (1.8, -5.1, .5))):
    k = Mesh(); duck(k); o = k.build(f'Duck {i + 1}', c, shade=True); pop(o, T2 - 2 + 4 * i, 14)
    for f in range(T1, 2390, 4): u = (f - T1) / 130; o.location = off + Vector((x - 2.2 * u, y + .35 * math.sin(3 * u), -.29)); o.rotation_euler = (0, 0, math.pi + rz * .3); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
g = []
while len(g) < 1500:
    a, d = r.uniform(0, TAU), (RP - .3) * math.sqrt(r.random()); x, y = d * math.cos(a), d * math.sin(a)
    if pond_d(x, y) > 1.12 and abs(y - path(x)) > .9 and all(math.hypot(x - q[0], y - q[1]) > 1.55 for q in PEE): g.append((Vector((x, y, 0)), (0, 0, r.uniform(0, 6.28)), r.uniform(.7, 1.3), r.random(), r.randrange(4)))
points('Grass', g, c, NG['grs']).location = off
swap(plate('SECTOR 9-C', c, off, 0, -.80, .98, R=11.11), plate('KALIBARD', c, off, 0, -.80, .98, mat_name='gold', name='Village name', R=11.11), T1 + 6)
camera('CAM 08 Peepal', CAM, off, [(2122, (0, 0, 4.3), 23.6, -86, 23, .02), (2128, (0, 0, 4.3), 23.5, -86, 23, .02), (2242, (0, 0, 4.2), 22.6, -88, 24, .02), (2259, (0, 0, 4.2), 22.6, -88, 24, .02), (2330, (0, -.4, 3.9), 22.0, -90, 27, .02), (2386, (0, -.4, 3.9), 21.8, -90, 27, .02)])

for o, q in RIMS:                                                # the rim lights touch the subject only, never the wall
    rc = bpy.data.collections.new(o.name + ' subjects'); [rc.objects.link(x) for x in q.objects if x.type == 'MESH' and not x.name.startswith('Studio')]; o.light_linking.receiver_collection = rc
# ================================================================== light: one warm afternoon sun from the front left, soft sky fill
sun = bpy.data.lights.new('Afternoon sun', 'SUN'); sun.energy = 4.6; sun.angle = math.radians(3.4); sun.color = (1.0, .86, .66); so = bpy.data.objects.new('Afternoon sun', sun); LIGHT.objects.link(so); so.rotation_euler = Vector((.66, .70, -.66)).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('Soft sky'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.66, .78, 1.0, 1); bg.inputs[1].default_value = .72
for i, o in enumerate(CAMS.values()): mk = sc.timeline_markers.new(o[0].name, frame=(254, 418, 460, 866, 1179, 1580, 1809, 2126)[i]); mk.camera = o[0]
sc.camera = bpy.data.objects['CAM 01 market 16']
def exclude(lc):
    for q in lc.children:
        if q.collection == LIB: q.exclude = True
        exclude(q)
exclude(bpy.context.view_layer.layer_collection)
for a in bpy.data.actions:                                       # baked keys: straight lines between them
    for lay in getattr(a, 'layers', []):
        for st in lay.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    if len(fc.keyframe_points) > 6:
                        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# ================================================================== where things are on the 1080 x 1920 frame (for the drawn labels and for the checks)
def track(cam, name, f0, f1, fn):
    r = {}
    for f in range(f0, f1 + 1): sc.frame_set(f); bpy.context.view_layer.update(); r[f] = {k: screen(CAMS[cam][0], p) for k, p in fn().items()}
    AN[name] = r
fr = bpy.data.objects['Arjun fruit']; track('CAM 03 Arjun fruit', 'arjun', 460, 632, lambda: {f'w{i + 1}': fr.matrix_world @ Vector((RW * math.cos(TAU * i / 5), RW * math.sin(TAU * i / 5), 0)) for i in range(5)})
o4 = OFF[4]; track('CAM 05 Aam', 'aam', 1179, 1419, lambda: {'left': o4 + Vector((-SPAN / 2, YT, ZT)), 'right': o4 + Vector((SPAN / 2, YT, ZT)), 'top': o4 + Vector((0, 0, 12))})
track('CAM 06 Chukrasia', 'chukrasia', 1580, 1718, lambda: {'seed': hero.matrix_world.translation, 'capsule': OFF[5] + base + Vector((0, 0, 1.2))})
track('CAM 08 Peepal', 'peepal', 2126, 2381, lambda: {**{f't{i + 1}': OFF[7] + Vector((x, y, h)) for i, (x, y, h) in enumerate(PEE)}, 'pond': OFF[7] + PC + Vector((0, 0, -.3))})
json.dump(AN, open(os.path.join(HERE, 'model_anchors.json'), 'w'), separators=(',', ':'))
bpy.ops.file.pack_all()                                          # the font travels inside the .blend
# ================================================================== render settings (render.py overrides size and samples)
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = 64; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 3; cy.transparent_max_bounces = 6; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 5; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.use_persistent_data = True; sc.render.filepath = '//frames/'; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'; sc.frame_set(254)
sc['about'] = __doc__; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True); print('SAVED', OUT, len(bpy.data.objects), 'objects')
