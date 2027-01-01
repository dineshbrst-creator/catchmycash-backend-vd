# get.py <date ...>: bands B04 B03 B02 (10 m, 16 bit) of clear Sentinel-2 passes for the area of the map shots
import os, sys, json, numpy as np, rasterio
from rasterio.warp import transform; from rasterio.windows import from_bounds; from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='40', GDAL_HTTP_MAX_RETRY='3', CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt')
C = (76.758912, 30.767463); (x,), (y,) = transform('EPSG:4326', 'EPSG:32643', [C[0]], [C[1]]); B = [round(v / 10) * 10 for v in (x - 4700, y - 7600, x + 6900, y + 5800)]
S = json.load(open('/home/user/dhanas/s2/scenes.json')); best = {}
for c, n in S:
    d = n.split('_')[2]
    if d in sys.argv[1:] and (d not in best or c < best[d][0]): best[d] = (c, n)
def one(d):
    f = f'/home/user/dhanas/sr/w_{d}.npz'
    if os.path.exists(f): return d, 'have'
    n = best[d][1]; u = f'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/43/R/FQ/{d[:4]}/{int(d[4:6])}/{n}/'; o = []
    try:
        for b in ('B04', 'B03', 'B02'):
            with rasterio.open(u + b + '.tif') as q: o.append(q.read(1, window=from_bounds(*B, q.transform)))
        a = np.stack(o); np.savez_compressed(f, t=a, b=B, n=n); return d, a.shape, [int(v) for v in np.median(a, (1, 2))], f'{(a[0] == 0).mean():.3f} empty'
    except Exception as e: return d, str(e)[:160]
with ThreadPoolExecutor(7) as e:
    for r in e.map(one, best): print(*r, flush=True)
