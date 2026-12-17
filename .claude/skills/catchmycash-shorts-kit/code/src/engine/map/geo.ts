// MAP ENGINE: the camera and the projection shared by the overlays, the stand-in background and the Google Earth Studio
// project writer (esp.ts). One camera model drives all three, so the overlays sit where Earth Studio puts the ground.
//
// Camera key: position above the ground (lat, lon, alt in metres above sea level), heading (deg, 0 = north up) and tilt
// (deg, 0 = looking straight down, 90 = horizon). Between keys: cubic ease in-out; altitude moves in log space so a zoom
// from 2,000 km to 500 m feels evenly paced (the way Earth Studio's logarithmic zoom does).

export type CamKey = {t: number; lat: number; lon: number; alt: number; head?: number; tilt?: number; ease?: 'io' | 'lin' | 'out' | 'in'};
export type Cam = {lat: number; lon: number; alt: number; head: number; tilt: number};
export type LonLat = [number, number];

const EASE = {
  io: (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2),
  lin: (u: number) => u,
  out: (u: number) => 1 - Math.pow(1 - u, 3),
  in: (u: number) => u * u * u,
};
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;

// Interpolation happens in LOOK space (the ground point looked at, the slant range, heading, tilt), so the subject stays
// centred while the camera turns or tilts around it; the camera position is derived from the look afterwards.
type Look = {tgt: LonLat; range: number; head: number; tilt: number};
const toLook = (k: CamKey): Look => {
  const head = k.head ?? 0, tilt = k.tilt ?? 0, ti = tilt * Math.PI / 180;
  return {tgt: offset([k.lon, k.lat], head, k.alt * Math.tan(ti)), range: k.alt / Math.cos(ti), head, tilt};
};
const fromLook = (l: Look): Cam => {
  const ti = l.tilt * Math.PI / 180, [lon, lat] = offset(l.tgt, l.head + 180, l.range * Math.sin(ti));
  return {lat, lon, alt: l.range * Math.cos(ti), head: l.head, tilt: l.tilt};
};
export const camAt = (keys: CamKey[], t: number): Cam => {
  const k = keys;
  if (t <= k[0].t) return full(k[0]);
  for (let i = 0; i < k.length - 1; i++) {
    const a = k[i], b = k[i + 1];
    if (t <= b.t) {
      const u = EASE[b.ease ?? 'io']((t - a.t) / Math.max(1e-6, b.t - a.t)), A = toLook(a), B = toLook(b);
      return fromLook({tgt: [lerp(A.tgt[0], B.tgt[0], u), lerp(A.tgt[1], B.tgt[1], u)], range: Math.exp(lerp(Math.log(A.range), Math.log(B.range), u)),
        head: lerp(A.head, B.head, u), tilt: lerp(A.tilt, B.tilt, u)});
    }
  }
  return full(k[k.length - 1]);
};
const full = (k: CamKey): Cam => ({lat: k.lat, lon: k.lon, alt: k.alt, head: k.head ?? 0, tilt: k.tilt ?? 0});

// ---- WGS84 ----
const A = 6378137, E2 = 6.69437999014e-3, R = Math.PI / 180;
type V = [number, number, number];
export const ecef = (lat: number, lon: number, h = 0): V => {
  const la = lat * R, lo = lon * R, n = A / Math.sqrt(1 - E2 * Math.sin(la) ** 2);
  return [(n + h) * Math.cos(la) * Math.cos(lo), (n + h) * Math.cos(la) * Math.sin(lo), (n * (1 - E2) + h) * Math.sin(la)];
};
const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const add = (a: V, b: V, s = 1): V => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s];
const mul = (a: V, s: number): V => [a[0] * s, a[1] * s, a[2] * s];

export type View = {w: number; h: number; fovV: number};   // fovV: vertical field of view, degrees

// The camera basis: D = look direction, U = screen up, Rt = screen right.
const basis = (c: Cam) => {
  const la = c.lat * R, lo = c.lon * R;
  const up: V = [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)];
  const east: V = [-Math.sin(lo), Math.cos(lo), 0];
  const north: V = [-Math.sin(la) * Math.cos(lo), -Math.sin(la) * Math.sin(lo), Math.cos(la)];
  const h = c.head * R, ti = c.tilt * R;
  const fwd = add(mul(north, Math.cos(h)), east, Math.sin(h));
  const right = add(mul(east, Math.cos(h)), north, -Math.sin(h));
  const D = add(mul(up, -Math.cos(ti)), fwd, Math.sin(ti));
  const U = add(mul(fwd, Math.cos(ti)), up, Math.sin(ti));
  return {D, U, Rt: right, up};
};

