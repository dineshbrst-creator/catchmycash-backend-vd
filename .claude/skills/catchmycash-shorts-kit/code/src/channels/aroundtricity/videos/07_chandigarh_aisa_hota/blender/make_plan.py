"""plan.npz: the two plan diagrams of the kit (story/Plans_A_B.svg) as smooth maps (u 0..6 columns, v 0..5 rows) -> x, y. 1 unit = 10 px of the drawing, y up, both centred.
The shapes are the kit's own lines, only read and interpolated: B keeps its wide curved base and narrower top.      python make_plan.py plan.npz   (needs numpy, scipy)"""
import re, sys, os, numpy as np
from scipy.interpolate import CubicSpline
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'story', 'Plans_A_B.svg')).read(); L = {}
for p, c in re.findall(r'<polyline points="([^"]+)"[^>]*stroke="(#\w+)"', s):
    q = np.array([tuple(map(float, x.split(','))) for x in p.split()])
    if len(q) == 37: L.setdefault(c, []).append(q)
out = {}; NU, NV = 241, 201; uu, vv = np.linspace(0, 6, NU), np.linspace(0, 5, NV)
for key, c, ctr in (('A', '#5de1b6', (648, 699.5)), ('B', '#ffcc51', (650, 1183))):
    C, R = np.stack(L[c][:7]), np.stack(L[c][7:]); v0 = np.linspace(0, 5, 37); F = CubicSpline(np.arange(7), np.stack([CubicSpline(v0, C[i])(vv) for i in range(7)]))(uu)      # u, v, xy
    err = max(np.abs(F[:, int(round(j * (NV - 1) / 5))][::1] - CubicSpline(np.linspace(0, 6, 37), R[j])(uu)).max() for j in range(6)); print(key, 'largest distance from the drawn rows', round(float(err), 1), 'px of', int(F[..., 0].max() - F[..., 0].min()))
    out[key] = np.stack([(F[..., 0] - ctr[0]) / 10, -(F[..., 1] - ctr[1]) / 10], -1).astype(np.float32); print(key, 'size', np.ptp(out[key].reshape(-1, 2), axis=0).round(1), 'top width', round(float(np.ptp(out[key][:, 0, 0])), 1), 'base width', round(float(np.ptp(out[key][:, -1, 0])), 1))
np.savez_compressed(sys.argv[1], **out)
