"""K, the see-through drop icons that stand over the real maps: a crystal drop with something in it. Square pictures with a clear background, one frame each: 1 rose, 2 the number 36, 3 the number 53, 4 the stadium under its lamps, 5 the question mark, 6 the river, 7 an empty drop, 8 the drop from above (it falls onto the map).
blender -b --python build_drops.py  ->  drops.blend        Original models."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts, land, wet
from land import scene, value, key_values, noise, obj, pos
from wet import *
SC, C = scene('K Drops', 1, 8); SC['tall'] = 1.0; T, ST = C['Things'], C['Studio']; water_mat(); velvet(); foliage(); HERE = os.path.dirname(os.path.abspath(__file__)); only = {}
def show(o, *fr): 
    for f in range(1, 9): o.hide_render = f not in fr; o.keyframe_insert('hide_render', frame=f)
d = drop('Drop', T); d.data.shape_keys.key_blocks['tear'].value = .10; show(d, *range(1, 9))
def inner(name, a, b_, c_, fr):                                  # a small coloured world behind the thing, only on the far side of the drop
    m, g, b, o_ = node_mat(name); geo = g.n('ShaderNodeNewGeometry'); x, y, z = g.sep(g.v('NORMALIZE', obj(g))); c = ramp_of(g, g.m('ADD', g.m('MULTIPLY', z, .5), .5), [(0, a), (.5, b_), (1, c_)]); em = g.n('ShaderNodeEmission', {'Color': c, 'Strength': .80}); tr = g.n('ShaderNodeBsdfTransparent'); mx = g.n('ShaderNodeMixShader'); lp = g.n('ShaderNodeLightPath'); g.L.new(g.m('MULTIPLY', geo.outputs['Backfacing'], g.m('SUBTRACT', 1.0, lp.outputs['Is Shadow Ray'])), mx.inputs[0]); g.L.new(tr.outputs[0], mx.inputs[1]); g.L.new(em.outputs[0], mx.inputs[2]); g.L.new(mx.outputs[0], o_.inputs['Surface']); M[name] = m; o = drop(name, T, name, 64); o.scale = (.955,) * 3; o.visible_shadow = False; show(o, *fr)
inner('Garden green', '#0B3B22', '#4E9A44', '#CDE9A0', (1,)); inner('City teal', '#062A2C', '#0F6A66', '#7FD3C4', (2, 3)); inner('Night blue', '#06141C', '#12517C', '#0A2350', (4,)); inner('Evening', '#2A0818', '#B23A24', '#34103F', (5,)); inner('River gold', '#17403C', '#3F8078', '#F6D79A', (6,)); inner('Clear sky', '#5E9A8C', '#BFE6DC', '#F2FFFA', (7, 8))
A = Vector((0, -.90, .42)).normalized(); Q = np.array(A.to_track_quat('Z', 'Y').to_matrix()); rs = sheets_to_mesh('Rose', [((P @ Q.T) + np.array((0, .12, -.14)), c, u) for P, c, u in rose_sheets(.66, n=34, nu=21, nv=31)], T); show(rs, 1)
if 'qgold' not in M: question('tmp', T, .1, emit=.30).hide_render = True
def number(txt, fr): cu = bpy.data.curves.new(txt, 'FONT'); cu.body = txt; cu.size = 1.46; cu.extrude = .08; cu.bevel_depth = .022; cu.bevel_resolution = 3; cu.align_x, cu.align_y = 'CENTER', 'CENTER'; cu.font = bpy.data.fonts.load(os.path.join(HERE, 'Poppins-Bold.ttf'), check_existing=True); cu.materials.append(M['qgold']); o = bpy.data.objects.new(txt, cu); T.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, .02); show(o, fr)
number('36', 2); number('53', 3); stadium_mats(lambda f: 1.0, lambda f: 1.0, lambda f: 1.0); hold = lib.empty('Stadium', T, (0, 0, -.14)); hold.scale = (.74 / 112,) * 3; hold.rotation_euler = (math.radians(20), 0, math.radians(14))
for o in stadium(T): o.parent = hold; show(o, 4)
qm = question('Question mark', T, .98); qm.location = (0, 0, .06); show(qm, 5)
m, g, b, o_ = node_mat('River'); n0 = noise(g, g.v('MULTIPLY', obj(g), (5.0, 5.0, 1.0)), 2.0, 5.0); c = mix(g, n0, S('#2B6460'), S('#7FB9A6')); g.L.new(c, b.inputs['Base Color']); g.L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .35; b.inputs['Roughness'].default_value = .1; M['river'] = m; M['landg'] = mat('River land', S('#4E8A3C'), .9, .25, 4.0, emit=.10)
k = Mesh(); k.lathe([(.01, -.02), (.70, -.02), (.70, -.10), (.01, -.10)], 64, 'landg'); land_ = k.build('Land', T); t = np.linspace(-1, 1, 60); V = []
for a in t: x, w = .26 * math.sin(a * 3.0), .13 + .03 * math.sin(a * 5); y = a * .66; V += [(x - w, y, .0), (x + w, y, .0)]
rv = mesh_from('River', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(59)], T, 'river')
for o in (land_, rv): o.rotation_euler = (math.radians(32), 0, 0); o.location = (0, 0, -.12); show(o, 6)
l = bpy.data.lights.new('Floodlight glow', 'POINT'); l.color = S('#E6F0FF'); l.shadow_soft_size = .22; l.energy = 8; o = bpy.data.objects.new('Floodlight glow', l); T.objects.link(o); o.location = (0, 0, .42); o.visible_glossy = o.visible_transmission = False; show(o, 4)
l = bpy.data.lights.new('Inner light', 'POINT'); l.color = S('#FFF3DC'); l.shadow_soft_size = .2; l.energy = 22; o = bpy.data.objects.new('Inner light', l); T.objects.link(o); o.location = (0, -.45, .35); o.visible_glossy = o.visible_transmission = False; show(o, 1, 2, 3, 5, 6)
parts.light('Sun', SC, 'SUN', (10, 14, 16), (0, 0, 0), 4.0, colour='#FFE9C4', angle=2.0); parts.light('Front light', SC, 'SUN', (-10, -16, 14), (0, 0, 0), 2.0, colour='#FFFFFF', angle=14.0); parts.light('Window', SC, 'AREA', (-7, -9, 10), (0, 0, 0), 900, (5, 7), '#FFFFFF'); parts.light('Edge light', SC, 'AREA', (9, 5, 3), (0, 0, 0), 500, (3, 9), '#CFF6FF'); SC.world = kit.sky('Studio air', '#CFE4C8', '#EAF4E6', '#9CCBDA', '#FFE2A8', (14, 30, 20), 9.0, .5, .1, .95, below='#3B5A48')
cam = lambda f: ((0, 0, .11 if f < 8 else 0), 2.5 / (2 * math.tan(math.radians(13))), 0, 10 if f < 8 else 62, 26, 5.0); co = parts.bake('Camera K', SC, ST, cam, 1, 8, None, (.05, 100)); co.data.sensor_fit = 'HORIZONTAL'
SC.render.film_transparent = True; SC.cycles.film_transparent_glass = True; SC.cycles.film_transparent_roughness = .1; key_values(range(1, 9)); parts.finish([SC], 'drops.blend', samples=128, exposure=.05, clear=24); SC.cycles.transmission_bounces = 14; SC.cycles.max_bounces = 16; SC.render.film_transparent = True; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('drops.blend'), compress=True); print('DONE drops')
