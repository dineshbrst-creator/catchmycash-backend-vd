// 90 v3 backdrop: a crisp golden-hour SKY DOME and three rings of sun-lit HILL RIDGES, both centred on the camera (no parallax,
// like a real far horizon). Original, procedural, no photos. Replaces the v2 painted dome + flat blue half-domes + haze ring.
//   sky: SphereGeometry(400) cut at 108 deg from the zenith, so the 8192 x 2048 canvas spends its pixels above the horizon
//        (canvas y = theta / 108 deg * H, horizon at y = 0.833 H; canvas x = u * W with three.js sphere u).
//        Layers: gradient zenith -> horizon, sun glow at the sun's azimuth, high cirrus streaks, cumulus band 3-16 deg up,
//        each cloud lit from the sun side (warm) with mauve shade and a darker flat base.
//   hills: ring A (near) r 250-300 m, 6-22 m tall · ring B r 292-346, 12-38 m · ring C (far) r 338-392, 22-60 m.
//        Height = periodic ridge noise x a cross-profile; colour = baked Lambert light from the golden sun + sky fill,
//        tree speckle, then aerial perspective toward the horizon haze (more in valleys and on far rings).
import React, {useMemo} from 'react';
import * as THREE from 'three';

const hasDoc = typeof document !== 'undefined';
const R = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const TH = 0.6 * Math.PI;                       // sky sphere theta length (108 deg)
/** v4 palettes. 'golden' = the v3 look (values unchanged); 'day' = natural colours (owner: "sky and cloud should be in natural
 *  color"): blue sky paling to the horizon, white clouds with blue-grey shade, green / blue-haze hills, neutral sunlight. */
type Pal = {sun: [number, number, number]; sky: [number, string][]; glow: [string, string, string]; core: [string, string, string]; cirrus: (ts: number, a: number) => string;
  lit: [string, string]; mid: [string, string]; shade: [string, string]; hiL: string; puffSh: string; base: string; sideSh: string; hz: string; horizon: string;
  rings: [string, string][]; sunC: [number, number, number]};
const PAL: Record<'golden' | 'day', Pal> = {
  golden: {sun: [12, 5, 4.5], sky: [[0, '#33479e'], [60, '#5a5fb2'], [38, '#9a78b4'], [22, '#dc90a0'], [11, '#f6a67e'], [4, '#ffc58e'], [0, '#ffdcae'], [-4, '#f7c9a0'], [-18, '#eebc9c']],
    glow: ['rgba(255,226,170,.75)', 'rgba(255,196,140,.32)', 'rgba(255,190,140,0)'], core: ['rgba(255,250,232,1)', 'rgba(255,240,205,.9)', 'rgba(255,220,170,0)'],
    cirrus: (ts, a) => `rgba(255,${Math.round(196 + 30 * ts)},${Math.round(170 + 30 * ts)},${a * (0.6 + 0.6 * ts)})`,
    lit: ['#fbd6c2', '#fff3de'], mid: ['#e2b0aa', '#fbcfae'], shade: ['#b096aa', '#d6a49e'], hiL: '255,244,226', puffSh: '150,110,150', base: '140,104,140', sideSh: 'rgba(120,96,140,.18)',
    hz: '255,214,170', horizon: '#f7c9a0', rings: [['#5e6496', '#7478a6'], ['#405a5e', '#5c6f6c'], ['#34532f', '#55703f']], sunC: [1.0, 0.8, 0.58]},
  day: {sun: [8, 8.2, 7.8], sky: [[0, '#6e8cba'], [60, '#7895c0'], [38, '#8aa4c8'], [22, '#a4b9d4'], [11, '#bccbdf'], [4, '#d2dcea'], [0, '#e2e8f0'], [-4, '#d8e4ef'], [-18, '#cfdbe8']],
    glow: ['rgba(255,252,240,.45)', 'rgba(250,250,245,.16)', 'rgba(250,250,245,0)'], core: ['rgba(255,255,250,1)', 'rgba(255,253,240,.85)', 'rgba(255,250,235,0)'],
    cirrus: (_ts, a) => `rgba(255,255,255,${a * 0.9})`,
    lit: ['#f6f8fb', '#ffffff'], mid: ['#dfe5ee', '#eef1f5'], shade: ['#a7b4c8', '#b9c3d2'], hiL: '255,255,255', puffSh: '110,126,156', base: '96,110,140', sideSh: 'rgba(90,106,140,.14)',
    hz: '222,233,244', horizon: '#d9e5f1', rings: [['#7d90b4', '#93a4c2'], ['#4a6a5c', '#5f7c68'], ['#3a6432', '#55803e']], sunC: [1.0, 0.97, 0.9]},
};

