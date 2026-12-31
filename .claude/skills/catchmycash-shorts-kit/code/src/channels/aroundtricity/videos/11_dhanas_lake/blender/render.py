"""Render frames of one of this reel's .blend files with Cycles on the GPU (CUDA).
  blender -b --python render.py -- hook.blend <outdir> <width> <samples> <frames>      frames: h44-158,s200-240/2 or h46,h100 (first letter of the scene name + reel frame)
Files are named by scene and reel frame (h0046.png). Frames that exist in the wanted width are skipped, so a stopped render continues. Motion blur: the scene property "blur" (frame ranges). "shift" = Blender frame minus reel frame (the ending is built in frames before 0, so that it runs into the opening)."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; blend, out, w, spp, spec = a[0], a[1], int(a[2]), int(a[3]), a[4]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); SC = {s.name[0].lower(): s for s in bpy.data.scenes}
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'CUDA'; p.get_devices()
for d in p.devices: d.use = d.type == 'CUDA'
print('CUDA', [d.name for d in p.devices if d.use]); os.makedirs(out, exist_ok=True)
for s in SC.values(): s.cycles.device = 'GPU'; s.cycles.samples = spp; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, round(w * s.get('tall', 16 / 9)), 100; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if s.render.film_transparent else 'RGB'; s.render.image_settings.compression = 30; s.cycles.denoising_use_gpu = True
blur = lambda s, f: any(int(r.split('-')[0]) <= f <= int(r.split('-')[1]) for r in s.get('blur', '').split(',') if r)
wide = lambda q: int.from_bytes(open(q, 'rb').read(20)[16:], 'big')      # a PNG's width, from its header
T = time.time(); n = 0
for part in spec.split(','):
    r, _, st = part[1:].partition('/'); s = SC[part[0]]; bpy.context.window.scene = s
    for f in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1, int(st or 1)):
        q = os.path.join(out, f'{part[0]}{f:04d}.png')
        if os.path.exists(q) and wide(q) == w: continue      # a test still of another size with the same name is rendered again (D142)
        t = time.time(); s.frame_set(f + int(s.get('shift', 0))); s.render.use_motion_blur = blur(s, f); s.render.filepath = os.path.abspath(q + '.tmp.png'); bpy.ops.render.render(write_still=True, scene=s.name); os.replace(q + '.tmp.png', q); n += 1; print(f'FRAME {part[0]}{f} {time.time() - t:.1f} s', flush=True)
print(f'DONE {n} frames in {time.time() - T:.0f} s')
