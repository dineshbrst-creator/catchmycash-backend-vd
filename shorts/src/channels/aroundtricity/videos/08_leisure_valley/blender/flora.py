"""Flowers, leaves and the little footbridge for the hook, made from curved sheets. A flower stands on z = 0 and is about 1 unit wide."""
import math, random
import numpy as np
from mathutils import Vector
from lib import Mesh, M, mat, srgb, lerp, clamp, smooth, TAU
S = lambda h: np.array(srgb(h))
def flora_materials():
    M.update({'petal2': mat('Rose petals', (1, 1, 1), .46, .10, 5.0, .15, attr=True, translucent=.30), 'leaf2': mat('Smooth leaves', (1, 1, 1), .42, .14, 9.0, .25, attr=True, translucent=.22, coat=.15), 'white2': mat('White petals', (1, 1, 1), .50, attr=True, translucent=.30), 'pollen': mat('Pollen', S('#FFC23A'), .8), 'stem2': mat('Stem', S('#4F8A3A'), .6), 'rail': mat('Red rails', S('#A9412B'), .38, coat=.25), 'plank': mat('Planks', (1, 1, 1), .75, .25, 14.0, .3, attr=True), 'lawn2': mat('Small lawn', S('#4FA53F'), .95, .30, 7.0, .5), 'sand2': mat('Dry stream bed', S('#D8BE90'), .95, .25, 9.0, .5), 'cream': mat('Cream frame', S('#FFF6E2'), .55)}); M.update({n: mat(n, S(h), .35, coat=.4) for n, h in (('rimrose', '#E8629F'), ('rimbridge', '#D9703C'), ('rimwhite', '#F4C542'))}); M.setdefault('stone', mat('Pebbles 2', (1, 1, 1), .8, .25, 9.0, .3, attr=True))
def sheet(k, P, m, C):                                            # P: rows x cols x 3, C: rows x cols x 3 (colours)
    k.grid([[tuple(p) for p in r] for r in P], m, [tuple(c) for r in C for c in r])
def rose_petal(k, az, R, H, op, wid, curl, c0, c1, q, m='petal2', nu=13, nv=19, z0=0.0, c=(0, 0)):
    u, v = np.linspace(-1, 1, nu), np.sin(np.linspace(0, np.pi / 2, nv)) ** 1.0; U, V = np.meshgrid(u, v); w = np.where(V < .56, .34 + .66 * np.sin(np.pi / 2 * np.clip(V / .56, 0, 1)), np.sqrt(np.clip(1 - (np.clip(V - .56, 0, 1) / .441) ** 2.3, 0, 1))); tip = np.clip((V - .70) / .30, 0, 1); r = R * (.42 * np.sin(np.pi / 2 * np.clip(V * 1.7, 0, 1)) + op * V ** 1.55) + curl * .55 * tip ** 1.6 + .05 * R * np.abs(U) ** 3 * (1 + 2 * op); z = H * V * (1 - .42 * op * V) - curl * .42 * tip ** 2 - .10 * H * tip * np.abs(U) ** 2 + .02 * H * tip * np.exp(-(U / .30) ** 2); ph = az + U * wid * w; j = .012 * np.sin(5 * U + q.uniform(0, 6)) * V + .010 * np.sin(9 * V + 4 * U + q.uniform(0, 6)) * V; r = r + j; P = np.stack([c[0] + r * np.cos(ph), c[1] + r * np.sin(ph), z0 + z + j], -1); t = np.clip(V * .75 + .30 * np.abs(U) ** 2, 0, 1)[..., None]; sheet(k, P, m, (c0 * (1 - t) + c1 * t) * q.uniform(.93, 1.06))
def rose(k, c=(0, 0), z0=0.0, s=1.0, c0='#C22A6C', c1='#F79AC6', seed=3, n=32):
    q = random.Random(seed)
    for i in range(n): t = i / (n - 1); rose_petal(k, i * 2.39996 + q.uniform(-.12, .12), s * lerp(.12, .56, t ** 1.05), s * lerp(.60, .50, t), lerp(0, .80, t ** 1.4), lerp(1.5, .78, t ** .7), s * lerp(.0, .24, t ** 1.6), S(c0), S(c1), q, z0=z0, c=c)
