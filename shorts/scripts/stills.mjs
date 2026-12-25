// Many stills of one video, fast: one bundle, up to 4 browsers that stay open (8 full-size stills in 3 s instead of one CLI start per still).
// usage: VIDEO=<id> [PUBLIC_DIR=public/ges/<name>] node scripts/stills.mjs <composition> <out dir> <frame | name=frame> ...      BUNDLE=<dir> keeps the bundle; BUNDLE_READY=1 uses it again
import {execFileSync} from 'child_process';
import fs from 'fs';
import os from 'os';
import path from 'path';
import {createRequire} from 'module';
const root = path.resolve(import.meta.dirname, '..'), {openBrowser, renderStill, selectComposition} = createRequire(path.join(root, 'package.json'))('@remotion/renderer');
const [comp, out, ...list] = process.argv.slice(2); if (!comp || !out || !list.length) { console.log('usage: VIDEO=<id> node scripts/stills.mjs <composition> <out dir> <frame | name=frame> ...'); process.exit(2); }
const dir = process.env.BUNDLE ?? fs.mkdtempSync(path.join(os.tmpdir(), 'stills-')), t0 = Date.now(), chrome = '/opt/pw-browsers/chromium';
if (!process.env.BUNDLE_READY) execFileSync('npx', ['remotion', 'bundle', 'src/index.ts', '--out-dir', dir], {cwd: root, stdio: ['ignore', 'ignore', 'inherit']});
fs.mkdirSync(out, {recursive: true}); const jobs = list.map((x) => x.includes('=') ? x.split('=') : [`f${String(x).padStart(4, '0')}`, x]), n = jobs.length; let bad = 0;
const opt = {...(fs.existsSync(chrome) ? {browserExecutable: chrome} : {}), chromiumOptions: {gl: 'swangle'}, logLevel: 'error'}, envVariables = Object.fromEntries(Object.entries(process.env).filter(([k]) => k.startsWith('REMOTION_')));
await Promise.all(Array.from({length: Math.min(4, n)}, async () => {
  const puppeteerInstance = await openBrowser('chrome', opt), composition = await selectComposition({serveUrl: dir, id: comp, puppeteerInstance, envVariables, ...opt});
  while (jobs.length) { const [name, f] = jobs.shift(); try { await renderStill({serveUrl: dir, composition, frame: Number(f), output: path.join(out, `${name}.jpg`), imageFormat: 'jpeg', jpegQuality: 92, puppeteerInstance, envVariables, timeoutInMilliseconds: 60000, ...opt}); } catch (e) { bad++; console.log('FAILED', name, f, String(e.message).slice(0, 300)); } }
  await puppeteerInstance.close({silent: true}); }));
if (!process.env.BUNDLE) fs.rmSync(dir, {recursive: true, force: true}); console.log(`${n - bad} of ${n} stills in ${((Date.now() - t0) / 1000).toFixed(1)} s -> ${out}`); process.exit(bad ? 1 : 0);
