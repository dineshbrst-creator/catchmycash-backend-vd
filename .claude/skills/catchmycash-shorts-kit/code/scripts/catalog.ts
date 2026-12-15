// CATALOG (v2): checks the asset registry + every channel, then writes into the skill:
//   global/CATALOG.md                 every asset (the GLOBAL library)
//   channels/INDEX.md                 every channel
//   channels/<id>/README.md           one channel: brief, MAIN kit, global extras, videos
//   npx tsx scripts/catalog.ts        (npm run catalog; run from shorts/ or the skill's code/ folder)
// Fails (exit 1) when: an id repeats, a ready asset's file / export / preview is missing, a kit / object / channel-asset folder
// is not registered, a channel names an unknown asset or style, a channel folder is not in src/channels/index.ts,
// or a channel video does not apply its own channel.
import fs from 'fs';
import path from 'path';
import {ASSETS, type Asset} from '../src/engine/library/registry';
import {CHANNELS, isMain, type ChannelProfile} from '../src/engine/library/channels';
import {STYLES} from '../src/engine/library/wardrobe';

const SRC = path.resolve(__dirname, '../src'), ENG = path.join(SRC, 'engine'), CH = path.join(SRC, 'channels');
const SKILL = fs.existsSync(path.resolve(__dirname, '../../SKILL.md')) ? path.resolve(__dirname, '../..') : path.resolve(__dirname, '../../.claude/skills/catchmycash-shorts-kit');
const GLOB = path.join(SKILL, 'global'), PREV = path.join(GLOB, 'previews'), SCH = path.join(SKILL, 'channels');
const err: string[] = [], warn: string[] = [];
const byId = new Map<string, Asset>();

// ---- assets ----
for (const a of ASSETS) {
  if (byId.has(a.id)) err.push(`duplicate id ${a.id}`); byId.set(a.id, a);
  if (!/^(char|style|env|obj)\.[a-z0-9-]+$/.test(a.id)) err.push(`${a.id}: id must be <char|style|env|obj>.<kebab-name>`);
  const f = path.join(ENG, a.file);
  if (a.status === 'planned') { if (a.exports.length) warn.push(`${a.id}: planned but lists exports`); continue; }
  if (!fs.existsSync(f)) { err.push(`${a.id}: file ${a.file} missing`); continue; }
  const src = fs.statSync(f).isDirectory() ? '' : fs.readFileSync(f, 'utf8');
  for (const e of a.exports) {
    const re = new RegExp(`export\\s+(const|function|type|class|let)\\s+${e}\\b|export\\s*\\{[^}]*\\b${e}\\b[^}]*\\}`);
    if (!re.test(src)) err.push(`${a.id}: export ${e} not found in ${a.file}`);
  }
  if (a.preview && !fs.existsSync(path.join(PREV, a.preview))) err.push(`${a.id}: preview ${a.preview} missing in global/previews`);
  if (!a.preview) warn.push(`${a.id}: no preview yet`);
}
// every kit / object / channel-asset folder that holds code must be registered
const used = new Set(ASSETS.map((a) => path.dirname(path.join(ENG, a.file.replace(/\/$/, '/x')))));
const leafDirs = (d: string): string[] => !fs.existsSync(d) ? [] : fs.readdirSync(d, {withFileTypes: true}).filter((e) => e.isDirectory()).flatMap((e) => {
  const p = path.join(d, e.name), sub = leafDirs(p); return fs.readdirSync(p).some((n) => /\.tsx?$/.test(n)) ? [p, ...sub] : sub; });
const chDirs = fs.readdirSync(CH, {withFileTypes: true}).filter((e) => e.isDirectory() && !e.name.startsWith('_')).map((e) => e.name);
for (const d of [...leafDirs(path.join(ENG, 'kits')), ...leafDirs(path.join(ENG, 'objects')), ...chDirs.flatMap((c) => leafDirs(path.join(CH, c, 'assets')))])
  if (!used.has(d)) err.push(`folder ${path.relative(SRC, d)} is not in the registry`);