// A camera POSE: position C and screen basis (D look direction, U screen up, Rt screen right) in Earth-centred metres, plus
// the Earth model that turns (lon, lat, h) into the same coordinates. A keyed camera (camAt) uses WGS84; an Earth Studio
// tracked camera (trackPose) uses Earth Studio's own globe, a sphere of radius 6,371,010 m (measured from its 3D-tracking
// export: every camera position sits at |P| = 6,371,010 + altitude).
export type Pose = {C: V; D: V; U: V; Rt: V; pt: (lon: number, lat: number, h: number) => V; alt: number};
export const poseOf = (c: Cam): Pose => ({C: ecef(c.lat, c.lon, c.alt), ...basis(c), pt: (lon, lat, h) => ecef(lat, lon, h), alt: c.alt});

// Earth Studio's 3D-tracking export (the After Effects .jsx), one row per frame: camera [x, y, z] in Earth-centred metres
// and the After Effects camera rotations [rx, ry, rz] in degrees (world = Rx·Ry·Rz · camera; camera x right, y down,
// z forward), plus the vertical field of view. scripts/map_track.ts writes it to <video>/ges/track.json.
export type Track = {fovV: number; earthR: number; frames: number[][]};
const sphere = (r0: number) => (lon: number, lat: number, h: number): V => {
  const la = lat * R, lo = lon * R, r = r0 + h; return [r * Math.cos(la) * Math.cos(lo), r * Math.cos(la) * Math.sin(lo), r * Math.sin(la)];
};
export const trackPose = (tr: Track, frame: number): Pose => {
  const row = tr.frames[Math.max(0, Math.min(tr.frames.length - 1, Math.round(frame)))];
  const [x, y, z, ax, ay, az] = row, a = ax * R, b = ay * R, g = az * R;
  const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cg = Math.cos(g), sg = Math.sin(g);
  // M = Rx(a) · Ry(b) · Rz(g); columns are the camera axes in world space
  const M = [
    [cb * cg, -cb * sg, sb],
    [sa * sb * cg + ca * sg, -sa * sb * sg + ca * cg, -sa * cb],
    [-ca * sb * cg + sa * sg, ca * sb * sg + sa * cg, ca * cb]];
  const col = (j: number): V => [M[0][j], M[1][j], M[2][j]];
  const C: V = [x, y, z], down = col(1);
  return {C, Rt: col(0), U: [-down[0], -down[1], -down[2]], D: col(2), pt: sphere(tr.earthR), alt: Math.hypot(x, y, z) - tr.earthR};
};

export type Projector = (lon: number, lat: number, h?: number) => {x: number; y: number; vis: boolean};
export const projector = (cam: Cam | Pose, v: View): Projector => {
  const ps = 'C' in cam ? cam : poseOf(cam), {C, D, U, Rt, pt} = ps, f = v.h / 2 / Math.tan((v.fovV * R) / 2);
  return (lon, lat, h = 0) => {
    const P = pt(lon, lat, h), d = sub(P, C), z = dot(d, D);
    const nrm = sub(pt(lon, lat, h + 1), P);   // the ground normal: the point faces the camera if dot(nrm, C - P) > 0
    const vis = z > 1 && dot(nrm, sub(C, P)) > 0;
    return {x: v.w / 2 + (dot(d, Rt) / z) * f, y: v.h / 2 - (dot(d, U) / z) * f, vis};
  };
};

