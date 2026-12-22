// MAP ENGINE: write the Google Earth Studio project (.esp) for a map video from its camera path (map.ts keys).
// usage:  VIDEO=<channel>/<video> npx tsx scripts/map_esp.ts   ->  <video>/ges/<MAP.title>.esp
// The format and the encodings are in espfile.ts. The overlays use the same path, so they line up with the footage.
// Once the owner has rendered the project (`keysIn: 'footage'` in map.ts) this refuses to run (D69).
import fs from 'fs';
import path from 'path';
import {camAt} from './geo';
import {buildEsp, espFrames} from './espfile';
import {MAP} from '@story/map';
import {END_REAL} from '@story/timeline';

const FPS = 30, STEP = 2, total = Math.round(END_REAL * FPS);
const out = path.join(process.env.STORY_DIR ?? '.', 'ges', `${MAP.title}.esp`);
if (MAP.keysIn === 'footage') { console.error(`map_esp: ${out} is already rendered (keysIn: 'footage'); it is frozen (D69)`); process.exit(1); }
const o = {name: MAP.title, total, cam: (f: number) => camAt(MAP.keys, f / FPS), step: STEP};
fs.mkdirSync(path.dirname(out), {recursive: true});
fs.writeFileSync(out, JSON.stringify(buildEsp(o), null, 1));
const fr = espFrames(o), alts = fr.map((f) => o.cam(f).alt);
console.log(`wrote ${out}: ${total} frames (${(total / FPS).toFixed(2)} s), ${fr.length} camera keys every ${STEP} frames, altitude ${Math.min(...alts).toFixed(0)}–${Math.max(...alts).toFixed(0)} m`);
