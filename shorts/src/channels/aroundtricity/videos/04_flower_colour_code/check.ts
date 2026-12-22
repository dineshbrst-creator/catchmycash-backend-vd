// Gates for this edited reel (KIND = "edit"): VIDEO=aroundtricity/04_flower_colour_code npm run gates -> hard / warning counts.
import fs from 'fs';
import path from 'path';
import {metres, projector, trackPose} from '../../../../engine/map/geo';
import {CHANDI_PATH, SECTORS} from './places';
import {GROUND, SHOTS} from './shots';
const D = __dirname, PUB = process.env.PUBLIC_DIR ?? 'public/ges/flower_v1', J = (f: string) => JSON.parse(fs.readFileSync(path.join(D, f), 'utf8'));
let hard = 0, warn = 0; const bad = (t: string) => { hard++; console.log('HARD', t); }, soft = (t: string) => { warn++; console.log('warn', t); };
// CAPTIONS: in order, no overlap, two rows at most, narrow enough for one line at 50 px (860 px), sector numbers as digits
const C = J('captions.json') as {s: number; e: number; rows: {w: string; s: number; e: number}[][]}[];
C.forEach((c, i) => {
  if (c.rows.length > 2) bad(`CAPTION ${i + 1}: ${c.rows.length} rows`);
  c.rows.forEach((r) => { const t = r.map((w) => w.w).join(' '); if (t.length > 32) bad(`CAPTION ${i + 1}: "${t}" is ${t.length} characters`); if (/solah|sattais|atthais/i.test(t)) bad(`CAPTION ${i + 1}: number in words`); });
  if (c.e <= c.s || c.e > 45 || (i && c.s < C[i - 1].e)) bad(`CAPTION ${i + 1}: time ${c.s}-${c.e}`);
  c.rows.flat().forEach((w) => { if (w.s < c.s - 0.001 || w.s > c.e) bad(`CAPTION ${i + 1}: "${w.w}" is spoken outside it`); });
});
// WORDS: the picture cuts tied to the voice (frame, word, tolerance in frames)
const W = (J('audio/words.json') as {w: string; s: number}[]), at = (w: string, n = 0) => W.filter((x) => x.w === w)[n]?.s * 30;
for (const [f, w, n, tol] of [[164, '16!', 0, 3], [411, '27', 0, 4], [510, 'gulaabi', 0, 3], [641, 'hata', 0, 6], [1046, 'Arjun', 0, 5]] as [number, string, number, number][])
  if (!(Math.abs(at(w, n) - f) <= tol)) bad(`WORD "${w}" is spoken at frame ${at(w, n)?.toFixed(0)}, the picture changes at ${f}`);
// CUES: every sound file exists and starts inside the video
const Q = J('audio/cues.json'); for (const s of [Q.voice, Q.bed, ...Q.sfx]) { if (!fs.existsSync(path.join(D, 'audio', s.file))) bad(`SOUND missing: ${s.file}`); if ((s.at ?? 0) >= 45) bad(`SOUND ${s.file} starts at ${s.at}`); }
// FRAMES: Earth Studio frames and model frames (they are not in the repository)
const has = (f: string) => fs.existsSync(path.join(PUB, f)), p = (n: number, w: number) => String(n).padStart(w, '0');
if (!has('01_Sector16')) soft(`FOOTAGE not here: ${PUB} (see README.md)`); else {
  for (const s of SHOTS) for (let i = 0; i < s.frames; i++) if (!has(`${s.name}/footage/${s.name}_${p(i, 3)}.jpeg`)) bad(`FRAME missing: ${s.name} ${i}`);
  for (const [k, a, b] of [['A', 270, 389], ['B16', 600, 840], ['B27', 600, 840], ['C16', 1110, 1169], ['C27', 1110, 1169]] as [string, number, number][]) for (let i = a; i <= b; i++) if (!has(`model/${k}/f${p(i, 4)}.jpg`)) bad(`MODEL frame missing: ${k} ${i}`);
}
// TRACK: one row per frame, and the drawn outlines stay on screen in the last view of shots 01-03
for (const [s, k] of [['01_Sector16', [16]], ['02_Sector27', [27]], ['03_DividingRoad', [27, 28]]] as [string, number[]][]) {
  const t = J(`ges/track_${s}.json`), n = SHOTS.find((x) => x.name === s)!.frames; if (t.frames.length < n) bad(`TRACK ${s}: ${t.frames.length} rows`);
  const P = projector(trackPose(t, n - 1), {w: 1080, h: 1920, fovV: t.fovV}); for (const q of k) for (const [lo, la] of SECTORS[q]) { const r = P(lo, la, GROUND); if (r.x < 0 || r.x > 1080 || r.y < 400 || r.y > 1700) bad(`TRACK ${s}: a corner of ${q} is at ${r.x.toFixed(0)}, ${r.y.toFixed(0)}`); }
}
if (metres(CHANDI_PATH[0], CHANDI_PATH[CHANDI_PATH.length - 1]) < 1000) bad('ROAD: the 27/28 line is too short');
console.log(`GATES hard=${hard} warnings=${warn}  (${C.length} captions, ${W.length} words, ${Q.sfx.length} sound cues)`); process.exit(hard ? 1 : 0);
