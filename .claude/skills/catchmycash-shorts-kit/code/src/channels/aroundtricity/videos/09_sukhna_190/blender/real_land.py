"""The real land round Sukhna Lake for the opening (build_hook_v2.py), from the same data as the area scene (area_data.py): terrain x 2.6, satellite colours, the lake's outline, forest and roofs where the satellite sees them. 1 unit = 100 m."""
import bpy, math, json, os
import numpy as np
from mathutils import Vector
import land
from lib import Mesh, mat, M
from land import *
D = np.load(os.path.join(HERE, 'area.npz')); LK = np.array(json.load(open(os.path.join(HERE, 'lake.json')))['lake']); x, y = D['x'], D['y']; EX = 2.6; z = (D['h'] - 353.0) / 100 * EX; z = np.where(D['lake'], -.12, np.maximum(z, -2.5)); wet = D['lake'].astype(float)
for _ in range(5): wet[1:-1, 1:-1] = np.maximum.reduce([wet[1:-1, 1:-1], wet[:-2, 1:-1], wet[2:, 1:-1], wet[1:-1, :-2], wet[1:-1, 2:]])
def at(px, py, A=z): i, j = np.clip((np.asarray(px) - x[0]) / .2, 0, len(x) - 1.001), np.clip((np.asarray(py) - y[0]) / .2, 0, len(y) - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; return (A[b, a] * (1 - u) + A[b, a + 1] * u) * (1 - v) + (A[b + 1, a] * (1 - u) + A[b + 1, a + 1] * u) * v
def ground(home, box, tint=None):
    """the land mesh inside box = (x0, x1, y0, y1)"""
    m, g, b, o = node_mat('Real land'); P = pos(g); px, py, pz = g.sep(P); im = bpy.data.images.load(os.path.join(HERE, 'area.jpg')); im.pack(); t = g.n('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; g.L.new(g.xyz(g.m('DIVIDE', g.m('SUBTRACT', px, float(x[0])), float(x[-1] - x[0])), g.m('DIVIDE', g.m('SUBTRACT', py, float(y[0])), float(y[-1] - y[0])), 0.0), t.inputs['Vector'])
    n5 = noise(g, P, 5.0, 6.0, .65); n1 = noise(g, P, 1.1, 5.0, .6); c = g.v('SCALE', t.outputs[0], g.m('ADD', .62, g.m('ADD', g.m('MULTIPLY', n5, .60), g.m('MULTIPLY', n1, .30)))); blade = noise(g, P, 26.0, 5.0, .7); sun = noise(g, P, 2.6, 4.0, .6); lawn = ramp_of(g, g.m('ADD', g.m('MULTIPLY', blade, .6), g.m('MULTIPLY', sun, .4)), [(.32, '#3E6B2A'), (.48, '#5F8E38'), (.60, '#86A94A'), (.74, '#B3C26A')]); r_, g_, b_ = g.sep(t.outputs[0]); green = g.m('MULTIPLY', g.step(g.m('SUBTRACT', g_, r_), .002, .030), g.m('SUBTRACT', 1.0, g.step(py, 0.0, 4.0))); c = mix(g, g.m('MULTIPLY', green, .72), c, lawn); grain = noise(g, P, 9.0, 6.0, .72); soil = ramp_of(g, grain, [(.34, '#8E6B45'), (.50, '#B8966A'), (.66, '#D9BE94')]); bare = g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.step(g.m('SUBTRACT', g_, r_), -.012, .010)), g.m('SUBTRACT', 1.0, g.step(py, 0.0, 4.0))); c = mix(g, g.m('MULTIPLY', bare, .45), c, soil)      # close to the camera a 10 m pixel is only a blur: the green ones get blades of grass
    g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .2; bump(g, b, n5, .3, .05); M['land'] = m
    i, j = (x > box[0]) & (x < box[1]), (y > box[2]) & (y < box[3]); X, Y = np.meshgrid(x[i], y[j]); return mesh_from('Land', np.stack([X, Y, z[np.ix_(j, i)]], -1).reshape(-1, 3), grid_faces(j.sum(), i.sum()), home, 'land')