// ---------------- sky
const elevY = (H: number, e: number) => ((90 - e) / 108) * H;          // canvas y of elevation e (deg)
function paintSkyV3(P: Pal, SUN: THREE.Vector3) {
  const SUN_U = Math.atan2(SUN.z, -SUN.x) / (2 * Math.PI), SUN_V = Math.acos(SUN.y) / TH;   // sphere u of the sun azimuth (x = -cos(2pi u), z = sin(2pi u)); canvas y fraction
  const W = 8192, H = 2048, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d')!, rnd = R(41);
  const sx = SUN_U * W, sy = SUN_V * H, hy = elevY(H, 0);
  // 1. gradient: deep blue zenith -> violet -> rose -> apricot -> bright horizon band -> haze below
  const gr = g.createLinearGradient(0, 0, 0, H);
  P.sky.forEach(([e, col], i) => gr.addColorStop(i === 0 ? 0 : Math.min(1, elevY(H, e) / H), col));
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  // 2. sun glow (wraps around u = 0/1): wide warm bloom + tight bright core, both stronger toward the horizon
  for (const ox of [-W, 0, W]) {
    g.save(); g.translate(sx + ox, sy); g.scale(1, 0.45);                 // squashed: the glow hugs the horizon and never reaches the pole
    let rg = g.createRadialGradient(0, 0, 0, 0, 0, W * 0.22); rg.addColorStop(0, P.glow[0]); rg.addColorStop(0.35, P.glow[1]); rg.addColorStop(1, P.glow[2]);
    g.fillStyle = rg; g.fillRect(-W * 0.22, -W * 0.22, W * 0.44, W * 0.44); g.restore();
    rg = g.createRadialGradient(sx + ox, sy, 0, sx + ox, sy, 120); rg.addColorStop(0, P.core[0]); rg.addColorStop(0.25, P.core[1]); rg.addColorStop(1, P.core[2]);
    g.fillStyle = rg; g.fillRect(sx + ox - 120, sy - 120, 240, 240);
  }
  // azimuth of a canvas x relative to the sun: 1 facing the sun, 0 opposite
  const toSun = (x: number) => 0.5 + 0.5 * Math.cos(((x - sx) / W) * 2 * Math.PI);
  // 3. high cirrus: long thin soft streaks, sun-tinted
  g.save(); g.filter = 'blur(9px)';
  for (let i = 0; i < 34; i++) {
    const e = 17 + rnd() * 22, y = elevY(H, e), x = rnd() * W, len = 400 + rnd() * 1000, th = 6 + rnd() * 12, a = 0.06 + 0.14 * rnd();
    const ts = toSun(x); g.fillStyle = P.cirrus(ts, a);
    for (const ox of [-W, 0, W]) { g.beginPath(); g.ellipse(x + ox, y, len / 2, th, (rnd() - 0.5) * 0.06, 0, 7); g.fill(); }
  }
  g.restore();
  // 4. cumulus band: each cloud on its own canvas (body -> sun-side light, source-atop -> flat darker base)
  const mixC = (a: string, b: string, t: number) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), t).getHexString();
  const cloud = (x: number, e: number, s: number) => {
    const w = (220 + rnd() * 380) * s, h = w * (0.22 + 0.14 * rnd()), pad = 30, oc = document.createElement('canvas'); oc.width = Math.ceil(w + 2 * pad); oc.height = Math.ceil(h * 1.5 + 2 * pad);
    const q = oc.getContext('2d')!, by = pad + h * 1.3, ts = toSun(x), d = ((((sx - x) / W) % 1) + 1.5) % 1 - 0.5, dir = d > 0 ? 1 : -1;
    const lit = mixC(P.lit[0], P.lit[1], ts), mid = mixC(P.mid[0], P.mid[1], ts), shade = mixC(P.shade[0], P.shade[1], ts);
    const puffs: [number, number, number][] = [], n = 12 + Math.floor(rnd() * 8);
    for (let k = 0; k < n; k++) { const t = 0.04 + 0.92 * rnd(), env = Math.sin(Math.PI * t), r = h * (0.18 + 0.3 * env * (0.6 + 0.6 * rnd())); puffs.push([pad + t * w, by - r * (0.5 + 0.3 * rnd()) - h * 0.55 * env * rnd(), r]); }
    for (let k = 0; k < 10; k++) { const t = 0.15 + 0.7 * rnd(), env = Math.sin(Math.PI * t); puffs.push([pad + t * w, by - h * (0.12 + 0.12 * rnd()), h * (0.14 + 0.1 * env)]); }   // filled base
    // 1. silhouette (one colour, soft edge) 2. body light: sun-side top -> mauve base 3. soft cauliflower highlights on the upper puffs
    q.filter = 'blur(1.4px)'; q.fillStyle = mid; for (const [px, py, r] of puffs) { q.beginPath(); q.arc(px, py, r, 0, 7); q.fill(); }
    q.filter = 'none'; q.globalCompositeOperation = 'source-atop';
    const vg = q.createLinearGradient(0, by - h * 1.2, 0, by); vg.addColorStop(0, lit); vg.addColorStop(0.45, mid); vg.addColorStop(1, shade); q.fillStyle = vg; q.fillRect(0, 0, oc.width, oc.height);
    const sg = q.createLinearGradient(dir > 0 ? oc.width : 0, 0, dir > 0 ? 0 : oc.width, 0); sg.addColorStop(0, `rgba(${P.hiL},.35)`); sg.addColorStop(1, P.sideSh); q.fillStyle = sg; q.fillRect(0, 0, oc.width, oc.height);
    for (const [px, py, r] of puffs.filter((p) => p[1] < by - h * 0.3)) {
      const lx = px + dir * r * 0.35, ly = py - r * 0.4, rg = q.createRadialGradient(lx, ly, 0, lx, ly, r * 1.1);
      rg.addColorStop(0, `rgba(${P.hiL},${0.3 + 0.2 * ts})`); rg.addColorStop(0.7, `rgba(${P.hiL},.08)`); rg.addColorStop(1, `rgba(${P.hiL},0)`); q.fillStyle = rg; q.fillRect(lx - r * 1.2, ly - r * 1.2, r * 2.4, r * 2.4);
      const sh = q.createRadialGradient(px - dir * r * 0.3, py + r * 0.55, 0, px - dir * r * 0.3, py + r * 0.55, r * 0.8);   // soft shade under each puff = cauliflower relief
      sh.addColorStop(0, `rgba(${P.puffSh},.22)`); sh.addColorStop(1, `rgba(${P.puffSh},0)`); q.fillStyle = sh; q.fillRect(px - r * 1.2, py - r * 0.4, r * 2, r * 2);
    }
    const bg = q.createLinearGradient(0, by - h * 0.3, 0, by); bg.addColorStop(0, `rgba(${P.base},0)`); bg.addColorStop(1, `rgba(${P.base},.45)`);
    q.fillStyle = bg; q.fillRect(0, by - h * 0.3, oc.width, h * 0.3);
    q.globalCompositeOperation = 'destination-out'; q.fillStyle = '#000'; q.fillRect(0, by, oc.width, oc.height);   // flat base
    const y = elevY(H, e), ky = (H / 108) / (W / 360); for (const ox of [-W, 0, W]) g.drawImage(oc, x + ox - oc.width / 2, y - by * ky, oc.width, oc.height * ky);
  };
  const list: [number, number, number][] = [];
  for (let i = 0; i < 70; i++) { const e = 2.5 + Math.pow(rnd(), 1.5) * 14; list.push([rnd() * W, e, 0.25 + (e / 16) * 0.5]); }   // nearer the horizon = farther = smaller
  list.sort((a, b) => a[1] - b[1]).forEach(([x, e, s]) => cloud(x, e, s));   // horizon (far) clouds first, higher (nearer) ones over them
  // 5. thin warm haze over the horizon so the far ridges melt into the sky
  const hz = g.createLinearGradient(0, elevY(H, 6), 0, elevY(H, -3)); hz.addColorStop(0, `rgba(${P.hz},0)`); hz.addColorStop(1, `rgba(${P.hz},.55)`);
  g.fillStyle = hz; g.fillRect(0, elevY(H, 6), W, elevY(H, -3) - elevY(H, 6));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t;
}