def leaf_sheet(k, base, az, L, W, rise, droop, c0='#2F6F2E', c1='#7DB64A', m='leaf2', fold=.22, nu=7, nv=13):
    u, v = np.linspace(-1, 1, nu), np.linspace(0, 1, nv); U, V = np.meshgrid(u, v); w = W * np.sin(np.pi * V ** .80) ** .85 * (1 - .15 * V); s = L * V; h = rise * s - droop * s ** 2 / L + fold * W * np.abs(U) * np.sin(np.pi * V) + .03 * W * np.sin(9 * V) * np.abs(U); d, e = (math.cos(az), math.sin(az)), (-math.sin(az), math.cos(az)); P = np.stack([base[0] + d[0] * s + e[0] * U * w, base[1] + d[1] * s + e[1] * U * w, base[2] + h], -1); t = np.clip(.25 + .75 * (1 - np.abs(U)) ** 3 + .2 * V, 0, 1)[..., None]; sheet(k, P, m, S(c0) * (1 - t) + S(c1) * t)
def star(k, c, n_, s, col='#FFFDF6', tip='#FFFFFF', m='white2', petals=5, seed=1, long=1.0):   # a white star flower that looks along n_
    q = random.Random(seed); n_ = Vector(n_).normalized(); a = n_.orthogonal().normalized(); b = n_.cross(a); c = Vector(c)
    for i in range(petals):
        th = TAU * i / petals + q.uniform(-.08, .08); d = a * math.cos(th) + b * math.sin(th); e = n_.cross(d); rows, cols = [], []
        for v in np.linspace(0, 1, 9):
            w = .30 * math.sin(math.pi * clamp(v * .90 + .06)) ** .8 * (1 - .25 * v); r = s * (.08 + .92 * v) * long; h = s * (.10 + .20 * v - .30 * v * v)
            rows.append([tuple(c + d * r + e * (u * w * s) + n_ * (h + .06 * s * abs(u) ** 2)) for u in (-1, -.5, 0, .5, 1)]); cols += [tuple(S(col) * (1 - v) + S(tip) * v)] * 5
        k.grid(rows, m, cols)
    k.ball(tuple(c + n_ * .12 * s), .13 * s, 'pollen', 8, 6)
    if len(k.c) and len(k.c) < len(k.v): k.c += [(1, .76, .2)] * (len(k.v) - len(k.c))
def bract(k, s=1.0, c0='#B0106E', c1='#F03BA8', seed=1):          # one papery bougainvillea bract: a broad pointed leaf
    leaf_sheet(k, (-.5 * s, 0, 0), 0.0, s, .42 * s, .10, .25, c0, c1, 'petal2', .30, 9, 13)
def bridge(k, R=.86):                                             # a small arched footbridge with red rails, along x
    arch = lambda x: .30 + .16 * (1 - (x / R) ** 2); n = 26; q = random.Random(2)
    for i in range(n): x0, x1 = -R + 2 * R * i / n + .004, -R + 2 * R * (i + 1) / n - .004; z = arch((x0 + x1) / 2); k.box((x0, -.20, z - .035), (x1, .20, z), 'plank', S(q.choice(('#D9B98A', '#CDA978', '#E3C89B'))))
    xs = np.linspace(-R, R, 25)
    for y in (-.20, .20):
        for h, r in ((.10, .010), (.19, .010), (.29, .016)): k.tube([Vector((x, y, arch(x) + h)) for x in xs], [r] * 25, 8, 'rail', (1, 1, 1))
        for x in np.linspace(-R, R, 7): k.tube([Vector((x, y, arch(x) - .03)), Vector((x, y, arch(x) + .30))], [.015, .015], 8, 'rail', (1, 1, 1))
        k.tube([Vector((x, y * .9, arch(x) - .055)) for x in xs], [.022] * 25, 8, 'rail', (1, 1, 1))
def base(k, r, rim, top='lawn2'):                                 # a round stand: coloured rim, green top
    k.lathe([(r * .98, 0), (r, .015), (r, .10), (r * .985, .115), (r * .94, .118)], 96, rim, c=(1, 1, 1)); k.lathe([(r * .94, .10), (r * .94, .122), (r * .90, .135), (r * .02, .14)], 72, top, c=(1, 1, 1))
