// npm run gates  ->  runs the checkers for VIDEO (a plain id from src/videos, or <channel>/<video> from src/channels).
import {spawnSync} from 'child_process';
import fs from 'fs';
import path from 'path';
import {videoDir} from './video_dir';
const d = videoDir();
if (!fs.existsSync(path.join(d, 'tsconfig.json'))) { console.error(`gates: no video at ${path.relative(process.cwd(), d)} (VIDEO=${process.env.VIDEO ?? ''})`); process.exit(1); }
const r = spawnSync('npx', ['tsx', '--tsconfig', path.join(d, 'tsconfig.json'), 'src/engine/check/gates.ts'], {stdio: 'inherit', shell: process.platform === 'win32'});
process.exit(r.status ?? 1);
