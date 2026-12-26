"""H, the clue on the table (reel frames 168-241, "toh ek surprising connection nazar aayega"): the real Chandigarh photo falls back from the camera onto a teal table; a rose, a footbridge and white flowers pop up on small stands;
a dotted line joins them and ends at a question mark. The answer (8 km, one valley) is not given here.
blender -b --python build_hook.py   ->  hook.blend        Needs photo_valley.jpg (the kit's CC0 photo) beside the script; it is not in the repository."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
import lib, kit, parts
SC = lib.start(30, 168, 243); SC.name = 'H Hook table'
from valley_model import *
from flora import *
from toys import t_rose, t_bridge, t_white
from kit import pchip, pixel, CAMF, basis
col = lambda n: (lambda c: (SC.collection.children.link(c), c)[1])(bpy.data.collections.new(n)); SET, TOYS, SIGNS = col('Table'), col('Souvenirs'), col('Signs'); materials(); flora_materials(); FR = range(168, 244)
table(SET, 0.0, 60); M['tablerim'] = mat('Rim teal', S('#14525D'), .4)
# ------------------------------------------------------------------ three small stands
def toy(name, at, f0, build):
    root = lib.empty(name, TOYS, at)
    for k, n, bev in build(): o = k.build(f'{name} {n}', TOYS, bev, shade=True); o.parent = root
    for f in FR: s = max(.001, lib.settle((f - f0) / 15)); root.scale = (s, s, s); root.rotation_euler = (0, 0, math.radians(-46 * (1 - smooth((f - f0) / 20)) + 7 * math.sin((f - f0) * .05))); root.keyframe_insert('scale', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    return root
PX = (-1.80, .05, 1.90); Y_ = -1.55; toy('Rose', (PX[0], Y_, 0), 181, t_rose); toy('Bridge', (PX[1], Y_, 0), 188, t_bridge); toy('White flowers', (PX[2], Y_, 0), 195, t_white)
# ------------------------------------------------------------------ the dotted line and the question mark
ctl = [(-3.6, -3.0), (-2.9, -2.62), (PX[0], -2.50), (-1.02, -2.30), (PX[1], -2.52), (.90, -2.34), (PX[2], -2.44), (2.62, -2.0), (2.86, -1.15), (2.55, -.45), (2.12, -.30)]; P = []
for i in range(len(ctl) - 1):                                     # Catmull-Rom through the points
    p0, p1, p2, p3 = [np.array(ctl[min(max(j, 0), len(ctl) - 1)]) for j in (i - 1, i, i + 1, i + 2)]
    for t in np.linspace(0, 1, 40, endpoint=False): P.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
P = np.array(P); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; fr = light_material('threadlight', '#FFC23A', 2.4, (.30, .56, 0.0)); tube_line('Dotted line', SIGNS, np.c_[P, 0 * L_ + .05], .040, 'threadlight', {'yy': -L_}, 10)
root, head, ring, bits = coin('q', SIGNS, '?', '#F2A91C', (2.02, -.02, 0), .56, .50)
for f in FR:
    s = max(.001, lib.settle((f - 219) / 14)); root.scale = (s, s, s); root.keyframe_insert('scale', frame=f); g = clamp((f - 221) / 18); ring.scale = (.5 + 1.6 * smooth(g),) * 2 + (1,); ring.keyframe_insert('scale', frame=f)
    for c in bits + [ring]: c.hide_render = f < 219 or (c is ring and g >= 1); c.keyframe_insert('hide_render', frame=f)
# ------------------------------------------------------------------ camera
def pose(f): u = smooth((f - 168) / 74); return (0, lerp(.10, .02, u), .35), lerp(11.7, 11.0, u), lerp(-8, 4, u), lerp(54, 47, u), 34, None
parts.bake('Camera H', SC, SET, pose, 168, 243, 5.6, (.05, 500))
for f in FR: head.rotation_euler = (-math.radians(pose(f)[3]) * .8, 0, 0); head.keyframe_insert('rotation_euler', frame=f); root.rotation_euler = (0, 0, math.radians(pose(f)[2])); root.keyframe_insert('rotation_euler', frame=f)
# ------------------------------------------------------------------ the photo: full screen at first, then it falls back and leans on its stand
W, H, B = 5.10, 5.10 * 751 / 1000, .20; m = bpy.data.materials.new('Photo'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(HERE, 'photo_valley.jpg')); t.image.pack(); t.interpolation = 'Cubic'; uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'uv'; nt.links.new(uvn.outputs[0], t.inputs[0]); hs = nt.nodes.new('ShaderNodeVectorMath'); hs.operation = 'SCALE'; hs.inputs['Scale'].default_value = .74; nt.links.new(t.outputs[0], hs.inputs[0]); nt.links.new(hs.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .10; b.inputs['Roughness'].default_value = .6; b.inputs['Specular IOR Level'].default_value = .15; M['photo'] = m
k = Mesh(); k.box((-W / 2 - B, -H / 2 - B, -.045), (W / 2 + B, H / 2 + B, 0), 'cream'); fr_ = k.build('Photo frame', SET, .02); me = bpy.data.meshes.new('Photo print'); me.from_pydata([(-W / 2, -H / 2, .006), (W / 2, -H / 2, .006), (W / 2, H / 2, .006), (-W / 2, H / 2, .006)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='uv'); [setattr(uv.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); pr = bpy.data.objects.new('Photo print', me); SET.objects.link(pr); pr.parent = fr_
fr_.rotation_mode = 'QUATERNION'; REST = Vector((-.02, 1.86, 1.36)); QR = Matrix.Rotation(math.radians(33), 3, 'X').to_quaternion(); last = None
for f in FR:
    c, r, u, bb, _ = CAMF['Camera H', f]; Q0 = Matrix((r, u, bb)).transposed().to_quaternion(); u_ = clamp((f - 171) / 17); g = 1 - (1 - u_) ** 3; wob = .10 * math.exp(-max(0, f - 188) / 5) * math.sin(max(0, f - 188) * .8); near = c - bb * (3.05 + .02 * (f - 168)) + r * .15; p = near.lerp(REST, g); p.z += .9 * math.sin(math.pi * g) * .3; q = Q0.slerp(QR, smooth(u_ * 1.15)); q = (Matrix.Rotation(math.radians(-7 * math.sin(math.pi * g)) + wob * .25, 3, 'Z').to_quaternion() @ q)
    if last and last.dot(q) < 0: q.negate()
    last = q.copy(); fr_.location = p; fr_.rotation_quaternion = q; fr_.keyframe_insert('location', frame=f); fr_.keyframe_insert('rotation_quaternion', frame=f)
k = Mesh(); k.tube([Vector((-1.5, 2.6, 0)), Vector((-1.5, 2.25, 1.2))], [.05, .05], 10, 'steel'); k.tube([Vector((1.5, 2.6, 0)), Vector((1.5, 2.25, 1.2))], [.05, .05], 10, 'steel'); st = k.build('Photo stand', SET, shade=True)
for f in FR: st.scale = (1, 1, max(.001, smooth((f - 172) / 10))); st.keyframe_insert('scale', frame=f)
studio(SC, 'Hook'); parts.light('Sun', SC, 'SUN', (-62, -46, 70), (0, 0, 0), 4.4, colour='#FFEDD0', angle=1.6); key_values(FR, [(fr, lambda f: 0.0 - float(L_[-1] + .2) * smooth((f - 197) / 25)), ] + [(q, lambda f: 0.0) for q in AIR['amount']]); SC['blur'] = '168-188'; parts.finish([SC], 'hook.blend', exposure=.20)
for f in (168, 176, 190, 215, 240): print(f, {n: [round(v) for v in pixel('Camera H', f, p)] for n, p in (('rose', (PX[0], Y_, .6)), ('bridge', (PX[1], Y_, .4)), ('white', (PX[2], Y_, .5)), ('q', (2.02, -.02, 1.06)), ('low', (0, -2.55, 0)))})
