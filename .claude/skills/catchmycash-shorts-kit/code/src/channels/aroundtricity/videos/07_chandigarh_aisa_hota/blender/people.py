"""Small hand-made people for the model world, and a rider on a black roadster bicycle. Metres; forward = +x, left = +y. Original figures, no real person."""
import bpy, math, random
from mathutils import Vector
import lib
from lib import Mesh, lerp, clamp, TAU, empty
from kit import S
V3 = lambda *a: Vector(a)
def rings(k, R, m, c, cap=True):                                 # R: list of closed rings of points
    i, n = len(k.v), len(R[0]); k.v += [tuple(p) for r in R for p in r]; k.c += [tuple(c)] * (n * len(R))
    for a in range(len(R) - 1):
        for b in range(n): k.f.append((i + a * n + b, i + a * n + (b + 1) % n, i + (a + 1) * n + (b + 1) % n, i + (a + 1) * n + b)); k.m.append(m)
    if cap: k.f += [tuple(range(i, i + n))[::-1], tuple(range(i + (len(R) - 1) * n, i + len(R) * n))]; k.m += [m] * 2
def oval(c, rx, ry, n=20, fold=0.0, ph=0.0, tilt=0.0, w=5): return [Vector((c[0] + rx * math.cos(a) * (1 + fold * math.sin(w * a + ph)), c[1] + ry * math.sin(a) * (1 + fold * math.sin(w * a + ph)), c[2] + tilt * rx * math.cos(a))) for a in [TAU * j / n for j in range(n)]]
def limb(k, P, R, m, c, sides=12, fold=.045, seed=0):            # a sleeve or trouser leg with soft folds
    q = random.Random(seed); Q, Z = [], []
    for (a, ra), (b, rb) in zip(zip(P, R), zip(P[1:], R[1:])):
        for i in range(7): u = i / 7; Q.append(a.lerp(b, u)); Z.append(lerp(ra, rb, u) * (1 + fold * math.sin(i * 2.4 + q.uniform(0, 1.2))))
    k.tube(Q + [P[-1]], Z + [R[-1]], sides, m, c)
def turban(k, c, r, col, m='cloth'):
    x, y, z = c; k.ball(c, r, m, 22, 12, col, (1.0, .93, .80)); dk = [v * .80 for v in col]
    for i in range(6):                                           # the wraps: tilted bands that cross at the front
        t = lerp(-.62, .62, i / 5); s = 1 if i % 2 else -1; h = lerp(-.42, .46, i / 5) * r; w = math.sqrt(max(.05, 1 - (h / (r * .80)) ** 2)); P = [Vector((x + r * 1.03 * w * math.cos(a), y + r * .96 * w * math.sin(a), z + h + s * .20 * r * math.sin(a) + .22 * r * math.cos(a))) for a in [TAU * j / 30 for j in range(31)]]; k.tube(P, [r * .135] * 31, 7, m, col if i % 2 else dk)
