// npm run gates  ->  runs the checkers for VIDEO (a plain id from src/videos, or <channel>/<video> from src/channels).
import {spawnSync} from 'child_process';
import fs from 'fs';
import path from 'path';
import {videoDir} from './video_dir';
const d = videoDir();
if (!fs.existsSync(path.join(d, 'tsconfig.json'))) { console.error(`gates: no video at ${path.relative(process.cwd(), d)} (VIDEO=${process.env.VIDEO ?? ''})`); process.exit(1); }
// map videos (KIND = "map") have their own gates (src/engine/map/check.ts)
const isMap = fs.existsSync(path.join(d, 'KIND')) && fs.readFileSync(path.join(d, 'KIND'), 'utf8').trim() === 'map';
const r = spawnSync('npx', ['tsx', '--tsconfig', path.join(d, 'tsconfig.json'), isMap ? 'src/engine/map/check.ts' : 'src/engine/check/gates.ts'], {stdio: 'inherit', shell: process.platform === 'win32', env: {...process.env, STORY_DIR: d}});
process.exit(r.status ?? 1);
