"""ges/lines.json: the lines drawn on the two map shots, as [lon, lat]. © OpenStreetMap contributors (ODbL).
  jm, mm   the middle of Jan Marg and Madhya Marg (from blender/make_city.py, city.npz)
  sectors  the mapped outlines of the city's sectors (Nominatim, polygon_geojson)
  python make_lines.py <city.npz> <sectors.json> lines.json"""
import sys, json, math, numpy as np
C, S = np.load(sys.argv[1]), json.load(open(sys.argv[2])); LON0, LAT0, AZ = 76.78562, 30.74669, math.radians(54.11); KX, KY = 111320 * math.cos(math.radians(30.74)), 110860
def geo(x, y): x, y = float(x), float(y); return [round(LON0 + (x * math.sin(AZ) - y * math.cos(AZ)) / KX, 6), round(LAT0 + (x * math.cos(AZ) + y * math.sin(AZ)) / KY, 6)]
out = {'jm': [geo(a, b) for a, b in C['jm'][::3]], 'mm': [geo(b, a) for a, b in C['mm'][::3]], 'sectors': {k: [[round(a, 6), round(b, 6)] for a, b in v] for k, v in S.items()}}
json.dump(out, open(sys.argv[3], 'w'), separators=(',', ':')); print('jm', len(out['jm']), 'mm', len(out['mm']), 'sectors', len(out['sectors']), 'points', sum(map(len, out['sectors'].values())))
