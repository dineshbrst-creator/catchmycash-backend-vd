"""Render one shot of street.blend.   python render.py -- street.blend <camera prefix> <first> <last> <step> <width> <height> <samples> <outdir> [GPU]
Frames are named by their reel frame (f0270.png). Existing frames are skipped, so a stopped render continues."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
blend, cam, f0, f1, step, w, h, spp, out = a[0], a[1], *map(int, a[2:8]), a[8]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); sc = bpy.context.scene
sc.timeline_markers.clear(); sc.camera = next(o for o in bpy.data.objects if o.type == 'CAMERA' and o.name.startswith(cam))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.cycles.samples = spp; sc.cycles.denoising_prefilter = 'FAST'
if 'GPU' in a:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'CUDA'; p.get_devices()
    for d in p.devices: d.use = d.type == 'CUDA'
    sc.cycles.device = 'GPU'
other = 'STREET 27' if '16' in cam or cam.startswith('CAM A') else 'STREET 16'
for c in bpy.data.collections:
    if c.name.startswith(other): c.hide_render = True
os.makedirs(out, exist_ok=True); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 30
for f in range(f0, f1 + 1, step):
    p = os.path.join(out, f'f{f:04d}.png')
    if os.path.exists(p): continue
    t = time.time(); sc.frame_set(f); sc.render.filepath = p + '.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.png', p); print(f'FRAME {f} {time.time() - t:.1f} s', flush=True)
