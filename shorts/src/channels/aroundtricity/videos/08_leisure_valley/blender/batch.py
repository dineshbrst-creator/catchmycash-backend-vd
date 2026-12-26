"""One job on the shared server for several scenes: build a scene's .blend (optional), then render frames of it, scene after scene.
  blender -b --python batch.py -- [build_plan.py+]plan.blend:<outdir>:<width>:<samples>:<frames> ...        one argument per scene; the frames as in render.py"""
import bpy, sys, subprocess, time
B = bpy.app.binary_path
for part in sys.argv[sys.argv.index('--') + 1:]:
    what, out, w, spp, spec = part.split(':'); script, _, blend = what.rpartition('+'); t = time.time()
    for cmd in ([[B, '-b', '--python-exit-code', '3', '--python', script]] if script else []) + [[B, '-b', '--python', 'render.py', '--', blend, out, w, spp, spec]]:
        r = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
        for l in r.stdout:                                       # each finished frame shows in the job's log at once
            if any(k in l for k in ('Error', 'Traceback', 'SAVED', 'DONE', 'FRAME', 'line ')) and 'HIPEW' not in l: print(l.rstrip()[:300], flush=True)
        if r.wait(): print(f'EXIT {r.returncode} {" ".join(cmd[3:])}', flush=True); break      # a scene that was not built is not rendered from its last file
    print(f'PART {part.split(":")[1]} {spec} {time.time() - t:.0f} s', flush=True)
print('BATCH DONE')
