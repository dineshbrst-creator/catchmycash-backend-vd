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

export type Projector = (lon: number, lat: number, h?: number) => {x: number; y: number; vis: boolean};
export const projector = (c: Cam, v: View): Projector => {
  const C = ecef(c.lat, c.lon, c.alt), {D, U, Rt} = basis(c), f = v.h / 2 / Math.tan((v.fovV * R) / 2);
  return (lon, lat, h = 0) => {
    const P = ecef(lat, lon, h), d = sub(P, C), z = dot(d, D);
    const n = ecef(lat, lon, 1), nrm = sub(n, P);   // the ground normal: the point faces the camera if dot(nrm, C - P) > 0
    const vis = z > 1 && dot(nrm, sub(C, P)) > 0;
    return {x: v.w / 2 + (dot(d, Rt) / z) * f, y: v.h / 2 - (dot(d, U) / z) * f, vis};
  };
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
export const cameraSpace = (c: Cam) => {
  const C = ecef(c.lat, c.lon, c.alt), {D, U, Rt} = basis(c);
  return (lon: number, lat: number, h = 0): V => { const d = sub(ecef(lat, lon, h), C); return [dot(d, Rt), dot(d, U), dot(d, D)]; };
};
