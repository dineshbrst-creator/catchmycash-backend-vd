// Gates for the camera files (KIND = "edit", maps only so far): VIDEO=aroundtricity/05_chandigarh_8_ped npm run gates
// It opens every .esp the way Earth Studio does (keys -> camera), then measures frames, holds, framing and the plan.
import fs from 'fs';
import path from 'path';
import {metres, projector, type Cam, type LonLat} from '../../../../engine/map/geo';
import {PLAN, GROUND, SHOTS, LANDS, KEEP_OUT} from './shots';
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
const V = {w: 1080, h: 1920, fovV: 20}, W = 2 * Math.tan(Math.PI / 18) * 1080 / 1920, same = (a: Cam, b: Cam) => a.lon === b.lon && a.lat === b.lat && a.alt === b.alt;
const cams: Record<string, Cam[]> = {};
for (const s of SHOTS) {
  const f = path.join(D, `${s.name}.esp`); if (!fs.existsSync(f)) { bad(`${s.name}.esp is missing`); continue; }
  const {d, cams: c} = readEsp(f), N = s.frames, st = d.settings, end = N - s.hold; cams[s.name] = c;
  if (d.modelVersion !== 18 || st.name !== s.name || st.frameRate !== 30 || st.dimensions.width !== 1080 || st.dimensions.height !== 1920 || st.duration !== N || d.scenes[0].duration !== N || d.playbackManager.range.end !== N || c.length !== N + 1) bad(`${s.name}: settings are not 1080 x 1920, 30 fps, ${N} frames`);
  if (shape(d) !== REF) bad(`${s.name}: the file is built differently from the imported 01_Sector16.esp`);
  if (c.some((x) => x.head !== 0 || x.tilt !== 0) || find(d.scenes[0], 'rotationZ').value.relative !== 0) bad(`${s.name}: not north up and straight down in every frame`);
  if (!c.slice(end).every((x) => same(x, c[end])) || same(c[end - 1], c[end])) bad(`${s.name}: the last ${s.hold} frames are not one still view`);
  const al = c.slice(0, end + 1).map((x) => x.alt), up = al[end] > al[0]; if (al.some((a, i) => i && (up ? a < al[i - 1] : a > al[i - 1]))) bad(`${s.name}: the height does not move one way`);
  const z = al.slice(1).map((a, i) => Math.abs(Math.log((a - GROUND) / (al[i] - GROUND)))), q = [0, ...z, 0], jerk = Math.max(...q.slice(1).map((x, i) => Math.abs(x - q[i])));
  // how far the ground slides under a fixed screen point near the edge, per frame (px): the comfort limit is 40
  let slide = 0; for (let i = 0; i < end; i++) { const p = projector(c[i], V), n = projector(c[i + 1], V); for (const [dx, dy] of [[-0.4, 0], [0.4, 0], [0, 0.7], [0, -0.7]]) { const w = (c[i].alt - GROUND) * W, lo = c[i].lon + dx * w / 95700, la = c[i].lat + dy * w / 110860, a = p(lo, la, GROUND), b = n(lo, la, GROUND); slide = Math.max(slide, Math.hypot(a.x - b.x, a.y - b.y)); } }
  if (slide > 40) bad(`${s.name}: the ground moves ${slide.toFixed(0)} px a frame`); if (jerk > 0.004) bad(`${s.name}: the move starts or stops with a jerk (${jerk.toFixed(4)})`);
  const w0 = (al[0] - GROUND) * W, w1 = (al[end] - GROUND) * W; info(`${s.name}: ${N} frames, ${Math.round(w0)} m -> ${Math.round(w1)} m wide, fastest ${slide.toFixed(1)} px a frame, hold ${s.hold}`);
  if (![...c].every((x) => metres([x.lon, x.lat], [76.775, 30.735]) < 9000)) bad(`${s.name}: the camera leaves Chandigarh`);
  // the plan: the excerpt fits the render and ends in the hold
  const p = PLAN.find((x) => x.name === s.name.replace(/_v\d+$/, '')); if (p) { if (p.srcOut !== N || p.srcOut - p.srcIn !== p.use || p.editOut - p.editIn !== p.use) bad(`${s.name}: the excerpt ${p.srcIn}-${p.srcOut} does not match the edit ${p.editIn}-${p.editOut}`); }
  // landmarks on the last view, clear of the caption band, the buttons and the Google Earth logo
  const P = projector(c[N], V); for (const [name, pt, box] of (LANDS[s.name] ?? []) as [string, LonLat, [number, number, number, number]?][]) { const r = P(pt[0], pt[1], GROUND), b = box ?? [40, 200, 1040, 1700]; info(`   ${name}: ${r.x.toFixed(0)}, ${r.y.toFixed(0)}`); if (r.x < b[0] || r.x > b[2] || r.y < b[1] || r.y > b[3]) bad(`${s.name}: ${name} lands at ${r.x.toFixed(0)}, ${r.y.toFixed(0)}`); }
  for (const [name, pt] of KEEP_OUT[s.name] ?? []) { for (const i of [p?.srcIn ?? 0, N]) { const r = projector(c[i], V)(pt[0], pt[1], GROUND); if (r.x > 0 && r.x < 1080 && r.y > 0 && r.y < 1920) bad(`${s.name}: ${name} is in frame ${i} at ${r.x.toFixed(0)}, ${r.y.toFixed(0)}`); } }
}
const extra = fs.readdirSync(D).filter((f) => f.endsWith('.esp') && !SHOTS.some((s) => `${s.name}.esp` === f)); if (extra.length) soft(`not in shots.ts: ${extra.join(', ')}`);
console.log(`GATES hard=${hard} warnings=${warn}  (${SHOTS.length} camera files, ${SHOTS.reduce((a, s) => a + s.frames, 0)} frames)`); process.exit(hard ? 1 : 0);
