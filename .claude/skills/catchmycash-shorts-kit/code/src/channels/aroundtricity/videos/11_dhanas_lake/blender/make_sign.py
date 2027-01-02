"""The outlines for the big sign of the hook: CHANDIGARH letter by letter with the places of its bulbs, the same name in Hindi and in Punjabi (shaped with HarfBuzz, so the vowel signs sit right), and the question mark. -> sign.json (metres; x = along the sign, y = up)
  python make_sign.py <folder with the .woff2 files: poppins-latin-800, poppins-devanagari-700, mukta-mahee-gurmukhi-800> [check picture]
Needs fontTools, brotli, uharfbuzz, shapely (+ PIL for the picture). Fonts: Poppins, Mukta Mahee (both SIL Open Font License)."""
import json, os, sys, glob, io
import numpy as np, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, MultiPolygon, LineString
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]
def font(part):
    f = TTFont(glob.glob(f'{D}/*{part}*.woff2')[0]); f.flavor = None; b = io.BytesIO(); f.save(b); return f, hb.Font(hb.Face(b.getvalue()))
def flat(glyphs, name, step=10):
    """the outline of a glyph as polygons (curves cut into short lines)"""
    pen = DecomposingRecordingPen(glyphs); glyphs[name].draw(pen); C, c, p = [], [], (0, 0)
    for op, a in pen.value:
        if op == 'moveTo': c = [a[0]]; p = a[0]
        elif op == 'lineTo': c.append(a[0]); p = a[0]
        elif op == 'qCurveTo':
            on = a[-1]; off = list(a[:-1])
            for i, q in enumerate(off):
                e = on if i == len(off) - 1 else ((q[0] + off[i + 1][0]) / 2, (q[1] + off[i + 1][1]) / 2)
                for t in np.linspace(0, 1, step + 1)[1:]: c.append(((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * q[0] + t * t * e[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * q[1] + t * t * e[1]))
                p = e
        elif op == 'curveTo':
            q, r, e = a
            for t in np.linspace(0, 1, step + 1)[1:]: u = 1 - t; c.append(tuple(u ** 3 * p[k] + 3 * u * u * t * q[k] + 3 * u * t * t * r[k] + t ** 3 * e[k] for k in (0, 1)))
            p = e
        else: C.append(c); c = []
    return [k for k in C if len(k) > 2]
def shape(contours):                                              # outlines -> one clean area: filled where the signed turns add up (TrueType: outer one way, holes the other)
    P = [Polygon(c).buffer(0) for c in contours]; area = lambda c: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) / 2; main = np.sign(area(max(contours, key=lambda c: abs(area(c)))))
    return unary_union([p for p, c in zip(P, contours) if np.sign(area(c)) == main]).difference(unary_union([p for p, c in zip(P, contours) if np.sign(area(c)) != main]))
def text(part, s, script=None, lang=None):
    f, h = font(part); g = f.getGlyphSet(); order = f.getGlyphOrder(); b = hb.Buffer(); b.add_str(s); b.guess_segment_properties()
    if script: b.script, b.language = script, lang
    hb.shape(h, b); x, out = 0, []
    for i, q in zip(b.glyph_infos, b.glyph_positions):
        c = flat(g, order[i.codepoint]); assert i.codepoint, f'missing glyph in {s}'
        if c: out.append(shape([[(a + x + q.x_offset, v + q.y_offset) for a, v in k] for k in c]))
        x += q.x_advance
    return out, x, f['head'].unitsPerEm, f['OS/2'].sCapHeight if hasattr(f['OS/2'], 'sCapHeight') else 700
polys = lambda a: [p for p in (a.geoms if isinstance(a, MultiPolygon) else [a]) if p.area > 0]
def pack(a, k, dx, dy=0.0):
    a = a.simplify(1.2); return [[[[round((x + dx) * k, 4), round((y + dy) * k, 4)] for x, y in r.coords[:-1]] for r in (p.exterior, *p.interiors)] for p in polys(a)]
def bulbs(a, k, dx, inset, gap):                                  # a row of bulbs that runs round inside the letter
    out = []
    for p in polys(a.buffer(-inset / k)):
        for r in (p.exterior, *p.interiors):
            L = r.length * k; n = max(3, round(L / gap)); out += [[round((q.x + dx) * k, 3), round(q.y * k, 3)] for q in (r.interpolate(i / n, normalized=True) for i in range(n))]
    keep = []
    for b in out:
        if all((b[0] - c[0]) ** 2 + (b[1] - c[1]) ** 2 > (gap * .62) ** 2 for c in keep): keep.append(b)
    return keep
CAP, TRACK = 6.3, 62                                              # height of the capitals in metres, extra space between the letters (font units)
G, w, em, cap = text('poppins-latin-800', 'CHANDIGARH'); k = CAP / cap; f, h = font('poppins-latin-800'); adv = [f['hmtx'][f.getBestCmap()[ord(c)]][0] for c in 'CHANDIGARH']; W = w + TRACK * 9; L = []
for i, a in enumerate(G): dx = TRACK * i - W / 2; x0, _, x1, y1 = a.bounds; L.append({'c': 'CHANDIGARH'[i], 'x': [round((x0 + dx) * k, 3), round((x1 + dx) * k, 3)], 'top': round(y1 * k, 3), 'shape': pack(a, k, dx), 'bulbs': bulbs(a, k, dx, .44, .56)})
out = {'cap': CAP, 'width': round(W * k, 2), 'letters': L}
Q, w, em, cap = text('poppins-latin-800', '?'); k = 15.0 / cap; x0, _, x1, _ = Q[0].bounds; out['ask'] = {'h': 15.0, 'shape': pack(Q[0], k, -(x0 + x1) / 2), 'bulbs': bulbs(Q[0], k, -(x0 + x1) / 2, .95, .95)}
for name, part, s, scr, lang, high in (('hindi', 'poppins-devanagari-700', 'चंडीगढ़', 'Deva', 'hi', 2.5), ('punjabi', 'mukta-mahee-gurmukhi-800', 'ਚੰਡੀਗੜ੍ਹ', 'Guru', 'pa', 2.5)):
    q, w, em, _ = text(part, s, scr, lang); a = unary_union(q); x0, y0, x1, y1 = a.bounds; k = high / (y1 - y0); out[name] = {'text': s, 'w': round((x1 - x0) * k, 3), 'h': high, 'shape': pack(a, k, -(x0 + x1) / 2, -y0)}
json.dump(out, open(f'{HERE}/sign.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('sign', out['width'], 'm wide, bulbs', sum(len(l['bulbs']) for l in L), '+', len(out['ask']['bulbs']), '| hindi', out['hindi']['w'], 'm, punjabi', out['punjabi']['w'], 'm |', os.path.getsize(f'{HERE}/sign.json') // 1024, 'KB')
if len(sys.argv) > 2:
    from PIL import Image, ImageDraw
    I = Image.new('RGB', (1500, 640), '#0B2A3A'); d = ImageDraw.Draw(I); s = 1400 / out['width']
    def draw(S, ox, oy, s, col):
        for p in S:
            d.polygon([(ox + x * s, oy - y * s) for x, y in p[0]], fill=col)
            for hole in p[1:]: d.polygon([(ox + x * s, oy - y * s) for x, y in hole], fill='#0B2A3A')
    for l in L: draw(l['shape'], 750, 200, s, '#B0311E'); [d.ellipse((750 + x * s - 3, 200 - y * s - 3, 750 + x * s + 3, 200 - y * s + 3), fill='#FFE08A') for x, y in l['bulbs']]
    draw(out['hindi']['shape'], 380, 420, 60, '#FFFFFF'); draw(out['punjabi']['shape'], 950, 420, 60, '#FFFFFF'); draw(out['ask']['shape'], 1320, 600, 22, '#FFB31A'); [d.ellipse((1320 + x * 22 - 4, 600 - y * 22 - 4, 1320 + x * 22 + 4, 600 - y * 22 + 4), fill='#FFF3C0') for x, y in out['ask']['bulbs']]
    I.save(sys.argv[2])
