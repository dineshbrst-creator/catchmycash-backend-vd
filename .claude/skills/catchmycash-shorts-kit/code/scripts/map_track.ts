// VIDEO=<channel>/<video> npx tsx scripts/map_track.ts <earth-studio-export>.jsx [track_<shot>.json]
//   -> <video>/ges/track.json: Earth Studio's own camera for every rendered frame (see Track in src/engine/map/geo.ts).
// Earth Studio writes the .jsx (After Effects 3D-tracking script) next to the footage when "3D camera tracking (.jsx)" is
// ticked in the render dialog. With track.json in map.ts (MAP.ges.track), the overlays are projected with the exact camera
// that drew each frame, so pins stay glued to the ground even where Earth Studio's interpolation differs from ours.
import fs from 'fs';
import path from 'path';
import {videoDir} from './video_dir';

const src = process.argv[2];
if (!src || !fs.existsSync(src)) { console.error('usage: VIDEO=<id> npx tsx scripts/map_track.ts <export>.jsx'); process.exit(1); }
const s = fs.readFileSync(src, 'utf8');
const close = (i: number) => { let d = 0; for (let j = i; j < s.length; j++) { if (s[j] === '[') d++; else if (s[j] === ']' && --d === 0) return j + 1; } throw new Error('unbalanced'); };
const series: Record<string, {t: number[]; v: any[]}> = {};
for (const m of s.matchAll(/([\w.]+)\.setValuesAtTimes\(\s*/g)) {
  const a0 = m.index! + m[0].length, a1 = close(a0), b0 = s.indexOf('[', a1), b1 = close(b0);
  series[m[1]] = {t: JSON.parse(s.slice(a0, a1)), v: JSON.parse(s.slice(b0, b1))};
}
const zoom = [...s.matchAll(/cameraZoom\.setValueAtTime\(([\d.]+),\s*([\d.]+)\)/g)].map((m) => +m[2]);
const ints = series['positionInts.position'], dec = series['positionDecimals.position'];
const rx = series.cameraXRotation, ry = series.cameraYRotation, rz = series.cameraZRotation;
if (!ints || !dec || !rx || !ry || !rz || !zoom.length) { console.error('not an Earth Studio 3D-tracking export'); process.exit(1); }
const H = +(s.match(/addComp\(\s*'[^']*',\s*(\d+),\s*(\d+)/) ?? [0, 0, 1920])[2];
const fov = (z: number) => (2 * Math.atan(H / 2 / z) * 180) / Math.PI;
const n = ints.v.length, r = (x: number, d: number) => +x.toFixed(d);
const frames = ints.v.map((p: number[], i: number) => [
  r(p[0] + dec.v[i][0], 3), r(p[1] + dec.v[i][1], 3), r(p[2] + dec.v[i][2], 3), r(rx.v[i], 6), r(ry.v[i], 6), r(rz.v[i], 6)]);
const z0 = zoom[0];
if (zoom.some((z) => Math.abs(z - z0) > 1e-6)) console.warn('warning: the lens zoom changes during the shot; track.json keeps the first value');
// Earth Studio's globe is a sphere of radius 6,371,010 m: |camera| - altitude in the Whittier export, constant to ±1 m
// over 1,805 frames on the keyed frames (C2.6 in HANDOFF.md).
const track = {fovV: r(fov(z0), 6), earthR: 6371010, frames};
const out = path.join(videoDir(), 'ges', process.argv[3] ?? 'track.json');   // optional 2nd argument: a file name, for a video with several shots
fs.writeFileSync(out, JSON.stringify(track));
console.log(`${out}: ${n} frames, vertical fov ${track.fovV.toFixed(3)}°, ${(fs.statSync(out).size / 1024).toFixed(0)} KB`);
