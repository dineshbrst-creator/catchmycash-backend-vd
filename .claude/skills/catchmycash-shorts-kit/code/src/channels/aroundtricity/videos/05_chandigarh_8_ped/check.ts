// Gates (KIND = "edit"): the camera files, then the edit, the captions, the sound cues, and (when they are on this machine) the footage and the model frames: VIDEO=aroundtricity/05_chandigarh_8_ped npm run gates
// It opens every .esp the way Earth Studio does (keys -> camera), then measures frames, holds, framing and the plan.
import fs from 'fs';
import path from 'path';
import {metres, projector, trackPose, type Cam, type LonLat} from '../../../../engine/map/geo';
import {PLAN, GROUND, SHOTS, LANDS, KEEP_OUT} from './shots';
import {MAPS, MODELS, NAMES, STOPS8} from './edit';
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
// ---------------------------------------------------------------- the edit
const J = (f: string) => JSON.parse(fs.readFileSync(path.join(__dirname, f), 'utf8')), END = 2580;
const beats = [[0, 150], ...MAPS.map((m) => [m.a, m.b]), ...MODELS.map(([a, b]) => [a, b + 1]), [220, 254], [375, 418], [723, 774], [1508, 1580], [2466, 2573], [2573, END]].sort((a, b) => a[0] - b[0]);
beats.forEach((b, i) => { if (b[0] !== (i ? beats[i - 1][1] : 0)) bad(`edit: a gap or an overlap at frame ${b[0]}`); }); if (beats[beats.length - 1][1] !== END) bad('edit: it does not end at 2580');
for (const m of MAPS) if (m.src + (m.b - m.a) < m.last + 1) bad(`edit: ${m.name} is cut before its still ending`);
type W = {w: string; s: number; e: number}; const words = J('audio/words.json') as W[], say1 = (w: string, n = 0) => { const q = words.filter((x) => x.w.replace(/[^\w]/g, '').toLowerCase() === w); return q[n] ? q[n].s * 30 : NaN; };
// a name may not appear before the voice says it (0.1 s early at most), and not more than 0.4 s late
for (const [t, w, n] of [['AMALTAS', 'amaltas', 0], ['PINK CASSIA', 'pink', 0], ['ARJUN', 'arjun', 0], ['BARGAD', 'bargad', 0], ['AAM', 'aam', 0], ['CHUKRASIA', 'chukrasia', 0], ['PILKHAN', 'pilkhan', 0], ['3 PEEPAL', 'peepal', 0], ['EK TALAAB', 'talaab', 0]] as [string, string, number][]) { const f = NAMES.find((q) => q.t === t)?.f ?? NaN, v = say1(w, n), d = (f - v) / 30; info(`${t}: sign ${f}, voice ${v.toFixed(0)}`); if (!(d > -0.3 && d < 0.4)) bad(`edit: the sign ${t} is ${d.toFixed(2)} s from the voice`); }
const caps = J('captions.json') as {s: number; e: number; rows: W[][]}[]; let shown = 0;
caps.forEach((c, i) => { const n = c.rows.flat().length; shown += n; const L = c.rows.map((r) => r.map((w) => w.w).join(' ').length); if (c.rows.length > 2 || Math.max(...L) > 33) bad(`captions: "${c.rows[0][0].w}..." has ${c.rows.length} lines, ${Math.max(...L)} letters`); if (c.e <= c.s || c.e > END / 30 || (i && c.s < caps[i - 1].e - 1e-6)) bad(`captions: wrong times at ${c.s}`); if (c.e - c.s < 0.8) soft(`captions: ${c.s} is up for ${(c.e - c.s).toFixed(2)} s`); });
if (shown !== words.length) bad(`captions: ${shown} words shown, ${words.length} spoken`); if (words.some((w) => w.e > 74.78 && w.s < 75.28)) bad('voice: a word falls into the quiet beat 74.75-75.30');
const cue = J('audio/cues.json'); if (cue.length !== 86 || cue.lufs !== -14) bad('sound: length or loudness'); for (const x of [cue.voice, cue.bed, ...cue.sfx]) if (!fs.existsSync(path.join(__dirname, 'audio', x.file))) bad(`sound: ${x.file} is missing`); if (cue.sfx.some((x: any) => x.at < 0 || x.at > 86 || (x.at > 74.4 && x.at < 75.28))) bad('sound: an effect outside the reel or in the quiet beat');
// the eight pins stay on the picture, between the header and the captions, and apart from each other
{ const m = MAPS.find((x) => x.name.startsWith('04_'))!, t = J(`ges/track_${m.name}.json`), p = projector(trackPose(t, m.last), {w: 1080, h: 1920, fovV: t.fovV}), P = STOPS8.map((s) => ({...p(s.at[0], s.at[1], GROUND), s})); P.forEach((a, i) => { if (a.x < 60 || a.x > 1020 || a.y < 390 || a.y > 1390) bad(`stops: ${a.s.tree} at ${a.x.toFixed(0)}, ${a.y.toFixed(0)}`); P.slice(i + 1).forEach((b) => { if (Math.hypot(a.x - b.x, a.y - b.y) < 72) bad(`stops: ${a.s.tree} and ${b.s.tree} touch`); }); }); }
// the model: 62 feet runs across the crown, level, and stays on the picture
{ const A = J('model_anchors.json'), a = A.aam['1390'], x0 = a.left[0], x1 = a.right[0]; info(`aam: ${x0} to ${x1}`); if (Math.abs(a.left[1] - a.right[1]) > 1 || x0 < 20 || x1 > 1060 || x1 - x0 < 850) bad('model: the 62-foot line'); if ([1, 2, 3, 4, 5].some((i) => !A.arjun['530'][`w${i}`])) bad('model: five ridges'); for (const f of Object.keys(A.peepal)) for (const k of ['t1', 't2', 't3']) { const [x, y] = A.peepal[f][k]; if (x < 100 || x > 980 || y < 400 || y > 1300) { bad(`model: peepal ${k} leaves the picture at ${f}`); break; } } }
{ const S = path.resolve(__dirname, '../../../../../public/ges/trees_v1'); if (fs.existsSync(S)) { for (const m of MAPS) for (let i = m.src; i <= m.last; i++) if (!fs.existsSync(`${S}/${m.name}/footage/${m.name}_${String(i).padStart(3, '0')}.jpeg`)) bad(`footage: ${m.name} ${i} is missing`);
  let held = 0; for (const [a, b] of MODELS) for (let f = a; f <= b; f++) { const q = `${S}/model/f${String(f).padStart(4, '0')}.jpg`; if (!fs.existsSync(q)) bad(`model frame ${f} is missing`); else { const d = fs.readFileSync(q), k = d.indexOf(Buffer.from([0xff, 0xc0])), w = k > 0 ? d.readUInt16BE(k + 7) : 0; if (w !== 1080) held++; } } if (held) soft(`${held} model frames are draft size (final: 1080 x 1920)`); } else soft('footage and model frames are not on this machine'); }
const extra = fs.readdirSync(D).filter((f) => f.endsWith('.esp') && !SHOTS.some((s) => `${s.name}.esp` === f)); if (extra.length) soft(`not in shots.ts: ${extra.join(', ')}`);
console.log(`GATES hard=${hard} warnings=${warn}  (${SHOTS.length} camera files, ${SHOTS.reduce((a, s) => a + s.frames, 0)} frames)`); process.exit(hard ? 1 : 0);
