// VIDEO=<channel>/<video> npx tsx scripts/map_esp.ts  ->  writes the Google Earth Studio project of a map video
// (src/engine/map/esp.ts) into <video>/ges/.
import {spawnSync} from 'child_process';
import path from 'path';
import {videoDir} from './video_dir';
const d = videoDir();
const r = spawnSync('npx', ['tsx', '--tsconfig', path.join(d, 'tsconfig.json'), 'src/engine/map/esp.ts'], {stdio: 'inherit', env: {...process.env, STORY_DIR: d}});
process.exit(r.status ?? 1);
