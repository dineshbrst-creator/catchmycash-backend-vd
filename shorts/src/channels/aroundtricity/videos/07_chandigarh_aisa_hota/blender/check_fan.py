"""The gap between the hand fan and everything under it, for every frame it is in the picture.  blender -b plan.blend --python check_fan.py     (or: python check_fan.py plan.blend, with the bpy module)
One height map of the finished city (frame 700, rays straight down, the fan hidden), then many points of the fan in every frame against it. A gap below zero means that the fan cuts through the city. Exit code 1 then."""
import sys, bpy, numpy as np
from mathutils import Euler, Matrix, Vector
if not bpy.data.filepath: bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
sc = next(s for s in bpy.data.scenes if s.name.startswith('F ')); home = bpy.data.collections['Hand fan']; O = [o for o in home.objects if o.type == 'MESH']; vl = sc.view_layers[0]; rng = np.random.default_rng(1); STEP = 1.5
piv = home.objects['Hand']; act = piv.animation_data.action; curves = act.fcurves if hasattr(act, 'fcurves') else [c for l in act.layers for s in l.strips for b in s.channelbags for c in b.fcurves]; C = {(c.data_path, c.array_index): c for c in curves}
def pose(f): g = lambda p, d: [C[(p, i)].evaluate(f) if (p, i) in C else d for i in range(3)]; return Matrix.LocRotScale(Vector(g('location', 0)), Euler(g('rotation_euler', 0)), Vector(g('scale', 1)))
rest = {o.name: piv.matrix_world.inverted() @ o.matrix_world for o in O}; P = {}
for o in O: n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); co = co if n < 4000 else co[rng.choice(n, 4000, replace=False)]; m = np.array(rest[o.name]); P[o.name] = co @ m[:3, :3].T + m[:3, 3]
for o in O: o.hide_viewport = True
sc.frame_set(700); dg = vl.depsgraph; X, Y = np.arange(-60, 60.1, STEP), np.arange(-45, 75.1, STEP); Z = np.full((len(X), len(Y)), -99.0)
for i, x in enumerate(X):
    for j, y in enumerate(Y):
        hit, at, *_ = sc.ray_cast(dg, Vector((x, y, 30)), Vector((0, 0, -1))); Z[i, j] = at.z if hit else -99      # from 30: the straight roads that flew off hang far above
R = []
for f in range(636, 751):
    m = np.array(pose(f)); best = (99, '', 0, 0, 0)
    for n, p in P.items():
        q = p @ m[:3, :3].T + m[:3, 3]; i, j = np.rint((q[:, 0] - X[0]) / STEP).astype(int), np.rint((q[:, 1] - Y[0]) / STEP).astype(int); ok = (i >= 0) & (i < len(X)) & (j >= 0) & (j < len(Y)); q, i, j = q[ok], i[ok], j[ok]
        if len(q): g = q[:, 2] - Z[i, j]; k = int(g.argmin()); best = min(best, (round(float(g[k]), 2), n, round(float(q[k, 0])), round(float(q[k, 1])), round(float(Z[i[k], j[k]]), 1)))
    R.append((f, *best))
bad = [r[0] for r in R if r[1] < 0]; print(f'height map {Z.shape}, {Z[Z > -90].min():.1f} to {Z.max():.1f}; fan check: {len(R)} frames, lowest gaps (frame, gap, part, x, y, height below):', sorted(R, key=lambda r: r[1])[:5]); print('frames in which the fan cuts through something:', bad); sys.stdout.flush()
if bad: sys.exit(1)
