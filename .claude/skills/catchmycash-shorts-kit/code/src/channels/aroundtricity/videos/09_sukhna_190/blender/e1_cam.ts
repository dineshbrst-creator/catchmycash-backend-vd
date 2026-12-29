// the tracked camera of map render E1 as (x, y, width) in the 3D scenes' units (100 m, origin = the middle of the first picture), for reel frames 60-240: the opening's 3D camera ends exactly in it.
//   npx tsx src/channels/aroundtricity/videos/09_sukhna_190/blender/e1_cam.ts  ->  blender/e1_cam.json
import fs from 'fs';
import path from 'path';
import {projector, trackPose} from '../../../../../engine/map/geo';
import {TRACKS} from '../ges/tracks';
const t = TRACKS.E1_Lake_to_Forest, LO = 76.8214, LA = 30.7419, KX = 956.87, KY = 1108.6, out: Record<number, number[]> = {};
for (let f = 60; f <= 240; f++) { const g = projector(trackPose(t, f - 60), {w: 1080, h: 1920, fovV: t.fovV}), p = (x: number, y: number) => g(LO + x / KX, LA + y / KY, 380), a = p(0, 0), b = p(10, 0), c = p(0, 10), kx = (b.x - a.x) / 10, ky = (a.y - c.y) / 10; out[f] = [(540 - a.x) / kx, (a.y - 960) / ky, 1080 / kx, 1080 / ky].map((v) => Math.round(v * 1000) / 1000); }
fs.writeFileSync(path.join(__dirname, 'e1_cam.json'), JSON.stringify(out)); console.log(out[60], out[100], out[130], out[140], out[240]);
