// NEW VIDEO for a channel: copy src/videos/_template to src/channels/<channel>/videos/<NN_name>/ and point it at the channel.
//   npm run new-video -- <channel id> <NN_name>          e.g.  npm run new-video -- aroundtricity 01_sukhna_lake
// Then: VIDEO=<channel id>/<NN_name> npm run gates   ·   scripts/cloud_render.sh <channel id>/<NN_name> out/x.mp4
import fs from 'fs';
import path from 'path';

const [ch, name] = process.argv.slice(2);
const fail = (m: string) => { console.error('new_video: ' + m); process.exit(1); };
if (!ch || !name) fail('usage: new_video <channel id> <NN_name>');
if (!/^\d\d_[a-z0-9_]+$/.test(name)) fail('name: two digits + _ + lowercase words, e.g. 01_sukhna_lake');
const SRC = path.resolve(__dirname, '../src'), cdir = path.join(SRC, 'channels', ch);
if (!fs.existsSync(path.join(cdir, 'profile.ts'))) fail(`no channel ${ch} (make it with: npm run new-channel -- ${ch} --area ...)`);
const dir = path.join(cdir, 'videos', name); if (fs.existsSync(dir)) fail(`${name} already exists in ${ch} (never overwrite a version: pick a new name)`);
fs.cpSync(path.join(SRC, 'videos/_template'), dir, {recursive: true});
// the template sits 2 folders below src/, a channel video 4: rewrite every '../../' import and the tsconfig paths
for (const f of fs.readdirSync(dir)) if (/\.(ts|tsx|json)$/.test(f)) {
  const p = path.join(dir, f);
  let s = fs.readFileSync(p, 'utf8').replace(/(['"])\.\.\/\.\.\//g, '$1../../../../');
  if (f === 'channel.ts') s = s.replace(/applyChannel\('[^']*'\)/, `applyChannel('${ch}')`);
  fs.writeFileSync(p, s);
}
console.log(`made src/channels/${ch}/videos/${name}/ (channel ${ch})\nnext: edit timeline / stage / takes / set / look / solids, then  VIDEO=${ch}/${name} npm run gates`);