// ---------------- hills
type Ring = {r0: number; r1: number; lo: number; hi: number; seed: number; haze: number; speck: number; trees: number};
export const RINGS: Ring[] = [
  {r0: 338, r1: 392, lo: 18, hi: 58, seed: 3, haze: 0.22, speck: 0.04, trees: 0},
  {r0: 292, r1: 346, lo: 10, hi: 34, seed: 7, haze: 0.16, speck: 0.1, trees: 1.6},
  {r0: 250, r1: 300, lo: 5, hi: 20, seed: 11, haze: 0.08, speck: 0.2, trees: 2.2},
];
function ridgeGeo(G: Ring, ri: number, P: Pal, SUN: THREE.Vector3) {
  const N = 1440, M = 14, rnd = R(G.seed), pos: number[] = [], idx: number[] = [];
  const oct = [2, 3, 4, 6, 9, 13, 19, 28].map((f) => ({f, a: 1 / Math.pow(f, 1.25), p: rnd() * 7}));
  const ridge = (th: number) => { let s = 0, n = 0; for (const o of oct) { s += o.a * Math.sin(o.f * th + o.p); n += o.a; } return s / n; };
  // tree canopy along the crest: scalloped 1-3 m bumps (≈ one crown every 4-6 m), only on the upper part of the slope
  const canopy = (th: number) => G.trees * Math.pow(Math.abs(Math.sin(th * 380 + 2.5 * Math.sin(th * 53 + G.seed))), 0.6) * (0.6 + 0.4 * Math.sin(th * 97 + G.seed));
  let mn = 1, mx = 0; for (let i = 0; i < N; i++) { const v = ridge((i / N) * Math.PI * 2); mn = Math.min(mn, v); mx = Math.max(mx, v); }
  for (let i = 0; i <= N; i++) {
    const th = (i / N) * Math.PI * 2, hn = (ridge(th) - mn) / (mx - mn), H = G.lo + (G.hi - G.lo) * Math.pow(hn, 1.6), tp = 0.42 + 0.16 * Math.sin(th * 9 + G.seed);
    for (let j = 0; j <= M; j++) {
      const t = j / M, r = G.r0 + (G.r1 - G.r0) * t;
      const prof = t < tp ? Math.pow(Math.sin((t / tp) * Math.PI / 2), 1.4) : 1 - 0.5 * Math.pow((t - tp) / (1 - tp), 1.2);
      const gully = 1 + 0.05 * Math.sin(th * 41 + t * 3) * Math.sin(th * 17 - t * 2), top = Math.max(0, prof - 0.6) / 0.4;
      pos.push(-Math.cos(th) * r, -1.5 + (H + 1.5) * prof * gully + canopy(th) * top, Math.sin(th) * r);
    }
  }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals();
  // bake light: Lambert from the golden sun + sky fill, tree speckle, aerial perspective (more in valleys)
  const nrm = geo.attributes.normal as THREE.BufferAttribute, col: number[] = [], lo = new THREE.Color(P.rings[ri][0]), hi = new THREE.Color(P.rings[ri][1]), hz = new THREE.Color(P.horizon), sunC = new THREE.Color(...P.sunC), c = new THREE.Color(), n = new THREE.Vector3();
  const sr = R(G.seed * 13);
  for (let v = 0; v < nrm.count; v++) {
    n.fromBufferAttribute(nrm, v); n.negate(); if (n.y < 0) n.negate();   // faces wind inward; we want the outward/up normal
    const y = pos[v * 3 + 1], a = THREE.MathUtils.clamp(y / G.hi, 0, 1), lam = Math.max(0, n.dot(SUN));
    c.copy(lo).lerp(hi, a);
    const amb = 0.5 + 0.18 * n.y; c.setRGB(c.r * (amb + 0.95 * lam * sunC.r), c.g * (amb + 0.95 * lam * sunC.g), c.b * (amb + 0.95 * lam * sunC.b));
    c.multiplyScalar(1 - G.speck / 2 + G.speck * sr());
    const mist = G.haze + (1 - G.haze) * 0.4 * Math.exp(-Math.max(0, y) / (G.hi * 0.22));
    c.lerp(hz, Math.min(1, mist));
    col.push(c.r, c.g, c.b);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); return geo;
}

