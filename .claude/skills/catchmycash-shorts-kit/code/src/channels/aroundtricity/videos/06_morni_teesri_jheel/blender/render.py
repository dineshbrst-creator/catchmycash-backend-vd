"""Render frames of sherla.blend with Cycles on the GPU (CUDA).
  blender -b --python render.py -- sherla.blend <outdir> <width> <samples> <frames>      frames: a645-824,b865-1080/2 or a645,d1290 (scene letter + reel frame)
Files are named by scene and reel frame (a0645.png). Frames that exist are skipped, so a stopped render continues."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; blend, out, w, spp, spec = a[0], a[1], int(a[2]), int(a[3]), a[4]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); SC = {s.name[0].lower(): s for s in bpy.data.scenes}
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'CUDA'; p.get_devices()
for d in p.devices: d.use = d.type == 'CUDA'
print('CUDA', [d.name for d in p.devices if d.use]); os.makedirs(out, exist_ok=True)
for s in SC.values(): s.cycles.device = 'GPU'; s.cycles.samples = spp; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, w * 16 // 9, 100; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.compression = 30; s.cycles.denoising_use_gpu = True        # the denoiser on the GPU: 0.4 s a frame instead of 4.7 s, same picture
BLUR = [('b', 1046, 1080), ('c', 1070, 1092), ('e', 1350, 1396)]        # the three fast pushes; no clods or drops are in the air there
T = time.time(); n = 0
for part in spec.split(','):
    r, _, st = part[1:].partition('/'); s = SC[part[0]]; bpy.context.window.scene = s
    for f in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1, int(st or 1)):
        q = os.path.join(out, f'{part[0]}{f:04d}.png')
        if os.path.exists(q): continue
        t = time.time(); s.frame_set(f); s.render.use_motion_blur = any(part[0] == k and x <= f <= y for k, x, y in BLUR); s.render.filepath = os.path.abspath(q + '.tmp.png'); bpy.ops.render.render(write_still=True, scene=s.name); os.replace(q + '.tmp.png', q); n += 1; print(f'FRAME {part[0]}{f} {time.time() - t:.1f} s', flush=True)
print(f'DONE {n} frames in {time.time() - T:.0f} s')
