// Gates for the camera files (KIND = "edit", maps only so far): VIDEO=aroundtricity/07_chandigarh_aisa_hota npm run gates
// It opens every .esp the way Earth Studio does (keys -> camera), then measures frames, holds, framing and speed.
import fs from 'fs';
import path from 'path';
import {projector, type Cam, type LonLat} from '../../../../engine/map/geo';
import {GROUND, KIT_ENDS, KIT_MID, SHEET, SHOTS, W} from './shots';
import {GRID, HIMALAYA_MADHYA, JAN_MARG, JAN_UDYOG, MADHYA_MARG, MATKA} from './places';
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
const cams: Record<string, Cam[]> = {}, width = (c: Cam) => (c.alt - GROUND) * W, at = (c: Cam, p: LonLat) => projector(c, V)(p[0], p[1], GROUND);
for (const s of SHOTS) {
  const f = path.join(D, `${s.name}.esp`); if (!fs.existsSync(f)) { bad(`${s.name}.esp is missing`); continue; }
  const {d, cams: c} = readEsp(f), N = s.frames, st = d.settings, end = N - s.hold; cams[s.name] = c;
  if (d.modelVersion !== 18 || st.name !== s.name || st.frameRate !== 30 || st.dimensions.width !== 1080 || st.dimensions.height !== 1920 || st.duration !== N || d.scenes[0].duration !== N || d.playbackManager.range.start !== 0 || d.playbackManager.range.end !== N || c.length !== N + 1) bad(`${s.name}: settings are not 1080 x 1920, 30 fps, ${N} frames, whole range`);
  if (shape(d) !== REF) bad(`${s.name}: the file is built differently from the imported 01_Sector16.esp`);
  if (find(d.scenes[0], 'fov') || d.scenes[0].world) bad(`${s.name}: the file brings its own lens or an overlay`);
  if (c.some((x) => x.head !== 0 || x.tilt !== 0) || find(d.scenes[0], 'rotationZ').value.relative !== 0) bad(`${s.name}: not north up and straight down in every frame`);
  if (c.some((x) => x.lat < 30.725 || x.lat > 30.755 || x.lon < 76.77 || x.lon > 76.80)) bad(`${s.name}: the camera leaves central Chandigarh (or latitude and longitude are swapped)`);
  if (same(c[0], c[1])) bad(`${s.name}: the move does not start at frame 0`);
  if (!c.slice(end).every((x) => same(x, c[end])) || same(c[end - 1], c[end])) bad(`${s.name}: the last ${s.hold} frames are not one still view`);
  const al = c.slice(0, end + 1).map((x) => x.alt), up = al[end] > al[0]; if (al.some((a, i) => i && (up ? a <= al[i - 1] : a >= al[i - 1]))) bad(`${s.name}: the height does not move one way`);
  const z = al.slice(1).map((a, i) => Math.abs(Math.log((a - GROUND) / (al[i] - GROUND)))), q = [...z, 0], jerk = Math.max(...q.slice(1).map((x, i) => Math.abs(x - q[i])));
  // how far the ground slides under a fixed screen point near the edge, per frame (px): the comfort limit is 40
  let slide = 0; for (let i = 0; i < end; i++) { const p = projector(c[i], V), n = projector(c[i + 1], V); for (const [dx, dy] of [[-0.4, 0], [0.4, 0], [0, 0.7], [0, -0.7]]) { const w = width(c[i]), lo = c[i].lon + dx * w / 95700, la = c[i].lat + dy * w / 110860, a = p(lo, la, GROUND), b = n(lo, la, GROUND); slide = Math.max(slide, Math.hypot(a.x - b.x, a.y - b.y)); } }
  if (slide > 40) bad(`${s.name}: the ground moves ${slide.toFixed(0)} px a frame`); if (jerk > 0.004) bad(`${s.name}: the move changes speed with a jerk (${jerk.toFixed(4)})`);
  const [mf, mw] = KIT_MID[s.name], [w0, w1] = KIT_ENDS[s.name]; for (const [fr, w] of [[0, w0], [mf, mw], [end, w1]] as [number, number][]) if (Math.abs(width(c[fr]) / w - 1) > 0.01) bad(`${s.name}: frame ${fr} is ${width(c[fr]).toFixed(0)} m wide, the kit's sheet says ${w}`);
  info(`${s.name}: ${N} frames, ${width(c[0]).toFixed(0)} -> ${width(c[mf]).toFixed(0)} (f${mf}) -> ${width(c[end]).toFixed(0)} m wide, still from ${end}, fastest ${slide.toFixed(1)} px a frame, first frame moves ${(z[0] * 960).toFixed(1)} px at the top edge, jerk ${jerk.toFixed(4)}`);
}
// 01: the chowk stays in the exact middle; both avenues cross the whole picture as an X; a second crossing (the sector's next corner) is in the first view
const S = cams['01_Straight'], G = cams['02_Grid'];
if (S.some((c) => { const p = at(c, MATKA); return Math.abs(p.x - 540) > 0.01 || Math.abs(p.y - 960) > 0.01; })) bad('01: Matka Chowk is not in the middle of every frame');
for (const [n, r] of [['Jan Marg', JAN_MARG], ['Madhya Marg', MADHYA_MARG]] as [string, typeof JAN_MARG][]) for (const f of [0, 79]) { const [a, b] = r.ends.map((p) => at(S[f], p)); const out = (p: {x: number; y: number}) => p.x < 0 || p.x > 1080 || p.y < 0 || p.y > 1920; info(`01 f${f}: ${n} from ${a.x.toFixed(0)}, ${a.y.toFixed(0)} to ${b.x.toFixed(0)}, ${b.y.toFixed(0)}`); if (!out(a) || !out(b)) bad(`01 f${f}: ${n} does not cross the whole picture`); }
// "keep one visible sector edge": the edge of Sector 17 from the chowk to its next corner (Himalaya Marg / Madhya Marg)
for (const f of [0, 79]) { const a = at(S[f], MATKA), b = at(S[f], HIMALAYA_MADHYA); let n = 0; for (let i = 0; i <= 100; i++) { const x = a.x + (b.x - a.x) * i / 100, y = a.y + (b.y - a.y) * i / 100; if (x > 0 && x < 1080 && y > 0 && y < 1920) n += 100 / 101; } const j = at(S[f], JAN_UDYOG); info(`01 f${f}: ${n.toFixed(0)} % of Sector 17's edge on Madhya Marg is in the picture (its next corner ${b.x.toFixed(0)}, ${b.y.toFixed(0)}; the other one ${j.x.toFixed(0)}, ${j.y.toFixed(0)})`); if (n < 90) bad(`01 f${f}: no whole sector edge in the picture`); }
// 02: starts on the same chowk; ends on the grid
const g0 = at(G[0], MATKA), g1 = at(G[149], MATKA); info(`02: the chowk goes from ${g0.x.toFixed(0)}, ${g0.y.toFixed(0)} to ${g1.x.toFixed(0)}, ${g1.y.toFixed(0)}`); if (Math.abs(g0.x - 540) > 0.01 || Math.abs(g0.y - 960) > 0.01) bad('02 does not open on Matka Chowk'); const m = at(G[149], GRID); if (Math.abs(m.x - 540) > 0.01 || Math.abs(m.y - 960) > 0.01) bad('02 does not end on the grid view');
const total = SHOTS.reduce((n, s) => n + s.frames, 0); if (total !== 240) bad(`the two projects have ${total} frames, not 240`);
if (fs.readFileSync(path.join(D, 'KEYFRAMES.csv'), 'utf8') !== SHEET()) bad('KEYFRAMES.csv is not from this camera plan');
const extra = fs.readdirSync(D).filter((f) => f.endsWith('.esp') && !SHOTS.some((s) => `${s.name}.esp` === f)); if (extra.length) soft(`not in shots.ts: ${extra.join(', ')}`);
console.log(`GATES hard=${hard} warnings=${warn}  (2 projects, ${total} frames)`); process.exit(hard ? 1 : 0);
