"""The three little stands: a rose, a footbridge over a dry channel, white flowers. Symbols of the gardens, not models of real things in them."""
import math, random
import numpy as np
from mathutils import Vector
from lib import *
from flora import *
R0 = .80
def t_rose():
    b = Mesh(); base(b, R0, 'rimrose'); k = Mesh(); rose(k, (0, 0), .42, .98); l = Mesh()
    for i in range(7): leaf_sheet(l, (.05 * math.cos(i * 1.9), .05 * math.sin(i * 1.9), .24 + .03 * (i % 2)), i * TAU / 7 + .2, .66 + .10 * (i % 3), .19, .30, .34)
    s = Mesh(); s.tube([Vector((0, 0, .10)), Vector((.01, 0, .30)), Vector((0, 0, .48))], [.045, .040, .07], 12, 'stem2', (1, 1, 1)); r = random.Random(4)
    for i in range(5): a = i * 1.35 + 2.2; rose(k, (.56 * math.cos(a), .56 * math.sin(a)), .16, .30, seed=20 + i, n=16, c0=('#C22A6C', '#B8132C', '#E9A21E', '#C22A6C', '#B8132C')[i], c1=('#F79AC6', '#EE3350', '#FFDF6A', '#F79AC6', '#EE3350')[i])
    return [(b, 'stand', .004), (k, 'petals', 0), (l, 'leaves', 0), (s, 'stem', 0)]
def t_bridge():
    b = Mesh(); base(b, R0, 'rimbridge', 'sand2'); k = Mesh(); g = Mesh(); q = random.Random(8)
    for sd in (-1, 1):                                            # two green banks, the dry bed between them runs along y
        rows = []
        for u in np.linspace(0, 1, 16):
            x_in = .17 + .035 * math.sin(3 * u * 2 + sd); row = []; y = -.74 + 1.48 * u; xo = math.sqrt(max(.0009, (R0 * .93) ** 2 - y * y))
            for v in np.linspace(0, 1, 12): x = lerp(min(x_in, xo), xo, v); z = .13 + .20 * smooth(v * 2.1) * (1 - .9 * smooth((v - .80) / .20)) * clamp((1 - abs(2 * u - 1)) * 5); row.append((sd * x, y, z))
            rows.append(row if sd > 0 else row[::-1])
        g.grid(rows, 'lawn2', [(1, 1, 1)] * (16 * 12))
    for _ in range(150): y = q.uniform(-.70, .70); x = q.gauss(0, .075); k.ball((x, y, .145), q.uniform(.012, .034), 'stone', 8, 5, S(q.choice(('#A79B8A', '#D8CCB6', '#8A7F72', '#C2A985'))), (1, .8, .6))
    d = Mesh(); bridge(d, .66); return [(b, 'stand', .004), (g, 'banks', 0), (k, 'pebbles', 0), (d, 'bridge', .003)]
def t_white():
    b = Mesh(); base(b, R0, 'rimwhite'); k, l = Mesh(), Mesh(); q = random.Random(6)
    for i in range(46): t = i * 2.39996; e = math.acos(1 - .92 * (i + .5) / 46); d = Vector((math.sin(e) * math.cos(t), math.sin(e) * math.sin(t), math.cos(e))); p = Vector((0, 0, .22)) + d * .38; leaf_sheet(l, tuple(p * 1.0), t, q.uniform(.24, .34), .085, .55 * math.cos(e) + .12, .5)
    for i in range(15): t = i * 2.39996 + .4; e = math.acos(1 - .80 * (i + .5) / 15); d = Vector((math.sin(e) * math.cos(t), math.sin(e) * math.sin(t), math.cos(e) + .25)).normalized(); star(k, tuple(Vector((0, 0, .24)) + d * .60), d, q.uniform(.19, .25), seed=i)
    return [(b, 'stand', .004), (l, 'leaves', 0), (k, 'flowers', 0)]
