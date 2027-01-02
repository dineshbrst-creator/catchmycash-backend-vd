"""A moving SKETCH of the opening (build_raaz.py), for judging story, timing and framing while the GPU server is busy. Nothing is rendered: bpy only builds the scene and gives the shapes; the faces are projected with the scene's own camera, cut at the water and painted flat, far to near, with Pillow: a mirrored copy in the water, a glow round what shines, drops, steam, stars.
  <python with bpy, numpy, Pillow> sketch_raaz.py <out folder> <first frame> <last frame> [step]  ->  r0000.jpg … (540 x 960)     run several ranges side by side, each in its own empty folder (it writes raaz.blend there)"""
import sys, os, math, runpy
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); OUT, A0, A1, *ST = sys.argv[1:]; sys.argv = ['build_raaz.py']; G = runpy.run_path(HERE + '/build_raaz.py', run_name='__main__'); SC = G['SC']; bpy.context.window.scene = SC; sys.path.insert(0, HERE)
import lib
NAMES = {v.name: k for k, v in lib.M.items() if hasattr(v, 'name')}; W, H = 1080, 1920
COL = {'enamel': (214, 38, 40), 'trim': (238, 226, 196), 'bulb': (255, 214, 120), 'neon': (255, 236, 190), 'rosebulb': (255, 96, 120), 'board': (18, 62, 80), 'steel': (96, 108, 116), 'deck': (54, 62, 70), 'edge': (232, 163, 28), 'conc': (176, 172, 160), 'falls': (150, 214, 228), 'patch': (226, 244, 246), 'xred': (232, 30, 18), 'xtube': (255, 140, 120), 'gate': (44, 111, 163), 'rail': (205, 212, 214), 'lampw': (255, 217, 160), 'lampr': (255, 58, 42), 'pane': (255, 190, 90), 'gold': (240, 150, 20), 'goldtrim': (255, 241, 207), 'askbulb': (255, 240, 196), 'core': (214, 238, 255), 'branch': (120, 190, 255)}
LIVE, BULB, BOLT = {'enamel', 'trim', 'neon', 'gold', 'goldtrim'}, {'bulb', 'rosebulb', 'askbulb'}, {'core', 'branch'}; OBJ, MIST = [], []
SC.frame_set(222); dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.collections['Things'].all_objects:                   # every shape once; only place, colour and "is it there" change
    if any(w in o.name.lower() for w in ('steam', 'smoke')): MIST.append(o); continue
    if o.type not in ('MESH', 'CURVE'): continue
    e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); mats = [NAMES.get(m.name if m else '', '') for m in me.materials]
    if n and len(me.polygons) < 90000 and any(m in COL for m in mats):
        v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); P = [(tuple(p.vertices), mats[p.material_index] if p.material_index < len(mats) else '', tuple(p.normal)) for p in me.polygons]; P = [p for p in P if p[1] in COL]; OBJ.append((o, np.c_[v.reshape(-1, 3), np.ones(n)], [p[0] for p in P], [p[1] for p in P], np.array([p[2] for p in P])))
    e.to_mesh_clear()
q = np.random.default_rng(4); STAR = np.c_[-np.abs(q.normal(0, 1, 260)) - .15, q.normal(0, .8, 260), np.abs(q.normal(0, .55, 260)) + .05] * 4000; SB = q.uniform(.25, 1, 260); TY = np.arange(-420, 424, 3.0); TH = 11 + 4.5 * np.abs(np.sin(TY * .05)) + 3.5 * q.random(len(TY)) + 3 * np.sin(TY * .013 + 1)
def drops(t, box, n, out, up, seed): r = np.random.default_rng(seed); x0, x1, y0, y1 = box; s = r.integers(0, 4, n); u = r.random(n); p = np.where(s[:, None] == 0, np.c_[x0 + u * (x1 - x0), np.full(n, y0)], np.where(s[:, None] == 1, np.c_[np.full(n, x1), y0 + u * (y1 - y0)], np.where(s[:, None] == 2, np.c_[x0 + u * (x1 - x0), np.full(n, y1)], np.c_[np.full(n, x0), y0 + u * (y1 - y0)]))); m = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); d = p - m; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; v = d * r.uniform(*out, n)[:, None] + r.normal(0, .8, (n, 2)); return t, p, v, r.uniform(*up, n), r.uniform(.05, .17, n), r.uniform(0, 5, n)
DX, CY, py = G['DX'], G['CY'], G['py']; BX, BY = G['BX'], G['BY']; DAM, POWER = G['DAM'], G['POWER']
SPRAY = [drops(G['UP'], (BX - 2, BX + 2, BY - 2, BY + 2), 1300, (.5, 5), (6, 18), 1), drops(DAM[0] + 1, (DX - 2, DX + 9.5, CY - 12.6, CY + 12.6), 1100, (.5, 4), (4, 12), 2), drops(DAM[1] + 4, (DX - 2, DX + 9.5, CY - 12.6, CY + 12.6), 800, (-1, 2), (3, 8), 3), drops(POWER[0] + 1, (DX - 7.5, DX + 5.6, py - 11.5, py + 12.5), 1100, (.5, 4), (4, 12), 4), drops(POWER[1] + 4, (DX - 7.5, DX + 5.6, py - 11.5, py + 12.5), 800, (-1, 2), (3, 8), 5), drops(292, (-5, 5, -2, 8), 700, (.5, 4), (4, 10), 6)]
def clip(P):
    R = []
    for a, b in zip(P, P[1:] + P[:1]):
        if a[2] >= 0: R.append(a)
        if (a[2] < 0) != (b[2] < 0): t = a[2] / (a[2] - b[2]); R.append([a[i] + (b[i] - a[i]) * t for i in range(3)])
    return R
