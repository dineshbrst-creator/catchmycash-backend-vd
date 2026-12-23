// Gates for the camera files (KIND = "edit", maps only so far): VIDEO=aroundtricity/06_morni_teesri_jheel npm run gates
// It opens every .esp the way Earth Studio does (keys -> camera), then measures frames, holds, match cuts, framing and speed.
import fs from 'fs';
import path from 'path';
import {projector, type Cam, type LonLat} from '../../../../engine/map/geo';
import {A, B, C, C500, GROUND, KIT_MID, MAIN, SHEET, SHERLA_G, SHOTS, TIKKAR, W, MIDDLE, type Pose} from './shots';
import {BADA, CHHOTA, SHERLA, SHERLA_IUAC, MISPRINT} from './places';
const D = path.join(__dirname, 'ges'); let hard = 0, warn = 0; const say = !!process.env.VERBOSE;
const bad = (t: string) => { hard++; console.log('HARD', t); }, soft = (t: string) => { warn++; console.log('warn', t); }, info = (t: string) => { if (say) console.log('    ', t); };
const find = (o: any, t: string): any => { if (Array.isArray(o)) { for (const x of o) { const r = find(x, t); if (r) return r; } return null; } if (o && typeof o === 'object') return o.type === t ? o : find(Object.values(o), t); return null; };
export const readEsp = (f: string): {cams: Cam[]; d: any} => {
  const d = JSON.parse(fs.readFileSync(f, 'utf8')), s = d.scenes[0], g = (k: string) => find(s, k), r = g('altitude').value;
  const K = ['longitude', 'latitude', 'altitude', 'rotationX', 'rotationY'].map((k) => g(k).keyframes as {time: number; value: number}[]);
  K[0].forEach((k, i) => { if (Math.abs(k.time * d.settings.duration - i) > 1e-6 || K.some((q) => q.length !== K[0].length || q[i].time !== k.time)) bad(`${path.basename(f)}: key ${i} is off its frame`); });
  return {d, cams: K[0].map((_, i) => ({lon: K[0][i].value * 360 - 180, lat: K[1][i].value * 180 - 90, alt: K[2][i].value * (r.maxValueRange - r.minValueRange) + r.minValueRange, head: K[3][i].value * 360, tilt: K[4][i].value * 180}))};
};
// the same structure, key for key, as a project the owner has already imported and rendered (01_Sector16, C3.11)
const shape = (o: any): string => Array.isArray(o) ? `[${o.length && typeof o[0] === 'object' ? (o[0].time !== undefined ? shape(o[0]) : o.map(shape).join()) : ''}]` : o && typeof o === 'object' ? `{${Object.keys(o).sort().map((k) => k + ':' + shape(o[k])).join()}}` : typeof o;
const REF = shape(JSON.parse(fs.readFileSync(path.join(__dirname, '../04_flower_colour_code/ges/01_Sector16.esp'), 'utf8')));
const V = {w: 1080, h: 1920, fovV: 20}, same = (a: Cam, b: Cam) => a.lon === b.lon && a.lat === b.lat && a.alt === b.alt;
const SAFE = [60, 220, 1020, 1420];                               // clear of the header, the subtitles, the buttons and the Google Earth logo
const TOP = 1290;                                                 // the highest ground anywhere in the wide view, metres above sea level (facts.md)
type Box = {x0: number; y0: number; x1: number; y1: number; cx: number; cy: number};
const box = (c: Cam, P: LonLat[], g: number): Box => { const p = projector(c, V), q = P.map((a) => p(a[0], a[1], g)), x = q.map((a) => a.x), y = q.map((a) => a.y), x0 = Math.min(...x), x1 = Math.max(...x), y0 = Math.min(...y), y1 = Math.max(...y); return {x0, x1, y0, y1, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2}; };
const inside = (b: Box) => b.x0 >= SAFE[0] && b.x1 <= SAFE[2] && b.y0 >= SAFE[1] && b.y1 <= SAFE[3], str = (b: Box) => `x ${b.x0.toFixed(0)}-${b.x1.toFixed(0)}, y ${b.y0.toFixed(0)}-${b.y1.toFixed(0)}`;
const PAIR = [...BADA, ...CHHOTA], cams: Record<string, Cam[]> = {};
for (const s of SHOTS) {
  const f = path.join(D, `${s.name}.esp`); if (!fs.existsSync(f)) { bad(`${s.name}.esp is missing`); continue; }
  const {d, cams: c} = readEsp(f), N = s.frames, st = d.settings, end = N - s.hold, lead = s.lead ?? 0, g = s.ground ?? GROUND; cams[s.name] = c;
  if (d.modelVersion !== 18 || st.name !== s.name || st.frameRate !== 30 || st.dimensions.width !== 1080 || st.dimensions.height !== 1920 || st.duration !== N || d.scenes[0].duration !== N || d.playbackManager.range.start !== 0 || d.playbackManager.range.end !== N || c.length !== N + 1) bad(`${s.name}: settings are not 1080 x 1920, 30 fps, ${N} frames, whole range`);
  if (shape(d) !== REF) bad(`${s.name}: the file is built differently from the imported 01_Sector16.esp`);
  if (find(d.scenes[0], 'fov') || d.scenes[0].world) bad(`${s.name}: the file brings its own lens or an overlay`);
  if (c.some((x) => x.head !== 0 || x.tilt !== 0) || find(d.scenes[0], 'rotationZ').value.relative !== 0) bad(`${s.name}: not north up and straight down in every frame`);
  if (c.some((x) => x.lat < 30.65 || x.lat > 30.68 || x.lon < 77.07 || x.lon > 77.13)) bad(`${s.name}: the camera leaves Morni (or latitude and longitude are swapped)`);
  if (!c.slice(0, lead + 1).every((x) => same(x, c[0])) || same(c[lead], c[lead + 1])) bad(`${s.name}: the move does not start at frame ${lead}`);
  if (!c.slice(end).every((x) => same(x, c[end])) || same(c[end - 1], c[end])) bad(`${s.name}: the last ${s.hold} frames are not one still view`);
  const al = c.slice(0, end + 1).map((x) => x.alt), up = al[end] > al[0]; if (al.some((a, i) => i && (up ? a < al[i - 1] : a > al[i - 1]))) bad(`${s.name}: the height does not move one way`);
  if (Math.min(...al) < TOP + 1000) bad(`${s.name}: the camera comes within ${(Math.min(...al) - TOP).toFixed(0)} m of the highest ground`);
  const z = al.slice(1).map((a, i) => Math.abs(Math.log((a - g) / (al[i] - g)))), q = [0, ...z, 0], jerk = Math.max(...q.slice(1).map((x, i) => Math.abs(x - q[i])));
  // how far the ground slides under a fixed screen point near the edge, per frame (px): the comfort limit is 40
  let slide = 0; for (let i = 0; i < end; i++) { const p = projector(c[i], V), n = projector(c[i + 1], V); for (const [dx, dy] of [[-0.4, 0], [0.4, 0], [0, 0.7], [0, -0.7]]) { const w = (c[i].alt - g) * W, lo = c[i].lon + dx * w / 95700, la = c[i].lat + dy * w / 110860, a = p(lo, la, g), b = n(lo, la, g); slide = Math.max(slide, Math.hypot(a.x - b.x, a.y - b.y)); } }
  if (slide > 40) bad(`${s.name}: the ground moves ${slide.toFixed(0)} px a frame`); if (jerk > 0.004) bad(`${s.name}: the move starts or stops with a jerk (${jerk.toFixed(4)})`);
  const [mf, mw] = KIT_MID[s.name], w = (c[mf].alt - g) * W; if (Math.abs(w / mw - 1) > 0.04) bad(`${s.name}: frame ${mf} is ${w.toFixed(0)} m wide, the kit's sheet says ${mw}`);
  info(`${s.name}: ${N} frames, ${lead ? `still to ${lead}, ` : ''}${((al[0] - g) * W).toFixed(0)} -> ${((al[end] - g) * W).toFixed(0)} m wide (frame ${mf}: ${w.toFixed(0)} m, sheet ${mw}), still from ${end}, fastest ${slide.toFixed(1)} px a frame, jerk ${jerk.toFixed(4)}, lowest ${Math.min(...al).toFixed(0)} m above sea`);
  // the lakes never slide backwards on the screen
  const t = (P: LonLat[], gr: number, dir: number) => { let worst = 0; for (let i = 1; i <= end; i++) worst = Math.max(worst, -dir * (box(c[i], P, gr).cx - box(c[i - 1], P, gr).cx)); return worst; };
  const back = s.name.startsWith('01') ? t(PAIR, TIKKAR, 1) : s.name.startsWith('02') ? t(PAIR, TIKKAR, -1) : s.name.startsWith('03') ? t(SHERLA, SHERLA_G, -1) : t(SHERLA, SHERLA_G, 1); if (back > 0.05) bad(`${s.name}: the subject slides back ${back.toFixed(2)} px`);
}
// the match cuts: the last view of one file IS the first view of the next, to the last digit
const last = (n: string) => cams[n][cams[n].length - 1], first = (n: string) => cams[n][0], key = (p: Pose, c: Cam) => Math.abs(p.at[0] - c.lon) < 1e-9 && Math.abs(p.at[1] - c.lat) < 1e-9 && Math.abs(p.alt - c.alt) < 1e-4;
for (const [a, b] of [['01_Tikkar_push', '02_Find_the_third'], ['02_Find_the_third', '03_Sherla_reveal'], ['03_Sherla_reveal', '04_Three_lakes'], ['04_Three_lakes', '01_Tikkar_push'], ['02_Find_the_third', '03_Sherla_reveal_500m'], ['03_Sherla_reveal_500m', '04_Three_lakes_500m'], ['04_Three_lakes_500m', '01_Tikkar_push']]) if (!same(last(a), first(b))) bad(`${a} does not end where ${b} starts`);
for (const [n, p, c] of [['A', A, first('01_Tikkar_push')], ['B', B, last('01_Tikkar_push')], ['C', C, last('03_Sherla_reveal')], ['C500', C500, last('03_Sherla_reveal_500m')]] as [string, Pose, Cam][]) if (!key(p, c)) bad(`pose ${n} is not in the files`);
// what each view shows
const a = first('01_Tikkar_push'), b = last('01_Tikkar_push'), pa = box(a, PAIR, TIKKAR), sa = box(a, SHERLA, SHERLA_G), pb = box(b, PAIR, TIKKAR); info(`A: Tikkar pair ${str(pa)}; Sherla ${str(sa)}`); info(`B: Bada ${str(box(b, BADA, TIKKAR))}; Chhota ${str(box(b, CHHOTA, TIKKAR))}`);
if (!inside(pa) || !inside(sa) || pa.cx > 540 || sa.cx < 540 || sa.cy > pa.cy) bad('the wide view does not show the Tikkar pair on the left and Sherla on the right, a little higher'); if (!inside(pb)) bad(`the twin-lake view cuts a lake or puts it under the subtitles: ${str(pb)}`);
for (const n of ['03_Sherla_reveal', '03_Sherla_reveal_500m']) { const c = last(n), r = box(c, SHERLA, SHERLA_G), m = projector(c, V)(SHERLA_IUAC[0], SHERLA_IUAC[1], SHERLA_G); info(`${n} end: pond ${str(r)}, field point ${m.x.toFixed(0)}, ${m.y.toFixed(0)}`); if (!inside(r) || Math.abs(m.x - 540) > 1 || Math.abs(m.y - 960) > 1 || r.x1 - r.x0 > 0.6 * 1080 || r.y1 - r.y0 > 0.6 * 1920) bad(`${n}: the pond is not centred with hillside around it`); }
const seen = cams['02_Find_the_third'].findIndex((c) => box(c, SHERLA, SHERLA_G).x1 < 1060); info(`02: Sherla is fully in the picture from frame ${seen} (${(10 + seen / 30).toFixed(2)} s of the reel)`); if (seen < 0 || seen > 131) bad('02: Sherla never comes into the picture');
const m1 = projector(cams['01_Tikkar_push'][1], V), m0 = projector(a, V), top: LonLat = [a.lon, a.lat + 0.045], step = Math.abs(m1(top[0], top[1], MIDDLE).y - m0(top[0], top[1], MIDDLE).y); info(`01: the picture moves ${step.toFixed(1)} px at the top edge in the first frame`); if (step < 1) bad('01 does not start moving at once');
if (Math.abs((MISPRINT[1] - SHERLA_IUAC[1]) * 110860 - 1164) > 5) bad('the misprinted latitude changed'); if (SHOTS.some((s) => [s.from.at, s.to.at].some((p) => Math.abs(p[1] - MISPRINT[1]) < 1e-3))) bad('a camera uses the misprinted latitude');
const total = MAIN.reduce((n, s) => n + s.frames, 0); if (total !== 630) bad(`the four projects have ${total} frames, not 630`);
if (fs.readFileSync(path.join(D, 'KEYFRAMES.csv'), 'utf8') !== SHEET()) bad('KEYFRAMES.csv is not from this camera plan');
const extra = fs.readdirSync(D).filter((f) => f.endsWith('.esp') && !SHOTS.some((s) => `${s.name}.esp` === f)); if (extra.length) soft(`not in shots.ts: ${extra.join(', ')}`);
console.log(`GATES hard=${hard} warnings=${warn}  (4 projects, ${total} frames; 2 spares)`); process.exit(hard ? 1 : 0);
