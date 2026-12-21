// VIDEO=<channel>/<video> npx tsx scripts/map_cues.ts  ->  <video>/audio/cues.json for engine/tools/mix.py, placed from
// the map video's own timing: a whoosh on every big camera move, a slam on titles / years, a pop on pins / chips / labels /
// tags / icons, a tick on counters, the movers' sounds, wind under the wide shots. Gains follow the jet short (C1.19).
// C2.10: a video with the clean look (MAP.look = 'clean') gets the SOFT sound set: softer hit / pop / whoosh files, lower
// gains, a shimmer when an outline (white route) draws itself, the bed MAP.bed (default music_v1.mp3); retime segments
// (footage time) are placed through the footage clock.
import {spawnSync} from 'child_process';
import path from 'path';
import {videoDir} from './video_dir';
const d = videoDir();
if (!process.env.STORY_DIR) {
  const r = spawnSync('npx', ['tsx', '--tsconfig', path.join(d, 'tsconfig.json'), __filename], {stdio: 'inherit', env: {...process.env, STORY_DIR: d}});
  process.exit(r.status ?? 1);
}
(async () => {
  const fs = await import('fs');
  const {MAP} = await import('@story/map' as any), {END_REAL} = await import('@story/timeline' as any), {clockAt} = await import('../src/engine/map/geo'), {ownerSwaps} = await import('../src/engine/map/calendar');
  const SOFT = MAP.look === 'clean';
  const F = SOFT ? {whoosh: 'sfx_whoosh_soft.mp3', slam: 'sfx_hit_soft.mp3', pop: 'sfx_pop_soft.mp3'} : {whoosh: 'sfx_whoosh.mp3', slam: 'sfx_slam.mp3', pop: 'sfx_pop.mp3'};
  const G = (classic: number, soft: number) => (SOFT ? soft : classic);
  const sfx: any[] = [], add = (file: string, at: number, gain: number, extra: object = {}) => sfx.push({file, at: +Math.max(0, at).toFixed(2), gain, ...extra});
  // footage time -> video time (the inverse of ges.clock, by bisection)
  const vt = (ft: number) => { const c = MAP.ges?.clock; if (!c) return ft; let a = 0, b = END_REAL + 5;
    for (let k = 0; k < 50; k++) { const m = (a + b) / 2; if (clockAt(c, m) < ft) a = m; else b = m; } return (a + b) / 2; };
  const RT = (MAP.ges?.retime ?? []).map((r: any) => ({...r, from: vt(r.from), to: vt(r.to)}));
  // C3.7: keys in footage time (MAP.keysIn = 'footage') are moved into voice time through the footage clock
  const K = MAP.keysIn === 'footage' ? MAP.keys.map((k: any) => ({...k, t: vt(k.t)})) : MAP.keys;
  for (let i = 1; i < K.length; i++) { const r = Math.abs(Math.log(K[i].alt / K[i - 1].alt)), turn = Math.abs((K[i].head ?? 0) - (K[i - 1].head ?? 0));
    const at = K[i - 1].t + (K[i].t - K[i - 1].t) * 0.35 - 0.3;
    // a Retime segment holds the picture: no whoosh for the camera moves it replaces
    const held = RT.some((rt: any) => at > rt.from + 0.3 && at < rt.to - (rt.fade ?? 0));
    if ((r > 1.0 || turn > 90) && !held) add(F.whoosh, at, r > 3 ? G(-8, -11) : G(-13, -15)); }
  for (const rt of RT) if (rt.fade) add(F.whoosh, rt.to - rt.fade - 0.25, G(-14, -16));   // the dissolve back
  // a cut from one retime segment straight into the next (C2.9)
  for (const rt of RT) if (RT.some((q: any) => Math.abs(q.to - rt.from) < 0.02)) add(F.whoosh, rt.from - 0.25, G(-11, -13));
  for (const it of MAP.items) {
    // soft set: the hit only on big one-line titles (chapter words) and years; other titles get a pop
    const big = it.k === 'year' || (it.k === 'title' && it.lines.length === 1 && (it.size ?? 100) >= 110);
    if (it.k === 'title' || it.k === 'year') { if (!SOFT || big) add(F.slam, it.from, it.k === 'year' ? G(-9, -13) : G(-14, -17)); else add(F.pop, it.from, -20); }
    // C3.4: a ring icon chimes instead of popping
    if (it.k === 'icon' && it.name === 'ring') add('sfx_chime.mp3', it.from, -16);
    else if (it.k === 'pin' || it.k === 'tag' || it.k === 'icon' || it.k === 'label' || it.k === 'sign') add(it.k === 'sign' ? 'sfx_gate.mp3' : F.pop, it.from, it.k === 'sign' ? -8 : G(-16, it.k === 'label' ? -23 : -20));
    if (it.k === 'region' && it.label) add(F.pop, it.from + 0.35, G(-18, -23));
    if (it.k === 'chips') (it.times ?? []).forEach((t: number) => add(F.pop, t, G(-15, -19)));
    if (it.k === 'counter') add('sfx_tick.mp3', it.from, G(-17, -20), {dur: it.run ?? 0.9, fade_out: 0.15});
    if (SOFT && it.k === 'route' && it.color === 'white') add('sfx_shimmer.mp3', it.from, -21);
    if (it.k === 'people') add('sfx_tick.mp3', it.from, -19, {dur: 0.7, fade_out: 0.15});
    if (it.k === 'route' && it.movers) for (const m of it.movers) {
      // C3: a boat paddles, an eye glides (whoosh); other icons as before
      if (m.icon === 'boat') { add('sfx_paddle.mp3', m.from, -17, {fade_out: 0.4}); continue; }
      if (m.icon === 'eye') { add(F.whoosh, m.from - 0.1, G(-14, -16)); continue; }
      if (m.icon === 'crown') { add('sfx_chime.mp3', m.from, -18); continue; }   // C3.4
      if (m.icon === 'drop') { add('sfx_drip.mp3', m.from, -19); continue; }      // C3.7
      add(m.icon === 'train' ? 'sfx_train.mp3' : m.icon === 'car' ? 'sfx_car.mp3' : 'sfx_pop.mp3', m.from, m.icon === 'train' ? -14 : -15, {fade_out: 0.4}); }
    // C3 overlay kinds (extras.tsx): a drip on each ripple, water filling the gauges and a hit on the "=" line, a rumble
    // under the cross-section and a trickle while water runs through its cracks, a stamp, a pop on a note card
    if (it.k === 'ripple') add('sfx_drip.mp3', it.from, -19);
    if (it.k === 'gauge') { add('sfx_fill.mp3', it.from + 0.3, -18, {fade_out: 0.4}); if (it.eqAt != null) add(F.slam, it.eqAt + 0.25, G(-14, -17)); }
    if (it.k === 'section') { add(F.pop, it.from, -20); add('sfx_rumble.mp3', it.crackAt, -18, {fade_out: 0.6});
      add('sfx_flow.mp3', it.flowAt, -20, {loop: true, dur: Math.max(0.5, Math.min(it.to, END_REAL) - it.flowAt), fade_in: 0.3, fade_out: 0.6}); }
    if (it.k === 'stamp') add('sfx_stamp.mp3', it.from + 0.12, -12);
    if (it.k === 'note') add(F.pop, it.from, -20);
    // C3.4: the 12-month wheel: a pop as it appears, clockwork while the hand turns, a pop each time the hub flag changes
    // owner
    if (it.k === 'calendar') {
      add(F.pop, it.from, -20);
      const [s0, s1] = it.split ?? [1, 7];
      for (let j = 1; j < it.hand.length; j++) { const [t0, p0] = it.hand[j - 1], [t1, p1] = it.hand[j]; if (p0 !== p1) add('sfx_clock.mp3', t0, -18, {dur: t1 - t0 + 0.15, fade_out: 0.15}); }
      // a pop where the hub flag changes owner (the same times as the picture, engine/map/calendar.ts)
      for (const u of ownerSwaps(it.hand, s0, s1 - s0, 30)) add(F.pop, u - 1 / 60, -18);
    }
    // C3.7: the journey bar: a pop as it appears, a drip as each stop lights, a chime when the whole journey glows; the
    // follow card: a pop, then a chime on the tap
    if (it.k === 'journey') { add(F.pop, it.from, -22); for (const st of it.stops) if (st.at > it.from + 0.1) add('sfx_drip.mp3', st.at, -17);
      if (it.done != null) add('sfx_chime.mp3', it.done, -19); }
    if (it.k === 'follow') { add(F.pop, it.from, -19); add('sfx_chime.mp3', it.tapAt, -15); }
  }
  // a heartbeat on every beat of a pulsing region (MapVideo's beat(): the first peak is at 8% of each beat)
  for (const it of MAP.items) if (it.k === 'region' && it.pulse && (!SOFT || it.dim)) {   // soft set: only the regions in focus (dimmed around)
    for (let k = 0; ; k++) { const at = it.from + (k + 0.08) / it.pulse - 0.04; if (at > Math.min(it.to, END_REAL) - 0.2) break; add('sfx_heartbeat.mp3', at, G(-15, -18)); } }
  // wind under each run of wide keys (above 20 km); C2.8: one cue per run (was one cue from the first to the last wide key)
  const runs: number[][] = [];
  K.forEach((k: any, i: number) => { if (k.alt <= 20000) return; const last = runs[runs.length - 1];
    if (last && K[i - 1]?.alt > 20000) last.push(k.t); else runs.push([k.t]); });
  for (const r of runs) add('sfx_wind.mp3', r[0] - 0.5, G(-22, -25), {loop: true, dur: r[r.length - 1] - r[0] + 2, fade_in: 0.4, fade_out: 0.8});
  add('sfx_wind.mp3', 0, G(-24, -26), {dur: 3.0, fade_out: 0.6});
  sfx.sort((a, b) => a.at - b.at);
  // the soft set never stacks the same sound twice within 0.12 s
  const out = SOFT ? sfx.filter((c, i) => !sfx.slice(0, i).some((p) => p.file === c.file && Math.abs(p.at - c.at) < 0.12)) : sfx;
  const bed = MAP.bed ?? {file: 'music_v1.mp3', gain: -10};
  const cues = {length: +(END_REAL).toFixed(2), lufs: -14, voice: {file: 'voice.wav', gain: 0}, bed: {offset: 0, duck: true, fade_out: SOFT ? 2.0 : 1.5, ...bed}, sfx: out};
  fs.writeFileSync(path.join(d, 'audio', 'cues.json'), JSON.stringify(cues, null, 1));
  console.log(`cues.json: ${out.length} sfx cues, ${cues.length}s`);
})();
