"""One job on the shared server for several scenes: build a scene's .blend (optional), then render frames of it, scene after scene.
  blender -b --python batch.py -- [build_plan.py+]plan.blend:<outdir>:<width>:<samples>:<frames> ...        one argument per scene; the frames as in render.py"""
import bpy, sys, subprocess, time
B = bpy.app.binary_path
for part in sys.argv[sys.argv.index('--') + 1:]:
    what, out, w, spp, spec = part.split(':'); script, _, blend = what.rpartition('+'); t = time.time()
    for cmd in ([[B, '-b', '--python', script]] if script else []) + [[B, '-b', '--python', 'render.py', '--', blend, out, w, spp, spec]]:
        r = subprocess.run(cmd, capture_output=True, text=True); tail = [l for l in (r.stdout + r.stderr).splitlines() if any(k in l for k in ('Error', 'Traceback', 'SAVED', 'DONE', 'FRAME', 'line '))]; print('\n'.join(tail[-60:]), flush=True)
    print(f'PART {part.split(":")[1]} {spec} {time.time() - t:.0f} s', flush=True)
print('BATCH DONE')
