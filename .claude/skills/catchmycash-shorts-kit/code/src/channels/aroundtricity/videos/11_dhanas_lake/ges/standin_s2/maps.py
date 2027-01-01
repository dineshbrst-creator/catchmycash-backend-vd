# draft only: stand-in pictures for our Earth Studio shots, drawn with the camera that is in the .esp files. Base = mosaic.npz (satellite), on top = the last 3D top views of scene H, so that the lake itself is sharp.
# standin.py <out root>  ->  <out root>/<shot>/footage/<shot>_NN.jpeg (540 x 960) + track_<shot>.json (same format as map_track.ts writes)
import sys, json, math, os, glob, numpy as np, cv2; sys.path.insert(0, '/home/user/dhanas/work'); from pre import find
D = '/home/user/catchmycash-backend-vd/shorts/src/channels/aroundtricity/videos/11_dhanas_lake/ges/'; C = (76.758912, 30.767463); R0 = 6371010.0; W, H = 1080, 1920; OUT = sys.argv[1]; HF = sys.argv[2]
z = np.load('/home/user/dhanas/sr/mosaic.npz'); M, X0, Y1, PX = z['m'], float(z['x0']), float(z['y1']), float(z['px'])
LIM = {'longitude': (-180, 180), 'latitude': (-89.9999, 89.9999)}
def cams(f):
    s = json.load(open(f))['scenes'][0]; o = []
    for k in ('longitude', 'latitude', 'altitude'): q = find(s, k); lo = q['value'].get('minValueRange', LIM.get(k, (0, 1))[0]); hi = q['value'].get('maxValueRange', LIM.get(k, (0, 1))[1]); o.append([k_['value'] * (hi - lo) + lo for k_ in q['keyframes']])
    return np.stack(o, 1)
W20 = 2 * math.tan(math.pi / 18) * 1080 / 1920
def top(f):     # width of the picture of scene H, metres, north up, middle = plant
    return 320 * 1.065 ** (f - 114)
def soft(w, h, m=.10):
    x = np.minimum(np.arange(w) + .5, w - np.arange(w) - .5) / w; y = np.minimum(np.arange(h) + .5, h - np.arange(h) - .5) / h; s = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); return np.minimum(s(x / m)[None, :], s(y / (m * w / h))[:, None]).astype(np.float32)
TOPS = {f: cv2.cvtColor(cv2.imread(f'{HF}/h{f:04d}.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32) for f in (114, 118) if os.path.exists(f'{HF}/h{f:04d}.jpg')}; SOFT = soft(1080, 1920, .22)
PLC = json.load(open(D + '../blender/place.json')); 
def lakes(f):     # only the two basins and a soft rim, for the wide views
    t = top(f) / 1080; a = np.zeros((1920, 1080), np.uint8)
    for k in ('upper', 'lower'): cv2.fillPoly(a, [np.round(np.stack([np.array(PLC[k])[:, 0] / t + 540, 960 - np.array(PLC[k])[:, 1] / t], 1)).astype(np.int32)], 255)
    r = int(12 / t) | 1; a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))); return cv2.GaussianBlur(a, (0, 0), 7 / t).astype(np.float32) / 255 * SOFT
