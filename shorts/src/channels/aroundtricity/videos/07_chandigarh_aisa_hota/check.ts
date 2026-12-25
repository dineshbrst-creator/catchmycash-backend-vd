// Gates for the camera files and the edit (KIND = "edit"): VIDEO=aroundtricity/07_chandigarh_aisa_hota npm run gates
// It opens every .esp the way Earth Studio does (keys -> camera), then measures frames, holds, framing and speed.
import fs from 'fs';
import path from 'path';
import {projector, trackPose, type Cam, type LonLat} from '../../../../engine/map/geo';
import {shotCam} from '../../../../engine/map/shots';
import {TRACKS} from './ges/tracks';
import {GROUND, KIT_ENDS, KIT_MID, SHEET, SHOTS, W} from './shots';
import {BEAT, CHIPS, HANDLE, HEADS, KIT, PORTRAIT, SEGS, STORY} from './edit';
import CAPS from './captions.json';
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
// ================================================================== the edit (edit.ts, captions.json, POST_CAPTION.md)
const R = path.join(__dirname), ROOT = process.env.PUBLIC_DIR ? path.resolve(process.env.PUBLIC_DIR) : path.resolve(__dirname, '../../../../../public/ges/aisa_v1');
SEGS.forEach((q, i) => { if (q.a !== (i ? SEGS[i - 1].b : 0) || q.b <= q.a) bad(`edit: ${q.id} does not follow the shot before it`); }); if (SEGS[SEGS.length - 1].b !== STORY || STORY !== 1740) bad('edit: the story is not 1,740 frames');
// the kit's cuts. 90 moved to 44 (the 3D hook); inside one running scene: 660 (the fan opens at 662), 888 (market), 1026 (lamps), 1386 (both models)
const cuts = SEGS.map((q) => q.a), inside: Record<number, number> = {90: 44, 660: BEAT.reveal, 888: BEAT.market, 1026: HEADS[0].b, 1386: HEADS[1].a};
for (const [a] of KIT) if (!cuts.includes(a) && inside[a] === undefined) bad(`edit: the kit cuts at frame ${a}, the edit does not`); for (const [k, v] of Object.entries(inside)) if (Number(k) !== 90 && Math.abs(Number(k) - v) > 4) bad(`edit: the beat of the kit's cut ${k} sits at ${v}`);
// labels: what a picture is stays readable the whole time
const chip = (f: number) => CHIPS.find(([a, b]) => f >= a && f < b)?.[2] ?? ''; const must = (a: number, b: number, re: RegExp, t: string) => { for (let f = a; f < b; f++) if (!re.test(chip(f))) { bad(`label at frame ${f} is "${chip(f)}", ${t}`); return; } };
must(52, 1182, /Kalpana|illustration|Dramatisation/i, 'an illustration must say so'); must(978, 1182, /^Dramatisation$/, 'the two lamps are a dramatisation'); must(662, 750, /^1950 .*Illustration/, 'the 1950 plan is an illustration'); must(1182, 1272, /Aaj$/, 'the map is today'); must(1272, 1332, /^1951/, '1951 after the portrait'); must(1332, 1728, /Illustration/, 'the models are illustrations');
if (HANDLE[0] > 1572 || HANDLE[1] < 1728) bad('@aroundtricity must stay readable for the whole vote (1572-1727)'); if (PORTRAIT[0] !== 1182 || PORTRAIT[1] !== 1272) bad('the portrait must stand on frames 1182-1271'); if (HEADS.some((h, i) => i && h.a < HEADS[i - 1].b)) bad('two headlines at once'); for (const h of HEADS) if (h.n && h.a < (h.n === '1' ? BEAT.pin1 + 4 : BEAT.pin2 + 2)) bad(`headline "${h.t}" comes in while its pin still falls through that row`); if (BEAT.sector < HEADS[HEADS.length - 1].b) bad('the comment bar covers the headline');
// captions: the kit's words, two short rows, one after the other, no gap inside a word
const words = CAPS.flatMap((c: any) => c.rows.flat().map((w: any) => w.w)).join(' '), vo = fs.readFileSync(path.join(R, 'story/03_Hinglish_VO.txt'), 'utf8').replace(/^\uFEFF/, '').trim().split(/\s+/).join(' '); if (words !== vo) bad('captions: the words are not the words of the voice text');
CAPS.forEach((c: any, i: number) => { const W = c.rows.flat(); if (c.rows.length > 2) bad(`caption ${i + 1} has ${c.rows.length} rows`); for (const r of c.rows) if (r.map((w: any) => w.w).join(' ').length > 30) bad(`caption ${i + 1}: a row is longer than 30 letters`); if (i && c.s < CAPS[i - 1].e - 1e-6) bad(`caption ${i + 1} starts before the last one ends`); if (W.some((w: any, k: number) => w.e <= w.s || w.s < c.s || w.e > c.e + 1e-6 || (k && w.s < W[k - 1].e - 1e-6))) bad(`caption ${i + 1}: the word times are out of order`); });
if (CAPS[CAPS.length - 1].e > STORY / 30 + 1e-6) bad('captions run past the story'); const pe = CAPS.findIndex((c: any) => c.rows[0][0].w.startsWith('Pehchaana')); if (pe < 1 || CAPS[pe].rows[0][0].s - CAPS[pe - 1].rows.flat().pop().e < 0.2) bad('no pause before "Pehchaana?"');
const post = fs.readFileSync(path.join(R, 'POST_CAPTION.md'), 'utf8').split('<!-- instagram -->')[1] ?? ''; for (const t of ['OpenStreetMap contributors', 'Joop van Bilsen / Anefo, Nationaal Archief, CC0', 'Google Earth', '3D illustrations', '@aroundtricity']) if (!post.includes(t)) bad(`the post caption does not name: ${t}`); if (post.trim().length > 2200) bad(`the post caption has ${post.trim().length} letters, Instagram takes 2,200`);
const L = JSON.parse(fs.readFileSync(path.join(D, 'lines.json'), 'utf8')); for (const [k, ends] of [['jm', JAN_MARG.ends], ['mm', MADHYA_MARG.ends]] as [string, LonLat[]][]) { const [a, b] = ends.map((p) => [(p[0] - MATKA[0]) * 95700, (p[1] - MATKA[1]) * 110860]), n = Math.hypot(b[0] - a[0], b[1] - a[1]); const off = Math.max(...L[k].map((p: number[]) => { const x = (p[0] - MATKA[0]) * 95700, y = (p[1] - MATKA[1]) * 110860; return Math.abs((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / n; })); info(`${k}: at most ${off.toFixed(0)} m from the straight axis`); if (off > 30) bad(`lines.json: ${k} leaves its avenue by ${off.toFixed(0)} m`); }
if (Object.keys(L.sectors).length < 50) bad('lines.json: sectors are missing');
// the owner's renders: Earth Studio's own camera must stay within 8 px of the plan on every frame, because the 3D city was built for the planned one
let far = 0; for (const s of SHOTS) { const t = TRACKS[s.name]; if (!t) { soft(`${s.name}: no tracked camera yet`); continue; } if (t.frames.length < s.frames) bad(`${s.name}: the track has ${t.frames.length} frames, the shot ${s.frames}`); if (Math.abs(t.fovV - 20) > 0.01) bad(`${s.name}: the lens is ${t.fovV}`);
  const plan = shotCam(s, GROUND); for (let f = 0; f < s.frames; f++) { const a = projector(trackPose(t, f), {...V, fovV: t.fovV}), b = projector(plan(f), V); for (const q of [MATKA, ...JAN_MARG.ends, ...MADHYA_MARG.ends]) { const m: any = a(q[0], q[1], GROUND), n: any = b(q[0], q[1], GROUND); if (n.x >= 0 && n.x <= 1080 && n.y >= 0 && n.y <= 1920) far = Math.max(far, Math.hypot(m.x - n.x, m.y - n.y)); } } }
if (far > 8) bad(`maps: the tracked camera is ${far.toFixed(1)} px away from the plan`); else console.log(`maps: tracked cameras at most ${far.toFixed(1)} px from the plan`);
// the voice: a picture may come at most 12 frames before its word (PLAN.md, rule 3) and 15 after it; SUPERBLOCK is complete when the word is said
const SAID = JSON.parse(fs.readFileSync(path.join(R, 'audio/words.json'), 'utf8')) as {w: string; s: number; e: number}[], said = (w: string, n = 0) => { const q = SAID.filter((x) => x.w.replace(/[^\w-]/g, '').toLowerCase() === w); return q[n] ? q[n].s * 30 : NaN; };
if (SAID.map((x) => x.w).join(' ') !== vo) bad('voice: words.json is not the voice text'); let lead = 0, lag = 0; for (const [what, f, w, n] of [['Mayer stands up', BEAT.names[0], 'albert', 0], ['Nowicki stands up', BEAT.names[1], 'nowicki', 0], ['the roads leave', BEAT.lift, 'hata', 0], ['the stop', BEAT.pehchaana, 'pehchaana', 0], ['the hand fan', BEAT.reveal, 'poora', 1], ['the park', BEAT.colour, 'beech', 0],
  ['the homes', BEAT.homes, 'aas-paas', 0], ['the market', BEAT.market, 'apni', 0], ['the last letter of SUPERBLOCK', BEAT.word + 22, 'superblock', 0], ['the right lamp', BEAT.lampR, 'crash', 0], ['the left lamp', BEAT.lampL, 'project', 0], ['the grid', BEAT.grid, 'mili', 0], ['pin 1', BEAT.pin1, 'sarkari', 0], ['pin 2', BEAT.pin2, 'business', 0], ['A jumps', BEAT.hopA, 'a', 0], ['B jumps', BEAT.hopB, 'b', 0], ['the comment bar', BEAT.sector, 'apna', 0]] as [string, number, string, number][]) {
  const d = f - said(w, n); if (!(d >= -12 && d <= 15)) bad(`voice: ${what} at frame ${f}, the word "${w}" at ${said(w, n).toFixed(0)}`); lead = Math.max(lead, -d); lag = Math.max(lag, d); } console.log(`voice: the pictures come at most ${lead.toFixed(0)} frames before and ${lag.toFixed(0)} after their words`);
// sound: four cue lists (with the approved music, and without), every file here; at the two lamps only their hum, one quiet switch and the headline's pop: no crash, no hit
for (const [f, len, music] of [['cues_v1', 63, true], ['cues_v1_58', 58, true], ['cues_v1_nomusic', 63, false], ['cues_v1_58_nomusic', 58, false]] as [string, number, boolean][]) { const c = JSON.parse(fs.readFileSync(path.join(R, 'audio', f + '.json'), 'utf8')); if (c.length !== len || c.lufs !== -14) bad(`sound: ${f} has the wrong length or loudness`); if (!!c.bed !== music || c.sfx.some((x: any) => /notes|bed/.test(x.file)) !== music) bad(`sound: ${f} ${music ? 'has no' : 'has'} music`);
  for (const x of [c.voice, ...(c.bed ? [c.bed] : []), ...c.sfx]) if (!fs.existsSync(path.join(R, 'audio', x.file))) bad(`sound: ${x.file} is missing`); for (const x of c.sfx) { if (x.at < 0 || x.at >= len) bad(`sound: ${x.file} starts outside ${f}`); if (x.at >= 32.6 && x.at < 39.3 && !/hum|switch|pop_soft/.test(x.file)) bad(`sound: ${x.file} at the two lamps`); } }
// files (warnings until the full 3D render is here)
const need = {maps: 0, model: 0}; for (const [n, k] of [['01_Straight', 52], ['02_Grid', 150]] as [string, number][]) for (let i = 0; i < k; i++) if (!fs.existsSync(path.join(ROOT, n, 'footage', `${n}_${String(i).padStart(3, '0')}.jpeg`))) need.maps++;
for (const q of SEGS) if (q.kind === 'model') for (let f = q.a; f < q.b; f++) if (!fs.existsSync(path.join(ROOT, 'model_v1', `${q.src}${String(f).padStart(4, '0')}.jpg`))) need.model++;
if (need.maps) soft(`${need.maps} map frames are not here yet`); if (need.model) soft(`${need.model} 3D frames are not here yet`);
console.log(`GATES hard=${hard} warnings=${warn}  (2 projects, ${total} frames; edit ${STORY} frames, ${CAPS.length} captions)`); process.exit(hard ? 1 : 0);
