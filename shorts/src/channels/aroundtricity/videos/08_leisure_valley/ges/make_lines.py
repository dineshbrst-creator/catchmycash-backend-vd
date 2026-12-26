"""Writes lines.json: the shapes drawn on the real maps, all from OpenStreetMap data (longitude, latitude).
   python3 make_lines.py <valley.npz>      (valley.npz comes from blender/make_valley.py)
belt = the mapped parkland outline from Sector 1 to Sector 53, stream = the mapped line of the valley floor inside it, slab = the piece of land the 3D model shows."""
import json, math, sys, os
import numpy as np
from shapely.geometry import LineString, Polygon
Z = np.load(sys.argv[1]); A = math.radians(55); LON, LAT = 76.7665, 30.743                # the model's origin = the last camera point of 04_Valley; 1 unit = 100 m, +y = heading 55 degrees
def ll(P): P = np.asarray(P, float)[:, :2]; e, n = 100 * (P[:, 0] * math.cos(A) + P[:, 1] * math.sin(A)), 100 * (-P[:, 0] * math.sin(A) + P[:, 1] * math.cos(A)); return [[round(LON + a / 95687, 6), round(LAT + b / 110860, 6)] for a, b in zip(e, n)]
belt = Polygon(Z['ring'][:, :2]).buffer(0); belt = max(belt.geoms, key=lambda g: g.area) if belt.geom_type != 'Polygon' else belt; s = belt.simplify(.07); s = s if s.geom_type == 'Polygon' else belt.simplify(.03)
line = LineString(Z['axis'][:, :2]).simplify(.05); inside = line.intersection(belt.buffer(.3)); parts = list(getattr(inside, 'geoms', [inside])); parts = [p for p in parts if p.length > .5]
P = np.concatenate([np.array(p.coords) for p in sorted(parts, key=lambda q: -np.array(q.coords)[:, 1].max())]); P = P[np.argsort(-P[:, 1], kind='stable')] if P[0, 1] < P[-1, 1] else P
Q = LineString(P); n = 160; even = np.array([Q.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)])
out = {'belt': ll(np.array(s.exterior.coords)), 'stream': ll(even), 'slab': ll([(-16.5, -41.5), (16.5, -41.5), (16.5, 46.5), (-16.5, 46.5)])}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lines.json'), 'w'), separators=(',', ':'))
print({k: len(v) for k, v in out.items()}, f'belt {belt.area:.0f} ha -> {s.area:.0f} ha, y {belt.bounds[1]:.1f}..{belt.bounds[3]:.1f}; stream {Q.length / 10:.2f} km, y {P[:, 1].min():.1f}..{P[:, 1].max():.1f}')