LK = {f: lakes(f) for f in TOPS}
def rot(c, hd): a = math.radians(hd); return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) if c else None
u, v = np.meshgrid(np.arange(W) + .5 - W / 2, np.arange(H) + .5 - H / 2); u, v = u.astype(np.float32), v.astype(np.float32)
KX, KY = math.radians(1) * R0 * math.cos(math.radians(C[1])), math.radians(1) * R0
def frame(cam, head):
    w = (cam[2] - 368) * W20; m = w / W; h = math.radians(head); cx, cy = (cam[0] - C[0]) * KX, (cam[1] - C[1]) * KY
    r, d = u * m, -v * m; E = cx + r * math.cos(h) + d * math.sin(h); N = cy - r * math.sin(h) + d * math.cos(h)          # right = east turned by the heading, up = north turned
    small = m > PX * 1.5; B = M; px = PX; k = 1
    if small: k = int(min(8, max(2, round(m / PX)))); B = PYR[k]; px = PX * k
    im = cv2.remap(B, ((E - X0) / px - .5).astype(np.float32), ((Y1 - N) / px - .5).astype(np.float32), cv2.INTER_CUBIC if not small else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    near = 1 - np.clip((w - 800) / 1100, 0, 1)
    if near > 0:          # close views: the forest of the satellite picture gets the trees of the 3D model
        t = top(118) / 1080; a = cv2.remap(FOR, ((E - X0) / PX - .5).astype(np.float32), ((Y1 - N) / PX - .5).astype(np.float32), cv2.INTER_LINEAR)[..., None] * near; tt = TILE if m <= t * 1.3 else cv2.GaussianBlur(TILE, (0, 0), m / t * .42)
        k = cv2.remap(tt, (E / t).astype(np.float32) % tt.shape[1], (-N / t).astype(np.float32) % tt.shape[0], cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); im = im * (1 - a) + k * a
    for f in sorted(TOPS, reverse=True):          # wide views first, sharper ones on top
        t = top(f) / 1080
        if t * 1080 < w * .05 and f != 118: continue
        q = TOPS[f]; kw = np.clip((w - 680) / 500, 0, 1); s = SOFT * (1 - kw) + LK[f] * kw
        if m > t * 1.6: kk = m / t; q = cv2.GaussianBlur(q, (0, 0), kk * .42)
        U = (E / t + 540 - .5).astype(np.float32); V = (-N / t + 960 - .5).astype(np.float32); a = cv2.remap(s, U, V, cv2.INTER_LINEAR, borderValue=0)[..., None]; im = im * (1 - a) + cv2.remap(q, U, V, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * a
    return np.clip(im, 0, 255).astype(np.uint8)
q = M.astype(np.float32); FOR = cv2.GaussianBlur(((q[..., 1] - q[..., 0] > 9) & (q.mean(2) < 72)).astype(np.float32), (0, 0), 5); FOR = np.clip((FOR - .55) / .3, 0, 1)
T0 = TOPS[118][1440:1880, 600:1040]; T0 = T0 - cv2.GaussianBlur(T0, (0, 0), 60) + T0.mean((0, 1)); T0 = np.hstack([T0, T0[:, ::-1]]); TILE = np.vstack([T0, T0[::-1]])
PYR = {k: cv2.resize(M, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA) for k in range(2, 9)}
def row(cam, head):      # camera [x, y, z] and the After Effects angles of a camera that looks straight down with this heading (world = Rx Ry Rz, x right, y down, z forward)
    lo, la = math.radians(cam[0]), math.radians(cam[1]); r = R0 + cam[2]; up = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]); e = np.array([-math.sin(lo), math.cos(lo), 0]); n = np.cross(up, e); h = math.radians(head)
    rt = e * math.cos(h) - n * math.sin(h); fw = n * math.cos(h) + e * math.sin(h); Q = np.stack([rt, -fw, -up], 1); b = math.asin(max(-1, min(1, Q[0, 2]))); a = math.atan2(-Q[1, 2], Q[2, 2]); g = math.atan2(-Q[0, 1], Q[0, 0]); return [*(up * r).round(3).tolist(), *(round(math.degrees(t), 6) for t in (a, b, g))]
for n, hd in (('01_Raft_to_Space', 0), ('02_Panel_Site_v2', 0), ('03_Four_Km', 304))[int(sys.argv[3])::3]:
    c = cams(D + n + '.esp'); d = f'{OUT}/{n}/footage'; os.makedirs(d, exist_ok=True); N = len(c) - 1; wd = len(str(N - 1)); last = None
    for i in range(N):
        im = last if i and np.allclose(c[i], c[i - 1], atol=1e-9) else frame(c[i], hd); last = im; cv2.imwrite(f'{d}/{n}_{i:0{wd}d}.jpeg', cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [1, 95])
    json.dump({'fovV': 20, 'earthR': 6371010, 'frames': [row(c[i], hd) for i in range(N)]}, open(f'{OUT}/track_{n}.json', 'w'), separators=(',', ':')); print(n, N, 'pictures, widths', [round((c[i][2] - 368) * W20) for i in (0, N // 4, N // 2, N - 1)])