// ---- channels ----
const real = Object.values(CHANNELS).filter((c) => c.kind === 'channel');
const videosOf = (id: string) => { const d = path.join(CH, id, 'videos'); return fs.existsSync(d) ? fs.readdirSync(d).filter((n) => /^\d\d_/.test(n)).sort() : []; };
for (const c of Object.values(CHANNELS)) {
  if (!STYLES[c.style]) err.push(`channel ${c.id}: unknown wardrobe style ${c.style}`);
  for (const id of [...c.main.characters, ...c.main.environments, ...c.main.objects]) {
    if (id === '*') continue; const a = byId.get(id);
    if (!a) err.push(`channel ${c.id}: unknown asset ${id}`); else if (a.status === 'planned' && c.kind === 'channel') warn.push(`channel ${c.id}: main asset ${id} is still planned`);
  }
}
for (const d of chDirs) if (!real.some((c) => c.id === d)) err.push(`src/channels/${d} is not in src/channels/index.ts (use npm run new-channel)`);
for (const c of real) {
  const d = path.join(CH, c.id);
  for (const f of ['profile.ts', 'BRIEF.md', 'videos/00_cast/stage.ts']) if (!fs.existsSync(path.join(d, f))) err.push(`channel ${c.id}: ${f} missing`);
  if (c.status === 'draft') warn.push(`channel ${c.id}: brief is a DRAFT (owner to confirm)`);
  if (!fs.existsSync(path.join(SCH, c.id, 'main/cast.jpg'))) warn.push(`channel ${c.id}: no main/cast.jpg preview in the skill yet`);
  for (const v of videosOf(c.id)) {
    const ch = path.join(d, 'videos', v, 'channel.ts');
    if (!fs.existsSync(ch) || !fs.readFileSync(ch, 'utf8').includes(`applyChannel('${c.id}')`)) err.push(`video ${c.id}/${v}: channel.ts must call applyChannel('${c.id}')`);
    const st = path.join(d, 'videos', v, 'stage.ts');
    if (fs.existsSync(st) && !/import '\.\/channel'/.test(fs.readFileSync(st, 'utf8'))) warn.push(`video ${c.id}/${v}: stage.ts should import './channel' first (gates)`);
  }
}
if (fs.existsSync(SCH)) for (const d of fs.readdirSync(SCH, {withFileTypes: true})) if (d.isDirectory() && !real.some((c) => c.id === d.name)) warn.push(`skill channels/${d.name} has no channel in the code (stale?)`);

// ---- global/CATALOG.md ----
const T: Record<string, string> = {character: 'Characters', style: 'Wardrobe styles', environment: 'Environments (sets)', object: 'Objects'};
const n = (s: string) => ASSETS.filter((a) => a.status === s).length;
const mainIn = (a: Asset) => real.filter((c) => isMain(c.id, a.id)).map((c) => c.id);
let md = `# CatchMyCash kit — GLOBAL asset catalog\n\nGenerated by \`scripts/catalog.ts\` from \`src/engine/library/registry.ts\` — do not edit by hand.\n\n`;
md += `**${ASSETS.length} assets** · ready ${n('ready')} · beta ${n('beta')} · planned ${n('planned')} · original ${ASSETS.filter((a) => a.origin === 'original').length} · kit-derived ${ASSETS.filter((a) => a.origin === 'kit-derived').length}\n\n`;
md += `Origin: **original** = made for CatchMyCash · **kit-derived** = restyled from the starter kit (check its terms before selling).\n`;
md += `"main in" = channels that have the asset in their MAIN kit; every other channel can still use it as a global extra.\n\n`;
for (const t of Object.keys(T)) {
  md += `## ${T[t]}\n\n| id | name | category | status | origin | ver | region / era | main in | file → exports | preview |\n|---|---|---|---|---|---|---|---|---|---|\n`;
  for (const a of ASSETS.filter((x) => x.type === t))
    md += `| \`${a.id}\` | ${a.name}${a.size ? ` (${a.size})` : ''}<br><sub>${a.desc}</sub> | ${a.category} | ${a.status} | ${a.origin} | ${a.version} | ${a.region} · ${a.era} | ${t === 'style' ? real.filter((c) => `style.${c.style}` === a.id).map((c) => c.id).join(', ') || '—' : mainIn(a).join(', ') || '—'} | \`${a.file}\`${a.exports.length ? ' → ' + a.exports.map((e) => `\`${e}\``).join(' ') : ''} | ${a.preview ? `![](previews/${a.preview})` : '—'} |\n`;
  md += '\n';
}
md += `## Channels\n\nSee [\`../channels/INDEX.md\`](../channels/INDEX.md).\n`;
fs.mkdirSync(GLOB, {recursive: true}); fs.writeFileSync(path.join(GLOB, 'CATALOG.md'), md);

