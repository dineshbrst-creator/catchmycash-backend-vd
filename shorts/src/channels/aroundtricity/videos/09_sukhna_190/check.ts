// Gates for the camera files (KIND = "edit"): VIDEO=aroundtricity/09_sukhna_190 npm run gates   (VERBOSE=1 prints every measurement)
// It opens every corrected .esp the way Earth Studio does (keys -> camera) and compares it with the kit's original, key by key.
import fs from 'fs';
import path from 'path';
import {projector, type Cam, type LonLat} from '../../../../engine/map/geo';
import {SHEET, find, refit} from './ges/make_v2';
import {STUDY, SUKHNA_LAKE, WATER} from './places';
import {SHOTS, W, altOf, kitWidth} from './shots';
const D = path.join(__dirname, 'ges'); let hard = 0, warn = 0; const say = !!process.env.VERBOSE;
const bad = (t: string) => { hard++; console.log('HARD', t); }, info = (t: string) => { if (say) console.log('    ', t); };
const KEYS = ['longitude', 'latitude', 'altitude', 'rotationX', 'rotationY'];
type Key = {time: number; value: number};
const open = (f: string): {d: any; k: Record<string, Key[]>; cams: Cam[]} => {
  const d = JSON.parse(fs.readFileSync(f, 'utf8')), g = (t: string) => find(d.scenes[0], t), r = g('altitude').value, k = Object.fromEntries(KEYS.map((t) => [t, g(t).keyframes as Key[]])), lat = g('latitude').value, lo = lat.minValueRange ?? -90, hi = lat.maxValueRange ?? 90;
  return {d, k, cams: k.longitude.map((_, i) => ({lon: k.longitude[i].value * 360 - 180, lat: k.latitude[i].value * (hi - lo) + lo, alt: k.altitude[i].value * (r.maxValueRange - r.minValueRange) + r.minValueRange, head: k.rotationX[i].value * 360, tilt: k.rotationY[i].value * 180}))};
};
const V = {w: 1080, h: 1920, fovV: 20}, same = (a: Cam, b: Cam) => Math.abs(a.lon - b.lon) < 1e-11 && Math.abs(a.lat - b.lat) < 1e-11 && a.alt === b.alt && a.head === b.head && a.tilt === b.tilt;   // the kit's longitudes carry rounding noise (6e-14 degrees)
const metres = (a: LonLat, b: LonLat) => Math.hypot((a[0] - b[0]) * 95687, (a[1] - b[1]) * 110860), cams: Record<string, Cam[]> = {};
// the owner's own project, saved by Earth Studio: the camera's groups must be nested the same way (the kit leaves out groups it does not use)
const OWN = JSON.parse(fs.readFileSync(path.join(__dirname, '../02_morni_twin_lakes/ges/morni_twin_lakes_owner.esp'), 'utf8'));
const paths = (a: any[], p = ''): string[] => a.flatMap((x) => [`${p}/${x.type}`, ...paths(x.attributes ?? [], `${p}/${x.type}`)]), REF = new Set(paths(OWN.scenes[0].attributes));
let total = 0, edit = 0;
for (const s of SHOTS) {
  const f = path.join(D, `${s.file}.esp`), k = path.join(D, 'kit', `${s.name}.esp`); if (!fs.existsSync(f) || !fs.existsSync(k)) { bad(`${s.file}.esp or the kit's original is missing`); continue; }
  const a = open(f), b = open(k), c = a.cams, N = s.frames, st = a.d.settings; cams[s.name] = c; total += N; edit += s.edit[1] - s.edit[0];
  // the kit's list: model version, size, duration, playback end, groups, normalised ranges, key times
  if (a.d.modelVersion !== 18 || st.name !== s.file || st.frameRate !== 30 || st.dimensions.width !== 1080 || st.dimensions.height !== 1920 || st.duration !== N || a.d.scenes.length !== 1 || a.d.scenes[0].duration !== N || a.d.playbackManager.range.start !== 0 || a.d.playbackManager.range.end !== N) bad(`${s.file}: settings are not model 18, 1080 x 1920, 30 fps, ${N} frames, whole range`);
  if (N !== Math.round((s.edit[1] - s.edit[0]) * 30)) bad(`${s.file}: ${N} frames do not fill its place in the reel`);
  const own = paths(a.d.scenes[0].attributes); for (const q of own) if (!REF.has(q)) bad(`${s.file}: ${q} is not where Earth Studio puts it`); if (!['longitude', 'latitude', 'altitude'].every((t) => own.includes(`/cameraGroup/cameraPositionGroup/position/${t}`))) bad(`${s.file}: the position group is not complete`);
  for (const t of KEYS) { const q = a.k[t]; if (q.length !== N + 1) bad(`${s.file}: ${t} has ${q.length} keys, not ${N + 1}`); if (q.some((x, i) => Math.abs(x.time * N - i) > 1e-6 || (i && x.time <= q[i - 1].time))) bad(`${s.file}: ${t} has a key that is off its frame`); if (q.some((x) => !(x.value >= 0 && x.value <= 1))) bad(`${s.file}: ${t} leaves its range`); }
  if (find(a.d.scenes[0], 'fov') || a.d.scenes[0].world || /kml|overlay/i.test(JSON.stringify(a.d))) bad(`${s.file}: the file brings its own lens or an overlay`);
  if (c.some((x) => x.head !== 0 || x.tilt !== 0) || find(a.d.scenes[0], 'rotationZ').value.relative !== 0) bad(`${s.file}: not north up, straight down and without roll in every frame`);
  // against the kit: everything but the heights and the name is the same, and the file is exactly what make_v2.ts makes of it
  for (const t of KEYS) if (t !== 'altitude' && JSON.stringify(a.k[t]) !== JSON.stringify(b.k[t])) bad(`${s.file}: ${t} was changed`);
  if (fs.readFileSync(f, 'utf8') !== JSON.stringify(refit(JSON.parse(fs.readFileSync(k, 'utf8')), s))) bad(`${s.file}: not the kit's file with new heights`);
  // holds, start and end views, a height that only goes one way
  const [m0, m1] = s.move, v0 = altOf(s.from), v1 = altOf(s.to), near = (x: Cam, v: typeof s.from, h: number) => metres([x.lon, x.lat], v.at) < 0.05 && Math.abs(x.alt - h) < 0.01;
  if (!c.slice(0, m0 + 1).every((x) => same(x, c[0])) || !near(c[0], s.from, v0)) bad(`${s.file}: the start view is wrong or does not stand still until frame ${m0}`); if (!c.slice(m1).every((x) => same(x, c[m1])) || !near(c[m1], s.to, v1) || same(c[m1 - 1], c[m1])) bad(`${s.file}: the end view is wrong or does not stand still from frame ${m1}`);
  const up = Math.sign(v1 - v0), g = (i: number) => s.from.ground + (s.to.ground - s.from.ground) * Math.abs((c[i].alt - v0) / (v1 - v0)), wid = (i: number) => (c[i].alt - g(i)) * W; if (c.slice(m0, m1 + 1).some((x, i, q) => i && (x.alt - q[i - 1].alt) * up <= 0)) bad(`${s.file}: the height goes back on itself`);
  for (const [i, v] of [[0, s.from], [N - 1, s.to]] as [number, typeof s.from][]) if (Math.abs(wid(i) / kitWidth(v) - 1) > 0.005) bad(`${s.file}: frame ${i} is ${wid(i).toFixed(0)} m wide, the kit means ${kitWidth(v).toFixed(0)}`);
  if (Math.min(...c.map((x) => x.alt)) < 5000) bad(`${s.file}: the camera comes close to the hills`);
  // how far the ground slides on the screen per frame near all four edges (comfort limit 40 px), and jerks in the zoom
  let slide = 0; for (let i = m0; i < m1; i++) { const p = projector(c[i], V), n = projector(c[i + 1], V), w = wid(i); for (const [dx, dy] of [[-0.4, 0], [0.4, 0], [0, 0.7], [0, -0.7]]) { const lo = c[i].lon + dx * w / 95687, la = c[i].lat + dy * w / 110860, x = p(lo, la, g(i)), y = n(lo, la, g(i)); slide = Math.max(slide, Math.hypot(x.x - y.x, x.y - y.y)); } }
  const z = c.slice(1).map((_, i) => Math.log(wid(i + 1) / wid(i))), jerk = Math.max(...z.slice(1).map((x, i) => Math.abs(x - z[i]))); if (slide > 40) bad(`${s.file}: the ground moves ${slide.toFixed(0)} px a frame`); if (jerk > 0.004) bad(`${s.file}: the zoom changes speed with a jerk (${jerk.toFixed(4)})`);
  info(`${s.file}: ${N} frames, ${wid(0).toFixed(0)} -> ${wid(N - 1).toFixed(0)} m wide, altitude ${v0} -> ${v1} m, moves ${m0}-${m1}, fastest ${slide.toFixed(1)} px a frame, jerk ${jerk.toFixed(4)}`);
}
if (total !== 750 || edit !== 25) bad(`the four projects have ${total} frames, not 750`);
if (!hard) {
  const E = (n: string) => cams[n], last = (n: string) => E(n)[E(n).length - 2]; if (!same(last('E1_Lake_to_Forest'), E('E2_West_Pair')[0])) bad('E2 does not start on the last view of E1'); if (!same(last('E4_Return'), E('E1_Lake_to_Forest')[0])) bad('E4 does not end on the first view of E1 (the loop)');
  const at = (c: Cam, p: LonLat, h: number) => projector(c, V)(p[0], p[1], h), box = (c: Cam, P: LonLat[], h: number) => { const q = P.map((p) => at(c, p, h)); return {x0: Math.min(...q.map((p) => p.x)), x1: Math.max(...q.map((p) => p.x)), y0: Math.min(...q.map((p) => p.y)), y1: Math.max(...q.map((p) => p.y))}; }, r0 = (b: any) => `x ${b.x0.toFixed(0)}-${b.x1.toFixed(0)}, y ${b.y0.toFixed(0)}-${b.y1.toFixed(0)}`;
  // clear of the headline (ends y 440), the subtitles (from y 1500), and the Reel buttons (from x 950)
  const FREE = {x0: 60, x1: 950, y0: 440, y1: 1500}, clear = (b: any) => b.x0 >= FREE.x0 && b.x1 <= FREE.x1 && b.y0 >= FREE.y0 && b.y1 <= FREE.y1;
  const l0 = box(E('E1_Lake_to_Forest')[0], SUKHNA_LAKE, 378), l1 = box(last('E1_Lake_to_Forest'), SUKHNA_LAKE, 378), l4 = box(E('E4_Return')[0], SUKHNA_LAKE, 378);
  info(`Sukhna Lake: E1 f0 and E4 end ${r0(l0)}; E1 end ${r0(l1)}; E4 f0 ${r0(l4)}`); if (!clear(l0)) bad(`the whole shoreline is not in view at the start: ${r0(l0)}`); if (l0.x1 - l0.x0 < 480) bad('the lake is too small at the start'); if (!clear(l1) || (l1.x0 + l1.x1) / 2 > 540 || (l1.y0 + l1.y1) / 2 < 960) bad(`E1 does not leave the lake at the lower left: ${r0(l1)}`); if (!clear(l4)) bad(`E4 does not show the lake at the start: ${r0(l4)}`);
  for (const [n, c, names, space] of [['E2 end', last('E2_West_Pair'), ['Majla Wala 3', 'Julahe Wala 4'], 250], ['E3 end', last('E3_East_Pair'), ['Kandalewla 2', 'Kandalewla 1'], 250], ['E4 start', E('E4_Return')[0], Object.keys(STUDY), 0]] as [string, Cam, string[], number][]) {
    for (const q of names) { const p = at(c, STUDY[q], 420), w = at(c, WATER[q].at, 420); info(`${n}: ${q} at ${p.x.toFixed(0)}, ${p.y.toFixed(0)}; the water next to it ${w.x.toFixed(0)}, ${w.y.toFixed(0)}`); for (const z of [p, w]) if (z.x < FREE.x0 + space || z.x > FREE.x1 - space * 0.5 || z.y < FREE.y0 + space || z.y > FREE.y1 - space) bad(`${n}: ${q} has no room around it (${z.x.toFixed(0)}, ${z.y.toFixed(0)})`); }
  }
  const e30 = Object.values(STUDY).map((p) => at(E('E3_East_Pair')[0], p, 440)); info(`E3 f0: the four points at ${e30.map((p) => `${p.x.toFixed(0)}, ${p.y.toFixed(0)}`).join(' / ')}`); if (e30.slice(2).some((p) => p.x < 60 || p.x > 950 || p.y < 440 || p.y > 1500)) bad('E3: the eastern pair is not in the first picture');
}
if (fs.readFileSync(path.join(D, 'KEYFRAMES.csv'), 'utf8') !== SHEET()) bad('KEYFRAMES.csv is not from this camera plan');
for (const [n, w] of Object.entries(WATER)) if (Math.abs(metres(w.at, STUDY[n]) - w.gap) > 90) bad(`${n}: the water is not next to its point`);
console.log(`GATES hard=${hard} warnings=${warn}  (${SHOTS.length} projects, ${total} frames)`); process.exit(hard ? 1 : 0);