def person(k, at, rz, top, bottom, skin='#9A6240', hair='#17110E', h=1.68, pose='stand', head=None, skirt=None, seed=0):
    """One figure into the mesh k. pose: stand, walk, run, bat, bowl, sit. head: None = hair, or a turban / scarf colour. skirt = colour of a long skirt or sari."""
    q = random.Random(seed); s = h / 1.70; C, Sn = math.cos(rz), math.sin(rz); W = lambda p: Vector((at[0] + (p[0] * C - p[1] * Sn) * s, at[1] + (p[0] * Sn + p[1] * C) * s, at[2] + p[2] * s)); i0 = len(k.v); lean = {'run': .16, 'bat': .22, 'bowl': .10}.get(pose, .02); drop = {'bat': .08, 'sit': .42}.get(pose, 0.0)
    hz = .92 - drop; hip = lambda sd: V3(0, sd * .085, hz); sh = lambda sd: V3(lean * .55, sd * .175, hz + .50); T, B_, Sk = S(top), S(bottom), S(skin); st = {'walk': .20, 'run': .34, 'bowl': .26, 'bat': .16}.get(pose, .03)
    legs = {1: (V3(st * .55, .09, hz * .53), V3(st, .09, .06)), -1: (V3(-st * .25 + (.10 if pose == 'run' else 0), -.09, hz * .53), V3(-st * 1.0, -.09, .06 + (.16 if pose == 'run' else 0)))}
    if pose == 'sit': legs = {sd: (V3(.40, sd * .10, hz), V3(.42, sd * .10, .06)) for sd in (1, -1)}
    arms = {'stand': {sd: (V3(.02, sd * .235, hz + .24), V3(.07, sd * .22, hz + .02)) for sd in (1, -1)}, 'walk': {1: (V3(-.10, .235, hz + .25), V3(-.02, .22, hz + .04)), -1: (V3(.10, -.235, hz + .25), V3(.22, -.20, hz + .10))}, 'run': {1: (V3(-.14, .25, hz + .28), V3(.10, .24, hz + .20)), -1: (V3(.20, -.25, hz + .30), V3(.34, -.20, hz + .42))}, 'bat': {1: (V3(.24, .20, hz + .24), V3(.36, .02, hz + .10)), -1: (V3(.24, -.16, hz + .22), V3(.36, -.03, hz + .02))}, 'bowl': {1: (V3(.20, .24, hz + .60), V3(.28, .22, hz + .86)), -1: (V3(-.06, -.26, hz + .72), V3(.06, -.24, hz + 1.02))}, 'sit': {sd: (V3(.12, sd * .22, hz + .26), V3(.32, sd * .12, hz + .10)) for sd in (1, -1)}}[pose]
    m = Mesh()
    for sd in (1, -1):
        kn, ft = legs[sd]; m.tube([hip(sd), hip(sd).lerp(kn, .5), kn, kn.lerp(ft, .5), ft], [.085, .078, .062, .054, .046], 9, 'cloth', B_); m.ball(tuple(ft + V3(.045, 0, -.025)), .052, 'cloth', 9, 6, S('#2C211B'), (1.8, .85, .68)); el, wr = arms[sd]; m.tube([sh(sd), sh(sd).lerp(el, .5), el], [.058, .052, .046], 8, 'cloth', T); m.tube([el, wr], [.040, .032], 7, 'skin', Sk); m.ball(tuple(wr), .042, 'skin', 8, 6, Sk)
    rings(m, [oval((lean * u * .6, 0, hz - .06 + z), rx, ry, 16, .02, seed) for u, z, rx, ry in ((0, 0, .115, .155), (.1, .10, .110, .150), (.4, .28, .108, .148), (.8, .48, .110, .176), (1, .57, .085, .130), (1.05, .62, .048, .055))], 'cloth', T)
    if skirt: rings(m, [oval((-.01 * j, 0, z), rx, ry, 18, .035, seed + j, w=7) for j, (z, rx, ry) in enumerate(((.06, .215, .225), (.35, .185, .200), (.65, .150, .175), (.95, .118, .155)))], 'cloth', S(skirt))
    hc = V3(lean * .85 + .01, 0, hz + .735); m.tube([hc + V3(-.012, 0, -.18), hc], [.050, .046], 9, 'skin', Sk); m.ball(tuple(hc), .098, 'skin', 14, 10, Sk, (1, .86, 1.14)); m.ball(tuple(hc + V3(.092, 0, -.008)), .018, 'skin', 7, 5, Sk)
    if head and head[0] == '#': turban(m, tuple(hc + V3(-.012, 0, .062)), .118, S(head))
    else: m.ball(tuple(hc + V3(-.014, 0, .026)), .104, 'hair', 14, 9, S(hair), (1, .92, 1.06)); (m.ball(tuple(hc + V3(-.10, 0, -.05)), .055, 'hair', 9, 6, S(hair), (1, .9, 1.3)) if skirt else None)
    if pose == 'bat': a, b = arms[-1][1], arms[-1][1] + V3(.10, .02, -.62); m.tube([a + V3(-.02, 0, .10), a + (b - a) * .25], [.017, .017], 7, 'wood', S('#3A2A1D')); i = len(m.v); d = (b - a).normalized(); m.v += [tuple(p) for z in (.25, 1.0) for p in [a + (b - a) * z + V3(x, y, 0) for x, y in ((-.016, -.052), (.016, -.052), (.016, .052), (-.016, .052))]]; m.c += [tuple(S('#D9B47A'))] * 8; m.f += [(i, i + 3, i + 2, i + 1), (i + 4, i + 5, i + 6, i + 7)] + [(i + j, i + (j + 1) % 4, i + 4 + (j + 1) % 4, i + 4 + j) for j in range(4)]; m.m += ['wood'] * 6
    n = len(k.v); k.v += [tuple(W(p)) for p in m.v]; k.c += m.c; k.f += [tuple(n + j for j in f) for f in m.f]; k.m += m.m

