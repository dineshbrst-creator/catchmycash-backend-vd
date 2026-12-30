// The one corrected copy:   npx tsx src/channels/aroundtricity/videos/10_rose_to_pca/ges/make_v2.ts
// Reads ges/kit/E01_Rose_Garden.esp, changes the values of the longitude, latitude and altitude keys and the project's name, nothing else, and writes ges/E01_Rose_Garden_v2.esp + KEYFRAMES.csv.
// The height follows the kit's own easing (one straight line, kit height -> new height); the middle moves in step with the height, so one point on the ground stays still on the screen.
// A v2 file that already exists and differs is never overwritten (the owner may have rendered it): FORCE=1 only before that.
import fs from 'fs';
import path from 'path';
import {SHOTS, W, widthOf} from '../shots';
const D = __dirname;
export const find = (o: any, t: string): any => { if (Array.isArray(o)) { for (const x of o) { const r = find(x, t); if (r) return r; } return null; } if (o && typeof o === 'object') return o.type === t ? o : find(Object.values(o), t); return null; };
export const range = (a: any, lo = 0, hi = 1) => { const v = a.value; return {lo: v.minValueRange ?? lo, hi: v.maxValueRange ?? hi}; };
export const refit = (d: any) => {
  const s = SHOTS[0], g = (t: string) => find(d.scenes[0], t), alt = g('altitude'), k = alt.keyframes.map((x: any) => x.value), k0 = k[0], k1 = k[k.length - 1];
  const put = (t: string, a: number, b: number) => { const q = g(t), {lo, hi} = range(q), up = (v: number) => (v - lo) / (hi - lo); q.keyframes.forEach((x: any, i: number) => { const u = (k[i] - k0) / (k1 - k0); x.value = u === 0 ? up(a) : u === 1 ? up(b) : up(a + (b - a) * u); }); q.value.relative = q.keyframes[0].value; };
  put('longitude', s.from.at[0], s.to.at[0]); put('latitude', s.from.at[1], s.to.at[1]); put('altitude', s.from.alt, s.to.alt); d.settings.name = s.file; return d;
};
export const SHEET = () => {
  const out = ['project,frame,time_s,latitude_N,longitude_E,frame_width_m,altitude_above_sea_level_m,ground_m,heading_deg,tilt_deg,roll_deg,lens_vertical_deg,height_in_the_kits_sheet_m,note'];
  for (const s of SHOTS) for (const [f, v, n] of [[0, s.from, 'hold'], [s.move[0], s.from, 'the move starts'], [s.move[1], s.to, 'the move ends; still from here'], [s.frames - 1, s.to, 'last frame; same view']] as [number, typeof s.from, string][])
    out.push([s.file, f, (f / 30).toFixed(3), v.at[1].toFixed(6), v.at[0].toFixed(6), widthOf(v).toFixed(0), Math.round(v.alt), v.ground, 0, 0, 0, 20, v.sheet ?? '', n].join(','));
  return out.join('\n') + '\n';
};
if (require.main === module) {
  const t = JSON.stringify(refit(JSON.parse(fs.readFileSync(path.join(D, 'kit', 'E01_Rose_Garden.esp'), 'utf8')))), f = path.join(D, `${SHOTS[0].file}.esp`);
  if (fs.existsSync(f) && fs.readFileSync(f, 'utf8') !== t && !process.env.FORCE) { console.error('E01_Rose_Garden_v2.esp exists and differs: not written'); process.exitCode = 1; }
  else { fs.writeFileSync(f, t); console.log('E01_Rose_Garden_v2.esp written'); }
  fs.writeFileSync(path.join(D, 'KEYFRAMES.csv'), SHEET()); for (const s of SHOTS) console.log(s.file, Math.round((s.from.alt - s.from.ground) * W), '->', Math.round((s.to.alt - s.to.ground) * W), 'm wide');
}