/** `tod` 'golden' = v3 look, anything else = natural day palette (v4). The sun direction matches the engine rig's sunOff. */
export const useBackdrop = (tod: string) => useMemo(() => {
  const P = PAL[tod === 'golden' ? 'golden' : 'day'], SUN = new THREE.Vector3(...P.sun).normalize();
  return {
    sky: new THREE.MeshBasicMaterial({map: hasDoc ? paintSkyV3(P, SUN) : null, color: hasDoc ? '#ffffff' : P.sky[3][1], side: THREE.BackSide, fog: false}),
    skyGeo: new THREE.SphereGeometry(400, 128, 48, 0, Math.PI * 2, 0, TH),
    hill: new THREE.MeshBasicMaterial({vertexColors: true, fog: false, side: THREE.DoubleSide}),
    ridges: RINGS.map((g, i) => ridgeGeo(g, i, P, SUN)),
  };
}, [tod]);

/** sky + hill rings; `cam` = camera position (both follow it in x/z; the sky also in y) */
export const Backdrop: React.FC<{b: ReturnType<typeof useBackdrop>; cam: THREE.Vector3}> = ({b, cam}) => (
  <group>
    <mesh geometry={b.skyGeo} material={b.sky} position={[cam.x, cam.y, cam.z]} renderOrder={-1} />
    {b.ridges.map((g, i) => <mesh key={i} geometry={g} material={b.hill} position={[cam.x, 0, cam.z]} />)}
  </group>
);
