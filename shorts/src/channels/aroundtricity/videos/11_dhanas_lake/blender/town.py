"""The other half of the story, as symbols that stand on the lake: the big electricity bill with its credit line, fourteen small office buildings, the golden one. Original models, no real building is copied; no number, no account, no amount is on the bill.
Front = +x. Blender 5.x."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector
import lib, kit, parts, land
from lib import Mesh, M, mat, TAU, settle, smooth, lerp
from kit import NG, S
from parts import node_mat, sattr, mix
from land import noise, pos, obj, bump
HERE = os.path.dirname(os.path.abspath(__file__))
def materials():
    m, g, b, o = node_mat('Concrete'); c = sattr(g, 'Col')[0]; P = obj(g); n = noise(g, P, 1.1, 7.0, .62); st = noise(g, g.v('MULTIPLY', P, (2.2, 2.2, .16)), 1.6, 5.0, .6); g.L.new(g.v('SCALE', c, g.m('ADD', .62, g.m('ADD', g.m('MULTIPLY', n, .34), g.m('MULTIPLY', st, .30)))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82; bump(g, b, n, .22, .04); M['conc'] = m
    m, g, b, o = node_mat('Brickwork'); P = obj(g); x, y, z = g.sep(P); br = g.n('ShaderNodeTexBrick', {'Vector': g.xyz(g.m('ADD', x, y), z, 0.0), 'Color1': (*S('#A5522F'), 1), 'Color2': (*S('#8A3F24'), 1), 'Mortar': (*S('#C9B7A0'), 1), 'Scale': 1.0, 'Mortar Size': .012, 'Brick Width': .46, 'Row Height': .15}); n = noise(g, P, 1.4, 5.0); g.L.new(g.v('SCALE', br.outputs[0], g.m('ADD', .66, g.m('MULTIPLY', n, .62))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .88; M['brick'] = m
    m, g, b, o = node_mat('Roof tiles'); P = obj(g); x, y, z = g.sep(P); w = g.m('POWER', g.m('ABSOLUTE', g.m('SINE', g.m('MULTIPLY', y, 9.0))), .6); c = g.v('SCALE', tuple(S('#2F6B45')), g.m('ADD', .55, g.m('MULTIPLY', w, .6))); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; bump(g, b, w, .5, .05); M['roof'] = m
    # window: dark glass; the light behind it comes on with the object's own colour (red channel, keyed), every room a little different (Col)
    m, g, b, o = node_mat('Windows'); c = sattr(g, 'Col')[0]; r_, warm, _ = g.sep(c); oi = g.n('ShaderNodeObjectInfo').outputs['Color']; on = g.sep(oi)[0]; P = obj(g); n = noise(g, P, 1.7, 3.0); b.inputs['Base Color'].default_value = (*S('#0D2230'), 1); b.inputs['Roughness'].default_value = .06; b.inputs['Coat Weight'].default_value = 1.0; g.L.new(mix(g, warm, S('#FFB45A'), S('#FFE3AE')), b.inputs['Emission Color']); g.L.new(g.m('MULTIPLY', g.m('MULTIPLY', r_, on), g.m('ADD', 1.5, g.m('MULTIPLY', n, 2.6))), b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'; M['pane'] = m
    m, g, b, o = node_mat('Gold'); oi = g.n('ShaderNodeObjectInfo').outputs['Color']; n = noise(g, obj(g), 1.2, 5.0); b.inputs['Base Color'].default_value = (*S('#F4B02A'), 1); b.inputs['Metallic'].default_value = .85; g.L.new(g.m('ADD', .20, g.m('MULTIPLY', n, .16)), b.inputs['Roughness']); b.inputs['Emission Color'].default_value = (*S('#FFA51E'), 1); g.L.new(g.m('ADD', .16, g.m('MULTIPLY', g.sep(oi)[1], .9)), b.inputs['Emission Strength']); M['goldw'] = m
    for n_, c, r, kw in (('plain', (1, 1, 1), .55, dict(attr=True)), ('paperw', S('#FFFBEF'), .62, dict(emit=.46)), ('headg', S('#0B5A46'), .45, dict(emit=.55)), ('ink', S('#8C978F'), .7, dict(emit=.10)), ('inkd', S('#143A32'), .6, dict(emit=.05)), ('letter', S('#FFFFFF'), .4, dict(emit=1.1)), ('goldl', S('#FFB31A'), .25, dict(metal=.4, emit=1.2)), ('greenb', S('#12A35A'), .4, dict(emit=.55)), ('goldb', S('#FFB31A'), .3, dict(metal=.4, emit=.75))): M[n_] = mat(n_, c, r, **kw)
CON, WHITE, DARK, WOOD = S('#C9C2B2'), S('#EFEBDD'), S('#6E6A60'), S('#6A3D20')
def raft(k, w, d, z=.34):                                        # a floor of white floats, one metre each
    for i in range(int(round(d))):
        for j in range(int(round(w))): x, y = -d / 2 + i + .5, -w / 2 + j + .5; k.box((x - .485, y - .485, -.35), (x + .485, y + .485, z), 'float', (1, 1, 1))
def pane(k, a, b, q, lit=.72): k.box(a, b, 'pane', (q.uniform(.45, 1.0) if q.random() < lit else .03, q.random(), 0))
def office(kind, seed, home):
    q = random.Random(seed); k = Mesh(); z0 = .34
    if kind == 0:                                                # concrete, a deep grid that keeps the sun out
        W, D, H, F_, B_ = 6.8, 5.0, 3.1, 2, 6; T_ = z0 + H * F_
        k.box((-D / 2, -W / 2, z0), (D / 2 - .7, W / 2, T_), 'conc', CON)
        for f in range(F_):
            for b in range(B_): y0 = -W / 2 + b * W / B_; pane(k, (D / 2 - .70, y0 + .10, z0 + f * H + .45), (D / 2 - .62, y0 + W / B_ - .10, z0 + f * H + 2.65), q)
        for f in range(F_ + 1): k.box((D / 2 - .8, -W / 2 - .12, z0 + f * H - .16), (D / 2 + .22, W / 2 + .12, z0 + f * H + .16), 'conc', WHITE)
        for b in range(B_ + 1): y = -W / 2 + b * W / B_; k.box((D / 2 - .8, y - .09, z0), (D / 2 + .16, y + .09, T_), 'conc', WHITE)
        k.box((-D / 2 - .1, -W / 2 - .12, T_), (D / 2 + .22, W / 2 + .12, T_ + .42), 'conc', CON); k.box((-1.2, .6, T_ + .42), (.9, 2.8, T_ + 1.9), 'conc', CON); top = T_ + .42
    elif kind == 1:                                              # brick with white bands
        W, D, H, F_ = 6.4, 4.8, 3.0, 2; T_ = z0 + H * F_; k.box((-D / 2, -W / 2, z0), (D / 2, W / 2, T_), 'brick', (1, 1, 1))
        for f in range(F_ + 1): k.box((-D / 2 - .1, -W / 2 - .1, z0 + f * H - .14), (D / 2 + .1, W / 2 + .1, z0 + f * H + .14), 'conc', WHITE)
        for f in range(F_):
            for y in (-2.25, -.75, .75, 2.25):
                if f == 0 and abs(y) < 1: continue
                k.box((D / 2 - .05, y - .62, z0 + f * H + .72), (D / 2 + .07, y + .62, z0 + f * H + 2.38), 'conc', WHITE); pane(k, (D / 2, y - .50, z0 + f * H + .84), (D / 2 + .09, y + .50, z0 + f * H + 2.26), q)
            for x in (-1.3, .4): pane(k, (x - .5, -W / 2 - .06, z0 + f * H + .84), (x + .5, -W / 2, z0 + f * H + 2.26), q); pane(k, (x - .5, W / 2, z0 + f * H + .84), (x + .5, W / 2 + .06, z0 + f * H + 2.26), q)
        pane(k, (D / 2, -.85, z0 + .1), (D / 2 + .08, .85, z0 + 2.3), q, 1.0); k.box((D / 2, -1.5, z0 + 2.45), (D / 2 + 1.3, 1.5, z0 + 2.62), 'conc', WHITE); [k.box((D / 2 + 1.05, s * 1.3 - .08, z0), (D / 2 + 1.21, s * 1.3 + .08, z0 + 2.45), 'conc', WHITE) for s in (-1, 1)]; k.box((-D / 2 - .1, -W / 2 - .1, T_), (D / 2 + .1, W / 2 + .1, T_ + .55), 'brick', (1, 1, 1)); top = T_ + .55
    elif kind == 2:                                              # a forest rest house: veranda, green tiled roof
        W, D, H = 7.2, 4.6, 3.2; k.box((-D / 2, -W / 2 + .3, z0), (D / 2 - 1.3, W / 2 - .3, z0 + H), 'conc', WHITE); k.box((-D / 2 - .1, -W / 2, z0), (D / 2 + .1, W / 2, z0 + .30), 'conc', CON)
        for y in (-2.6, -1.3, 1.3, 2.6): pane(k, (D / 2 - 1.32, y - .42, z0 + 1.0), (D / 2 - 1.24, y + .42, z0 + 2.4), q, .9)
        k.box((D / 2 - 1.32, -.52, z0 + .3), (D / 2 - 1.22, .52, z0 + 2.5), 'plain', WOOD)
        for i in range(6): y = -W / 2 + .25 + i * (W - .5) / 5; k.box((D / 2 - .14, y - .10, z0 + .3), (D / 2 + .06, y + .10, z0 + H - .25), 'plain', WHITE)
        x0, x1, y0, y1, e, zr = -D / 2 - .5, D / 2 + .5, -W / 2 - .5, W / 2 + .5, z0 + H - .28, z0 + H + 2.0; i = len(k.v); k.v += [(x0, y0, e), (x1, y0, e), (x1, y1, e), (x0, y1, e), (0, y0 + 1.7, zr), (0, y1 - 1.7, zr), (x0, y0, e - .14), (x1, y0, e - .14), (x1, y1, e - .14), (x0, y1, e - .14)]; k.c += [(1, 1, 1)] * 10
        for f in ((1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5), (0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (3, 9, 6, 0), (6, 9, 8, 7)): k.f.append(tuple(i + a for a in f)); k.m.append('roof')
        top = zr
    else:                                                        # three floors, long horizontal blades, a round stair tower
        W, D, H, F_ = 5.8, 4.8, 2.7, 3; T_ = z0 + H * F_; k.box((-D / 2, -W / 2, z0), (D / 2 - .35, W / 2, T_), 'conc', CON)
        for f in range(F_):
            for b in range(4): y0 = -W / 2 + .15 + b * (W - 1.8) / 4; pane(k, (D / 2 - .36, y0 + .04, z0 + f * H + .5), (D / 2 - .28, y0 + (W - 1.8) / 4 - .04, z0 + f * H + 2.3), q)
            for z in (0, .62, 1.24, 1.86): k.box((D / 2 - .35, -W / 2, z0 + f * H + .42 + z), (D / 2 + .10, W / 2 - 1.5, z0 + f * H + .49 + z), 'conc', WHITE)
        for f in range(F_ + 1): k.box((-D / 2 - .08, -W / 2 - .08, z0 + f * H - .13), (D / 2 + .12, W / 2 + .08, z0 + f * H + .13), 'conc', WHITE)
        k.lathe([(.95, z0), (.95, T_ + 1.0), (.85, T_ + 1.1), (.01, T_ + 1.1)], 28, 'conc', (D / 2 - .5, W / 2 - .75, 0), CON); [pane(k, (D / 2 + .36, W / 2 - .95, z0 + .5 + 1.25 * j), (D / 2 + .47, W / 2 - .55, z0 + 1.45 + 1.25 * j), q, 1.0) for j in range(6)]; top = T_ + 1.1
    raft(k, W + 2.2, D + 3.0); o = k.build(f'Office {kind}', home, bevel=.02); return o.data, (W, D, top)
def golden(home, seed=5):
    """the fifteenth: five floors, upright blades, gold"""
    q = random.Random(seed); k = Mesh(); z0, W, D, H, F_, B_ = .34, 8.4, 6.0, 2.35, 5, 9; T_ = z0 + H * F_; k.box((-D / 2, -W / 2, z0), (D / 2 - .6, W / 2, T_), 'goldw', (1, 1, 1))
    for f in range(F_):
        for b in range(B_):
            y0 = -W / 2 + b * W / B_
            if f == 0 and b in (3, 4, 5): continue
            pane(k, (D / 2 - .60, y0 + .08, z0 + f * H + .35), (D / 2 - .52, y0 + W / B_ - .08, z0 + f * H + 2.1), q, .92)
        for s in (-1, 1): [pane(k, (x - .62, *((-W / 2 - .05, z0 + f * H + .5) if s < 0 else (W / 2, z0 + f * H + .5))), (x + .62, *((-W / 2, z0 + f * H + 1.95) if s < 0 else (W / 2 + .05, z0 + f * H + 1.95))), q, .9) for x in (-1.9, -.3, 1.3)]
    for f in range(F_ + 1): k.box((-D / 2 - .1, -W / 2 - .12, z0 + f * H - .30), (D / 2 + .06, W / 2 + .12, z0 + f * H + .22), 'goldw', (1, 1, 1))
    for b in range(B_ + 1):
        if b in (4, 5): z1 = z0 + H
        else: z1 = z0
        y = -W / 2 + b * W / B_; k.box((D / 2 - .7, y - .15, z1), (D / 2 + .34, y + .15, T_ + .43), 'goldw', (1, 1, 1))
    pane(k, (D / 2 - .58, -1.3, z0 + .05), (D / 2 - .5, 1.3, z0 + 2.1), q, 1.0); k.box((D / 2 - .6, -2.1, z0 + H - .12), (D / 2 + 1.7, 2.1, z0 + H + .12), 'goldw', (1, 1, 1)); [k.tube([Vector((D / 2 + 1.4, s * 1.8, z0)), Vector((D / 2 + 1.4, s * 1.8, z0 + H))], [.11, .11], 12, 'goldw', (1, 1, 1)) for s in (-1, 1)]; k.box((-D / 2 - .1, -W / 2 - .12, T_), (D / 2 + .3, W / 2 + .12, T_ + .5), 'goldw', (1, 1, 1)); raft(k, W + 3.0, D + 5.0); o = k.build('Golden office', home, bevel=.02); return o, T_ + .5
def letters(s, size, m, at, home, parent, depth=.05, rot=(math.pi / 2, 0, math.pi / 2), align='CENTER', bev=.0, follow=None):
    """follow(y, z) = how far the paper behind the word stands forward there: the word is bent with it (a flat wide word sinks into a curved sheet)"""
    font = bpy.data.fonts.load(os.path.join(HERE, 'Poppins-Bold.ttf'), check_existing=True); cu = bpy.data.curves.new(s, 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.bevel_depth = bev; cu.align_x = align; cu.align_y = 'CENTER'; cu.font = font; cu.materials.append(M[m]); o = bpy.data.objects.new(s, cu); home.objects.link(o); o.rotation_euler = rot; o.location = at; o.parent = parent
    if follow:
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = s; bpy.data.objects.remove(o); o = bpy.data.objects.new(s, me); home.objects.link(o); o.rotation_euler = rot; o.location = at; o.parent = parent
        for v in me.vertices: v.co.z += follow(at[1] + v.co.x, at[2] + v.co.y) - at[0]
        me.update()
    return o
def bill(home, w=4.7, h=6.6):
    """a sheet of paper as high as a house, front = +x, its foot at z = 0. Returns the empty that carries it and the parts that move: the credit row (scale it), its seal, the twenty pieces of the total"""
    e = lib.empty('Bill', home); bow = lambda y, z: -.75 * (1 - (y / w) ** 2) * .9 + .30 * max(0, z / (2 * h) - .5) ** 2 * 4; ny, nz = 40, 50; zc = h
    def sheet(name, y0, y1, z0, z1, m, off): k = Mesh(); Y, Z_ = np.linspace(y0, y1, ny), np.linspace(z0, z1, nz); k.grid([[Vector((bow(y, z) + off, y, z)) for y in Y] for z in Z_], m); o = k.build(name, home, shade=True); o.parent = e; return o
    sheet('Paper', -w, w, 0, 2 * h, 'paperw', 0.0); b = sheet('Paper back', -w, w, 0, 2 * h, 'paperw', -.10); b.data.flip_normals(); sheet('Bill head', -w, w, 2 * h - 2.5, 2 * h, 'headg', .03)
    letters('BIJLI BILL', 1.95, 'letter', (0, 0, 2 * h - 1.28), home, e, .05, follow=lambda y, z: bow(y, z) + .10)
    def row(z, a, b_, m='ink', t=.17, name='Row'): o = sheet(name, a, b_, z - t, z + t, m, .03); return o
    for z, a, b_, c, d in ((2 * h - 3.55, -4.0, -.9, 2.2, 4.0), (2 * h - 4.55, -4.0, -1.7, 2.6, 4.0), (2 * h - 5.55, -4.0, -.4, 1.9, 4.0)): row(z, a, b_); row(z, c, d)
    cr = lib.empty('Credit', home, (0, 0, 4.55), e); k = Mesh(); W_, H_, rr = 4.35, 1.18, .42; pts = []
    for cx, cy, a0 in ((W_ - rr, H_ - rr, 0), (-W_ + rr, H_ - rr, 90), (-W_ + rr, -H_ + rr, 180), (W_ - rr, -H_ + rr, 270)): pts += [(cx + rr * math.cos(math.radians(a0 + 90 * i / 8)), cy + rr * math.sin(math.radians(a0 + 90 * i / 8))) for i in range(9)]
    n = len(pts); k.v = [(.34, y, z) for y, z in pts] + [(.02, y, z) for y, z in pts]; k.f = [tuple(range(n))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]; k.m = ['greenb'] * (n + 1); o = k.build('Credit box', home, bevel=.03); o.parent = cr; letters('SOLAR CREDIT', 1.36, 'letter', (.42, .0, .34), home, cr, .04); letters('Dhanas Lake se', .84, 'letter', (.42, .0, -.66), home, cr, .03)
    tot = [sheet(f'Total {i}', -4.0 + 8.0 * i / 20, -4.0 + 8.0 * (i + 1) / 20, 1.59, 2.31, 'inkd', .04) for i in range(20)]; row(2.75, -4.2, 4.2, 'inkd', .04, 'Line')
    seal = lib.empty('Seal', home, (1.0, 3.55, 6.45), e); k = Mesh(); k.lathe([(.01, -.16), (1.02, -.16), (1.12, -.06), (1.12, .06), (1.02, .16), (.86, .16), (.82, .10), (.01, .10)], 64, 'goldb'); o = k.build('Seal disc', home); o.rotation_euler = (0, math.pi / 2, 0); o.parent = seal; k = Mesh(); P = [Vector((.24, -.46, .0)), Vector((.24, -.12, -.36)), Vector((.24, .52, .42))]; k.tube(P, [.13] * 3, 16, 'letter'); [k.ball(p, .13, 'letter', 16, 10) for p in P]; o = k.build('Seal tick', home, shade=True); o.parent = seal
    k = Mesh(); raft(k, 11, 6); o = k.build('Bill raft', home, bevel=.02); o.parent = e; return e, cr, seal, tot
def small_bill(home, name, at, s=1.0):
    """a little bill with a tick that hangs over a building, for the last picture"""
    e = lib.empty(name, home, at); k = Mesh(); k.box((-.04, -.95, 0), (.04, .95, 2.5), 'paperw'); k.box((-.06, -.95, 1.95), (.07, .95, 2.5), 'headg'); [k.box((-.05, -.70, z - .05), (.06, b, z + .05), 'ink') for z, b in ((1.62, .5), (1.32, .1))]; o = k.build(name + ' sheet', home, bevel=.02); o.parent = e; k = Mesh(); k.lathe([(.01, .05), (.56, .05), (.56, .14), (.01, .14)], 40, 'greenb'); o = k.build(name + ' seal', home); o.rotation_euler = (0, math.pi / 2, 0); o.location = (0, .18, .62); o.parent = e; k = Mesh(); P = [Vector((.20, -.24 + .18, .62)), Vector((.20, -.06 + .18, .42)), Vector((.20, .28 + .18, .86))]; k.tube(P, [.075] * 3, 12, 'letter'); [k.ball(p, .075, 'letter', 12, 8) for p in P]; o = k.build(name + ' tick', home, shade=True); o.parent = e; e.scale = (s,) * 3; return e