// The inverse: the ground point (h = 0 on the pose's Earth) seen at screen pixel (x, y), or null for the sky. Used to
// trace places on Earth Studio frames (scripts/map_trace.ts).
export const unproject = (ps: Pose, v: View, x: number, y: number, h = 0): LonLat | null => {
  const f = v.h / 2 / Math.tan((v.fovV * R) / 2), rx = (x - v.w / 2) / f, ry = (v.h / 2 - y) / f;
  const dir = add(add(ps.D, ps.Rt, rx), ps.U, ry), n = Math.hypot(...dir), u: V = [dir[0] / n, dir[1] / n, dir[2] / n];
  // iterate: intersect the ray with the sphere through the pose's Earth model at the current guess
  let s = 0, r0 = Math.hypot(...ps.pt(0, 0, h));
  for (let it = 0; it < 6; it++) {
    const b = dot(ps.C, u), c = dot(ps.C, ps.C) - r0 * r0, disc = b * b - c; if (disc < 0) return null;
    s = -b - Math.sqrt(disc); const P = add(ps.C, u, s), lat = Math.asin(P[2] / Math.hypot(...P)) / R, lon = Math.atan2(P[1], P[0]) / R;
    const r1 = Math.hypot(...ps.pt(lon, lat, h)); if (Math.abs(r1 - r0) < 0.01) return [lon, lat]; r0 = r1;
  }
  const P = add(ps.C, u, s); return [Math.atan2(P[1], P[0]) / R, Math.asin(P[2] / Math.hypot(...P)) / R];
};

// metres on the ground per screen pixel at the screen centre (top-down camera)
export const mPerPx = (c: Cam, v: View) => (2 * c.alt * Math.tan((v.fovV * R) / 2)) / v.h;

// distance in metres between two points (haversine)
export const metres = (a: LonLat, b: LonLat) => {
  const dla = (b[1] - a[1]) * R, dlo = (b[0] - a[0]) * R;
  const s = Math.sin(dla / 2) ** 2 + Math.cos(a[1] * R) * Math.cos(b[1] * R) * Math.sin(dlo / 2) ** 2;
  return 2 * 6371000 * Math.asin(Math.sqrt(s));
};
// a point `m` metres from `p` on bearing `deg` (flat approximation, fine below ~50 km)
export const offset = (p: LonLat, deg: number, m: number): LonLat => {
  const b = deg * R, dn = Math.cos(b) * m, de = Math.sin(b) * m;
  return [p[0] + de / (111320 * Math.cos(p[1] * R)), p[1] + dn / 110540];
};

// A camera key that LOOKS AT `target` from `range` metres away (slant distance), facing `head`, tilted `tilt` from
// straight down. Use it for tilted shots so the subject stays centred: the camera sits behind the target.
export const aim = (t: number, target: LonLat, range: number, head = 0, tilt = 0, ease?: CamKey['ease']): CamKey => {
  const ti = tilt * R, back = range * Math.sin(ti), alt = range * Math.cos(ti);
  const [lon, lat] = offset(target, head + 180, back);
  return {t, lat, lon, alt, head, tilt, ease};
};

// word timing helper for map.ts: the start (s) of the first word matching `w` at or after `after` seconds
export const wordAt = (words: [string, number, number][]) => (w: string, after = 0) => {
  const n = (x: string) => x.toLowerCase().replace(/[^a-z0-9]/g, '');
  const hit = words.find((x) => x[1] >= after - 1e-6 && n(x[0]) === n(w));
  if (!hit) throw new Error(`map.ts: word "${w}" not found after ${after}s`);
  return hit[1];
};

// camera-space coordinates (right, up, depth) of a ground point, for drawing big polygons that reach behind the camera:
// clip them at depth > near first, then divide (see standin.tsx).
export const cameraSpace = (cam: Cam | Pose) => {
  const {C, D, U, Rt, pt} = 'C' in cam ? cam : poseOf(cam);
  return (lon: number, lat: number, h = 0): V => { const d = sub(pt(lon, lat, h), C); return [dot(d, Rt), dot(d, U), dot(d, D)]; };
};

