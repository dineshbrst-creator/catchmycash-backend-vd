"""Render frames of trees.blend with Cycles on the GPU (CUDA).
  blender -b --python render.py -- trees.blend <outdir> <width> <samples> <frames: 254-308,418-459 or 254,300 or 254-308/6 (every 6th)>
  or: ... <samples> times:model_times.json[:108-131,349-517/6]   (v2: reel frame -> frame of the scene, fractions too; files are named by the reel frame)
Files are named by their reel frame (f0254.png). Frames that exist are skipped, so a stopped render continues."""
import bpy, sys, os, time, json
a = sys.argv[sys.argv.index('--') + 1:]; blend, out, w, spp, spec = a[0], a[1], int(a[2]), int(a[3]), a[4]
SH = [('01', 254, 308), ('02', 418, 459), ('03', 460, 632), ('04', 866, 1073), ('05', 1179, 1419), ('06', 1580, 1718), ('07', 1809, 2003), ('08', 2126, 2381)]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); sc = bpy.context.scene; sc.timeline_markers.clear()
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'CUDA'; p.get_devices()
for d in p.devices: d.use = d.type == 'CUDA'
sc.cycles.device = 'GPU'; print('CUDA', [d.name for d in p.devices if d.use]); sc.cycles.samples = spp; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, w * 16 // 9, 100; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 30; os.makedirs(out, exist_ok=True)
M = None
if spec.startswith('times:'):
    _, tf, *rest = spec.split(':'); M = {int(k): float(v) for k, v in json.load(open(tf)).items()}; spec = rest[0] if rest else f'{min(M)}-{max(M)}'
F = [f for s in spec.split(',') for r, _, st in [s.partition('/')] for f in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1, int(st or 1)) if M is None or f in M]; now = None; T = time.time()
for f in F:
    m = f if M is None else M[f]; n = next(k for k, x, y in SH if x <= m < y + 1); q = os.path.join(out, f'f{f:04d}.png')
    if os.path.exists(q): continue
    if n != now:
        now = n; sc.camera = next(o for o in bpy.data.objects if o.type == 'CAMERA' and o.name.startswith('CAM ' + n))
        for c in sc.collection.children:
            if c.name[:2].isdigit(): c.hide_render = not c.name.startswith(n)
    t = time.time(); sc.frame_set(int(m), subframe=m - int(m)); sc.render.filepath = os.path.abspath(q + '.tmp.png'); bpy.ops.render.render(write_still=True); os.replace(q + '.tmp.png', q); print(f'FRAME {f} {time.time() - t:.1f} s', flush=True)
print(f'DONE {len(F)} frames in {time.time() - T:.0f} s')
