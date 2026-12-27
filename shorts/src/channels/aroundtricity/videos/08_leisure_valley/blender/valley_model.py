"""The corridor of Leisure Valley as a model on a studio table: a slab of land with its soil layers, the valley, the city with its sector roads, gardens, hills behind it. 1 unit = 100 m, +y = up the valley.
Everything has a time to leave (tout) and a time to come back (tin), so the city can go and return in a wave. Illustration: the valley is drawn deeper than it is, houses and trees are invented (make_valley.py)."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector
import lib, kit, parts
from lib import Mesh, M, mat, srgb, lerp, clamp, smooth, TAU
from kit import NG, S, mesh_from, grid_faces, modifier, mesh_points, fbm, vn, sm, mixc
from parts import vattr, sattr, mix, tree_mesh, shrub_mesh, node_mat, leaf_material, wall_material
HERE = os.path.dirname(os.path.abspath(__file__)); D = np.load(os.path.join(HERE, 'valley.npz')); X0, X1, Y0, Y1, BASE = -16.5, 16.5, -41.5, 46.5, -4.3; AXIS, CHAN = D['axis'], D['chan']; MID = 1140.0
GX, GY, GZ, GU, GC = [D[k].astype(float) for k in ('gx', 'gy', 'gz', 'gu', 'gc')]
def sample(A, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); i = np.clip(np.searchsorted(GX, x) - 1, 0, len(GX) - 2); j = np.clip(np.searchsorted(GY, y) - 1, 0, len(GY) - 2); u, v = np.clip((x - GX[i]) / (GX[i + 1] - GX[i]), 0, 1), np.clip((y - GY[j]) / (GY[j + 1] - GY[j]), 0, 1)
    return (A[j, i] * (1 - u) + A[j, i + 1] * u) * (1 - v) + (A[j + 1, i] * (1 - u) + A[j + 1, i + 1] * u) * v
DEEPEST = -float(GZ.min()); DK = DEEPEST / 1.65; BANK = DK ** -.65                    # the lowest point of the land and its share of v1 (1.65 units): everything that belongs to the depth follows it. BANK: a gentle valley still shows some bare earth in its steepest banks
height = lambda x, y: sample(GZ, x, y); inval = lambda x, y: sample(GU, x, y)
_o = np.argsort(AXIS[:, 1]); axis_x = lambda y: np.interp(y, AXIS[_o, 1], AXIS[_o, 0])

# ------------------------------------------------------------------ leaving and coming back
def clamp01(g, x): return g.m('MINIMUM', g.m('MAXIMUM', x, 0.0), 1.0)
def city_k(g, out=11.0, back=15.0):                              # 1 = there, 0 = gone; a small hop before it goes, a soft overshoot when it comes back
    F = g.frame(); a = clamp01(g, g.m('DIVIDE', g.m('SUBTRACT', F, g.attr('tout')), out)); hop = g.m('MULTIPLY', .22, g.m('SINE', g.m('MULTIPLY', g.m('MINIMUM', g.m('DIVIDE', a, .42), 1.0), math.pi))); ko = g.m('MULTIPLY', g.m('ADD', 1.0, hop), g.m('SUBTRACT', 1.0, g.step(a, .30, 1.0)))
    u = clamp01(g, g.m('DIVIDE', g.m('SUBTRACT', F, g.attr('tin')), back)); ki = g.m('SUBTRACT', 1.0, g.m('MULTIPLY', g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', u, -5.2)), g.m('COSINE', g.m('MULTIPLY', u, 6.4))), g.m('SUBTRACT', 1.0, u)))
    e = g.m('LESS_THAN', F, MID); return g.m('ADD', g.m('MULTIPLY', ko, e), g.m('MULTIPLY', ki, g.m('SUBTRACT', 1.0, e)))
def open_k(g): F = g.frame(); e = g.m('LESS_THAN', F, MID); a = g.step(F, g.m('ADD', g.attr('tout'), 3.0), g.m('ADD', g.attr('tout'), 15.0)); b = g.m('MAXIMUM', g.m('LESS_THAN', g.attr('tin'), 0.0), g.m('SUBTRACT', 1.0, g.step(F, g.m('SUBTRACT', g.attr('tin'), 6.0), g.m('ADD', g.attr('tin'), 3.0)))); return g.m('ADD', g.m('MULTIPLY', a, e), g.m('MULTIPLY', b, g.m('SUBTRACT', 1.0, e)))
_G = {}
def standing(coll, kind='city', flat=False, sway=0.0):            # instances of a collection on points that carry rz, scl (vector), pick, tout, tin
    n = f'{coll.name} {kind}'
    if n in _G: return _G[n]
    g = _G[n] = NG(n); k = city_k(g) if kind == 'city' else open_k(g) if kind == 'open' else 1.0; ci = g.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; src = g.i.outputs[0]
    if kind != 'still': de = g.n('GeometryNodeDeleteGeometry', domain='POINT'); g.L.new(src, de.inputs['Geometry']); g.L.new(g.cmp('LESS_THAN', k, .004), de.inputs['Selection']); src = de.outputs[0]
    ip = g.n('GeometryNodeInstanceOnPoints'); g.L.new(src, ip.inputs['Points']); g.L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; fi = g.n('FunctionNodeFloatToInt'); g.L.new(g.attr('pick'), fi.inputs[0]); g.L.new(fi.outputs[0], ip.inputs['Instance Index'])
    e = g.n('FunctionNodeEulerToRotation'); rz = g.attr('rz')
    if sway: F = g.frame(); g.L.new(g.xyz(g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', F, .13), g.m('MULTIPLY', rz, 9.0))), sway), g.m('MULTIPLY', g.m('SINE', g.m('ADD', g.m('MULTIPLY', F, .10), g.m('MULTIPLY', rz, 17.0))), sway), rz), e.inputs[0])
    else: g.L.new(g.xyz(0.0, 0.0, rz), e.inputs[0])
    g.L.new(e.outputs[0], ip.inputs['Rotation']); s = g.attr('scl', 'FLOAT_VECTOR')
    if kind != 'still': x, y, z = g.sep(s); w = g.m('ADD', .35, g.m('MULTIPLY', .65, g.m('MINIMUM', k, 1.0))) if flat else k; s = g.xyz(g.m('MULTIPLY', x, w), g.m('MULTIPLY', y, w), g.m('MULTIPLY', z, k))
    g.L.new(s, ip.inputs['Scale']); g.L.new(ip.outputs[0], g.o.inputs[0]); return g
def stand(name, home, coll, P, rz, scl, pick, tout, tin, kind='city', flat=False, sway=0.0):
    n = len(P); scl = np.asarray(scl, float); scl = np.repeat(scl[:, None], 3, 1) if scl.ndim == 1 else scl; o = mesh_points(name, np.asarray(P, float), home, {'rz': rz, 'pick': pick, 'tout': np.broadcast_to(tout, (n,)), 'tin': np.broadcast_to(tin, (n,))}, {'scl': scl}); modifier(o, standing(coll, kind, flat, sway), 'Stand'); return o
def sinking():                                                    # a merged mesh whose parts sink into the ground: position = base + (position - base) * k
    if 'sink' not in _G:
        g = _G['sink'] = NG('Sink'); k = city_k(g); p = g.n('GeometryNodeInputPosition').outputs[0]; x, y, z = g.sep(p); b = g.attr('base'); low = g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.m('MINIMUM', k, 1.0)), g.attr('drop')); nz = g.m('SUBTRACT', g.m('ADD', b, g.m('MULTIPLY', g.m('SUBTRACT', z, b), k)), low); sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(x, y, nz), sp.inputs['Position'])
        de = g.n('GeometryNodeDeleteGeometry', domain='POINT'); g.L.new(sp.outputs[0], de.inputs['Geometry']); g.L.new(g.cmp('LESS_THAN', k, .004), de.inputs['Selection']); g.L.new(de.outputs[0], g.o.inputs[0])
    return _G['sink']

# ------------------------------------------------------------------ materials
FRAME = []                                                        # shader values that hold the current frame, the front of the parkland's light and so on: (socket, function of the frame)
def value(g, name, v=0.0): x = g.n('ShaderNodeValue'); x.name = x.label = name; x.outputs[0].default_value = v; return x.outputs[0]
def soil_colours(g, h):                                          # h = depth below the plain in units, positive downwards
    r = g.n('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'LINEAR'; e = r.color_ramp.elements; T = 4.6; L = [(0.0, '#33241A'), (.05, '#4A3323'), (.07, '#7E5233'), (.25, '#8E5E3A'), (.27, '#DDC298'), (.40, '#D2B283'), (.425, '#BE6F3E'), (.92, '#B4653A'), (.94, '#CF925C'), (1.00, '#C88954'), (1.02, '#B0603A'), (1.48, '#A95A34'), (1.52, '#9C8A6E'), (1.84, '#B09B7B'), (1.88, '#8B4A2F'), (2.60, '#7C3F2A'), (2.64, '#CDA573'), (2.86, '#C39A68'), (2.90, '#5F3A28'), (3.6, '#4B2E22'), (4.6, '#38241B')]
    e[0].position, e[0].color = L[0][0] / T, (*srgb(L[0][1]), 1); e[1].position, e[1].color = L[-1][0] / T, (*srgb(L[-1][1]), 1)
    for p, c in L[1:-1]: q = e.new(p / T); q.color = (*srgb(c), 1)
    g.L.new(g.m('DIVIDE', h, T), r.inputs[0]); return r.outputs[0]
def materials():
    M.update({'house': None, 'bark': mat('Bark', (1, 1, 1), .9, attr=True), 'petal': mat('Petals', (1, 1, 1), .55, attr=True, translucent=.25), 'stone': mat('Pebbles', (1, 1, 1), .8, .25, 9.0, .3, attr=True), 'deck': mat('Bridge concrete', S('#CFC7B4'), .8, .12, 5.0), 'median': mat('Median', S('#6FA556'), .95, .25, 6.0), 'table': mat('Table', S('#0D3B44'), .62, .06, .35), 'roofm': mat('Large roofs', (1, 1, 1), .75, .10, 4.0, attr=True), 'hill': None, 'grass': mat('Grass blades', (1, 1, 1), .8, attr=True, translucent=.35), 'ivory': mat('Ivory', S('#FBF3DF'), .42, coat=.25), 'ink': mat('Ink', S('#0A2A31'), .5), 'steel': mat('Pin', S('#E9DFC6'), .30, metal=.6)}); M['leaf'] = leaf_material('Model leaves', translucent=.28, rough=.6)
    m, g, b, o = node_mat('House plaster'); c = sattr(g, 'Col')[0]; r = g.n('ShaderNodeObjectInfo').outputs['Random']; h = g.n('ShaderNodeHueSaturation', {'Color': c}); g.put(h.inputs['Hue'], g.m('ADD', .492, g.m('MULTIPLY', g.m('FRACT', g.m('MULTIPLY', r, 5.7)), .016))); g.L.new(g.v('SCALE', h.outputs[0], g.m('ADD', .84, g.m('MULTIPLY', r, .22))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; M['house'] = m
    m, g, b, o = node_mat('Wooded hills'); c = sattr(g, 'Col')[0]; P = g.n('ShaderNodeTexCoord').outputs['Object']; n = g.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 3.4, 'Detail': 9.0, 'Roughness': .68}).outputs[0]; dn = g.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 2.1, 'Detail': 3.0}).outputs[1]; vo = g.n('ShaderNodeTexVoronoi', {'Vector': g.v('ADD', P, g.v('SCALE', dn, .55)), 'Scale': 4.6}); g.L.new(g.v('SCALE', c, g.m('ADD', g.m('SUBTRACT', 1.06, g.m('MULTIPLY', vo.outputs[0], .22)), g.m('MULTIPLY', g.m('SUBTRACT', n, .5), .95))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1; bp = g.n('ShaderNodeBump', {'Strength': .7, 'Distance': .14, 'Height': g.m('ADD', g.m('MULTIPLY', g.m('SUBTRACT', 1.0, vo.outputs[0]), .35), n)}); g.L.new(bp.outputs[0], b.inputs['Normal']); M['hill'] = m
    m, g, b, o = node_mat('Asphalt'); t = g.n('ShaderNodeTexNoise', {'Vector': g.n('ShaderNodeTexCoord').outputs['Object'], 'Scale': 7.0, 'Detail': 6.0}); g.L.new(g.v('SCALE', tuple(S('#59646A')), g.m('ADD', .80, g.m('MULTIPLY', t.outputs[0], .4))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; M['road'] = m
    M['wall'] = wall_material('Large walls', (.16, .84, .24, .80))
    # the cut land: colour from the depth (straight, slightly wavy layers), darker and damp right under the surface
    m, g, b, o = node_mat('Soil layers'); P = g.n('ShaderNodeTexCoord').outputs['Object']; x, y, z = g.sep(P); wob = sattr(g, 'wob')[2]; dep = sattr(g, 'dep')[2]; n1 = g.n('ShaderNodeTexNoise', {'Vector': g.v('MULTIPLY', P, (1.6, 1.6, 11.0)), 'Scale': 1.0, 'Detail': 8.0, 'Roughness': .62}).outputs[0]; n2 = g.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 9.0, 'Detail': 7.0, 'Roughness': .6}).outputs[0]; n3 = g.n('ShaderNodeTexVoronoi', {'Vector': g.v('MULTIPLY', P, (1.0, 1.0, 1.5)), 'Scale': 10.0}).outputs[0]
    h = g.m('ADD', g.m('SUBTRACT', wob, z), g.m('MULTIPLY', g.m('SUBTRACT', n1, .5), .16)); c = soil_colours(g, g.m('MAXIMUM', h, .0)); c = g.v('SCALE', c, g.m('ADD', .70, g.m('MULTIPLY', n2, .62))); c = mix(g, g.m('MULTIPLY', g.m('SUBTRACT', 1.0, g.step(dep, .05, .15)), .92), c, S('#35251A')); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92
    bp = g.n('ShaderNodeBump', {'Strength': .75, 'Distance': .06, 'Height': g.m('ADD', g.m('MULTIPLY', n1, 1.0), g.m('ADD', g.m('MULTIPLY', n2, .8), g.m('MULTIPLY', g.m('SUBTRACT', 1.0, n3), .35)))}); g.L.new(bp.outputs[0], b.inputs['Normal']); M['soil'] = m
def ground_material(im_city, im_nature):                         # two pictures of the ground; which one is seen depends on the wave. The parkland can light up from the top down
    m, g, b, o = node_mat('Ground'); P = g.n('ShaderNodeTexCoord').outputs['Object']; x, y, z = g.sep(P); uv = g.xyz(g.m('DIVIDE', g.m('SUBTRACT', x, X0), X1 - X0), g.m('DIVIDE', g.m('SUBTRACT', y, Y0), Y1 - Y0), 0.0)
    def pic(f): i = bpy.data.images.load(os.path.join(HERE, f), check_existing=True); i.pack(); t = g.n('ShaderNodeTexImage', {'Vector': uv}); t.image = i; t.extension = 'EXTEND'; t.interpolation = 'Cubic'; return t.outputs[0]
    F = value(g, 'Frame', 720.0); FRAME.append((F, lambda f: float(f))); to, ti = sattr(g, 'tout')[2], sattr(g, 'tin')[2]; early = g.m('LESS_THAN', F, MID); st = g.m('ADD', g.m('MULTIPLY', early, g.m('SUBTRACT', 1.0, g.step(F, to, g.m('ADD', to, 7.0)))), g.m('MULTIPLY', g.m('SUBTRACT', 1.0, early), g.step(F, ti, g.m('ADD', ti, 9.0))))
    n = g.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 16.0, 'Detail': 7.0, 'Roughness': .62}).outputs[0]; n5 = g.n('ShaderNodeTexNoise', {'Vector': P, 'Scale': 60.0, 'Detail': 4.0}).outputs[0]; bank = g.m('MULTIPLY', g.step(g.m('ADD', sattr(g, 'slp')[2], g.m('MULTIPLY', g.m('SUBTRACT', n, .5), .9)), .50, .86), .90); soil = g.v('SCALE', soil_colours(g, g.m('MAXIMUM', g.m('ADD', g.m('SUBTRACT', sattr(g, 'wob')[2], z), g.m('MULTIPLY', g.m('SUBTRACT', n, .5), .10)), 0.0)), 1.12); c = mix(g, st, mix(g, bank, pic(im_nature), soil), pic(im_city)); c = g.v('SCALE', c, g.m('ADD', .70, g.m('ADD', g.m('MULTIPLY', n, .34), g.m('MULTIPLY', n5, .28))))
    u = sattr(g, 'gu')[2]; belt = value(g, 'Belt front', 60.0); BELT['front'] = belt; inside = g.m('SUBTRACT', 1.0, g.step(u, .86, 1.12)); lit = g.m('MULTIPLY', inside, g.step(y, belt, g.m('ADD', belt, 1.6))); amt = value(g, 'Belt light', 0.0); BELT['light'] = amt; c = mix(g, g.m('MULTIPLY', lit, g.m('MULTIPLY', amt, .55)), c, S('#46D67F')); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .2
    # a thin golden line of light runs with the wave
    q = lambda t: (lambda d: g.m('EXPONENT', g.m('MULTIPLY', g.m('MULTIPLY', d, d), -.10)))(g.m('SUBTRACT', F, g.m('ADD', t, 4.0))); e = g.m('ADD', g.m('MULTIPLY', early, q(to)), g.m('MULTIPLY', g.m('SUBTRACT', 1.0, early), g.m('MULTIPLY', q(ti), .55))); em = mix(g, g.m('MINIMUM', g.m('MULTIPLY', lit, amt), 1.0), S('#FFC14A'), S('#35E487')); g.L.new(em, b.inputs['Emission Color']); g.L.new(g.m('ADD', g.m('MULTIPLY', e, 1.35), g.m('MULTIPLY', g.m('MULTIPLY', lit, amt), .16)), b.inputs['Emission Strength'])
    bp = g.n('ShaderNodeBump', {'Strength': .55, 'Distance': .035, 'Height': g.m('ADD', n, g.m('MULTIPLY', n5, .6))}); g.L.new(bp.outputs[0], b.inputs['Normal']); M['ground'] = m; return m
BELT = {}

# ------------------------------------------------------------------ the slab
def slab(home, tout, tin):
    XX, YY = np.meshgrid(GX, GY); sl = np.hypot(np.gradient(GZ, GX, axis=1), np.gradient(GZ, GY, axis=0)); f = grid_faces(len(GY), len(GX)); q = (XX.ravel(), YY.ravel()); o = mesh_from('Ground', np.stack([*q, GZ.ravel()], -1), f, home, 'ground', attrs={'tout': tout(*q), 'tin': tin(*q), 'gu': GU.ravel(), 'wob': wobble(*q), 'slp': sl.ravel() * BANK}); walls(home, GX, GY, GZ); return o
def wobble(x, y): return .20 * (fbm(np.asarray(x) * .13 + 3, np.asarray(y) * .13, 301, 3) - .5) * 2 + .06 * (fbm(np.asarray(x) * 1.3, np.asarray(y) * 1.3, 302, 3) - .5)
def relief(s, h): return .055 * (fbm(s * .9, h * 7.0, 305, 4) - .5) * 2 + .035 * (fbm(s * 5.0, h * 9.0, 306, 3) - .5) * 2 + .03 * np.where((h > .27) & (h < .425), -1, 1) + .025 * np.where((h > 1.5) & (h < 1.86), 1, 0)
def walls(home, gx, gy, gz, rows=96, sides='FBLR'):
    v = np.linspace(0, 1, rows) ** 1.25
    for sd in sides:
        s, top, fx, fy, n = {'F': (gx, gz[0], gx, 0 * gx + Y0, (0, -1)), 'B': (gx[::-1], gz[-1][::-1], gx[::-1], 0 * gx + gy[-1], (0, 1)), 'L': (gy[::-1], gz[::-1, 0], 0 * gy + gx[0], gy[::-1], (-1, 0)), 'R': (gy, gz[:, -1], 0 * gy + gx[-1], gy, (1, 0))}[sd]; st = 1 if sd == 'F' else 3; ix = np.unique(np.r_[np.arange(0, len(s), st), len(s) - 1]); s, top, fx, fy = s[ix], top[ix], fx[ix], fy[ix]; w = wobble(fx, fy); z = top[None] + (BASE - top[None]) * v[:, None]; h = w[None] - z; r = relief(s[None] + 0 * z, h) * sm((top[None] - z) / .12) * (1 - sm((v[:, None] - .96) / .04)); V = np.stack([fx[None] + n[0] * r, fy[None] + n[1] * r, z], -1).reshape(-1, 3)
        mesh_from(f'Cut {sd}', V, grid_faces(rows, len(s), True), home, 'soil', attrs={'wob': np.broadcast_to(w, z.shape).ravel(), 'dep': (top[None] - z).ravel()})
def table(home, z=BASE, r=420): mesh_from('Table', [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)], [(0, 1, 2, 3)], home, 'table', shade=False)
def ridged(x, y, seed, o=5):                                      # sharp crests, soft gullies: 0..1
    t = k = 0.0; a = 1.0; w = 1.0
    for i in range(o): n = (1 - np.abs(2 * vn(x * 2.03 ** i + 11.7 * i, y * 2.03 ** i - 5.3 * i, seed + 17 * i) - 1)) ** 2; t = t + a * n * w; k += a; w = np.clip(n * 1.6, 0, 1); a *= .5
    return t / k
def hills(home, up=-999.0, trees=None):                                       # wooded foothills behind the slab, a height field; they rise one row after the other from the frame "up"
    x, y = np.linspace(-135, 135, 1100), 47.4 + 76 * np.linspace(0, 1, 330) ** 1.25; X, Y = np.meshgrid(x, y); wx, wy = X + 9 * (fbm(X * .05, Y * .05, 421, 3) - .5), Y + 9 * (fbm(X * .05, Y * .05, 422, 3) - .5); R_ = ridged(wx * .050, wy * .085, 430, 6); R_ = R_ / (1 + .55 * np.maximum(0, R_ - .45)); big = fbm(X * .030, Y * .05, 440, 3); E = np.interp(Y, [47, 50, 56, 66, 80, 98, 124], [0, .7, 2.8, 5.2, 7.6, 10.0, 12.0]); Z = E * (.18 + .95 * R_) * (.60 + .8 * big) + .10 * E ** .5 * (fbm(X * .9, Y * .9, 450, 4) - .5)
    gx, gy = np.gradient(Z, axis=1) / np.gradient(X, axis=1), np.gradient(Z, axis=0) / np.gradient(Y, axis=0); st = np.sqrt(gx ** 2 + gy ** 2); n = fbm(X * .55, Y * .55, 460, 4); c = mixc(S('#2B6644'), S('#649B54'), sm((n - .34) / .34)); c = mixc(c, S('#93AD62'), .40 * sm((R_ - .60) / .25)); c = mixc(c, S('#A58B63'), .30 * sm((st - 1.05) / .75) * sm((n - .50) / .2)); c = mixc(c, S('#4F8F88'), .55 * sm((Y - 58) / 45)); c = c * (.80 + .35 * np.clip(R_ * 1.3, 0, 1))[..., None]
    o = mesh_from('Foothills', np.stack([X, Y, BASE * (1 - sm((Y - 47.4) / 1.2)) * 0 + np.maximum(Z, 0) - .35 * (Y < 47.6)], -1).reshape(-1, 3), grid_faces(len(y), len(x)), home, 'hill', c.reshape(-1, 3), {'up': (up + (Y - 47.4) * .42 + .06 * np.abs(X)).ravel()}); g = NG('Rise'); F = g.frame(); u = clamp01(g, g.m('DIVIDE', g.m('SUBTRACT', F, g.attr('up')), 26.0)); k = g.m('SUBTRACT', 1.0, g.m('MULTIPLY', g.m('MULTIPLY', g.m('EXPONENT', g.m('MULTIPLY', u, -5.2)), g.m('COSINE', g.m('MULTIPLY', u, 6.4))), g.m('SUBTRACT', 1.0, u))); x_, y_, z_ = g.sep(g.n('GeometryNodeInputPosition').outputs[0]); sp = g.n('GeometryNodeSetPosition'); g.L.new(g.i.outputs[0], sp.inputs['Geometry']); g.L.new(g.xyz(x_, y_, g.m('ADD', g.m('MULTIPLY', z_, k), g.m('MULTIPLY', g.m('SUBTRACT', 1.0, k), BASE - 1.5))), sp.inputs['Position']); g.L.new(sp.outputs[0], g.o.inputs[0]); modifier(o, g, 'Rise')
    if trees: r = np.random.default_rng(44); n_ = 15000; k_ = 47.7 + 22 * r.uniform(0, 1, n_) ** 1.7; xs = r.uniform(-62, 62, n_); i, j = np.searchsorted(y, k_).clip(1, len(y) - 1), np.searchsorted(x, xs).clip(1, len(x) - 1); zz = np.maximum(Z, 0)[i, j]; ok = fbm(xs * .35, k_ * .35, 466, 3) > .40; n_ = int(ok.sum()); T_ = up + (k_ - 47.4) * .42 + .06 * np.abs(xs) + 10; stand('Trees on the hills', home, trees, np.c_[xs, k_, zz - .02][ok], r.uniform(0, TAU, n_), r.uniform(.8, 1.5, n_) * TS, r.integers(0, 4, n_), T_[ok], -999.0, 'open')
    x = np.linspace(-135, 135, 1500); v = np.linspace(0, 1, 40); w = wobble(x, 0 * x + 47.4); z = v[:, None] * BASE + 0 * x[None]; rl = relief(x[None] + 0 * z, w[None] - z) * sm(v[:, None] / .06); f = mesh_from('Cut of the foothills', np.stack([x[None] + 0 * z, 47.38 - rl, z], -1).reshape(-1, 3), grid_faces(40, len(x), True), home, 'soil', attrs={'wob': np.broadcast_to(w, z.shape).ravel(), 'dep': (-z).ravel(), 'up': np.broadcast_to(up + .06 * np.abs(x), z.shape).ravel()}); q = NG('Rise of the cut'); F = q.frame(); u = clamp01(q, q.m('DIVIDE', q.m('SUBTRACT', F, q.attr('up')), 26.0)); x_, y_, z_ = q.sep(q.n('GeometryNodeInputPosition').outputs[0]); sp = q.n('GeometryNodeSetPosition'); q.L.new(q.i.outputs[0], sp.inputs['Geometry']); q.L.new(q.xyz(x_, y_, q.m('ADD', z_, q.m('MULTIPLY', q.m('SUBTRACT', 1.0, q.m('SUBTRACT', 1.0, q.m('EXPONENT', q.m('MULTIPLY', u, -5.2)))), BASE * 1.35))), sp.inputs['Position']); q.L.new(sp.outputs[0], q.o.inputs[0]); modifier(f, q, 'Rise'); return o
AIR = {'amount': [], 'power': []}
def wrap(m): g = NG.__new__(NG); g.t, g.N, g.L = m.node_tree, m.node_tree.nodes, m.node_tree.links; return g
def far_haze(name, colour, y0, y1, most, side=100.0):             # the air between here and the far end of the set: colour of the sky at the horizon, by position, so it does not depend on the lens
    g = wrap(M[name]); o = g.N['Material Output']; s = o.inputs['Surface'].links[0].from_socket; x, y, z = g.sep(g.n('ShaderNodeNewGeometry').outputs['Position']); amt, pw = value(g, 'Air', 1.0), value(g, 'Air light', 1.0); AIR['amount'].append(amt); AIR['power'].append(pw); f = g.m('MULTIPLY', g.m('MULTIPLY', g.m('MAXIMUM', g.step(y, y0, y1), g.step(g.m('ABSOLUTE', x), side, side + 90.0)), most), amt); em = g.n('ShaderNodeEmission'); em.inputs[0].default_value = (*S(colour), 1); g.L.new(pw, em.inputs[1]); mx = g.n('ShaderNodeMixShader'); g.L.new(f, mx.inputs[0]); g.L.new(s, mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface'])
LOW = '#FFE3B6'                                                   # the sky at the horizon
def soft_sky(name, strength, top='#2A7F8F', mid='#93CFCB', cloud=.26):   # one even colour up to the horizon, so the far end of the table disappears in it; soft clouds higher up
    w = bpy.data.worlds.new(name); w.use_nodes = True; g = NG.__new__(NG); g.t, g.N, g.L = w.node_tree, w.node_tree.nodes, w.node_tree.links; d = g.n('ShaderNodeTexCoord').outputs['Generated']; x, y, z = g.sep(d); r = g.n('ShaderNodeValToRGB'); g.L.new(g.m('ADD', g.m('MULTIPLY', z, .5), .5), r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = .508, (*srgb(LOW), 1); e[1].position, e[1].color = .86, (*srgb(top), 1); q = e.new(.625); q.color = (*srgb(mid), 1)
    n = g.n('ShaderNodeTexNoise', {'Scale': 2.6, 'Detail': 9.0, 'Roughness': .56, 'Distortion': .25}); g.L.new(g.v('MULTIPLY', d, (1.0, 1.0, 2.8)), n.inputs['Vector']); f = g.m('MULTIPLY', g.m('MULTIPLY', g.step(n.outputs[0], .42, .68), g.step(z, .03, .20)), cloud); c = mix(g, f, r.outputs[0], (1.0, .985, .95)); bg = w.node_tree.nodes['Background']; g.L.new(c, bg.inputs[0]); bg.inputs[1].default_value = strength; return w
def studio(SC, name, strength=.95, glow=.35): SC.world = soft_sky(name, strength); far_haze('table', LOW, 46, 112, 1.0, 70); far_haze('hill', LOW, 52, 128, .80); return SC.world

# ------------------------------------------------------------------ roads, houses, trees, flowers
def city(home, tout, tin, tin_g, q=random.Random(4)):
    for nm, m, z, lift in (('road', 'road', .030, 1.0), ('median', 'median', .046, 1.0), ('inner', 'road', .024, 1.0)):
        v = D[nm + '_v']; x, y = v[:, 0], v[:, 1]; g = height(x, y); flat = np.maximum(g, -.06); V = np.stack([x, y, flat + z], 1); mesh_from(f'Sector roads {nm}', V, D[nm + '_f'], home, m, attrs={'tout': tout(x, y), 'tin': tin(x, y), 'base': V[:, 2], 'drop': np.where(g < -.12, 2.2, .16)}, shade=False); modifier(home.objects[f'Sector roads {nm}'], sinking(), 'Sink')
    r = D['rim']; a, b = r[:, 0], r[:, 1]; za, zb = np.maximum(height(a[:, 0], a[:, 1]), -.06) + .03, np.maximum(height(b[:, 0], b[:, 1]), -.06) + .03; V = np.stack([np.c_[a, za - .10], np.c_[b, zb - .10], np.c_[b, zb + .012], np.c_[a, za + .012]], 1).reshape(-1, 3); x, y = np.repeat(a[:, 0], 4), np.repeat(a[:, 1], 4); g = height(x, y); mesh_from('Road edges', V, np.arange(len(V)).reshape(-1, 4), home, 'deck', attrs={'tout': tout(x, y), 'tin': tin(x, y), 'base': V[:, 2], 'drop': np.where(g < -.12, 2.2, .16)}, shade=False); modifier(home.objects['Road edges'], sinking(), 'Sink')
    k = Mesh(); at = []                                           # piers under the bridges over the valley
    for (x, y), g in zip(a[::9], height(a[::9, 0], a[::9, 1])):
        if g < -.17: k.box((x - .035, y - .035, g - .1), (x + .035, y + .035, -.03), 'deck'); at += [(x, y)] * 8
    if at: at = np.array(at); o = k.build('Bridge piers', home); [o.data.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, np.float32)) for n, v in (('tout', tout(at[:, 0], at[:, 1])), ('tin', tin(at[:, 0], at[:, 1])), ('base', np.full(len(at), -2.0)), ('drop', np.full(len(at), .5)))]; modifier(o, sinking(), 'Sink')
    # small houses: eight plain types, each used about five hundred times
    HC = bpy.data.collections.new('House types'); PROTO.children.link(HC); [house(i, HC) for i in range(8)]; H = D['house']; x, y = H[:, 0], H[:, 1]; j = np.array([q.uniform(0, 3.5) for _ in H]); stand('Houses', home, HC, np.c_[x, y, height(x, y) - .004], H[:, 4] + np.where(H[:, 8] > 0, 0, math.pi), np.stack([H[:, 2] * 2, H[:, 3] * 2, H[:, 5]], 1), H[:, 6], tout(x, y) + j, tin(x, y) + j * 1.6, 'city', True)
    # large mapped buildings: walls with rows of windows, flat roofs
    v, f, o_, cc = D['bigv'], D['bigf'], D['bigo'], D['bigc']; bi = o_[:, 0].astype(int); c = cc[bi]; TN = np.array([S(h) for h in ('#F3E8CF', '#EADBB9', '#D9B48A', '#C9714B', '#F7F0DF', '#DDD2BC')]); tone = np.array([q.choices(range(6), (5, 4, 2, 2.2, 4, 3))[0] for _ in cc]); zb = height(cc[:, 0], cc[:, 1]); J = np.array([q.uniform(0, 4) for _ in cc]); V = v.astype(float).copy(); V[:, 2] += zb[bi] - .01; o = mesh_from('Large buildings', V, f, home, 'wall', TN[tone[bi]], {'tout': tout(c[:, 0], c[:, 1]) + J[bi], 'tin': tin(c[:, 0], c[:, 1]) + J[bi], 'base': zb[bi], 'drop': np.full(len(V), .05)}, shade=False); vattr(o, 'win', np.stack([o_[:, 2] * np.maximum(1, np.round(o_[:, 1] / .10)), o_[:, 3] * np.maximum(2, np.round(cc[bi, 2] / .085)), np.ones(len(V))], 1)); vattr(o, 'cen', np.c_[c[:, :2], zb[bi]]); modifier(o, sinking(), 'Sink')
    v, f, ro = D['roofv'].astype(float).copy(), D['rooff'], D['roofo']; v[:, 2] += zb[ro] - .01; RT = np.array([S(h) for h in ('#F6EFDE', '#E5D8BC', '#CDBFA0', '#D98A5F', '#FFFaf0', '#D6CCB6')]); mesh_from('Large roofs', v, f, home, 'roofm', RT[tone[ro]], {'tout': tout(*cc[ro, :2].T) + J[ro], 'tin': tin(*cc[ro, :2].T) + J[ro], 'base': zb[ro], 'drop': np.full(len(v), .05)}, shade=False); modifier(home.objects['Large roofs'], sinking(), 'Sink')
    trees(home, tout, tin, tin_g); flowers(home, tout, tin_g); print('city:', len(H), 'houses', len(cc), 'large buildings', len(D['tree']), 'trees', len(D['bed']), 'flowers')
PROTO = bpy.data.collections.new('Model parts') if bpy.data.collections.get('Model parts') is None else bpy.data.collections['Model parts']
def house(i, home):                                               # one plain house in a unit box (1 x 1 x 1): body, floor line, windows, parapet, stair room, tank
    q = random.Random(60 + i); k = Mesh(); W = [S(h) for h in ('#FFFBF1', '#F6ECD6', '#FBF3E2', '#F0DDBB', '#FFFFFA', '#E9D2AA', '#F8F1E2', '#E4E2D8')][i]; ac = [S(h) for h in ('#C8683F', '#B9573A', '#8FA6A0', '#D98E5E', '#5E7F80', '#C46A43', '#D7A05B', '#A9553A')][i]; gl = S('#21404A'); rf = [S(h) for h in ('#EADFC6', '#DCCDAE', '#F0E8D6', '#CF7C52', '#E6DABF', '#D2C3A2', '#C9714A', '#E9E0CB')][i]; wing = i in (1, 3, 4, 6); x1 = .16 if wing else .5
    def body(x0, x1, y0, y1, z1, col):
        k.box((x0, y0, 0), (x1, y1, z1), 'house', col); k.box((x0 - .025, y0 - .035, z1 * .47), (x1 + .025, y1 + .035, z1 * .52), 'house', W * 1.03); t = .035
        for a, b in (((x0 - .02, y0 - .03, z1), (x1 + .02, y0 + t, z1 + .09)), ((x0 - .02, y1 - t, z1), (x1 + .02, y1 + .03, z1 + .09)), ((x0 - .02, y0, z1), (x0 + t, y1, z1 + .09)), ((x1 - t, y0, z1), (x1 + .02, y1, z1 + .09))): k.box(a, b, 'house', W * 1.04)
        k.box((x0, y0, z1), (x1, y1, z1 + .02), 'house', rf); n = max(2, round((x1 - x0) / .24))
        for f in (0, 1):
            for s, yy in ((-1, y0), (1, y1)):
                for j in range(n):
                    if q.random() < .12: continue
                    c = x0 + (j + .5) * (x1 - x0) / n; w = .055 + .02 * (q.random() < .4); z = z1 * (.14 + .50 * f); k.box((c - w, min(yy, yy + s * .012), z), (c + w, max(yy, yy + s * .012), z + z1 * .24), 'house', gl)
            for s, xx in ((-1, x0), (1, x1)): z = z1 * (.14 + .50 * f); c = (y0 + y1) / 2; k.box((min(xx, xx + s * .008), c - .10, z), (max(xx, xx + s * .008), c + .10, z + z1 * .24), 'house', gl)
    body(-.5, x1, -.5, .5, .86, W)
    if wing: body(x1, .5, -.5, .22, .46, ac if i in (1, 6) else W * .97)
    if i in (0, 2, 5, 7): k.box((-.5, -.545, 0), (-.18, -.5, .80), 'house', ac)                                  # a brick panel on the front
    sx = q.uniform(-.36, -.12); k.box((sx, -.05, .86), (sx + .26, .30, 1.16), 'house', W); k.box((sx - .02, -.08, 1.16), (sx + .28, .33, 1.20), 'house', W * 1.03); k.lathe([(.055, 0), (.055, .13), (.02, .15)], 8, 'house', (sx + .13, .12, 1.20), S('#30383A') if i % 2 else S('#F2F2EE')); k.build(f'House type {i}', home); return
def tree_types():
    if bpy.data.collections.get('Tree types'): return bpy.data.collections['Tree types']
    c = bpy.data.collections.new('Tree types'); PROTO.children.link(c); G = [('#2A5F2C', '#6FA845'), ('#245628', '#5B983E'), ('#376F2C', '#8AB84C'), ('#2B6238', '#67A353')]
    for i, (a, b) in enumerate(G): tree_mesh(f'Tree {i}', c, 210 + i, (9.2, 10.4, 8.6, 9.6)[i], (4.5, 4.7, 4.2, 4.4)[i], 560, 1.25, S(a), S(b))
    tree_mesh('Tree 4 young', c, 214, 9.0, 3.4, 420, 1.1, S('#3C7A33'), S('#93C158')); tree_mesh('Tree 5 small', c, 215, 7.4, 3.7, 380, 1.15, S('#2F6A33'), S('#79B04E'))
    for i, (a, b, s) in enumerate((('#C2185B', '#F0479A', 6), ('#E58FB8', '#FBD0E2', 7), ('#C93A17', '#FF6A35', 8), ('#7B62C4', '#B7A2EA', 9))): tree_mesh(f'Tree {s} in flower', c, 220 + i, 8.6, 4.3, 620, 1.15, S(a), S(b), core=False); 
    return c
TS = .0250                                                        # tree types are about 10 units high, crowns 9 wide
def trees(home, tout, tin, tin_g):
    C = tree_types(); T = D['tree'].astype(float); r = np.random.default_rng(6)
    for g, nm, kind, ti in ((0, 'City trees', 'city', tin), (1, 'Old trees', 'still', tin), (2, 'Trees of the open land', 'open', tin), (3, 'Garden trees', 'city', tin_g)):
        q = T[T[:, 5] == g]; n = len(q); j = r.uniform(0, 5, n); stand(nm, home, C, np.c_[q[:, :2], q[:, 2] - .01], r.uniform(0, TAU, n), q[:, 3] * TS * r.uniform(.94, 1.06, n), q[:, 4], tout(q[:, 0], q[:, 1]) + j, ti(q[:, 0], q[:, 1]) + j + 3, kind, sway=.018)
FLOWERS = ('#E0213A', '#FF6FA8', '#FFC928', '#FFF7E8', '#E0218A', '#FF7A2B', '#A98BE8')
def flower_types():
    c = bpy.data.collections.new('Flower types'); PROTO.children.link(c); q = random.Random(9)
    for i, h in enumerate(FLOWERS):
        k = Mesh(); k.ball((0, 0, .30), .52, 'petal', 8, 5, S('#2F6F2E'), (1, 1, .8))
        for a in range(9): t = a * 2.39996; r = .10 + .40 * math.sqrt(a / 9); j = q.uniform(.82, 1.12); k.ball((r * math.cos(t), r * math.sin(t), .62 + .16 * (1 - r) + q.uniform(-.04, .05)), q.uniform(.15, .20), 'petal', 6, 4, S(h) * j, (1, 1, .85))
        k.build(f'Flower {i}', c)
    for i, h in enumerate(('#D81B7A', '#F0479A', '#FF8A3D')): shrub_mesh(f'Shrub {i} in flower', c, 240 + i, 260, S(h) * .72, S(h))
    return c
def flowers(home, tout, tin_g):
    C = flower_types(); B = D['bed'].astype(float); r = np.random.default_rng(16); n = len(B); x, y = B[:, 0], B[:, 1]; from_ = D['out_bougainvillea']; bx = (x > from_[:, 0].min()) & (x < from_[:, 0].max()) & (y > from_[:, 1].min()) & (y < from_[:, 1].max()); pick = B[:, 4].copy(); size = B[:, 3] * .062; sh = bx & (r.uniform(size=n) < .55); pick[sh] = 7 + r.integers(0, 3, sh.sum()); size[sh] = r.uniform(.10, .16, sh.sum()); j = r.uniform(0, 6, n); stand('Flower beds', home, C, np.c_[x, y, B[:, 2] - .004], r.uniform(0, TAU, n), size, pick, tout(x, y) + j, tin_g(x, y) + 5 + j * 1.8, 'city')

# ------------------------------------------------------------------ pebbles, grass, the edge of the cut
def pebble_types():
    c = bpy.data.collections.new('Pebble types'); PROTO.children.link(c); q = random.Random(5)
    for i, h in enumerate(('#9A8F80', '#C9BDA6', '#7E7468', '#B79E7E', '#D9CDB6')):
        k = Mesh(); k.ball((0, 0, .12), .5, 'stone', 9, 6, S(h), (1, q.uniform(.68, .9), q.uniform(.5, .7))); k.v = [tuple(x * (1 + .10 * math.sin(7 * v[0] + 5 * v[1] + i)) for x in v) for v in k.v]; k.build(f'Pebble {i}', c, shade=True)
    return c
def grass_types():
    c = bpy.data.collections.new('Grass types'); PROTO.children.link(c)
    for i, (a, b) in enumerate((('#4B7A2C', '#9CBB52'), ('#5E8431', '#C2C467'), ('#3E7030', '#86B04C'))): lib.tuft(f'Tuft {i}', c, 'grass', 16, 1.0, S(a), S(b), 70 + i, .85, .5); c.objects[-1].data.materials.clear(); c.objects[-1].data.materials.append(M['grass'])
    return c
def small_things(home, y_near=-20.0, n_stone=5200, n_grass=9000, top=None, zf=None):   # denser towards the cut edge, where the camera comes close
    r = np.random.default_rng(31); zf = zf or height; PB, GR = pebble_types(), grass_types(); t = r.uniform(0, 1, n_stone * 4); i = (t * (len(CHAN) - 1)).astype(int); T = np.gradient(CHAN[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; w = r.normal(0, .115, len(t)); x, y = CHAN[i, 0] - T[i, 1] * w, CHAN[i, 1] + T[i, 0] * w; p = np.where(y < y_near, 1.0, .16); ok = (r.uniform(size=len(t)) < p) & (y > Y0 + .03) & (y < 32) & (sample(GC, x, y) < 1.5); x, y = x[ok][:n_stone], y[ok][:n_stone]; n = len(x)
    stand('Pebbles in the stream bed', home, PB, np.c_[x, y, zf(x, y)], r.uniform(0, TAU, n), r.uniform(.022, .075, n) * r.choice((1, 1, 1, 1.7), n), r.integers(0, 5, n), 0, 0, 'still')
    x, y = r.uniform(X0 + .05, X1 - .05, n_grass * 6), Y0 + .02 + (r.uniform(0, 1, n_grass * 6) ** 2.2) * (y_near - Y0); u, c = sample(GU, x, y), sample(GC, x, y); ok = (c > 1.05) & (r.uniform(size=len(x)) < np.where(u < 1.25, 1.0, .35)); x, y = x[ok][:n_grass], y[ok][:n_grass]; n = len(x); near = np.exp(-(y - Y0) / 5.0)
    stand('Grass', home, GR, np.c_[x, y, zf(x, y) - .005], r.uniform(0, TAU, n), r.uniform(.055, .115, n) * (.8 + .5 * near), r.integers(0, 3, n), 0, 0, 'still', sway=.05)
    x = r.uniform(X0 + .02, X1 - .02, 2600); y = np.full(len(x), Y0) + r.uniform(-.03, .05, len(x)); n = len(x); stand('Turf at the cut edge', home, GR, np.c_[x, y, zf(x, np.maximum(y, Y0)) - .02], r.uniform(0, TAU, n), r.uniform(.06, .12, n), r.integers(0, 3, n), 0, 0, 'still', sway=.05)
    # stones that stick out of the gravel layers of the front cut
    n = 1500; x = r.uniform(X0 + .1, X1 - .1, n); lay = r.choice(3, n, p=(.55, .30, .15)); h = np.choose(lay, (r.uniform(1.54, 1.84, n), r.uniform(.30, .39, n), r.uniform(2.95, 4.2, n))); z = wobble(x, 0 * x + Y0) - h; tp = zf(x, 0 * x + Y0); ok = z < tp - .16; x, z, h = x[ok], z[ok], h[ok]; n = len(x); stand('Stones in the cut', home, PB, np.c_[x, Y0 - relief(x, h) + .008, z], r.uniform(0, TAU, n), r.uniform(.045, .15, n) * np.where(lay == 1, .7, 1.0)[ok], r.integers(0, 5, n), 0, 0, 'still')

# ------------------------------------------------------------------ signs in the model: numbered coins on a pin, the outline of the parkland, the stream as a dashed blue line
def coin(name, home, text, rim, at, r=1.0, stem=2.1):             # returns the foot (moves, turns, grows), the head (tilts towards the camera) and the ring on the ground
    root = lib.empty(name, home, at); font = bpy.data.fonts.load(os.path.join(HERE, 'Poppins-Bold.ttf'), check_existing=True); m = mat(f'Rim {name}', S(rim), .35, coat=.4, emit=.30); M[f'rim{name}'] = m; seg = 96; zc = stem + r; head = lib.empty(f'Head {name}', home, (0, 0, zc)); head.parent = root; k = Mesh()
    def disc(R, y0, y1, mt): i = len(k.v); k.v += [(R * math.cos(TAU * a / seg), y, R * math.sin(TAU * a / seg)) for y in (y0, y1) for a in range(seg)]; k.f += [tuple(range(i, i + seg)), tuple(range(i + 2 * seg - 1, i + seg - 1, -1))] + [(i + a, i + seg + a, i + seg + (a + 1) % seg, i + (a + 1) % seg) for a in range(seg)]; k.m += [mt] * (seg + 2)
    disc(r, -.10, .10, f'rim{name}'); disc(r * .80, -.13, .13, 'ivory'); c = k.build(f'Coin {name}', home, .012); c.parent = head; p = Mesh(); p.tube([Vector((0, 0, -.05)), Vector((0, 0, stem * .5)), Vector((0, 0, stem + .12))], [.030, .055, .08], 16, 'steel'); p.ball((0, 0, .02), .10, 'steel', 16, 8); pin = p.build(f'Pin {name}', home); pin.parent = root
    cu = bpy.data.curves.new(f'Number {name}', 'FONT'); cu.body = text; cu.size = r * (1.36 if len(text) == 1 else 1.06); cu.extrude = .012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = font; cu.resolution_u = 24; cu.materials.append(M['ink']); t = bpy.data.objects.new(f'Number {name}', cu); home.objects.link(t); t.rotation_euler = (math.pi / 2, 0, 0); t.location = (0, -.146, -.02 * r); t.parent = head
    q = Mesh(); q.v = [(R * math.cos(TAU * a / 72), R * math.sin(TAU * a / 72), .035) for R in (.30, .42) for a in range(72)]; q.f = [(a, (a + 1) % 72, 72 + (a + 1) % 72, 72 + a) for a in range(72)]; q.m = [f'rim{name}'] * 72; ring = q.build(f'Ring {name}', home); ring.location = at
    for o in (c, pin, t, ring): o.visible_shadow = False
    return root, head, ring, [c, pin, t]
def tube_line(name, home, P, r, m, attrs=None, sides=8):          # a tube along P; s = length along it
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.stack([-T[:, 1], T[:, 0], 0 * T[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; Bn = np.cross(T, N); a = np.arange(sides) * TAU / sides; V = (P[:, None] + (N[:, None] * np.cos(a)[None, :, None] + Bn[:, None] * np.sin(a)[None, :, None]) * r).reshape(-1, 3); n = len(P); F = np.array([(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return mesh_from(name, V, F, home, m, attrs={'s': np.repeat(L, sides), 'yy': np.repeat(P[:, 1], sides), **{k: np.repeat(v, sides) for k, v in (attrs or {}).items()}})
def light_material(name, colour, power, dash=None):               # shines where yy > front; dash = (length, share lit, speed): the dashes move down the stream
    m, g, b, o = node_mat(name); yy, s = sattr(g, 'yy')[2], sattr(g, 's')[2]; fr = value(g, 'Front', 60.0); F = value(g, 'Frame', 0.0); on = g.m('GREATER_THAN', yy, fr)
    if dash: FRAME.append((F, lambda f: float(f))); u = g.m('FRACT', g.m('DIVIDE', g.m('SUBTRACT', s, g.m('MULTIPLY', F, dash[2])), dash[0])); on = g.m('MULTIPLY', on, g.m('LESS_THAN', u, dash[1]))
    tip = g.m('SUBTRACT', 1.0, g.step(g.m('SUBTRACT', yy, fr), 0.0, 2.2)); em = g.n('ShaderNodeEmission'); em.inputs[0].default_value = (*S(colour), 1); g.L.new(g.m('ADD', power, g.m('MULTIPLY', tip, power * 1.6)), em.inputs[1]); tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.L.new(on, mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o.inputs['Surface']); M[name] = m; return fr
def key_values(frames, tracks):                                   # writes shader values on every frame. tracks: (socket, function of the frame)
    for sock, fn in FRAME + tracks:
        for f in frames: sock.default_value = float(fn(f)); sock.keyframe_insert('default_value', frame=f)
