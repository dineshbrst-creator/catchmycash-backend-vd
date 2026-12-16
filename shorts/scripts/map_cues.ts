// VIDEO=<channel>/<video> npx tsx scripts/map_cues.ts  ->  <video>/audio/cues.json for engine/tools/mix.py, placed from
// the map video's own timing: a whoosh on every big camera move, a slam on titles / years, a pop on pins / chips / labels /
// tags / icons, a tick on counters, the movers' sounds, wind under the wide shots. Gains follow the jet short (C1.19).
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
  const {MAP} = await import('@story/map' as any), {END_REAL} = await import('@story/timeline' as any);
  const sfx: any[] = [], add = (file: string, at: number, gain: number, extra: object = {}) => sfx.push({file, at: +Math.max(0, at).toFixed(2), gain, ...extra});
  const K = MAP.keys;
  for (let i = 1; i < K.length; i++) { const r = Math.abs(Math.log(K[i].alt / K[i - 1].alt)), turn = Math.abs((K[i].head ?? 0) - (K[i - 1].head ?? 0));
    const at = K[i - 1].t + (K[i].t - K[i - 1].t) * 0.35 - 0.3;
    // a Retime segment holds the picture: no whoosh for the camera moves it replaces
    const held = (MAP.ges?.retime ?? []).some((rt: any) => at > rt.from + 0.3 && at < rt.to - (rt.fade ?? 0));
    if ((r > 1.0 || turn > 90) && !held) add('sfx_whoosh.mp3', at, r > 3 ? -8 : -13); }
  for (const rt of MAP.ges?.retime ?? []) if (rt.fade) add('sfx_whoosh.mp3', rt.to - rt.fade - 0.25, -14);   // the dissolve back
  // a cut from one retime segment straight into the next (C2.9)
  for (const rt of MAP.ges?.retime ?? []) if ((MAP.ges?.retime ?? []).some((q: any) => Math.abs(q.to - rt.from) < 0.02)) add('sfx_whoosh.mp3', rt.from - 0.25, -11);
  for (const it of MAP.items) {
    if (it.k === 'title' || it.k === 'year') add('sfx_slam.mp3', it.from, it.k === 'year' ? -9 : -14);
    if (it.k === 'pin' || it.k === 'tag' || it.k === 'icon' || it.k === 'label' || it.k === 'sign') add(it.k === 'sign' ? 'sfx_gate.mp3' : 'sfx_pop.mp3', it.from, it.k === 'sign' ? -8 : -16);
    if (it.k === 'region' && it.label) add('sfx_pop.mp3', it.from + 0.35, -18);
    if (it.k === 'chips') (it.times ?? []).forEach((t: number) => add('sfx_pop.mp3', t, -15));
    if (it.k === 'counter') add('sfx_tick.mp3', it.from, -17, {dur: it.run ?? 0.9, fade_out: 0.15});
    if (it.k === 'people') add('sfx_tick.mp3', it.from, -19, {dur: 0.7, fade_out: 0.15});
    if (it.k === 'route' && it.movers) for (const m of it.movers) add(m.icon === 'train' ? 'sfx_train.mp3' : m.icon === 'car' ? 'sfx_car.mp3' : 'sfx_pop.mp3', m.from, m.icon === 'train' ? -14 : -15, {fade_out: 0.4});
  }
  // a heartbeat on every beat of a pulsing region (MapVideo's beat(): the first peak is at 8% of each beat)
  for (const it of MAP.items) if (it.k === 'region' && it.pulse) {
    for (let k = 0; ; k++) { const at = it.from + (k + 0.08) / it.pulse - 0.04; if (at > Math.min(it.to, END_REAL) - 0.2) break; add('sfx_heartbeat.mp3', at, -15); } }
  // wind under each run of wide keys (above 20 km); C2.8: one cue per run (was one cue from the first to the last wide key)
  const runs: number[][] = [];
  K.forEach((k: any, i: number) => { if (k.alt <= 20000) return; const last = runs[runs.length - 1];
    if (last && K[i - 1]?.alt > 20000) last.push(k.t); else runs.push([k.t]); });
  for (const r of runs) add('sfx_wind.mp3', r[0] - 0.5, -22, {loop: true, dur: r[r.length - 1] - r[0] + 2, fade_in: 0.4, fade_out: 0.8});
  add('sfx_wind.mp3', 0, -24, {dur: 3.0, fade_out: 0.6});
  sfx.sort((a, b) => a.at - b.at);
  const cues = {length: +(END_REAL).toFixed(2), lufs: -14, voice: {file: 'voice.wav', gain: 0}, bed: {file: 'music_v1.mp3', gain: -10, offset: 0, duck: true, fade_out: 1.5}, sfx};
  fs.writeFileSync(path.join(d, 'audio', 'cues.json'), JSON.stringify(cues, null, 1));
  console.log(`cues.json: ${sfx.length} sfx cues, ${cues.length}s`);
})();
