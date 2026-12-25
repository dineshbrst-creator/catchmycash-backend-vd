"""Street data for make_city.py from the official OpenStreetMap service, one small tile after the other (finished tiles are skipped). © OpenStreetMap contributors, ODbL.
  python get_osm.py <folder> 76.765 30.725 76.810 30.765 0.005        (west south east north step, in degrees)"""
import os, sys, time, urllib.request
out = sys.argv[1]; x0, y0, x1, y1, st = map(float, sys.argv[2:7]); os.makedirs(out, exist_ok=True)
for i in range(round((x1 - x0) / st)):
    for j in range(round((y1 - y0) / st)):
        a, b = x0 + i * st, y0 + j * st; f = f'{out}/{a:.4f}_{b:.4f}_{st:.4f}.xml'
        if os.path.exists(f) and os.path.getsize(f) > 500: continue
        u = f'https://api.openstreetmap.org/api/0.6/map?bbox={a:.5f},{b:.5f},{a + st:.5f},{b + st:.5f}'
        for _ in range(4):
            try: open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'map-study/1.0'}), timeout=60).read()); break
            except Exception as e: print(a, b, e); time.sleep(3)
        time.sleep(1.0)
