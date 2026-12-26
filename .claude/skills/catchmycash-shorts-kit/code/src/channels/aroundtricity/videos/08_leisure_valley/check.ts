// Gates for the camera files (KIND = "edit"): VIDEO=aroundtricity/08_leisure_valley npm run gates   (VERBOSE=1 prints every measurement)
// It opens every .esp the way Earth Studio does (keys -> camera), then measures frames, holds, heading, framing and speed.
import fs from 'fs';
import path from 'path';
import {projector, type Cam, type LonLat} from '../../../../engine/map/geo';
import {GROUND, HEAD, KIT, KIT_MID04, SHEET, SHOTS, W} from './shots';
import {BOUGAINVILLEA, EDGE53, FRAGRANCE, PARKS, RAJENDRA, ROSE, SHANTI, STADIUM, VALLEY} from './places';
const D = path.join(__dirname, 'ges'); let hard = 0, warn = 0; const say = !!process.env.VERBOSE;
const bad = (t: string) => { hard++; console.log('HARD', t); }, soft = (t: string) => { warn++; console.log('warn', t); }, info = (t: string) => { if (say) console.log('    ', t); };
const find = (o: any, t: string): any => { if (Array.isArray(o)) { for (const x of o) { const r = find(x, t); if (r) return r; } return null; } if (o && typeof o === 'object') return o.type === t ? o : find(Object.values(o), t); return null; };
const readEsp = (f: string): {cams: Cam[]; d: any} => {
  const d = JSON.parse(fs.readFileSync(f, 'utf8')), s = d.scenes[0], g = (k: string) => find(s, k), r = g('altitude').value;
  const K = ['longitude', 'latitude', 'altitude', 'rotationX', 'rotationY'].map((k) => g(k).keyframes as {time: number; value: number}[]);
  K[0].forEach((k, i) => { if (Math.abs(k.time * d.settings.duration - i) > 1e-6 || K.some((q) => q.length !== K[0].length || q[i].time !== k.time)) bad(`${path.basename(f)}: key ${i} is off its frame`); });
  return {d, cams: K[0].map((_, i) => ({lon: K[0][i].value * 360 - 180, lat: K[1][i].value * 180 - 90, alt: K[2][i].value * (r.maxValueRange - r.minValueRange) + r.minValueRange, head: K[3][i].value * 360, tilt: K[4][i].value * 180}))};
};
// the same structure, key for key, as a project the owner has already imported and rendered (01_Sector16, C3.11)
const shape = (o: any): string => Array.isArray(o) ? `[${o.length && typeof o[0] === 'object' ? (o[0].time !== undefined ? shape(o[0]) : o.map(shape).join()) : ''}]` : o && typeof o === 'object' ? `{${Object.keys(o).sort().map((k) => k + ':' + shape(o[k])).join()}}` : typeof o;
const REF = shape(JSON.parse(fs.readFileSync(path.join(__dirname, '../04_flower_colour_code/ges/01_Sector16.esp'), 'utf8')));
const V = {w: 1080, h: 1920, fovV: 20}, same = (a: Cam, b: Cam) => a.lon === b.lon && a.lat === b.lat && a.alt === b.alt && a.head === b.head;
const g0 = (n: string) => SHOTS.find((s) => s.name === n)!.ground ?? GROUND, cams: Record<string, Cam[]> = {};
const at = (n: string, f: number, p: LonLat) => projector(cams[n][f], V)(p[0], p[1], g0(n)), box = (n: string, f: number, P: LonLat[]) => { const q = P.map((p) => at(n, f, p)); return {x0: Math.min(...q.map((p) => p.x)), x1: Math.max(...q.map((p) => p.x)), y0: Math.min(...q.map((p) => p.y)), y1: Math.max(...q.map((p) => p.y))}; };
const metres = (a: LonLat, b: LonLat) => Math.hypot((a[0] - b[0]) * 95687, (a[1] - b[1]) * 110860), r0 = (b: {x0: number; x1: number; y0: number; y1: number}) => `x ${b.x0.toFixed(0)}-${b.x1.toFixed(0)}, y ${b.y0.toFixed(0)}-${b.y1.toFixed(0)}`;
for (const s of SHOTS) {
  const f = path.join(D, `${s.name}.esp`); if (!fs.existsSync(f)) { bad(`${s.name}.esp is missing`); continue; }
  const {d, cams: c} = readEsp(f), N = s.frames, st = d.settings, end = N - s.hold, g = g0(s.name), width = (x: Cam) => (x.alt - g) * W; cams[s.name] = c;
  if (d.modelVersion !== 18 || st.name !== s.name || st.frameRate !== 30 || st.dimensions.width !== 1080 || st.dimensions.height !== 1920 || st.duration !== N || d.scenes[0].duration !== N || d.playbackManager.range.start !== 0 || d.playbackManager.range.end !== N || c.length !== N + 1) bad(`${s.name}: settings are not 1080 x 1920, 30 fps, ${N} frames, whole range`);
  if (s.frames !== Math.round((s.edit[1] - s.edit[0]) * 30)) bad(`${s.name}: ${s.frames} frames do not fill its place in the reel`);
  if (shape(d) !== REF) bad(`${s.name}: the file is built differently from the imported 01_Sector16.esp`);
  if (find(d.scenes[0], 'fov') || d.scenes[0].world || JSON.stringify(d).includes('kml')) bad(`${s.name}: the file brings its own lens or an overlay`);
  if (c.some((x) => Math.abs(x.head - HEAD) > 1e-9 || x.tilt !== 0) || find(d.scenes[0], 'rotationZ').value.relative !== 0) bad(`${s.name}: not heading ${HEAD}, straight down and without roll in every frame`);
  if (c.some((x) => x.lat < 30.72 || x.lat > 30.77 || x.lon < 76.73 || x.lon > 76.81)) bad(`${s.name}: the camera leaves Leisure Valley (or latitude and longitude are swapped)`);
  // moves: 01-03 from the very first frame, 04 from rest (it continues a still view); then one still view to the end
  const rest = s.name === '04_Valley', first = Math.abs(Math.log((c[1].alt - g) / (c[0].alt - g))) * 960; if (rest ? first > 0.3 : first < 1.5) bad(`${s.name}: the first frame moves ${first.toFixed(2)} px at the top edge`);
  if (!c.slice(end).every((x) => same(x, c[end])) || same(c[end - 1], c[end])) bad(`${s.name}: the last ${s.hold} frames are not one still view`);
  const al = c.slice(0, end + 1).map((x) => x.alt); if (al.some((a, i) => i && a <= al[i - 1])) bad(`${s.name}: the height does not rise all the way`);
  const z = al.slice(1).map((a, i) => Math.log((a - g) / (al[i] - g))), q = [...z, 0], jerk = Math.max(...q.slice(1).map((x, i) => Math.abs(x - q[i])));
  // how far the ground slides on the screen per frame (px), measured near all four edges: the comfort limit is 40
  let slide = 0; const a0 = HEAD * Math.PI / 180; for (let i = 0; i < end; i++) { const p = projector(c[i], V), n = projector(c[i + 1], V); for (const [dx, dy] of [[-0.4, 0], [0.4, 0], [0, 0.7], [0, -0.7]]) { const w = width(c[i]), e = (dx * Math.cos(a0) + dy * Math.sin(a0)) * w, no = (-dx * Math.sin(a0) + dy * Math.cos(a0)) * w, lo = c[i].lon + e / 95687, la = c[i].lat + no / 110860, a = p(lo, la, g), b = n(lo, la, g); slide = Math.max(slide, Math.hypot(a.x - b.x, a.y - b.y)); } }
  if (slide > 40) bad(`${s.name}: the ground moves ${slide.toFixed(0)} px a frame`); if (jerk > 0.004) bad(`${s.name}: the move changes speed with a jerk (${jerk.toFixed(4)})`);
  for (const [fr, w] of KIT[s.name]) if (Math.abs(width(c[fr]) / w - 1) > 0.01) bad(`${s.name}: frame ${fr} is ${width(c[fr]).toFixed(0)} m wide, the kit's sheet says ${w}`);
  info(`${s.name}: ${N} frames, widths ${KIT[s.name].map(([fr]) => `${width(c[fr]).toFixed(0)} (f${fr})`).join(' -> ')} m, still from ${end}, fastest ${slide.toFixed(1)} px a frame, first frame ${first.toFixed(1)} px, jerk ${jerk.toFixed(4)}`);
}
// the seam: 04 opens on exactly the last camera of 03
if (!same(cams['03_Fragrance'][89], cams['04_Valley'][0])) bad('the last view of 03 and the first view of 04 are not the same camera');
if (!same(cams['04_Valley'][89], cams['04_Valley'][209])) bad('04: frame 89 and frame 209 are not the same view');
// 01-03: a stable aim, the whole garden in every frame, and at the end inside the free area between title (y 215-400) and subtitles (y 1395-1525), left of the Reel buttons (x 950)
const FREE = {x0: 60, x1: 945, y0: 410, y1: 1385};
for (const [n, p, P, what] of [['01_Rose', ROSE, PARKS.rose, 'the Rose Garden'], ['02_Shanti', SHANTI, PARKS.shanti, 'Shanti Kunj'], ['03_Fragrance', FRAGRANCE, PARKS.fragrance, 'the Garden of Fragrance']] as [string, LonLat, LonLat[], string][]) {
  if (cams[n].some((_, i) => { const q = at(n, i, p); return Math.abs(q.x - 540) > 0.01 || Math.abs(q.y - 960) > 0.01; })) bad(`${n}: the aim is not steady`);
  const a = box(n, 0, P), b = box(n, 89, P); info(`${n}: ${what} ${r0(a)} -> ${r0(b)}`); if (a.x0 < 0 || a.x1 > 1080 || a.y0 < 0 || a.y1 > 1920) bad(`${n}: ${what} is cut off in the first frame`); if (b.x0 < FREE.x0 || b.x1 > FREE.x1 || b.y0 < FREE.y0 || b.y1 > FREE.y1) bad(`${n}: ${what} ends under a title, the subtitles or the buttons`);
  if (Math.abs((b.y0 + b.y1) / 2 - 960) > 40) bad(`${n}: ${what} ends ${((b.y0 + b.y1) / 2 - 960).toFixed(0)} px away from the middle`); if (b.y1 - b.y0 < 280) bad(`${n}: ${what} is only ${(b.y1 - b.y0).toFixed(0)} px long at the end`);
}
const st2 = at('02_Shanti', 89, STADIUM), ro2 = box('02_Shanti', 89, PARKS.rose), sh2 = box('02_Shanti', 89, PARKS.shanti); info(`02 f89: stadium at ${st2.x.toFixed(0)}, ${st2.y.toFixed(0)}; Rose Garden above, ${r0(ro2)}`); if (!(st2.y > sh2.y1 && st2.y < 1395 && ro2.y1 < sh2.y0 + 10 && ro2.y0 > 0)) bad('02: at the end Shanti Kunj is not between the Rose Garden and the stadium');
// 04: Sector 1 on top, Sector 53 at the bottom, every point clear of title, subtitles (this shot: y 1530-1665), the logo and the buttons
const top = box('04_Valley', 209, PARKS.rajendra), low = box('04_Valley', 209, PARKS.spring53); info(`04 f209: Rajendra Park ${r0(top)}; the Sector 53 park ${r0(low)}`); if (top.y0 < 405) bad(`04: Rajendra Park reaches into the title (y ${top.y0.toFixed(0)})`); if (low.y1 > 1525) bad(`04: the Sector 53 park reaches into the subtitles (y ${low.y1.toFixed(0)})`);
const pts: [string, LonLat][] = [['1 Rajendra Park', RAJENDRA], ['3 Bougainvillea Garden', BOUGAINVILLEA], ['16 Rose Garden', ROSE], ['16 Shanti Kunj', SHANTI], ['36 Garden of Fragrance', FRAGRANCE], ['53 edge', EDGE53]]; let y = 405;
for (const [n, p] of pts) { const q = at('04_Valley', 209, p); info(`04 f209: ${n} at ${q.x.toFixed(0)}, ${q.y.toFixed(0)}`); if (q.y <= y) bad(`04: ${n} is not below the point before it`); y = q.y; if (q.x < 300 || q.x > 780 || q.y > 1500) bad(`04: ${n} leaves no room for its label`); }
const km = metres(RAJENDRA, EDGE53) / 1000; info(`Rajendra Park to the Sector 53 edge: ${km.toFixed(2)} km`); if (km < 7.5 || km > 8.6) bad(`"kareeb 8 km" does not fit ${km.toFixed(2)} km`);
const v = at('04_Valley', 209, VALLEY); if (Math.abs(v.x - 540) > 0.01 || Math.abs(v.y - 960) > 0.01) bad('04 does not end on the kit\'s centre'); const c42 = cams['04_Valley'][42]; info(`04 f42: ${metres([c42.lon, c42.lat], KIT_MID04).toFixed(0)} m from the kit's rough middle point`); if (metres([c42.lon, c42.lat], KIT_MID04) > 220) bad('04: the path leaves the kit\'s middle key');
const total = SHOTS.reduce((n, s) => n + s.frames, 0); if (total !== 480) bad(`the four projects have ${total} frames, not 480`);
if (fs.readFileSync(path.join(D, 'KEYFRAMES.csv'), 'utf8') !== SHEET()) bad('KEYFRAMES.csv is not from this camera plan');
const extra = fs.readdirSync(D).filter((f) => f.endsWith('.esp') && !SHOTS.some((s) => `${s.name}.esp` === f)); if (extra.length) soft(`not in shots.ts: ${extra.join(', ')}`);
console.log(`GATES hard=${hard} warnings=${warn}  (4 projects, ${total} frames)`); process.exit(hard ? 1 : 0);
