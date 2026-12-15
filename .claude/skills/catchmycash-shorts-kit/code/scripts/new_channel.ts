// NEW CHANNEL: make src/channels/<id>/ from the _new template (profile, brief, assets/, videos/00_cast) and add it to the index.
//   npm run new-channel -- <id> --area plain|himachal|global [--url <link>]... [--name "Name"] [--region "text"]
// Works on Mac / Windows / Linux (plain Node, no sed).
import fs from 'fs';
import path from 'path';

const ROOT = path.resolve(__dirname, '../src/channels');
const a = process.argv.slice(2), id = a[0];
const opt = (k: string) => { const i = a.indexOf(k); return i > 0 ? a[i + 1] : undefined; };
const urls = a.flatMap((x, i) => (x === '--url' ? [a[i + 1]] : []));
const area = opt('--area') ?? 'global';
const fail = (m: string) => { console.error('new_channel: ' + m); process.exit(1); };
if (!id || id.startsWith('-')) fail('usage: new_channel <id> --area plain|himachal|global [--url <link>] [--name "Name"] [--region "text"]');
if (!/^[a-z0-9][a-z0-9_-]*$/.test(id)) fail('id: lowercase letters, digits, - or _ (use the channel handle, e.g. aroundtricity)');
if (!['plain', 'himachal', 'global'].includes(area)) fail(`--area must be plain, himachal or global (got ${area})`);
const dir = path.join(ROOT, id); if (fs.existsSync(dir)) fail(`${path.relative(process.cwd(), dir)} already exists`);

const P = {
  plain: {style: 'plain', envs: "'env.chandigarh', 'env.downtown', 'env.market'", region: 'plains'},
  himachal: {style: 'himachal', envs: "'env.himachal'", region: 'mountains · Himachal'},
  global: {style: 'plain', envs: "'env.downtown', 'env.market'", region: 'any'},
}[area as 'plain' | 'himachal' | 'global'];
const rep: [string, string][] = [
  ['__ID__', id], ['__NAME__', opt('--name') ?? id], ['__HANDLE__', '@' + id], ['__AREA__', area], ['__STYLE__', P.style],
  ['__ENVS__', P.envs], ['__REGION__', opt('--region') ?? P.region],
  ['__URLS__', urls.map((u) => `'${u.replace(/'/g, '')}'`).join(', ')], ['__URLS_MD__', urls.join(' · ') || '—'],
];
fs.cpSync(path.join(ROOT, '_new'), dir, {recursive: true});
const walk = (d: string): string[] => fs.readdirSync(d, {withFileTypes: true}).flatMap((e) => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
for (const f of walk(dir)) if (/\.(ts|tsx|md|json)$/.test(f)) {
  let s = fs.readFileSync(f, 'utf8'); for (const [k, v] of rep) s = s.split(k).join(v); fs.writeFileSync(f, s);
}
// add to src/channels/index.ts
const ix = path.join(ROOT, 'index.ts'); let s = fs.readFileSync(ix, 'utf8');
const v = id.replace(/[^a-z0-9_]/g, '_').replace(/^(\d)/, '_$1');
s = s.replace('// </imports>', `import {PROFILE as ${v}} from './${id}/profile';\n// </imports>`).replace('  // </list>', `  ${v},\n  // </list>`);
fs.writeFileSync(ix, s);
console.log(`made src/channels/${id}/ (area ${area}, wardrobe ${P.style})
next:  1) fill src/channels/${id}/BRIEF.md + profile.ts (topic, audience, main cast / sets / objects)
       2) VIDEO=${id}/00_cast npm run gates   (main cast preview)
       3) npm run catalog                      (checks it, writes the skill's channels/${id}/README.md)
       4) npm run new-video -- ${id} 01_my_story`);
