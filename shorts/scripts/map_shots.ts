// VIDEO=<channel>/<video> npx tsx scripts/map_shots.ts   ->  one Earth Studio project per shot in <video>/shots.ts:
// <video>/ges/<shot>.esp, plus ges/KEYFRAMES.csv (start, end of the move, last frame; for typing in by hand).
// It never changes an existing .esp (a rendered project is frozen): FORCE=1 overwrites while nothing is rendered yet.
import fs from 'fs';
import path from 'path';
import {pathToFileURL} from 'url';
import {buildEsp} from '../src/engine/map/espfile';
import {shotCam, type Shot} from '../src/engine/map/shots';
import {videoDir} from './video_dir';

const main = async () => {
  const d = videoDir(), {SHOTS, GROUND, SHEET} = await import(pathToFileURL(path.join(d, 'shots.ts')).href) as {SHOTS: Shot[]; GROUND: number; SHEET?: () => string};
  const files: [string, string][] = [], W = 2 * Math.tan(Math.PI / 18), rows = ['shot,frame,time_s,longitude,latitude,altitude_m_above_sea_level,height_m_above_ground,heading_deg,tilt_deg,fov_vertical_deg,frame_width_m,frame_height_m,note'];
  for (const s of SHOTS) {
    const cam = shotCam(s, GROUND), move = s.frames - s.hold;
    files.push([`${s.name}.esp`, JSON.stringify(buildEsp({name: s.name, total: s.frames, cam, step: 1}), null, 1)]);
    for (const [f, note] of [[0, 'start, ease out of it'], [move, 'end of the move, ease into it, hold starts'], [s.frames - 1, 'last frame of the edit, same view']] as [number, string][]) {
      const c = cam(f), h = c.alt - (s.ground ?? GROUND);
      rows.push([s.name, f, (f / 30).toFixed(3), c.lon.toFixed(6), c.lat.toFixed(6), c.alt.toFixed(0), h.toFixed(0), c.head, 0, 20, (h * W * 1080 / 1920).toFixed(0), (h * W).toFixed(0), `"${note}"`].join(','));
    }
  }
  files.push(['KEYFRAMES.csv', SHEET ? SHEET() : rows.join('\n') + '\n']);   // a video can bring its own table
  const out = path.join(d, 'ges'); fs.mkdirSync(out, {recursive: true});
  const changed = files.filter(([n, t]) => n.endsWith('.esp') && fs.existsSync(path.join(out, n)) && fs.readFileSync(path.join(out, n), 'utf8') !== t).map(([n]) => n);
  if (changed.length && !process.env.FORCE) { console.error(`map_shots: ${changed.join(', ')} would change. A rendered project is frozen: use a new shot name, or FORCE=1 if nothing is rendered yet.`); process.exit(1); }
  for (const [n, t] of files) { fs.writeFileSync(path.join(out, n), t); console.log('wrote', path.relative(process.cwd(), path.join(out, n)), `${(t.length / 1024).toFixed(0)} KB`); }
};
main();
