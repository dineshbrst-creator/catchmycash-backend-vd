// VIDEO=<channel>/<video> npx tsx scripts/map_trace.ts <frame> [x,y ...]
//   Prints, for one Earth Studio frame, where every overlay anchor of map.ts lands on screen (1080×1920 pixels), and for
//   each x,y given, the ground point [lon, lat] seen at that pixel. Use it to re-trace EST coordinates: find the place on
//   the frame (public/<ges.dir>/), read its pixel, and paste the printed [lon, lat] into map.ts. An argument @lon,lat
//   prints where that ground point lands instead.
//   Output JSON on the last line (for the overlay sheet: src/engine/tools/map_trace_sheet.py).
import {spawnSync} from 'child_process';
import path from 'path';
import {videoDir} from './video_dir';
if (!process.env.MAP_TRACE_INNER) {
  const d = videoDir();
  const r = spawnSync('npx', ['tsx', '--tsconfig', path.join(d, 'tsconfig.json'), __filename, ...process.argv.slice(2)],
    {stdio: 'inherit', env: {...process.env, STORY_DIR: d, MAP_TRACE_INNER: '1'}});
  process.exit(r.status ?? 1);
}
(async () => {
  const {viewAt, viewProjector, unproject, groundAt} = await import('../src/engine/map/geo');
  const {MAP} = await import('@story/map' as any);
  // the frame number is the VIDEO frame; with a Retime segment the background shows source frame v.frame (printed)
  const W = 1080, H = 1920, FPS = 30, f = +process.argv[2], t = f / FPS, v = viewAt(MAP, t, FPS, W, H), view = {w: W, h: H, fovV: v.fovV};
  const P = viewProjector(v, W, H), pts: any[] = [];
  MAP.items.forEach((it: any, i: number) => {
    const at = it.at ?? it.labelAt ?? (it.ring ? it.ring[0] : it.path ? it.path[Math.floor(it.path.length / 2)] : null);
    const on = t >= it.from && t <= it.to;
    const geo = it.ring ?? it.path;
    if (at) { const p = P(at[0], at[1]); pts.push({i, k: it.k, on, x: Math.round(p.x), y: Math.round(p.y), vis: p.vis, name: it.label ?? it.text ?? it.name ?? '',
      poly: geo ? geo.map((q: number[]) => { const r = P(q[0], q[1]); return [Math.round(r.x), Math.round(r.y)]; }) : undefined}); }
  });
  for (const p of pts) if (p.on) console.log(`item ${p.i} ${p.k} "${p.name}" -> (${p.x}, ${p.y})${p.vis ? '' : ' HIDDEN'}`);
  for (const a of process.argv.slice(3).filter((x) => x.startsWith('@'))) { const [lo, la] = a.slice(1).split(',').map(Number), q = P(lo, la); console.log(`[${lo}, ${la}] -> (${Math.round(q.x)}, ${Math.round(q.y)})${q.vis ? '' : ' HIDDEN'}`); }
  const picks = process.argv.slice(3).filter((x) => !x.startsWith('@')).map((s) => s.split(',').map(Number)).map(([x, y]) => ({x, y, ll: (() => { const sx = v.push ? (x - v.push.tx) / v.push.z : x, sy = v.push ? (y - v.push.ty) / v.push.z : y;
    let ll = unproject(v.pose, view, sx, sy, typeof v.ground === "number" ? v.ground : 0);   // then refine with the ground under the guess
    for (let k = 0; k < 3 && ll; k++) ll = unproject(v.pose, view, sx, sy, groundAt(v.ground, ll[0], ll[1]));
    return ll; })()}));
  for (const q of picks) console.log(`pixel (${q.x}, ${q.y}) -> [${q.ll ? q.ll[0].toFixed(6) + ', ' + q.ll[1].toFixed(6) : 'sky'}]`);
  console.log(JSON.stringify({f, t, src: v.frame, push: v.push, alt: Math.round(v.pose.alt), pts, picks}));
})();