// ---- channels/INDEX.md + channels/<id>/README.md ----
const list = (l: string[]) => l.includes('*') ? 'all' : `${l.length}`;
let ix = `# Channels — index\n\nGenerated by \`scripts/catalog.ts\` from \`shorts/src/channels/*/profile.ts\` — do not edit by hand.\n\n`;
ix += `Each channel folder = its brief + its **MAIN** kit (characters / sets / objects it uses all the time) + its videos.\n`;
ix += `Everything else is in the **GLOBAL** library ([\`../global/CATALOG.md\`](../global/CATALOG.md)): available to every channel, never required.\n\n`;
ix += `| channel | handle | area | wardrobe | topic | main chars / sets / objects | videos | status |\n|---|---|---|---|---|---|---|---|\n`;
for (const c of real) ix += `| [${c.name}](${c.id}/README.md) | ${c.urls[0] ? `[${c.handle}](${c.urls[0]})` : c.handle} | ${c.area} | \`${c.style}\` | ${c.topic} | ${list(c.main.characters)} / ${list(c.main.environments)} / ${list(c.main.objects)} | ${videosOf(c.id).length} | ${c.status} |\n`;
ix += `\nPresets for new channels: ${Object.values(CHANNELS).filter((c) => c.kind === 'preset').map((c) => `\`${c.id}\` (${c.audience}, wardrobe \`${c.style}\`)`).join(' · ')}\n\n`;
ix += `New channel: \`npm run new-channel -- <id> --area plain|himachal|global --name "Name" --url <link>\` · new video: \`npm run new-video -- <id> <NN_name>\`\n`;
fs.mkdirSync(SCH, {recursive: true}); fs.writeFileSync(path.join(SCH, 'INDEX.md'), ix);

const row = (a: Asset) => `| \`${a.id}\` | ${a.name}<br><sub>${a.desc}</sub> | ${a.status} | ${a.origin} | ${a.type === 'character' ? 'in the cast above' : a.preview ? `![](../../global/previews/${a.preview})` : '—'} |\n`;
const assetsOf = (c: ChannelProfile, t: string, main: boolean) => ASSETS.filter((a) => a.type === t && isMain(c.id, a.id) === main);
for (const c of real) {
  const brief = fs.readFileSync(path.join(CH, c.id, 'BRIEF.md'), 'utf8').replace(/^# .*\n+/, '').replace(/^## /gm, '### ');
  let r = `# ${c.name} (${c.handle}) — channel kit\n\nGenerated by \`scripts/catalog.ts\` — edit \`shorts/src/channels/${c.id}/profile.ts\` and \`BRIEF.md\`, not this file.\n\n`;
  r += `| | |\n|---|---|\n| Status | **${c.status.toUpperCase()}** |\n| Links | ${c.urls.join(' · ') || '—'} |\n| Area preset · wardrobe | ${c.area} · \`style.${c.style}\` |\n| Region | ${c.region} |\n| Topic | ${c.topic} |\n| Audience | ${c.audience} |\n| Language | ${c.language} |\n\n`;
  r += fs.existsSync(path.join(SCH, c.id, 'main/cast.jpg')) ? `![${c.id} main cast](main/cast.jpg)\n\n` : `_(main cast preview not rendered yet: \`VIDEO=${c.id}/00_cast\`)_\n\n`;
  r += `## MAIN kit (use these first)\n\n`;
  for (const [t, h] of [['character', 'Characters'], ['environment', 'Environments'], ['object', 'Objects']]) {
    const l = assetsOf(c, t, true); r += `### ${h} (${l.length})\n\n`;
    r += l.length ? `| id | name | status | origin | preview |\n|---|---|---|---|---|\n${l.map(row).join('')}\n` : '—\n\n';
  }
  r += `## GLOBAL extras (optional — only when the story needs them)\n\n`;
  for (const [t, h] of [['character', 'Characters'], ['environment', 'Environments'], ['object', 'Objects']]) {
    const l = assetsOf(c, t, false); r += `- **${h}:** ${l.length ? l.map((a) => `\`${a.id}\`${a.status !== 'ready' ? ` (${a.status})` : ''}`).join(', ') : '—'}\n`;
  }
  r += `\nDetails and previews: [\`../../global/CATALOG.md\`](../../global/CATALOG.md). Channel-only assets: \`shorts/src/channels/${c.id}/assets/\`.\n\n`;
  const vs = videosOf(c.id);
  r += `## Videos (${vs.length})\n\n${vs.map((v) => `- \`${c.id}/${v}\` (${(fs.readFileSync(path.join(CH, c.id, 'videos', v, 'VERSION'), 'utf8').trim()) || 'v1'})`).join('\n')}\n\n`;
  r += `Make one: \`npm run new-video -- ${c.id} 01_my_story\` → \`VIDEO=${c.id}/01_my_story npm run gates\` → \`bash scripts/cloud_render.sh ${c.id}/01_my_story out/${c.id}_01_my_story_v1.mp4 Preview lite 4\`\n\n`;
  r += `## Brief\n\n${brief}`;
  fs.mkdirSync(path.join(SCH, c.id), {recursive: true}); fs.writeFileSync(path.join(SCH, c.id, 'README.md'), r);
}

for (const w of warn) console.log('warn  ' + w);
for (const e of err) console.log('FAIL  ' + e);
console.log(`\nCATALOG: ${err.length ? 'FAIL' : 'PASS'}  assets=${ASSETS.length}  channels=${real.length}  errors=${err.length}  warnings=${warn.length}  -> ${path.relative(process.cwd(), SKILL)}/{global/CATALOG.md, channels/}`);
process.exit(err.length ? 1 : 0);
