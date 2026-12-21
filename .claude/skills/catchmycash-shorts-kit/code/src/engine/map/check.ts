// MAP ENGINE gates (run by `VIDEO=<id> npm run gates` when the video's KIND is "map"). Prints hard / warning counts like
// the 3D gates. HARD: a camera key out of order or under the ground, an item with to <= from or outside the video, a
// projected overlay anchor off screen while it is visible, a missing Earth Studio frame (when ges is set).
// WARN: a caption window longer than 2.5 s, overlapping titles, an EST coordinate still in map.ts (re-trace on the frames).
import fs from 'fs';
import path from 'path';
import {viewAt, viewProjector, clockAt, type LonLat} from './geo';
import type {Item} from './spec';
import {MAP} from '@story/map';
import {WORDS, CAPS, END_REAL} from '@story/timeline';
const W = 1080, H = 1920, FPS = 30, hard: string[] = [], warn: string[] = [];
const k = MAP.keys;
k.forEach((x, i) => { if (i && x.t <= k[i - 1].t) hard.push(`camera key ${i} at ${x.t.toFixed(2)}s is not after key ${i - 1}`); if (x.alt < 50) hard.push(`camera key ${i}: altitude ${x.alt} m`); });
// C3.7: keys in footage time end with the footage, not the voice
const keyEnd = MAP.keysIn === 'footage' && MAP.ges?.clock ? clockAt(MAP.ges.clock, END_REAL) : END_REAL;
if (k[k.length - 1].t < keyEnd - 0.05) warn.push(`camera keys end at ${k[k.length - 1].t.toFixed(2)}s, before the ${MAP.keysIn === 'footage' ? 'footage' : 'voice'} end ${keyEnd.toFixed(2)}`);
const anchor = (it: Item): LonLat | null => it.k === 'pin' || it.k === 'label' || it.k === 'sign' || it.k === 'icon' || it.k === 'chips' || it.k === 'ripple' ? it.at
  : it.k === 'region' ? (it.labelAt ?? [it.ring.reduce((s, p) => s + p[0], 0) / it.ring.length, it.ring.reduce((s, p) => s + p[1], 0) / it.ring.length])
  : it.k === 'route' ? (it.labelAt ?? it.path[Math.floor(it.path.length / 2)]) : it.k === 'tag' && it.at ? it.at : null;
MAP.items.forEach((it, i) => {
  const name = `item ${i} (${it.k}${'text' in it ? ' "' + it.text + '"' : 'label' in it && it.label ? ' "' + it.label + '"' : ''})`;
  if (it.to <= it.from) hard.push(`${name}: to ${it.to} <= from ${it.from}`);
  if (it.from < 0 || it.from > END_REAL) hard.push(`${name}: starts outside the video (${it.from.toFixed(2)}s)`);
  const a = anchor(it); if (!a) return;
  // C3.6: a route with no label only needs some of its line on screen (a long canal or pipeline the camera travels along
  // has no single point that stays in frame); labelled routes keep the anchor rule
  const line = it.k === 'route' && !it.label ? it.path.flatMap((p, j) => j ? Array.from({length: 12}, (_, s) => [it.path[j - 1][0] + (p[0] - it.path[j - 1][0]) * (s + 1) / 12, it.path[j - 1][1] + (p[1] - it.path[j - 1][1]) * (s + 1) / 12] as LonLat) : [p]) : null;
  for (let t = Math.max(it.from + 0.4, 0); t < Math.min(it.to, END_REAL) - 0.1; t += 0.25) {
    if (line) { const pr = viewProjector(viewAt(MAP, t, FPS, W, H), W, H);
      if (!line.some((q) => { const p = pr(q[0], q[1]); return p.vis && p.x >= 0 && p.x <= W && p.y >= 0 && p.y <= H; })) { hard.push(`${name}: no part of the line on screen at ${t.toFixed(2)}s`); break; }
      continue; }
    const p = viewProjector(viewAt(MAP, t, FPS, W, H), W, H)(a[0], a[1]);
    const half = it.k === 'sign' ? 240 : it.k === 'chips' ? ((Math.min(it.icons.length, 3) - 1) / 2) * 240 + 105 : 40;   // half the drawn width
    if (!p.vis || p.x < half || p.x > W - half || p.y < 40 || p.y > H - 40) { hard.push(`${name}: anchor off screen at ${t.toFixed(2)}s (${p.x.toFixed(0)}, ${p.y.toFixed(0)})`); break; }
  }
});
const titles = MAP.items.filter((x) => x.k === 'title' || x.k === 'year' || x.k === 'counter' || x.k === 'people');
titles.forEach((a, i) => titles.slice(i + 1).forEach((b) => { if (a.from < b.to - 0.3 && b.from < a.to - 0.3) warn.push(`screen graphics overlap: ${a.k} ${a.from.toFixed(2)}–${a.to.toFixed(2)}s and ${b.k} ${b.from.toFixed(2)}–${b.to.toFixed(2)}s`); }));
CAPS.forEach(([a, b]) => { const d = WORDS[b][2] - WORDS[a][1]; if (d > 2.5) warn.push(`caption "${WORDS.slice(a, b + 1).map((x) => x[0]).join(' ')}" lasts ${d.toFixed(1)}s`); });
const src = fs.readFileSync(path.join(process.env.STORY_DIR ?? '', 'map.ts'), 'utf8'), est = (src.match(/\bEST\b/g) || []).length;
if (est) warn.push(`${est} EST (estimated) coordinates in map.ts: re-trace them on the Google Earth frames`);
if (MAP.ges) { const total = Math.round(END_REAL * FPS), dir = path.join('public', MAP.ges.dir), need = new Set<number>();
  // the frames the video shows (with a footage clock or retimes these are not simply 0..total-1), C2.10
  for (let f = 0; f < total; f++) { const v = viewAt(MAP, f / FPS, FPS, W, H); need.add(v.frame); if (v.fade) need.add(v.fade.frame); }
  for (const f of [...need].sort((a, b) => a - b)) { const fn = path.join(dir, `${MAP.ges.prefix}${String(f).padStart(MAP.ges.digits, '0')}.${MAP.ges.ext}`); if (!fs.existsSync(fn)) { hard.push(`Earth Studio frame missing: ${fn}`); break; } } }
for (const x of hard) console.log('HARD  ' + x);
for (const x of warn) console.log('warn  ' + x);
console.log(`\nMAP gates: hard=${hard.length} warnings=${warn.length}  (${Math.round(END_REAL * FPS)} frames, ${MAP.items.length} items, ${k.length} camera keys)`);
process.exit(hard.length ? 1 : 0);