def draw(f):
    SC.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = SC.camera; M = np.array(cam.evaluated_get(dg).matrix_world.inverted()); vert = cam.data.sensor_fit == 'VERTICAL'; fo = cam.data.lens * (H / cam.data.sensor_height if vert else W / cam.data.sensor_width)
    def px(P): v = np.c_[np.asarray(P, float).reshape(-1, 3), np.ones(len(P))] @ M.T; z = -v[:, 2]; k = fo / np.maximum(z, .1); return W / 2 + v[:, 0] * k, H / 2 - v[:, 1] * k, z
    hy = float(px([[-6000, 6, 0]])[1][0]); y = np.arange(H)[:, None]; up = np.clip(y / max(hy, 1), 0, 1) ** 1.7; dn = np.clip((y - hy) / max(H - hy, 1), 0, 1) ** .8; sky = np.array([5, 11, 34]) * (1 - up) + np.array([28, 98, 132]) * up; wat = np.array([22, 80, 104]) * (1 - dn) + np.array([4, 16, 27]) * dn; im = Image.fromarray(np.repeat(np.where(y < hy, sky, wat)[:, None, :], W, 1).astype(np.uint8)); d = ImageDraw.Draw(im)
    X, Y, z = px(STAR)
    for a, b, c, s in zip(X, Y, z, SB):
        if c > 0 and 0 < a < W and 0 < b < hy - 40: r = 1 + 1.6 * s; d.ellipse([a - r, b - r, a + r, b + r], fill=tuple(int(v * s) for v in (190, 215, 255)))
    X, Y, z = px(np.c_[np.full(len(TY), -130.0), TY, TH]); k = z > 1; d.polygon([(X[k][0], hy + 3)] + list(zip(X[k], Y[k])) + [(X[k][-1], hy + 3)], fill=(7, 23, 30))
    h = G['hint'](f)
    if h > .03: a = np.linspace(0, 2 * math.pi, 40); g = Image.new('RGB', (W, H)); gd = ImageDraw.Draw(g); [gd.polygon(list(zip(*px(np.c_[BX + r * np.cos(a), BY + r * np.sin(a), 0 * a])[:2])), fill=tuple(int(min(255, v * h * s)) for v in (80, 190, 255))) for r, s in ((27, .10), (24, .17), (21, .25), (18, .34), (15, .45), (12, .58), (9, .74), (6, .95))]; im = ImageChops.screen(im, g.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im)
    A, B = [], []
    for o, V, P, K, N in OBJ:
        if o.hide_render: continue
        R = np.array(o.evaluated_get(dg).matrix_world); w = (V @ R.T)[:, :3]
        if w[:, 2].max() <= 0: continue
        on = tuple(o.color); n = N @ R[:3, :3].T; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; S = .42 + .50 * np.abs(n[:, 0]) + .16 * np.maximum(n[:, 2], 0); x1, y1, z1 = px(w); x2, y2, z2 = px(w * [1, 1, -1]); L = w.tolist()
        for p, k, s in zip(P, K, S):
            g = on[0] if k in LIVE else on[1] if k in BULB or k in BOLT else 1.0
            if k in BOLT: 
                if on[0] < .05 or g < .05: continue
                s = min(1.0, .5 + .5 * g)
            elif k in BULB: s = .16 + .9 * min(g, 1.15)
            elif k in LIVE: s = s * (.20 + .85 * min(g, 1.1))
            c = tuple(int(min(255, a * s)) for a in COL[k]); p = list(p); low = min(L[i][2] for i in p) < 0
            if low:
                Q = clip([L[i] for i in p])
                if len(Q) < 3: continue
                T = (px(Q), px(np.array(Q) * [1, 1, -1]))
            else: T = ((x1[p], y1[p], z1[p]), (x2[p], y2[p], z2[p]))
            for D, (X, Y, z) in zip((A, B), T):
                if z.min() > 1 and X.max() > 0 and X.min() < W and Y.max() > 0 and Y.min() < H: D.append((z.mean(), list(zip(X.tolist(), Y.tolist())), c))
    lay = im.copy(); d = ImageDraw.Draw(lay)
    for z, pt, c in sorted(B, key=lambda a: -a[0]): d.polygon(pt, fill=c)
    lay = np.asarray(lay.filter(ImageFilter.GaussianBlur(6))); row = np.arange(H); sh = (5 * np.sin(row * .11 + f * .5) * np.clip((row - hy) / 260, 0, 1) + 3 * np.sin(row * .31 - f * .8)).astype(int); lay = Image.fromarray(np.stack([np.roll(lay[r], sh[r], 0) for r in range(H)])); im = Image.blend(im, lay, .36)
    fog = Image.new('L', (W, H)); fd = ImageDraw.Draw(fog)                       # steam of the power house
    for o in MIST:
        if o.hide_render: continue
        e = o.evaluated_get(dg); C = np.array([e.matrix_world @ v.co for v in o.data.vertices]); lo, hi = C.min(0), C.max(0); r = np.random.default_rng(len(o.name) + int(lo[1] * 3) % 7)
        for i in range(16): a, b, c0 = r.random(3); u = (c0 + f * .016) % 1; p = [lo[0] + (hi[0] - lo[0]) * (.35 + .3 * a), lo[1] + (hi[1] - lo[1]) * (.25 + .30 * b + .25 * u), lo[2] + (hi[2] - lo[2]) * u * .9]; (X,), (Y,), (z,) = px([p]); R = fo / max(z, 1) * (hi[1] - lo[1]) * (.10 + .20 * u); t = Image.new('L', (1, 1)); fd.ellipse([X - R, Y - R, X + R, Y + R], fill=int(175 * (1 - u) ** .8)) if lo[2] + 3 > 0 and z > 1 and p[2] > 0 else None
    d = ImageDraw.Draw(im)
    for z, pt, c in sorted(A, key=lambda a: -a[0]): d.polygon(pt, fill=c)
    if fog.getbbox(): im = Image.composite(Image.new('RGB', (W, H), (176, 196, 210)), im, fog.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(im)
    for t0, p, v, vz, r, lag in SPRAY:
        t = (f - t0 - lag) / 30
        if t.max() <= 0 or f > t0 + 75: continue
        t_ = np.maximum(t, 0) * 1.5; z_ = vz * t_ - 4.9 * t_ ** 2; k = (t > 0) & (z_ > 0); X, Y, zz = px(np.c_[p + v * t_[:, None], z_])
        for a, b, c, s in zip(X[k], Y[k], zz[k], r[k]):
            if c > 1: R = max(1.2, s * fo / c); d.ellipse([a - R, b - R, a + R, b + R], fill=(206, 232, 244))
    a = np.asarray(im).astype(float); m = np.clip((a.max(2) - 205) / 45, 0, 1)[..., None] * (np.ptp(a, 2)[..., None] > 18); br = Image.fromarray((a * m).astype(np.uint8)).resize((W // 4, H // 4), Image.BOX); gl = ImageChops.screen(br.filter(ImageFilter.GaussianBlur(3)), br.filter(ImageFilter.GaussianBlur(11))).resize((W, H), Image.BICUBIC); im = ImageChops.screen(im, gl)
    fl = .55 * math.exp(-(f - G['UP']) / 2.6) if f >= G['UP'] else 0.0
    if fl > .02: im = Image.blend(im, Image.new('RGB', (W, H), (196, 226, 255)), fl)
    im.resize((540, 960), Image.LANCZOS).save(f'{OUT}/r{f:04d}.jpg', quality=92)
import time; t0 = time.time(); F = list(range(int(A0), int(A1) + 1, int(ST[0]) if ST else 1))
for f in F: draw(f)
print(f'SKETCH {len(F)} pictures, {(time.time() - t0) / len(F):.2f} s each')
