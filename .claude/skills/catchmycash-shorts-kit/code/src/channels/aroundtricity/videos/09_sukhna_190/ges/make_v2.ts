// The corrected copies of the kit's four camera projects:   npx tsx src/channels/aroundtricity/videos/09_sukhna_190/ges/make_v2.ts
// Reads ges/kit/<project>.esp, changes the height keys and the project's name, nothing else, and writes ges/<project>_v2.esp + KEYFRAMES.csv.
// A v2 file that already exists and differs is never overwritten (the owner may have rendered it): FORCE=1 only before that.
import fs from 'fs';
import path from 'path';
import {SHOTS, W, altOf, lineOf} from '../shots';
const D = __dirname;
export const find = (o: any, t: string): any => { if (Array.isArray(o)) { for (const x of o) { const r = find(x, t); if (r) return r; } return null; } if (o && typeof o === 'object') return o.type === t ? o : find(Object.values(o), t); return null; };
export const refit = (d: any, s: (typeof SHOTS)[number]) => {
  const q = find(d.scenes[0], 'altitude'), {minValueRange: lo, maxValueRange: hi} = q.value, {a, b} = lineOf(s), up = (alt: number) => (alt - lo) / (hi - lo), held = (alt: number, v: number) => Math.abs(alt - v) < 1e-6;
  // keys that hold the first or the last view get exactly that view, so nothing drifts and E1 meets E2 to the last digit
  for (const k of q.keyframes) { const alt = k.value * (hi - lo) + lo; k.value = held(alt, s.from.kitAlt) ? up(altOf(s.from)) : held(alt, s.to.kitAlt) ? up(altOf(s.to)) : up(a * alt + b); }
  q.value.relative = q.keyframes[0].value; d.settings.name = s.file; return d;
};
export const SHEET = () => {
  const out = ['project,frame,time_s,latitude_N,longitude_E,frame_width_m,altitude_above_sea_level_m,height_above_ground_m,ground_m,heading_deg,tilt_deg,roll_deg,lens_vertical_deg,kit_altitude_m,note'];
  for (const s of SHOTS) for (const [f, v, n] of [[0, s.from, s.move[0] ? 'hold' : 'the move starts here'], ...(s.move[0] ? [[s.move[0], s.from, 'the move starts']] : []), [s.move[1], s.to, 'the move ends; still from here'], [s.frames - 1, s.to, 'last frame; same view']] as [number, typeof s.from, string][])
    out.push([s.file, f, (f / 30).toFixed(3), v.at[1].toFixed(6), v.at[0].toFixed(6), ((altOf(v) - v.ground) * W).toFixed(0), altOf(v), altOf(v) - v.ground, v.ground, 0, 0, 0, 20, v.kitAlt, n].join(','));
  return out.join('\n') + '\n';
};
if (require.main === module) {
  for (const s of SHOTS) {
    const t = JSON.stringify(refit(JSON.parse(fs.readFileSync(path.join(D, 'kit', `${s.name}.esp`), 'utf8')), s)), f = path.join(D, `${s.file}.esp`);
    if (fs.existsSync(f) && fs.readFileSync(f, 'utf8') !== t && !process.env.FORCE) { console.error(`${s.file}.esp exists and differs: not written`); process.exitCode = 1; continue; }
    fs.writeFileSync(f, t); console.log(s.file, 'altitude', s.from.kitAlt, '->', altOf(s.from), '…', s.to.kitAlt, '->', altOf(s.to), 'm; width', Math.round((altOf(s.from) - s.from.ground) * W), '->', Math.round((altOf(s.to) - s.to.ground) * W), 'm');
  }
  fs.writeFileSync(path.join(D, 'KEYFRAMES.csv'), SHEET());
}
