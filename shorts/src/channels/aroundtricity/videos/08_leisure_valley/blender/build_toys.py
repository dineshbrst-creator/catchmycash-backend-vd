"""T, the three stands as turning icons on a transparent ground, for the labels over the real maps. Frames 0-89 rose, 100-189 footbridge, 200-289 white flowers (each pops up, then turns slowly).
blender -b --python build_toys.py   ->  toys.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math
import lib, kit, parts
from lib import *
SC = lib.start(30, 0, 289); SC.name = 'T Toys'
from flora import *
from toys import t_rose, t_bridge, t_white
c = bpy.data.collections.new('Stands'); SC.collection.children.link(c); flora_materials()
for i, build in enumerate((t_rose, t_bridge, t_white)):
    root = lib.empty(f'Stand {i}', c); objs = []
    for k, n, bev in build(): o = k.build(f'{n} {i}', c, bev, shade=True); o.parent = root; objs.append(o)
    for f in range(0, 90): s = max(.001, lib.settle((f + 1) / 15)); root.scale = (s, s, s); root.rotation_euler = (0, 0, math.radians(-120 * (1 - smooth((f + 1) / 24)) - 14 + 34 * f / 89)); root.keyframe_insert('scale', frame=100 * i + f); root.keyframe_insert('rotation_euler', frame=100 * i + f)
    for o in objs:
        for f, h in ((0, i > 0), (100 * i - 5, i > 0), (100 * i, False), (100 * i + 90, True)):
            if f >= 0: o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
        for a in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(o.animation_data.action, 'layers') else o.animation_data.action.fcurves:
            for q in a.keyframe_points: q.interpolation = 'CONSTANT'
parts.bake('Camera T', SC, c, lambda f: ((0, 0, .46), 6.9, 0, 40, 20, None), 0, 289, None, (.1, 100)); SC.render.film_transparent = True; SC.world = kit.sky('Light', '#FFF1D8', '#DCEBEA', '#A9CDD6', '#FFF6E0', (-.4, -1, .5), 6, .8, 0, 1.0, '#7F8F80'); parts.light('Sun', SC, 'SUN', (-5, -5, 8), (0, 0, 0), 4.0, colour='#FFF0D6', angle=2); SC['blur'] = ''
parts.finish([SC], 'toys.blend', exposure=.10); SC.render.image_settings.color_mode = 'RGBA'; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('toys.blend'), compress=True)
