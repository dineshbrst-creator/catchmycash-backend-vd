"""S, past the stadium (reel frames 774-893): starts as the last picture of E03 seen from straight above (the same place, height and lens), comes down and turns, evening falls, the sixteen floodlights go on. The gold thread runs down the N-Choe beside the ground (64 m away, never through it) and on to the horizon, where the question mark waits: "Par aage kahaan jaati hai?"
Metres, x = east, y = north, origin = middle of the ground. blender -b --python build_pca.py  ->  pca.blend        An illustration: streets, parks and the stream's line after OpenStreetMap, houses and trees filled in."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, json
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts, land, wet
from land import scene, value, key_values, noise, obj, pos
from wet import *
F0, F1 = 774, 894; SC, C = scene('S Stadium', F0, F1); FR = range(F0, F1 + 1); T, LAND, WA, ST = C['Things'], C['Land'], C['Water'], C['Studio']; q = random.Random(9); Z = np.load('pca_area.npz'); HERE = os.path.dirname(os.path.abspath(__file__))
EVE = lambda f: smooth((f - 792) / 34); ONS = [808 + 1.6 * i for i in range(16)]; lamp = lambda f: sum(1 / 16 for a in ONS if f >= a)

# ------------------------------------------------------------------ the stream: one line from north to south, 9 m wide, in a shallow bed
choe = np.concatenate([Z['choe1'], Z['choe0'][1:]])[::-1]; choe = choe[(choe[:, 1] > -5600) & (choe[:, 1] < 1100)]; seg = np.r_[0, np.cumsum(np.hypot(*np.diff(choe, axis=0).T))]; s_ = np.arange(0, seg[-1], 6.0); cx, cy = np.interp(s_, seg, choe[:, 0]), np.interp(s_, seg, choe[:, 1])
sm_ = lambda a, n=9: np.convolve(np.pad(a, n // 2, 'edge'), np.ones(n) / n, 'valid'); cx, cy = sm_(sm_(cx)), sm_(sm_(cy)); tx, ty = np.gradient(cx), np.gradient(cy); L_ = np.hypot(tx, ty); nx, ny = -ty / L_, tx / L_; at_pca = int(np.argmin(np.hypot(cx, cy))); print('stream passes the middle of the ground at', round(float(np.hypot(cx, cy).min())), 'm, length', round(float(s_[-1])), 'm')
def ribbon(name, w, z, material, c, h=0.0):
    V = np.stack([np.stack([cx + nx * w * e, cy + ny * w * e, np.full(len(cx), z)], -1) for e in np.linspace(-1, 1, 5)], 1).reshape(-1, 3); return mesh_from(name, V, grid_faces(len(cx), 5), c, material, None, {'along': np.repeat(s_, 5)})
# ------------------------------------------------------------------ ground: my own drawing of the map data
x0, x1, y0, y1 = [float(v) for v in Z['ext']]; gx, gy = np.linspace(x0, x1, 401), np.linspace(y0, y1, 701); GX, GY = np.meshgrid(gx, gy); near = np.full(GX.shape, 1e9)
for i in range(0, len(cx), 2): near = np.minimum(near, (GX - cx[i]) ** 2 + (GY - cy[i]) ** 2) if abs(cx[i]) < 1100 and -2800 < cy[i] < 900 else near
near = np.sqrt(near); GZ = -3.6 * (1 - np.clip((near - 7) / 15, 0, 1)); GZ[Z['road']] = 0.0;             # the big road crosses the stream on a bank, the water goes under it
m, g, b, o_ = node_mat('Area'); im = g.n('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, 'pca_ground.jpg')); im.image.pack(); px, py, pz = g.sep(pos(g)); g.L.new(g.xyz(g.m('DIVIDE', g.m('SUBTRACT', px, x0), x1 - x0), g.m('DIVIDE', g.m('SUBTRACT', py, y0), y1 - y0), 0.0), im.inputs[0]); g.L.new(g.v('SCALE', im.outputs[0], .92), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; M['area'] = m; mesh_from('Area', np.stack([GX, GY, GZ], -1).reshape(-1, 3), grid_faces(701, 401), LAND, 'area')
m, g, b, o_ = node_mat('Far plain'); n = noise(g, pos(g), .0011, 6.0); v = g.n('ShaderNodeTexVoronoi', {'Vector': pos(g), 'Scale': .0045}).outputs[1]; vx, vy, vz = g.sep(v); c = ramp_of(g, g.m('ADD', g.m('MULTIPLY', n, .5), g.m('MULTIPLY', vx, .5)), [(.15, '#4E7034'), (.45, '#7E9A48'), (.62, '#A7A05C'), (.85, '#C0A768')]); g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1; M['farplain'] = m; mesh_from('Plain', [(-60000, -90000, -4.2), (60000, -90000, -4.2), (60000, 9000, -4.2), (-60000, 9000, -4.2)], [(0, 1, 2, 3)], LAND, 'farplain', shade=False)
m, g, b, o_ = node_mat('Choe'); F = value(g, 'Frame', lambda f: f); x_, y_, z_ = g.sep(pos(g)); n0 = noise(g, g.xyz(x_, g.m('ADD', y_, g.m('MULTIPLY', F, .35)), 0.0), .10, 5.0); g.L.new(mix(g, g.step(n0, .35, .65), S('#4B4A33'), S('#7E7450')), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .10; bump(g, b, noise(g, g.xyz(x_, g.m('ADD', y_, g.m('MULTIPLY', F, .5)), 0.0), .55, 3.0), .35, .6); M['choe'] = m; ribbon('Stream', 7.0, -2.4, 'choe', WA)
# the gold thread: it reaches the ground on "iske bagal", then runs on to the horizon
FRONT = kit.pchip([774, 782, 806, 830, 850, 880, 895], [0, s_[at_pca] - 620, s_[at_pca] - 120, s_[at_pca] + 260, s_[at_pca] + 1100, s_[at_pca] + 4200, s_[-1]])
m, g, b, o_ = node_mat('Gold thread'); al = sattr(g, 'along')[2]; fr_ = value(g, 'Front', lambda f: FRONT(f)); on = g.m('LESS_THAN', al, fr_); head = g.m('EXPONENT', g.m('DIVIDE', g.m('SUBTRACT', al, fr_), 70.0)); em = g.n('ShaderNodeEmission', {'Color': (*S('#FFC22E'), 1)}); g.L.new(g.m('ADD', 3.2, g.m('MULTIPLY', head, 9.0)), em.inputs['Strength']); tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); g.L.new(on, mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o_.inputs['Surface']); M['thread'] = m
V, A_ = [], []; wd = 1.7 + np.clip((s_ - s_[at_pca] - 300) / 900, 0, 6)
for e in range(8): th = TAU * e / 8; V.append(np.stack([cx + nx * wd * math.cos(th), cy + ny * wd * math.cos(th), -.6 + wd * .7 * math.sin(th)], -1))
V = np.stack(V, 1).reshape(-1, 3); n_ = len(cx); mesh_from('Gold thread', V, [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(n_ - 1) for j in range(8)], T, 'thread', None, {'along': np.repeat(s_, 8)})
# ------------------------------------------------------------------ houses (six plain types with roof room, tank, parapet), trees, cars
HT = bpy.data.collections.new('House types'); land.PROTO.children.link(HT); m, g, b, o_ = node_mat('House'); c = sattr(g, 'Col')[0]; g.L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; M['house'] = m
m, g, b, o_ = node_mat('Window lights'); rnd = g.n('ShaderNodeObjectInfo').outputs['Random']; wn = g.n('ShaderNodeTexWhiteNoise', {'Vector': g.v('FLOOR', g.v('SCALE', obj(g), .5))}, noise_dimensions='4D'); g.L.new(rnd, wn.inputs['W']); g.L.new(g.m('MULTIPLY', g.m('MULTIPLY', g.m('GREATER_THAN', wn.outputs[0], .42), value(g, 'Eve', EVE)), 5.0), b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*S('#FFC773'), 1); b.inputs['Base Color'].default_value = (*S('#26343C'), 1); b.inputs['Roughness'].default_value = .2; M['win'] = m
for i, (wc, rc, hh) in enumerate((('#EDE8DC', '#C9C4B6', 7.0), ('#E3D8C2', '#B8AE9C', 10.0), ('#F4F1EA', '#D6D2C6', 7.0), ('#D9CDBB', '#A9A092', 10.0), ('#E8DCD0', '#BDB2A5', 7.0), ('#CFC6B6', '#CFC9BB', 10.0))):
    qq = random.Random(i); k = Mesh(); W_, D_ = 8.7, 14.5; k.box((-W_ / 2, -D_ / 2, 0), (W_ / 2, D_ / 2, hh), 'house', S(wc)); k.box((-W_ / 2 + .35, -D_ / 2 + .35, hh), (W_ / 2 - .35, D_ / 2 - .35, hh + .06), 'house', S(rc))
    for a, b_ in (((-W_ / 2, -D_ / 2), (W_ / 2, -D_ / 2 + .3)), ((-W_ / 2, D_ / 2 - .3), (W_ / 2, D_ / 2)), ((-W_ / 2, -D_ / 2), (-W_ / 2 + .3, D_ / 2)), ((W_ / 2 - .3, -D_ / 2), (W_ / 2, D_ / 2))): k.box((*a, hh), (*b_, hh + .9), 'house', S(wc))
    rx = qq.uniform(-1.4, 1.4); k.box((rx - 1.8, 1.5, hh), (rx + 1.8, 5.2, hh + 2.7), 'house', S(wc)); k.box((rx - 2.0, 1.3, hh + 2.7), (rx + 2.0, 5.4, hh + 2.9), 'house', S(rc)); k.tube([Vector((rx + .6, 3, hh + 2.9)), Vector((rx + .6, 3, hh + 4.2))], [.62, .62], 10, 'house', S('#22282C' if i % 2 else '#3D7FB5')); k.box((-W_ / 2, -D_ / 2 - 1.1, 3.2), (W_ / 2, -D_ / 2, 3.4), 'house', S(rc))
    for fl in range(int(hh // 3.3)):
        for e in (-1, 1):
            for wx in (-2.6, 0, 2.6): k.box((wx - .75, e * D_ / 2 - .06, fl * 3.3 + 1.0), (wx + .75, e * D_ / 2 + .06, fl * 3.3 + 2.5), 'win', S('#26343C'))
            for wy in (-4, 0, 4): k.box((e * W_ / 2 - .06, wy - .7, fl * 3.3 + 1.0), (e * W_ / 2 + .06, wy + .7, fl * 3.3 + 2.4), 'win', S('#26343C'))
    k.build(f'House {i}', HT)
H_ = Z['houses']; H_ = H_[(H_[:, 1] < 640)]; lib.points('Houses', [(Vector((float(h[0]), float(h[1]), 0)), (0, 0, float(h[2])), float(h[3]), 0, int(h[5])) for h in H_], LAND, lib.scatter('Houses', HT, 0.0))
TT = bpy.data.collections.new('City trees'); land.PROTO.children.link(TT)
for i, (a, b_) in enumerate((('#234F26', '#5F9A3C'), ('#1F4A24', '#4F8A34'), ('#3C6A26', '#8FAE44'), ('#25552F', '#5A9A4C'), ('#33682C', '#7DB04C'), ('#2C5F26', '#6BA23E'))): parts.tree_mesh(f'City tree {i}', TT, 310 + i, (9.2, 10.4, 8.6, 9.6, 9.0, 7.6)[i], (4.9, 5.2, 4.6, 4.8, 4.0, 4.3)[i], 300, 1.7, S(a), S(b_))
R_ = Z['trees']; lib.points('Trees', [(Vector((float(h[0]), float(h[1]), -.4)), (0, 0, float(h[2])), float(h[3]), 0, int(h[4])) for h in R_], LAND, lib.scatter('City trees', TT, 0.0))
for n_, r_, e_ in (('car', .3, 0), ('glass', .1, 0), ('tyre', .9, 0), ('lamp', .3, 6.0), ('tail', .3, 6.0)): M[n_] = mat('Car ' + n_, (1, 1, 1), r_, attr=True, emit=e_)
CT = bpy.data.collections.new('Car types'); land.PROTO.children.link(CT)
for i, c in enumerate(('#F2F2EE', '#C9CDD0', '#2B2F34', '#B3352C', '#3C5E8C')): parts.car_mesh(f'Car {i}', CT, c)
lib.points('Cars', [(Vector((float(h[0]), float(h[1]), .1)), (0, 0, float(h[2])), 1.25, 0, int(h[4])) for h in Z['cars']], LAND, lib.scatter('Cars', CT, 0.0))

# ------------------------------------------------------------------ the ground itself and its neighbour, the blue hockey field
stadium_mats(lamp, lambda f: smooth((f - 790) / 26), lambda f: 1.0 if f > 815 else 0.0); move = lib.empty('PCA place', T, (6.0, 12.0, 0))              # the oval's middle on the owner's aerial
for o in stadium(T): o.parent = move
HO = Z['hockey']; hc = HO.mean(0); M['bluest'] = mat('Hockey stands', S('#8E97C2'), .8); M['bluef'] = mat('Hockey field', S('#2F3F9E'), .7, emit=.05); M['wline'] = mat('Lines', S('#F4F6FF'), .7)
k = Mesh(); n_ = len(HO); rows = [(1.0, 0.0), (1.0, 8.5), (.93, 8.0), (.86, 5.8), (.79, 3.6), (.72, 1.6), (.72, 0.1)]
for s, z in rows: k.v += [(float(hc[0] + (x - hc[0]) * s), float(hc[1] + (y - hc[1]) * s), z) for x, y in HO]
for j in range(len(rows) - 1): k.f += [(j * n_ + i, j * n_ + (i + 1) % n_, (j + 1) * n_ + (i + 1) % n_, (j + 1) * n_ + i) for i in range(n_)]; k.m += ['bluest'] * n_
k.f.append(tuple((len(rows) - 1) * n_ + i for i in range(n_))); k.m.append('bluef'); a = math.radians(-6); rot = lambda x, y: (hc[0] + x * math.cos(a) - y * math.sin(a), hc[1] + x * math.sin(a) + y * math.cos(a))
for (ax, ay), (bx, by) in (((-27, -45), (27, -45)), ((-27, 45), (27, 45)), ((-27, -45), (-27, 45)), ((27, -45), (27, 45)), ((-27, 0), (27, 0))): k.tube([Vector((*rot(ax, ay), .3)), Vector((*rot(bx, by), .3))], [.35, .35], 4, 'wline')
k.build('Hockey ground', T)
for i, (c0, n_) in enumerate(((LAMPS[j][0], LAMPS[j][1]) for j in range(0, 16, 2))):
    l = bpy.data.lights.new(f'Flood {i}', 'SPOT'); l.color = S('#EEF5FF'); l.spot_size = math.radians(95); l.spot_blend = .5; l.shadow_soft_size = 3.0; o = bpy.data.objects.new(f'Flood {i}', l); T.objects.link(o); o.parent = move; o.location = c0; o.rotation_euler = (Vector((0, 0, 0)) - c0).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = False
    for f in FR: l.energy = 190000 * lamp(f); l.keyframe_insert('energy', frame=f)

# ------------------------------------------------------------------ the camera: E03's last picture (2,799 m up, 555.2 m wide), then down and round until it looks downstream; the question mark stands on the horizon
END = 145.0; pose = land.pose_of([(774, (0, 0, 0), 555.2, 0, 89.9, 11.32), (777, (0, 0, 0), 553, 0, 89.8, 11.4), (800, (-30, 0, 0), 430, 38, 55, 24), (826, (-55, -10, 5), 370, 96, 31, 34), (850, (-80, -40, 12), 400, 134, 20, 38), (874, (-120, -110, 40), 520, END, 13.5, 40), (894, (-130, -130, 62), 560, END + 3, 12.0, 40)])
co = parts.bake('Camera S', SC, ST, pose, F0, F1, None, (2.0, 150000)); look = Vector((-math.sin(math.radians(END + 2)), math.cos(math.radians(END + 2)), 0)); qp = look * 3300; qm = question('Question mark', T, 1.0, emit=1.15)
for f in FR: r = settle((f - 853) / 16); s = max(1e-3, 760 * r); qm.scale = (s, s, s); qm.location = (qp.x, qp.y, 455 * min(1, r)); qm.rotation_euler = (0, 0, math.radians(END + 2 + 7 * math.sin(f * .12))); [qm.keyframe_insert(p, frame=f) for p in ('scale', 'location', 'rotation_euler')]; qm.hide_render = f < 853; qm.keyframe_insert('hide_render', frame=f)

# ------------------------------------------------------------------ light: day as on the aerial, then a clear blue evening with a warm rim in the west; the plain fades into the haze
su = parts.light('Sun', SC, 'SUN', (260, -330, 420), (0, 0, 0), 4.0, colour='#FFF3DC', angle=.6); l2 = parts.light('Low sun', SC, 'SUN', (-900, -350, 210), (0, 0, 0), 0.0, colour='#FF9E68', angle=2.0); w = kit.sky('Evening', '#FFBE92', '#8593C6', '#1C2F6A', '#FF9A5C', (-1, -.75, .05), 6.0, .60, .45, 1.0, below='#FFBE92'); SC.world = w; bg = w.node_tree.nodes['Background']
for f in FR: e = EVE(f); su.data.energy = 4.0 * (1 - .97 * e); su.data.keyframe_insert('energy', frame=f); l2.data.energy = .85 * e; l2.data.keyframe_insert('energy', frame=f); bg.inputs[1].default_value = lerp(.95, .74, e); bg.inputs[1].keyframe_insert('default_value', frame=f)
kit.haze_group(); [kit.hazed(M[k_]) for k_ in ('area', 'farplain', 'choe', 'house', 'win', 'leaf', 'bark', 'car') if k_ in M]
for k_ in ('farplain', 'choe'):                               # far away the plain and the channel melt into the sky itself: no line where the ground ends
    nt = M[k_].node_tree; o_ = nt.nodes['Material Output']; s_ = o_.inputs['Surface'].links[0].from_socket; cd = nt.nodes.new('ShaderNodeCameraData'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 3600, 7600; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(cd.outputs['View Distance'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mx.inputs[0]); nt.links.new(s_, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs['Surface'])
hz = NG.__new__(NG); hz.t = kit.HAZE['tree']; hz.N, hz.L = hz.t.nodes, hz.t.links; em = next(x for x in hz.N if x.bl_idname == 'ShaderNodeEmission'); dist = next(x for x in hz.N if x.bl_idname == 'ShaderNodeCameraData').outputs['View Distance']; hz.L.new(ramp_of(hz, hz.m('DIVIDE', dist, 9000.0), [(0, '#4A5F9E'), (.22, '#7F86B4'), (.55, '#D9A79C'), (1, '#FFBE92')]), em.inputs[0]); em.inputs[1].default_value = .88      # blue near, the colour of the horizon far away
for f in FR:
    t = smooth((f - 786) / 30)
    for k_, v in (('near', 350), ('far', lerp(12000, 7000, t)), ('top', t)): kit.HAZE[k_].default_value = v; kit.HAZE[k_].keyframe_insert('default_value', frame=f)
key_values(FR); SC['blur'] = '790-894'; parts.finish([SC], 'pca.blend', samples=96, exposure=.0, clear=16); bloom(SC, 1.5, .26, .55); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('pca.blend'), compress=True); 
json.dump({n: [[round(v, 1) for v in kit.pixel('Camera S', f, p)[:2]] for f in FR] for n, p in {'pca': (6, 12, 45), 'choe': (float(cx[at_pca]), float(cy[at_pca]), 0), 'question': (float(qp.x), float(qp.y), 455)}.items()}, open('track_S.json', 'w')); print('DONE pca')