// What a map video shows at time t: the background frame, the camera pose and lens that drew it, and (when a Retime
// segment is active, see spec.ts) a 2D push-in `push` (screen x' = tx + x·z) plus an optional cross-fade to the normal
// frame `fade`. Earth Studio's tracked camera is used when the video has its track, else the keyed camera path.
// Ground height under the overlays (MapSpec.ground): metres above sea level, constant or per point. Earth Studio draws the
// imagery on its terrain, so an inland city (Chandigarh ~380 m) needs it or tilted shots put overlays below the real places.
export type Ground = number | ((lon: number, lat: number) => number);
type RetimeLike = {from: number; to: number; frames: [number, number]; settle: number; zoom?: [number, number]; focus?: LonLat; dst?: [number, number]; fade?: number};
// The footage clock (C2.10): when a new voice take runs at another pace than the one the Earth Studio camera was planned on,
// `ges.clock` maps video time -> footage time through anchor pairs [video t, footage t] (e.g. the same word in both takes),
// with a monotone cubic (Fritsch-Carlson), so the camera's speed changes smoothly; slope 1 outside the anchors. Retime
// segments stay in footage time. Between two footage frames the image is blended (ViewAt.fade) instead of repeated.
export const clockAt = (pts: [number, number][] | undefined, t: number): number => {
  if (!pts || pts.length < 2) return t;
  const n = pts.length, X = pts.map((p) => p[0]), Y = pts.map((p) => p[1]);
  if (t <= X[0]) return Y[0] + (t - X[0]);
  if (t >= X[n - 1]) return Y[n - 1] + (t - X[n - 1]);
  const d = X.slice(1).map((x, i) => (Y[i + 1] - Y[i]) / (x - X[i]));
  const m = X.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2));
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], r = a * a + b * b;
    if (r > 9) { const k = 3 / Math.sqrt(r); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; }
  }
  let i = 0; while (t > X[i + 1]) i++;
  const hh = X[i + 1] - X[i], u = (t - X[i]) / hh, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * Y[i] + (u3 - 2 * u2 + u) * hh * m[i] + (-2 * u3 + 3 * u2) * Y[i + 1] + (u3 - u2) * hh * m[i + 1];
};
// fade.blend: an in-between frame of the same shot (footage clock / retime), drawn with the same push-in (C2.10)
export type ViewAt = {pose: Pose; fovV: number; frame: number; push?: {z: number; tx: number; ty: number}; fade?: {frame: number; a: number; blend?: boolean}; ground?: Ground};
// Content-aware footage clock (C2.10): from sparse anchors [video t, footage t] and the footage's per-frame motion
// (engine/tools/ges_motion.py: mean |luma change| to the next frame, 0-255), dense pairs in which fast frames (motion >= hi)
// play at 1x and slow frames (<= lo) take the stretch, so a fast fly never shows repeated or ghosted frames. Footage inside
// `still` windows (footage seconds, e.g. retime holds) counts as slow. Slow frames go at most 2x faster or slower; the rest
// of a segment's stretch is spread evenly over all its frames.
export const contentClock = (anchors: [number, number][], motion: number[], fps = 30, still: [number, number][] = [], lo = 4, hi = 12): [number, number][] => {
  const g = (ft: number) => { if (still.some(([a, b]) => ft >= a && ft < b)) return 1;
    const m = motion[Math.max(0, Math.min(motion.length - 1, Math.floor(ft * fps + 1e-6)))] ?? 0; return Math.max(0, Math.min(1, (hi - m) / (hi - lo))); };
  const out: [number, number][] = [anchors[0]];
  for (let i = 0; i + 1 < anchors.length; i++) {
    const [v0, f0] = anchors[i], [v1, f1] = anchors[i + 1], cuts = [f0];
    for (let k = Math.floor(f0 * fps) + 1; k / fps < f1 - 1e-6; k++) cuts.push(k / fps);
    cuts.push(f1);
    const steps = cuts.slice(1).map((b, j) => ({df: b - cuts[j], g: g((b + cuts[j]) / 2)}));
    const sumG = steps.reduce((s, x) => s + x.g * x.df, 0), L = 1 + ((v1 - v0) - (f1 - f0)) / Math.max(sumG, 1e-9);
    // slow frames take the stretch up to 2x (or 0.5x); whatever is left is spread evenly over the whole segment
    const Lc = sumG < 1e-6 ? 1 : Math.max(0.5, Math.min(2, L)), r0 = (x: {g: number}) => 1 + (Lc - 1) * x.g;
    const c = (v1 - v0) / steps.reduce((s2, x) => s2 + x.df * r0(x), 0);
    let v = v0;
    steps.forEach((x, j) => { v += x.df * r0(x) * c; out.push([j === steps.length - 1 ? v1 : v, cuts[j + 1]]); });
  }
  return out;
};
type GesLike = {track?: Track; retime?: RetimeLike[]; clock?: [number, number][]; motion?: number[]};
export const viewAt = (spec: {fovV: number; keys: CamKey[]; ges?: GesLike; ground?: Ground}, t: number, fps = 30, w = 1080, h = 1920): ViewAt => {
  const g = spec.ground ? {ground: spec.ground} : {};
  return {...viewAt0(spec, t, fps, w, h), ...g};
};
const viewAt0 = (spec: {fovV: number; keys: CamKey[]; ges?: GesLike; ground?: Ground}, tv: number, fps: number, w: number, h: number): ViewAt => {
  const tr = spec.ges?.track;
  if (!tr) return {pose: poseOf(camAt(spec.keys, tv)), fovV: spec.fovV, frame: Math.round(tv * fps)};
  const clk = spec.ges?.clock, t = clockAt(clk, tv), frame = Math.round(t * fps);
  const rt = spec.ges?.retime?.find((r) => t >= r.from && t < r.to);
  if (!rt) {
    if (!clk) return {pose: trackPose(tr, frame), fovV: tr.fovV, frame};
    const fr = Math.max(0, Math.min(tr.frames.length - 1, t * fps)), f0 = Math.floor(fr), a = fr - f0;   // blend f0 -> f0 + 1
    if ((spec.ges?.motion?.[f0] ?? 0) >= 12) { const fs = Math.round(fr); return {pose: trackPose(tr, fs), fovV: tr.fovV, frame: fs}; }   // fast: whole frames
    return {pose: trackPose(tr, Math.round(fr)), fovV: tr.fovV, frame: f0, fade: a > 0.04 && f0 + 1 < tr.frames.length ? {frame: f0 + 1, a, blend: true} : undefined};
  }
  const cl = (x: number) => Math.max(0, Math.min(1, x)), us = cl((t - rt.from) / rt.settle), u = EASE.io(cl((t - rt.from) / (rt.to - rt.from)));
  const sf = rt.frames[0] + (rt.frames[1] - rt.frames[0]) * EASE.out(us), src = clk ? Math.floor(sf) : Math.round(sf), pose = trackPose(tr, Math.round(sf));
  const ba = sf - src;   // with a footage clock, blend the in-between frame (C2.10)
  const z = rt.zoom ? lerp(rt.zoom[0], rt.zoom[1], u) : 1;
  let tx = 0, ty = 0;
  if (rt.focus) {
    const c = projector(trackPose(tr, rt.frames[1]), {w, h, fovV: tr.fovV})(rt.focus[0], rt.focus[1], groundAt(spec.ground, rt.focus[0], rt.focus[1])), d = rt.dst ?? [c.x, c.y];
    tx = lerp(c.x, d[0], u) - c.x * z; ty = lerp(c.y, d[1], u) - c.y * z;
  } else { tx = (w - w * z) / 2; ty = (h - h * z) / 2; }
  tx = Math.min(0, Math.max(w - w * z, tx)); ty = Math.min(0, Math.max(h - h * z, ty));   // never show past the frame's edge
  const fd = rt.fade && t > rt.to - rt.fade ? {frame, a: EASE.io((t - (rt.to - rt.fade)) / rt.fade)}
    : clk && ba > 0.04 && (spec.ges?.motion?.[src] ?? 0) < 12 ? {frame: src + 1, a: ba, blend: true} : undefined;
  return {pose, fovV: tr.fovV, frame: src, push: {z, tx, ty}, fade: fd};
};
// the projector of a ViewAt (with its push-in applied)
export const groundAt = (g: Ground | undefined, lon: number, lat: number) => (g == null ? 0 : typeof g === 'number' ? g : g(lon, lat));
export const viewProjector = (v: ViewAt, w = 1080, h = 1920): Projector => {
  const P0 = projector(v.pose, {w, h, fovV: v.fovV}), q = v.push;
  const P: Projector = v.ground == null ? P0 : (lon, lat, hh) => P0(lon, lat, hh ?? groundAt(v.ground, lon, lat));
  return q ? (lon, lat, hh?: number) => { const p = P(lon, lat, hh); return {x: q.tx + p.x * q.z, y: q.ty + p.y * q.z, vis: p.vis}; } : P;
};
