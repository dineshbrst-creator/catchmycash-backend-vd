// writes v2/ges/<flight>.esp, KEYFRAMES.csv and plan_<flight>.json (pose per picture, for the draft). Never changes an existing .esp unless FORCE=1.
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
import {buildEsp} from '../../../../../engine/map/espfile';
import {FLIGHTS} from './shots';
const D = path.join(path.dirname(fileURLToPath(import.meta.url)), 'ges'), rows = ['project,frame,time_s,latitude_N,longitude_E,altitude_above_sea_level_m,heading_deg,tilt_deg,lens_vertical_deg,note']; fs.mkdirSync(D, {recursive: true});
for (const s of FLIGHTS) {
  // Earth Studio's latitude scale ends at 89.9999, the engine's at 90 (D132)
  const cam = (f: number) => { const c = s.cam(f); return {...c, lat: (c.lat + 89.9999) * 180 / 179.9998 - 90}; }, p = path.join(D, `${s.name}.esp`), t = JSON.stringify(buildEsp({name: s.name, total: s.frames, cam, step: 1}), null, 1);
  if (fs.existsSync(p) && fs.readFileSync(p, 'utf8') !== t && !process.env.FORCE) throw new Error(`${s.name}.esp would change: a rendered project is frozen`);
  fs.writeFileSync(p, t); fs.writeFileSync(path.join(D, `plan_${s.name}.json`), JSON.stringify(Array.from({length: s.frames}, (_, f) => { const c = s.cam(f); return [c.lon, c.lat, c.alt, c.head, c.tilt].map((x) => +x.toFixed(7)); })));
  for (const [f, n] of s.notes) { const c = s.cam(f); rows.push([s.name, f, (f / 30).toFixed(3), c.lat.toFixed(6), c.lon.toFixed(6), c.alt.toFixed(0), c.head.toFixed(2), c.tilt.toFixed(2), 20, `"${n}"`].join(',')); }
  console.log(s.name, s.frames, 'pictures');
}
fs.writeFileSync(path.join(D, 'KEYFRAMES.csv'), rows.join('\n') + '\n');