# ------------------------------------------------------------------ the rider: bicycle + figure, every moving part its own object under one root
WR = .345; REAR, FRONT, BB = V3(-.57, 0, WR), V3(.61, 0, WR), V3(-.08, 0, .30); CR = .17; TH, SHN = .455, .465; HIP = V3(-.215, 0, 1.01)
def rider(home, turban_col='#0E7F86', kurta='#F4F0E6', bag='#D98A1E'):
    root = empty('Rider', home); P = lambda n, f, bev=0.0: (lambda k: (f(k), k.build(n, home, bev, True))[1])(Mesh()); K, CH, BR, SK, WH = S('#111416'), S('#D3D8DA'), S('#5A3420'), S('#8F5738'), S(kurta); out = []
    def frame(k):
        seat, hd0, hd1 = V3(-.245, 0, .93), V3(.425, 0, .70), V3(.375, 0, .95); T = lambda a, b, r=.0155: k.tube([a, b], [r, r], 12, 'paintb', K)
        T(BB, V3(-.225, 0, .82)); T(BB, V3(.415, 0, .75), .0175); T(V3(-.222, 0, .80), V3(.385, 0, .90)); T(hd0, hd1, .020)
        for s in (-1, 1): T(REAR + V3(0, s * .055, 0), BB + V3(0, s * .03, 0), .010); T(REAR + V3(0, s * .055, 0), V3(-.222, s * .018, .81), .009); k.tube([FRONT + V3(0, s * .05, 0), FRONT + V3(-.045, s * .05, .16), V3(.435, s * .035, .66)], [.009, .012, .014], 10, 'paintb', K)
        k.tube([V3(-.225, 0, .80), seat], [.012, .012], 10, 'steel', CH); k.tube([hd1, V3(.365, 0, 1.06)], [.013, .013], 10, 'steel', CH)
        for s in (-1, 1): k.tube([V3(.365, 0, 1.06), V3(.40, s * .10, 1.075), V3(.37, s * .22, 1.07), V3(.25, s * .27, 1.045), V3(.19, s * .275, 1.035)], [.011] * 5, 10, 'steel', CH); k.tube([V3(.27, s * .265, 1.05), V3(.15, s * .278, 1.03)], [.0165, .0165], 10, 'rubber', S('#26211D'))
        k.ball((.33, .15, 1.10), .028, 'steel', 12, 8, CH, (1, 1, .7)); rings(k, [oval((-.29 + .0, 0, z), a, b, 18) for z, a, b in ((.925, .085, .055), (.945, .135, .095), (.975, .140, .100), (.985, .125, .085))], 'leather', BR); rings(k, [oval((-.14, 0, z), a, b, 12) for z, a, b in ((.945, .09, .022), (.968, .10, .028), (.978, .09, .020))], 'leather', BR)
        for c, a0, a1 in ((REAR, 25, 205), (FRONT, 25, 175)):                    # mudguards
            i = len(k.v); N = 30; g = [(-.030, -.012), (-.020, .004), (0, .010), (.020, .004), (.030, -.012)]
            for j in range(N + 1): a = math.radians(lerp(a0, a1, j / N)); k.v += [(c.x - (WR + .035 + dz) * math.cos(a) * -1, y, c.z + (WR + .035 + dz) * math.sin(a)) for y, dz in g]; k.c += [tuple(K)] * 5
            for j in range(N):
                for b in range(4): k.f.append((i + j * 5 + b, i + j * 5 + b + 1, i + j * 5 + 6 + b, i + j * 5 + 5 + b)); k.m.append('paintb')
        k.ball((REAR.x - WR - .042, 0, REAR.z + .10), .022, 'tail', 10, 7, S('#C22A1C'), (.5, 1, 1)); k.tube([BB + V3(0, -.045, 0), BB + V3(0, -.058, 0)], [.095, .095], 24, 'paintb', K); k.tube([REAR + V3(0, -.045, 0), REAR + V3(0, -.058, 0)], [.045, .045], 18, 'paintb', K); k.tube([BB.lerp(REAR, .0) + V3(0, -.052, .07), REAR + V3(0, -.052, .036)], [.013, .013], 6, 'paintb', K); k.tube([BB + V3(0, -.052, -.07), REAR + V3(0, -.052, -.036)], [.013, .013], 6, 'paintb', K)
        z = REAR.z + WR + .085                                                 # carrier with a steel lunch box and a rolled cloth bag
        for s in (-1, 1): k.tube([V3(-.30, s * .06, z), V3(-.88, s * .06, z)], [.006, .006], 8, 'steel', CH); k.tube([REAR + V3(0, s * .06, 0), V3(-.74, s * .06, z)], [.005, .005], 8, 'steel', CH)
        for j in range(5): x = -.36 - j * .125; k.tube([V3(x, -.06, z), V3(x, .06, z)], [.005, .005], 8, 'steel', CH)
        for j in range(3): k.lathe([(.0, 0), (.083, 0), (.088, .008), (.088, .078), (.083, .085), (0, .085)], 28, 'steel', (-.52, 0, z + .008 + j * .087), CH)
        k.lathe([(.083, 0), (.078, .018), (.045, .032), (.012, .036), (.012, .052), (.0, .054)], 28, 'steel', (-.52, 0, z + .008 + 3 * .087), CH); [k.tube([V3(-.52, s * .094, z + .01), V3(-.52, s * .094, z + .30), V3(-.52, s * .05, z + .345), V3(-.52, 0, z + .352)], [.005] * 4, 6, 'steel', CH) for s in (-1, 1)]
        c = S(bag); k.tube([V3(-.72, -.16, z + .075), V3(-.72, -.15, z + .075), V3(-.72, .15, z + .075), V3(-.72, .16, z + .075)], [.045, .072, .072, .045], 18, 'cloth', c); [k.tube([V3(-.72 + .075 * math.cos(a), y, z + .075 + .075 * math.sin(a)) for a in [TAU * j / 16 for j in range(17)]], [.006] * 17, 6, 'leather', BR) for y in (-.08, .08)]
    out.append(P('Bicycle', frame))
    def wheel(k):
        ring = lambda r: [Vector((r * math.cos(a), 0, r * math.sin(a))) for a in [TAU * i / 56 for i in range(57)]]; k.tube(ring(WR - .017), [.0175] * 57, 10, 'rubber', S('#1A1A1B')); k.tube(ring(WR - .042), [.0095] * 57, 8, 'steel', CH); k.tube([V3(0, -.04, 0), V3(0, .04, 0)], [.022, .022], 14, 'steel', CH)
        for i in range(32): a = TAU * i / 32; b = a + (.28 if i % 4 < 2 else -.28); s = .03 if i % 2 else -.03; k.tube([V3(.02 * math.cos(b), s, .02 * math.sin(b)), V3((WR - .045) * math.cos(a), 0, (WR - .045) * math.sin(a))], [.0014, .0014], 4, 'steel', CH)
    wheels = []
    for n, c in (('Wheel rear', REAR), ('Wheel front', FRONT)): o = P(n, wheel); o.location = c; wheels.append(o)
    cranks = []
    for s in (1, -1): o = P('Crank', lambda k: (k.tube([V3(0, 0, 0), V3(CR, 0, 0)], [.011, .009], 8, 'steel', CH), k.box((CR - .045, -.045, -.012), (CR + .045, .045, .012), 'rubber', S('#26211D')))); o.location = BB + V3(0, s * .085, 0); cranks.append((s, o))
    def body(k):
        cx = lambda z: -.215 + (z - .98) * .30; R = [(.915, .155, .190), (.97, .170, .200), (1.05, .148, .186), (1.14, .130, .170), (1.24, .126, .170), (1.34, .130, .188), (1.42, .126, .202), (1.475, .108, .180), (1.515, .078, .110), (1.545, .056, .062)]; rings(k, [oval((cx(z), 0, z), a, b, 36, .022 * (1 - j / 11), j * 1.3, w=6) for j, (z, a, b) in enumerate(R)], 'cloth', WH)
        i = len(k.v); nu, nv = 40, 10                                          # the back of the kurta hangs over the saddle in folds
        for b in range(nv + 1):
            v = b / nv
            for a in range(nu + 1): t = lerp(math.radians(74), math.radians(286), a / nu); r = 1 + .30 * v + .055 * v * math.sin(a * 1.05 + .6 * math.sin(a * .31)); k.v.append((cx(1.04) + .155 * r * math.cos(t) - .02 * v, .192 * r * math.sin(t), 1.05 - .33 * v + .018 * math.sin(a * .8) * v)); k.c.append(tuple(WH * (1 - .10 * v)))
        for b in range(nv):
            for a in range(nu): j = i + b * (nu + 1) + a; k.f.append((j, j + nu + 1, j + nu + 2, j + 1)); k.m.append('cloth')
        for s in (-1, 1): limb(k, [V3(cx(1.45), s * .175, 1.445), V3(.02, s * .335, 1.235), V3(.185, s * .285, 1.075)], [.072, .060, .047], 'cloth', WH, 14, .05, 5 + s); k.ball((.20, s * .278, 1.058), .042, 'skin', 12, 8, SK, (1.15, .8, .85))
        hx = cx(1.54) + .035; k.tube([V3(hx - .03, 0, 1.52), V3(hx - .01, 0, 1.62)], [.056, .053], 14, 'skin', SK); k.ball((hx, 0, 1.675), .098, 'skin', 22, 14, SK, (1.0, .86, 1.12)); [k.ball((hx - .012, s * .086, 1.665), .024, 'skin', 10, 7, SK, (.7, .45, 1.25)) for s in (-1, 1)]; k.ball((hx + .045, 0, 1.615), .070, 'hair', 14, 9, S('#1B1410'), (.95, 1.0, .95)); turban(k, (hx - .012, 0, 1.752), .134, S(turban_col))
    out.append(P('Rider body', body)); legs = []
    for s in (1, -1):
        a = P('Thigh', lambda k: limb(k, [V3(0, 0, 0), V3(0, 0, -TH)], [.094, .068], 'cloth', WH, 16, .04, 3)); b = P('Shin', lambda k: (limb(k, [V3(0, 0, .01), V3(0, 0, -.2), V3(0, 0, -SHN + .05)], [.068, .072, .060], 'cloth', WH, 16, .05, 8), k.tube([V3(0, 0, -SHN + .06), V3(0, 0, -SHN)], [.036, .034], 10, 'skin', SK), k.ball((.055, 0, -SHN - .028), .058, 'leather', 16, 9, BR, (2.0, .80, .72)))); legs.append((s, a, b))
    for o in out + wheels + [c for _, c in cranks] + [x for _, a, b in legs for x in (a, b)]: o.parent = root
    def pose(f, at, rz, dist, lean=0.0):                          # dist = metres ridden: turns wheels and pedals
        root.location = at; root.rotation_euler = (lean, 0, rz); root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
        for w in wheels: w.rotation_euler = (0, dist / WR, 0); w.keyframe_insert('rotation_euler', frame=f)
        ph = dist / WR / 2.45
        for s, o in cranks: a = ph + (0 if s > 0 else math.pi); o.rotation_euler = (0, a, 0); o.keyframe_insert('rotation_euler', frame=f)
        for s, th, sh in legs:
            a = ph + (0 if s > 0 else math.pi); ped = BB + V3(CR * math.cos(a), s * .095, -CR * math.sin(a) + .085); hip = HIP + V3(0, s * .085, 0); d = ped - hip; D = min(math.hypot(d.x, d.z), TH + SHN - .004); base = math.atan2(d.x, -d.z); q = math.acos(clamp((TH ** 2 + D ** 2 - SHN ** 2) / (2 * TH * D), -1, 1)); A = base + q; kn = hip + V3(math.sin(A) * TH, 0, -math.cos(A) * TH); e = ped - kn; B = math.atan2(e.x, -e.z); th.location, sh.location = hip, kn; th.rotation_euler, sh.rotation_euler = (0, -A, 0), (0, -B, 0)
            for o in (th, sh): o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    return root, pose
def materials(M, mat):
    M.update({'cloth': mat('Cloth', (1, 1, 1), .88, .06, 9.0, .25, attr=True), 'skin': mat('Skin', (1, 1, 1), .55, attr=True), 'hair': mat('Hair', (1, 1, 1), .6, attr=True), 'wood': mat('Wood', (1, 1, 1), .6, .12, 8.0, attr=True), 'leather': mat('Leather', (1, 1, 1), .5, .1, 12.0, .2, attr=True), 'paintb': mat('Black bicycle paint', (1, 1, 1), .22, attr=True, coat=.6), 'steel': mat('Bright steel', (1, 1, 1), .18, attr=True, metal=1.0), 'rubber': mat('Rubber', (1, 1, 1), .85, attr=True), 'tail': mat('Reflector', (1, 1, 1), .2, attr=True)})