def lake(home, a='#3F9C94', b='#7CCDB6', scale=.6, wave=.34):
    water('lake', a, b, scale, wave); k = Mesh(); k.v = [(p, q, .03) for p, q in LK]; k.f = [tuple(range(len(LK)))]; k.m = ['lake']; return k.build('Lake', home)
def bank():                                                      # the stone bank of the lake, from the Lake Club to the regulator, smoothed; and the direction out of the lake
    a, b = [int(np.argmin(np.hypot(*(LK - np.array(q)).T))) for q in ((-9.85, 2.03), (7.36, -3.55))]; E = LK[a:b + 1]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(E, axis=0).T))]; t = np.linspace(0, s[-1], 240); Q = np.stack([np.interp(t, s, E[:, k]) for k in (0, 1)], 1); w = np.ones(15) / 15; Q = np.stack([np.convolve(np.pad(Q[:, k], 7, 'edge'), w, 'valid') for k in (0, 1)], 1); N = np.gradient(Q, axis=0); N /= np.hypot(*N.T)[:, None]; return Q, np.stack([N[:, 1], -N[:, 0]], 1)
def ribbon(home, name, Q, N, a, b, h0, h1, m):                   # a strip along the bank between the distances a and b from the water, h0 / h1 high at its two edges
    n = len(Q); mesh_from(name, np.stack([np.c_[Q + N * a, np.full(n, h0)], np.c_[Q + N * b, np.full(n, h1)]], 1).reshape(-1, 3), grid_faces(n, 2), home, m, shade=False)
def forest(home, r, n, box, gap, s0, s1, drop=None, name='Forest', mask='forest', sway=0.0, t0=None):
    p = np.stack([r.uniform(box[0], box[1], n), r.uniform(box[2], box[3], n)], 1); i, j = ((p[:, 0] - x[0]) / .2).astype(int), ((p[:, 1] - y[0]) / .2).astype(int); p = p[D[mask][j, i] & (at(p[:, 0], p[:, 1], wet) < .5)]; q = np.floor(p / gap).astype(int); _, k = np.unique(q[:, 0] * 100000 + q[:, 1], return_index=True); p = p[k]
    if drop is not None: p = p[~drop(p[:, 0], p[:, 1])]
    m = len(p); print(name, m); return stand(name, home, tree_types(), np.c_[p, at(p[:, 0], p[:, 1]) - .02], r.uniform(0, TAU, m), r.uniform(s0, s1, m), r.choice(6, m, p=(.33, .31, .06, .19, .10, .01)), sway, None if t0 is None else t0(p))
def town(home, r, n, box, gap=.42, drop=None):
    H = bpy.data.collections.new('Houses'); land.PROTO.children.link(H)
    for i, (w, h, c_) in enumerate(((.24, .10, '#E9E2D4'), (.30, .13, '#D8CCBA'), (.20, .16, '#F4F0E6'), (.26, .09, '#C9B7A2'), (.22, .12, '#E6D3BC'))): k = Mesh(); k.box((-w / 2, -w * .4, -.1), (w / 2, w * .4, h), 'paint', S(c_)); k.build(f'House {i}', H)
    p = np.stack([r.uniform(box[0], box[1], n), r.uniform(box[2], box[3], n)], 1); i, j = ((p[:, 0] - x[0]) / .2).astype(int), ((p[:, 1] - y[0]) / .2).astype(int); p = p[D['built'][j, i] & (at(p[:, 0], p[:, 1], wet) < .02)]; q = np.floor(p / gap).astype(int); _, k = np.unique(q[:, 0] * 100000 + q[:, 1], return_index=True); p = p[k]
    if drop is not None: p = p[~drop(p[:, 0], p[:, 1])]
    m = len(p); print('houses', m); stand('Town', home, H, np.c_[p, at(p[:, 0], p[:, 1])], math.radians(-38) + r.integers(0, 2, m) * math.pi / 2 + r.normal(0, .04, m), r.uniform(.8, 1.25, m), r.integers(0, 5, m), 0.0)
