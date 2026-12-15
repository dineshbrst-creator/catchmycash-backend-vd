// 90 set piece: a small ORIGINAL airbase for the jet demo (not a registered kit yet; promote it to engine/kits/airbase if a second
// video needs it). Invented names only. Scale: real x 0.68.
//   apron (concrete, 5 m panels): x -50..50, z -14..18 · arched hangar x -7..11, z -30..-14 (door 12 x 5 m facing +z)
//   runway 18 m wide: z 27..45 (centre 36), x -700..330, threshold at x 312 (jets take off toward -x) · taxiway x 38..50, z 18..27
//   tower (30, -26) · windsock (-28, 22) · v3: sky dome + hill ridges come from backdrop.tsx (both follow the camera);
//   paintDome / paintSky / hillGeo / paintHaze below are the v2 versions, kept for reference and unused
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon as toon, LOOK_SKY, type Tod} from '../../../../engine/look/look';
import {drawAsphalt, drawPlaque, INK} from '../../../../engine/look/draw';
import {Backdrop, useBackdrop} from './backdrop';
type V3 = [number, number, number];
type Box = [number, number, number, number, number, number, string];

export const AF = {apron: {x0: -50, x1: 50, z0: -14, z1: 18}, rwy: {z0: 27, z1: 45, x0: -700, x1: 330, thr: 312}, taxi: {x0: 38, x1: 50},
  hangar: {x: 2, z0: -30, z1: -14, rx: 9, h: 7, door: [6, 5] as [number, number]}, tower: [30, -26] as [number, number], sock: [-28, 22] as [number, number],
  lights: [[-30, -10], [36, -8]] as [number, number][], sheds: [[-52, -40, 14], [-34, -44, 12], [58, -40, 16]] as [number, number, number][]};

const hasDoc = typeof document !== 'undefined';
const FONT = '"Archivo Black", Impact, sans-serif';
const canvas = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
const tex = (c: HTMLCanvasElement, rep = false) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const R = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);

// ---------------- painters
/** concrete apron: one 5 x 5 m panel per tile, each its own tone, joints, faint oil + tyre marks */
function paintConcrete() {
  const [c, g] = canvas(512, 512), rnd = R(3); g.fillStyle = '#c4c2bb'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '255,255,255' : '60,56,64'},${0.04 + rnd() * 0.06})`; g.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 3, 2 + rnd() * 3); }
  for (let i = 0; i < 5; i++) { g.fillStyle = `rgba(60,56,70,${0.04 + rnd() * 0.05})`; g.beginPath(); g.ellipse(rnd() * 512, rnd() * 512, 20 + rnd() * 50, 10 + rnd() * 30, rnd() * 3, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(70,64,80,.55)'; g.lineWidth = 4; g.strokeRect(2, 2, 508, 508);
  return tex(c, true);
}
/** v4 grass DETAIL (1 tile = 16 m, 1024 px ≈ 16 mm/px), tileable: clumps 0.2-1 m (what still reads from the air), ~70k blades, clover, daisies, bare specks.
 *  Mowing stripes and the big colour patches come from the vertex colours of GrassField (they multiply this map). */
function paintGrassV4() {
  const N = 1024, [c, g] = canvas(N, N), rnd = R(19); g.fillStyle = '#7a8a62'; g.fillRect(0, 0, N, N);
  const wrap = (x: number, y: number, r: number, draw: (x: number, y: number) => void) => {   // repeat near the edges so the tile is seamless
    for (const dx of [0, N, -N]) for (const dy of [0, N, -N]) { const X = x + dx, Y = y + dy; if (X > -r && X < N + r && Y > -r && Y < N + r) draw(X, Y); }
  };
  const tones = ['92,108,72', '106,120,82', '130,140,96', '76,92,62', '146,148,104', '112,126,84'];
  for (let i = 0; i < 700; i++) { const x = rnd() * N, y = rnd() * N, r = 14 + rnd() * 56, t = tones[Math.floor(rnd() * tones.length)], a = 0.3 + rnd() * 0.35;
    wrap(x, y, r, (X, Y) => { const rg = g.createRadialGradient(X, Y, 0, X, Y, r); rg.addColorStop(0, `rgba(${t},${a})`); rg.addColorStop(1, `rgba(${t},0)`); g.fillStyle = rg; g.fillRect(X - r, Y - r, 2 * r, 2 * r); }); }
  for (let i = 0; i < 70000; i++) {                                         // blades seen from above: short strokes, light tips / dark roots
    const x = rnd() * N, y = rnd() * N, l = 3 + rnd() * 7, an = rnd() * Math.PI * 2, lt = rnd();
    const col = lt > 0.55 ? `rgba(${150 + rnd() * 30 | 0},${166 + rnd() * 24 | 0},${120 + rnd() * 24 | 0},${0.35 + rnd() * 0.4})` : `rgba(${56 + rnd() * 18 | 0},${72 + rnd() * 20 | 0},${48 + rnd() * 14 | 0},${0.3 + rnd() * 0.35})`;
    wrap(x, y, 12, (X, Y) => { g.strokeStyle = col; g.lineWidth = 1 + (rnd() > 0.8 ? 1 : 0); g.beginPath(); g.moveTo(X, Y); g.lineTo(X + Math.cos(an) * l, Y + Math.sin(an) * l); g.stroke(); });
  }
  for (let i = 0; i < 60; i++) { const x = rnd() * N, y = rnd() * N; wrap(x, y, 30, (X, Y) => { for (let k = 0; k < 14; k++) { g.fillStyle = 'rgba(70,120,50,.55)'; g.beginPath(); g.arc(X + (rnd() - 0.5) * 40, Y + (rnd() - 0.5) * 40, 2.5 + rnd() * 2, 0, 7); g.fill(); } }); }   // clover
  for (let i = 0; i < 260; i++) { const x = rnd() * N, y = rnd() * N, yl = rnd() > 0.7; wrap(x, y, 4, (X, Y) => { g.fillStyle = yl ? 'rgba(250,220,80,.85)' : 'rgba(255,255,250,.9)'; g.beginPath(); g.arc(X, Y, 1.6, 0, 7); g.fill(); }); }   // daisies / buttercups
  for (let i = 0; i < 40; i++) { const x = rnd() * N, y = rnd() * N, r = 4 + rnd() * 10; wrap(x, y, r, (X, Y) => { g.fillStyle = 'rgba(140,120,80,.35)'; g.beginPath(); g.ellipse(X, Y, r, r * 0.6, rnd() * 3, 0, 7); g.fill(); }); }   // bare specks
  const t = tex(c, true); t.anisotropy = 16; return t;
}
/** v4 grass macro: one vertex every 4 m (x) / 1.5 m (z) over the whole field. Colours = 6 m mowing stripes along the runway
 *  (light / dark by mowing direction), 20-120 m patches of lusher, drier and yellower grass, darker near the field edges. */
function buildGrassField(x0: number, x1: number, z0: number, z1: number, y: number, tile: number) {
  const nx = Math.round((x1 - x0) / 4), nz = Math.round((z1 - z0) / 1.5), g = new THREE.PlaneGeometry(x1 - x0, z1 - z0, nx, nz).rotateX(-Math.PI / 2);
  const pos = g.attributes.position as THREE.BufferAttribute, uv = g.attributes.uv as THREE.BufferAttribute, col: number[] = [], cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
  const r = R(53), waves = Array.from({length: 9}, (_, i) => ({kx: (r() - 0.5) * 0.08 / (1 + i * 0.4), kz: (r() - 0.5) * 0.08 / (1 + i * 0.4), p: r() * 7, a: 1 / (1 + i * 0.5)}));
  const noise = (x: number, z: number, o: number) => { let s = 0, n = 0; for (const w of waves) { s += w.a * Math.sin(w.kx * x + w.kz * z + w.p + o); n += w.a; } return s / n; };
  const lush = new THREE.Color('#b4c49e'), dry = new THREE.Color('#dcd4aa'), base = new THREE.Color('#ffffff'), c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i) + cx, z = pos.getZ(i) + cz; uv.setXY(i, x / tile, z / tile);
    const band = z / 6, f = band - Math.floor(band), stripe = (Math.floor(band) % 2 === 0 ? 1 : -1) * Math.min(1, Math.min(f, 1 - f) * 8);   // soft-edged 6 m stripes
    const n1 = noise(x, z, 0), n2 = noise(x * 2.3, z * 2.3, 3.1);
    c.copy(base).lerp(lush, Math.max(0, n1) * 0.35).lerp(dry, Math.max(0, n2 - 0.25) * 0.6);
    c.multiplyScalar(1 + 0.12 * stripe + 0.06 * noise(x * 5, z * 5, 1.7));
    col.push(c.r, c.g, c.b);
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.translate(cx, y, cz); return g;
}
/** v2 mown grass (unused since v4): two greens in stripes + specks. 1 tile = 20 m */
function paintGrass() {   // v2: 1024 px (≈ 5 cm/px), mower stripes 2.5 m, darker damp patches + tufts, so air-to-ground shots keep detail
  const N = 1024, [c, g] = canvas(N, N), rnd = R(11); g.fillStyle = '#76a248'; g.fillRect(0, 0, N, N);
  g.fillStyle = 'rgba(128,178,84,.55)'; for (let x = 0; x < N; x += 256) g.fillRect(x, 0, 128, N);
  for (let i = 0; i < 30; i++) { const x = rnd() * N, y = rnd() * N, r = 30 + rnd() * 90; for (const [dx, dy] of [[0, 0], [N, 0], [-N, 0], [0, N], [0, -N]]) {
    const gr = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r); gr.addColorStop(0, `rgba(${rnd() > 0.4 ? '70,110,48' : '150,170,80'},.32)`); gr.addColorStop(1, 'rgba(70,110,48,0)');
    g.fillStyle = gr; g.fillRect(x + dx - r, y + dy - r, 2 * r, 2 * r); } }
  for (let i = 0; i < 26000; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '168,206,112' : '52,92,44'},${0.18 + rnd() * 0.25})`; g.fillRect(rnd() * N, rnd() * N, 2, 3 + rnd() * 4); }
  return tex(c, true);
}
/** corrugated metal (ribs run over the arch) */
function paintCorr(base: string) {
  const [c, g] = canvas(256, 256); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let x = 0; x < 256; x += 16) { g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(x, 0, 5, 256); g.fillStyle = 'rgba(30,26,40,.22)'; g.fillRect(x + 10, 0, 5, 256); }
  g.fillStyle = 'rgba(30,26,40,.3)'; g.fillRect(0, 0, 256, 3); return tex(c, true);
}
/** runway designator (two digits, reads from the approach end) */
function paintNumber(t: string) {
  const [c, g] = canvas(512, 384); g.fillStyle = '#f4f2ea'; g.font = `900 330px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, 256, 200);
  return tex(c);
}
/** haze band: opaque pale blue at the bottom fading to clear at the top (alpha in the map) */
function paintHaze() {
  const [c, g] = canvas(8, 256), gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.55, 'rgba(255,255,255,.35)'); gr.addColorStop(0.85, 'rgba(255,255,255,.85)'); gr.addColorStop(1, 'rgba(255,255,255,.95)');
  g.fillStyle = gr; g.fillRect(0, 0, 8, 256); return tex(c);
}
/** farmland around the base: one quad per field (60 m cells, 3 m hedges), tones vary; nothing inside the airfield rectangle */
function buildFields() {
  const r = R(31), pos: number[] = [], col: number[] = [], C = ['#8db85a', '#a8c860', '#7aa64a', '#c8c068', '#9ab858', '#b8a858', '#6f9a4a'].map((h) => new THREE.Color(h));
  for (let i = -20; i < 20; i++) for (let j = -20; j < 20; j++) {
    const x0 = i * 60, z0 = j * 60, x1 = x0 + 60, z1 = z0 + 60;
    if (x1 > -730 && x0 < 360 && z1 > -130 && z0 < 112) continue;
    const c = C[Math.floor(r() * C.length)].clone().multiplyScalar(0.92 + r() * 0.14), g = 1.5;
    const q = [[x0 + g, z0 + g], [x0 + g, z1 - g], [x1 - g, z1 - g], [x0 + g, z0 + g], [x1 - g, z1 - g], [x1 - g, z0 + g]];
    for (const [x, z] of q) { pos.push(x, -0.05, z); col.push(c.r, c.g, c.b); }
  }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals(); return geo;
}
/** far hills: flattened spheres, vertex colours from hazy base to a deeper top (flat painted layers) */
function hillGeo(top: string, base: string) {
  const g = new THREE.SphereGeometry(1, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2), p = g.attributes.position as THREE.BufferAttribute, col: number[] = [], a = new THREE.Color(base), b = new THREE.Color(top);
  for (let i = 0; i < p.count; i++) { const k = Math.pow(p.getY(i), 0.7), c = a.clone().lerp(b, k); col.push(c.r, c.g, c.b); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); return g;
}
/** v2 sky DOME (a sphere around the camera, so steep up-shots work): canvas y 0 = zenith, H/2 = horizon, below = horizon haze.
 *  The kit's cylinder stops (horizon at 0.86) are remapped onto the upper half; clouds sit in a band 8-25 deg above the horizon. */
function paintDome(SK: (typeof LOOK_SKY)['day']) {
  const W = 4096, H = 1024, [c, g] = canvas(W, H), rnd = R(29), gr = g.createLinearGradient(0, 0, 0, H);
  SK.stops.forEach(([k, col]) => gr.addColorStop(Math.min(1, k <= 0.86 ? (k / 0.86) * 0.5 : 0.5 + (k - 0.86) / 0.14 * 0.5), col));
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 26; i++) { const x = rnd() * W, y = H * (0.36 + rnd() * 0.1), s = 0.5 + rnd() * 1.0; g.fillStyle = SK.cloud;
    for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(x + k * 34 * s, y - Math.sin((k / 5) * Math.PI) * 14 * s, 44 * s, 15 * s, 0, 0, 7); g.fill(); }
    g.fillStyle = SK.cloudShade; g.beginPath(); g.ellipse(x + 85 * s, y + 9 * s, 120 * s, 6 * s, 0, 0, 7); g.fill(); }
  return tex(c, true);
}
function paintSky(SK: (typeof LOOK_SKY)['day']) {
  const [c, g] = canvas(4096, 512), rnd = R(23), gr = g.createLinearGradient(0, 0, 0, 512);
  SK.stops.forEach(([k, col]) => gr.addColorStop(k, col)); g.fillStyle = gr; g.fillRect(0, 0, 4096, 512);
  for (let i = 0; i < 20; i++) { const x = rnd() * 4096, y = 110 + rnd() * 200, s = 0.6 + rnd() * 1.2; g.fillStyle = SK.cloud;
    for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(x + k * 34 * s, y - Math.sin((k / 5) * Math.PI) * 20 * s, 44 * s, 22 * s, 0, 0, 7); g.fill(); }
    g.fillStyle = SK.cloudShade; g.beginPath(); g.ellipse(x + 85 * s, y + 13 * s, 120 * s, 8 * s, 0, 0, 7); g.fill(); }
  return tex(c, true);
}

export const useAirfieldMats = () => useMemo(() => {
  const T = (f: () => THREE.Texture, color: string, extra: THREE.MeshToonMaterialParameters = {}) => hasDoc ? toon({map: f(), ...extra}) : toon({color, ...extra});
  const nf = <M extends THREE.Material>(m: M) => { m.fog = false; return m; };
  return {
    concrete: nf(T(paintConcrete, '#c4c2bb')), grass: nf(T(paintGrassV4, '#6f9a44', {vertexColors: true})), asphalt: nf(T(() => drawAsphalt('#4e505c'), '#4e505c')),
    paint: nf(toon({color: '#f4f2ea'})), yellow: nf(toon({color: '#f2c230'})), number: nf(hasDoc ? toon({map: paintNumber('27'), transparent: true, alphaTest: 0.4}) : toon({color: '#f4f2ea'})),
    fields: nf(toon({vertexColors: true})), hedge: nf(toon({color: '#4f7a3a'})),
    farHill: nf(new THREE.MeshBasicMaterial({vertexColors: true})),
    haze: nf(new THREE.MeshBasicMaterial({map: hasDoc ? paintHaze() : null, color: '#c8daee', transparent: true, depthWrite: false, side: THREE.DoubleSide})),
    corr: T(() => paintCorr('#9aa4ae'), '#9aa4ae', {side: THREE.DoubleSide}), corrIn: toon({color: '#5a606a', side: THREE.BackSide}), wall: toon({color: '#d8d2c4', side: THREE.DoubleSide}),
    door: toon({color: '#6a7a8a'}), trim: toon({color: '#3e4452'}), roof: toon({color: '#5a6470'}), tower: toon({color: '#e6e0d2'}), towerD: toon({color: '#bdb6a6'}),
    cab: new THREE.MeshBasicMaterial({color: new THREE.Color(0.55, 0.72, 0.86)}), lamp: new THREE.MeshBasicMaterial({color: new THREE.Color(2.2, 2.1, 1.8)}),
    red: new THREE.MeshBasicMaterial({color: new THREE.Color(2.2, 0.3, 0.25)}), redT: toon({color: '#c8342a'}), white: toon({color: '#f4f0e6'}), orange: toon({color: '#f07a2a', side: THREE.DoubleSide}),
    pole: toon({color: '#8a8e96'}), tyre: toon({color: '#2c2a30'}), tug: toon({color: '#e8b030'}),
    sign: toon({map: drawPlaque([['SQUADRON 7', 1.4, '#f6e7b4'], ['KESTREL FLIGHT', 0.8, '#f2c230']], {w: 1024, h: 300, bg: '#2a3440', border: '#f2c230', rivets: true})}),
    shed: ['#d8cfbf', '#c9d3d8', '#e0d6c0'].map((c) => toon({color: c})), shedRoof: toon({color: '#6a7480'}),
    tree: ['#4f8a3e', '#5f9a44', '#3f7a3a'].map((c) => nf(toon({color: c}))), trunk: nf(toon({color: '#6a4a30'})),
    edge: nf(new THREE.MeshBasicMaterial({color: new THREE.Color(2.0, 1.9, 1.6)})), sky: {} as Record<string, THREE.Texture>,
  };
}, []);
export type AirfieldMats = ReturnType<typeof useAirfieldMats>;

// ---------------- primitives
const box = new THREE.BoxGeometry(1, 1, 1), cyl = new THREE.CylinderGeometry(1, 1, 1, 18), sph = new THREE.SphereGeometry(1, 20, 14), plane = new THREE.PlaneGeometry(1, 1);
const cone = new THREE.CylinderGeometry(0.15, 0.36, 2.2, 16, 5, true).rotateZ(-Math.PI / 2);
const M: React.FC<{g?: THREE.BufferGeometry; m: THREE.Material; p: V3; s: V3 | number; r?: V3; sh?: boolean; rc?: boolean}> = ({g = box, m, p, s, r, sh = true, rc = true}) =>
  <mesh geometry={g} material={m} position={p} scale={s as any} rotation={r} castShadow={sh} receiveShadow={rc} />;
/** flat ground plane, uv tiled `tile` m */
const Flat: React.FC<{m: THREE.Material; x0: number; x1: number; z0: number; z1: number; y: number; tile: number}> = ({m, x0, x1, z0, z1, y, tile}) => {
  const g = useMemo(() => { const p = new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-Math.PI / 2); const uv = p.attributes.uv as THREE.BufferAttribute, pos = p.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, (pos.getX(i) + (x0 + x1) / 2) / tile, (pos.getZ(i) + (z0 + z1) / 2) / tile); return p; }, [x0, x1, z0, z1, tile]);
  return <mesh geometry={g} material={m} position={[(x0 + x1) / 2, y, (z0 + z1) / 2]} receiveShadow />;
};

const Hangar: React.FC<{m: AirfieldMats}> = ({m}) => {
  const H = AF.hangar, L = H.z1 - H.z0;
  const shell = useMemo(() => new THREE.CylinderGeometry(1, 1, 1, 48, 1, true, -Math.PI / 2, Math.PI).rotateX(-Math.PI / 2), []);
  const face = useMemo(() => { const s = new THREE.Shape(); s.moveTo(-H.rx, 0); s.absellipse(0, 0, H.rx, H.h, Math.PI, 0, true, 0); s.lineTo(H.rx, 0); s.closePath();
    const hole = new THREE.Path(); hole.moveTo(-H.door[0], 0); hole.lineTo(-H.door[0], H.door[1]); hole.lineTo(H.door[0], H.door[1]); hole.lineTo(H.door[0], 0); hole.closePath();
    const front = new THREE.Shape(s.getPoints(48)); front.holes.push(hole);
    return {front: new THREE.ExtrudeGeometry(front, {depth: 0.3, bevelEnabled: false}), back: new THREE.ExtrudeGeometry(new THREE.Shape(s.getPoints(48)), {depth: 0.3, bevelEnabled: false})}; }, []);
  useMemo(() => { const t = (m.corr as THREE.MeshToonMaterial).map; if (t) t.repeat.set(14, 3); }, [m]);
  return (<group position={[H.x, 0, 0]}>
    <mesh geometry={shell} material={m.corr} position={[0, 0, (H.z0 + H.z1) / 2]} scale={[H.rx, H.h, L]} castShadow receiveShadow />
    <mesh geometry={shell} material={m.corrIn} position={[0, 0, (H.z0 + H.z1) / 2]} scale={[H.rx - 0.05, H.h - 0.05, L - 0.1]} />
    <mesh geometry={face.front} material={m.wall} position={[0, 0, H.z1 - 0.3]} castShadow receiveShadow />
    <mesh geometry={face.back} material={m.wall} position={[0, 0, H.z0]} receiveShadow />
    {/* door frame + parked sliding doors (at the back of the opening, folded to the sides) */}
    <M m={m.trim} p={[0, H.door[1] + 0.15, H.z1 + 0.02]} s={[2 * H.door[0] + 0.4, 0.3, 0.12]} />
    {[-1, 1].map((s) => <React.Fragment key={s}>
      <M m={m.trim} p={[s * (H.door[0] + 0.1), H.door[1] / 2, H.z1 + 0.02]} s={[0.25, H.door[1], 0.14]} />
      {[0, 1].map((k) => <M key={k} m={m.door} p={[s * (H.door[0] - 0.5 - k * 0.12), H.door[1] / 2, H.z1 - 0.6 - k * 0.25]} s={[1.0, H.door[1] - 0.05, 0.1]} />)}
    </React.Fragment>)}
    <M m={m.sign} p={[0, H.door[1] + 0.95, H.z1 + 0.04]} s={[4.6, 1.35, 0.04]} sh={false} />
    {/* roof lights inside */}
    {[-3, 0, 3].map((x) => [-27, -22, -17].map((z) => <M key={x + '_' + z} m={m.lamp} p={[x, H.h * Math.sqrt(1 - (x / H.rx) ** 2) - 0.4, z]} s={[1.2, 0.08, 0.3]} sh={false} />))}
  </group>);
};
const Tower: React.FC<{m: AirfieldMats; f: number}> = ({m, f}) => {
  const [x, z] = AF.tower, oct = useMemo(() => new THREE.CylinderGeometry(2.6, 2.3, 2.2, 8, 1), []), cap = useMemo(() => new THREE.CylinderGeometry(3.1, 3.1, 0.4, 8, 1), []);
  return (<group position={[x, 0, z]}>
    <M m={m.towerD} p={[-2, 1.6, 0]} s={[9, 3.2, 6]} />
    <M m={m.roof} p={[-2, 3.3, 0]} s={[9.3, 0.2, 6.3]} />
    {[-5.5, -3.5, -1.5, 0.5].map((wx) => <M key={wx} m={m.cab} p={[wx, 1.9, 3.02]} s={[1.2, 0.9, 0.04]} sh={false} />)}
    <M m={m.tower} p={[1, 7.2, 0]} s={[3, 14.4, 3]} />
    {[3, 6, 9, 12].map((y) => <M key={y} m={m.cab} p={[1, y, 1.52]} s={[0.5, 0.9, 0.04]} sh={false} />)}
    <mesh geometry={cap} material={m.roof} position={[1, 14.5, 0]} castShadow />
    <mesh geometry={oct} material={m.cab} position={[1, 15.8, 0]} />
    {Array.from({length: 8}, (_, i) => { const a = (i + 0.5) / 8 * Math.PI * 2; return <M key={i} m={m.trim} p={[1 + Math.sin(a) * 2.45, 15.8, Math.cos(a) * 2.45]} s={[0.1, 2.2, 0.1]} sh={false} />; })}
    <mesh geometry={cap} material={m.roof} position={[1, 17.1, 0]} castShadow />
    <M g={cyl} m={m.pole} p={[1, 18.6, 0]} s={[0.06, 2.6, 0.06]} />
    <M g={sph} m={(f % 40) < 20 ? m.red : m.redT} p={[1, 19.95, 0]} s={0.16} sh={false} />
  </group>);
};
const Windsock: React.FC<{m: AirfieldMats; f: number}> = ({m, f}) => {
  const [x, z] = AF.sock, droop = 0.12 + 0.05 * Math.sin(f * 0.11), yaw = 0.08 * Math.sin(f * 0.05);
  return (<group position={[x, 0, z]}>
    <M g={cyl} m={m.pole} p={[0, 2.3, 0]} s={[0.07, 4.6, 0.07]} />
    <group position={[0, 4.5, 0]} rotation={[0, yaw, -droop]}>
      <M g={cyl} m={m.pole} p={[0, 0, 0]} s={[0.4, 0.05, 0.4]} r={[Math.PI / 2, 0, Math.PI / 2]} />
      {[0, 1, 2, 3, 4].map((k) => { const x0 = k * 0.44 + 0.22, r = 0.36 - (k + 0.5) * 0.042;
        return <mesh key={k} geometry={cyl} material={k % 2 ? m.white : m.orange} position={[x0, 0, 0]} rotation={[0, 0, Math.PI / 2]} scale={[r, 0.44, r]} castShadow />; })}
    </group>
  </group>);
};
const Floodlight: React.FC<{m: AirfieldMats; x: number; z: number}> = ({m, x, z}) => (
  <group position={[x, 0, z]}>
    <M g={cyl} m={m.pole} p={[0, 5, 0]} s={[0.14, 10, 0.14]} />
    <M m={m.trim} p={[0, 10.1, 0]} s={[1.6, 0.5, 0.4]} />
    {[-0.5, 0, 0.5].map((dx) => <M key={dx} m={m.lamp} p={[dx, 10.0, 0.21]} s={[0.4, 0.3, 0.02]} sh={false} />)}
  </group>
);
/** runway edge lights (instanced) */
const EdgeLights: React.FC<{m: AirfieldMats}> = ({m}) => {
  const im = useMemo(() => { const xs: number[] = []; for (let x = AF.rwy.x0 + 10; x < AF.rwy.x1; x += 25) xs.push(x);
    const k = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.09, 0.09, 0.32, 10), m.edge, xs.length * 2), o = new THREE.Object3D();
    xs.forEach((x, i) => [AF.rwy.z0 - 0.6, AF.rwy.z1 + 0.6].forEach((z, j) => { o.position.set(x, 0.16, z); o.updateMatrix(); k.setMatrixAt(i * 2 + j, o.matrix); }));
    return k; }, [m]);
  return <primitive object={im} />;
};
/** trees along the field boundary (instanced crowns + trunks) */
const Trees: React.FC<{m: AirfieldMats}> = ({m}) => {
  const ims = useMemo(() => { const r = R(91), pts: [number, number, number][] = [];
    for (let i = 0; i < 90; i++) pts.push([-260 + r() * 520, -70 - r() * 50, 4 + r() * 3]);
    for (let i = 0; i < 70; i++) pts.push([-260 + r() * 520, 62 + r() * 40, 4 + r() * 3]);
    const crowns = m.tree.map((mt) => new THREE.InstancedMesh(sph, mt, pts.length)), trunk = new THREE.InstancedMesh(cyl, m.trunk, pts.length), o = new THREE.Object3D();
    const n = [0, 0, 0];
    pts.forEach(([x, z, h], i) => { const k = i % 3; o.position.set(x, h * 0.6, z); o.scale.set(h * 0.42, h * 0.5, h * 0.42); o.updateMatrix(); crowns[k].setMatrixAt(n[k]++, o.matrix);
      o.position.set(x, h * 0.2, z); o.scale.set(0.2, h * 0.4, 0.2); o.updateMatrix(); trunk.setMatrixAt(i, o.matrix); });
    crowns.forEach((c, k) => { c.count = n[k]; }); return [...crowns, trunk]; }, [m]);
  return <>{ims.map((k, i) => <primitive key={i} object={k} />)}</>;
};

export const Airfield: React.FC<{m: AirfieldMats; f: number; tod: Tod; cam: THREE.Vector3; parked?: V3 | null}> = ({m, f, tod, cam, parked}) => {
  const k = tod === 'golden' ? 'golden' : 'day';
  const bd = useBackdrop(tod);   // v3: crisp golden sky + lit hill ridges (backdrop.tsx); v2's paintDome / hillGeo / haze ring stay below, unused
  const fields = useMemo(() => buildFields(), []), grassG = useMemo(() => buildGrassField(-730, 360, -130, 112, -0.03, 16), []);
  const A = AF.apron, W = AF.rwy, dashes = useMemo(() => { const o: number[] = []; for (let x = W.thr - 40; x > W.x0 + 20; x -= 36) o.push(x); return o; }, []);
  useMemo(() => { const t = (m.asphalt as THREE.MeshToonMaterial).map; if (t) { t.wrapS = t.wrapT = THREE.RepeatWrapping; } }, [m]);
  return (
    <group>
      <Backdrop b={bd} cam={cam} />
      {/* ground: farmland + hedges outside, mown grass on the field, apron + hangar floor, taxiway, runway */}
      <mesh geometry={fields} material={m.fields} receiveShadow />
      <M m={m.hedge} p={[0, -0.7, 0]} s={[2400, 0.2, 2400]} sh={false} />
      <mesh geometry={grassG} material={m.grass} receiveShadow />
      <Flat m={m.concrete} x0={A.x0} x1={A.x1} z0={AF.hangar.z0} z1={A.z1} y={0} tile={5} />
      <Flat m={m.asphalt} x0={AF.taxi.x0} x1={AF.taxi.x1} z0={A.z1} z1={W.z0} y={0} tile={6} />
      <Flat m={m.asphalt} x0={W.x0} x1={W.x1} z0={W.z0} z1={W.z1} y={0} tile={6} />
      {/* runway paint: edges, centre line, threshold bars, designator, aiming points */}
      {[W.z0 + 0.6, W.z1 - 0.6].map((z) => <M key={z} m={m.paint} p={[(W.x0 + W.x1) / 2, 0.012, z]} s={[W.x1 - W.x0 - 4, 0.004, 0.45]} sh={false} />)}
      {dashes.map((x) => <M key={x} m={m.paint} p={[x, 0.012, (W.z0 + W.z1) / 2]} s={[20, 0.004, 0.5]} sh={false} />)}
      {Array.from({length: 12}, (_, i) => { const z = W.z0 + 1.6 + i * 1.32 + (i >= 6 ? 1.6 : 0); return <M key={i} m={m.paint} p={[W.thr + 6, 0.012, z]} s={[18, 0.004, 0.8]} sh={false} />; })}
      <mesh geometry={plane} material={m.number} position={[W.thr - 12, 0.014, (W.z0 + W.z1) / 2]} rotation={[-Math.PI / 2, 0, Math.PI / 2]} scale={[9, 6.75, 1]} />
      {[W.z0 + 4.5, W.z1 - 4.5].map((z) => <M key={z} m={m.paint} p={[W.thr - 70, 0.012, z]} s={[28, 0.004, 3]} sh={false} />)}
      <EdgeLights m={m} />
      {/* apron paint: lead-in line, parking T, taxi line to the runway */}
      <M m={m.yellow} p={[(-8 + 44) / 2, 0.008, 4]} s={[52, 0.004, 0.16]} sh={false} />
      <M m={m.yellow} p={[44, 0.008, (4 + 33) / 2]} s={[0.16, 0.004, 29]} sh={false} />
      <M m={m.yellow} p={[-5.6, 0.008, 4]} s={[0.16, 0.004, 3]} sh={false} />
      {[-1, 1].map((s) => <M key={s} m={m.yellow} p={[10, 0.008, 4 + s * 6]} s={[30, 0.004, 0.12]} sh={false} />)}
      <Hangar m={m} />
      <Tower m={m} f={f} />
      <Windsock m={m} f={f} />
      {AF.lights.map(([x, z]) => <Floodlight key={x} m={m} x={x} z={z} />)}
      {AF.sheds.map(([x, z, w], i) => <group key={i} position={[x, 0, z]}><M m={m.shed[i % 3]} p={[0, 2, 0]} s={[w, 4, 8]} /><M m={m.shedRoof} p={[0, 4.15, 0]} s={[w + 0.6, 0.3, 8.6]} />
        {Array.from({length: Math.floor(w / 3)}, (_, k) => <M key={k} m={m.trim} p={[-w / 2 + 1.5 + k * 3, 1.6, 4.02]} s={[1.6, 2.4, 0.04]} sh={false} />)}</group>)}
      <Trees m={m} />
      {/* flight-line kit: fire bottle cart, tow tractor, tool chest; chocks under the parked jet */}
      <group position={[13.5, 0, -3.5]}><M g={cyl} m={m.redT} p={[0, 0.75, 0]} s={[0.32, 1.0, 0.32]} /><M g={sph} m={m.redT} p={[0, 1.25, 0]} s={[0.32, 0.18, 0.32]} />
        {[-1, 1].map((s) => <M key={s} g={cyl} m={m.tyre} p={[0, 0.22, s * 0.42]} s={[0.22, 0.1, 0.22]} r={[Math.PI / 2, 0, 0]} />)}<M m={m.pole} p={[0.5, 0.6, 0]} s={[0.05, 1.0, 0.7]} r={[0, 0, 0.5]} /></group>
      <group position={[-9.5, 0, -6]}><M m={m.tug} p={[0, 0.55, 0]} s={[2.6, 0.7, 1.5]} /><M m={m.tug} p={[0.6, 1.1, 0]} s={[1.0, 0.5, 1.3]} /><M m={m.trim} p={[-0.3, 1.35, 0]} s={[0.1, 0.9, 1.3]} />
        {[[-0.85, 0.8], [0.85, 0.8], [-0.85, -0.8], [0.85, -0.8]].map(([x, z], i) => <M key={i} g={cyl} m={m.tyre} p={[x, 0.3, z]} s={[0.3, 0.2, 0.3]} r={[Math.PI / 2, 0, 0]} />)}</group>
      <group position={[-8.2, 0, 1.4]}><M m={m.redT} p={[0, 0.55, 0]} s={[0.9, 1.0, 0.55]} />{[0.2, 0.45, 0.7, 0.92].map((y) => <M key={y} m={m.trim} p={[0, y, 0.28]} s={[0.8, 0.03, 0.02]} sh={false} />)}</group>
      {parked && [[0.36, 1.05], [-0.36, 1.05], [0.36, -1.05], [-0.36, -1.05], [-3.38, 0], [-4.02, 0]].map(([dx, dz], i) =>
        <M key={i} m={m.yellow} p={[parked[0] + dx, 0.08, parked[2] + dz]} s={[0.2, 0.16, 0.3]} />)}
    </group>
  );
};

/** checker solids of the airfield (the jets are added by the video) */
export function airfieldSolids(): Box[] {
  const H = AF.hangar, [tx, tz] = AF.tower, [sx, sz] = AF.sock, o: Box[] = [
    [H.x - H.rx, H.x + H.rx, 0, H.h, H.z0, H.z1, 'hangar'], [tx - 6.5, tx + 2.5, 0, 3.4, tz - 3, tz + 3, 'tower base'], [tx - 0.5, tx + 2.5, 0, 14.4, tz - 1.5, tz + 1.5, 'tower shaft'],
    [tx - 2.1, tx + 4.1, 14.3, 17.3, tz - 3.1, tz + 3.1, 'tower cab'], [sx - 0.1, sx + 0.1, 0, 4.6, sz - 0.1, sz + 0.1, 'windsock pole'], [sx - 0.2, sx + 2.4, 4.0, 4.9, sz - 0.4, sz + 0.4, 'windsock'],
    [13.1, 13.9, 0, 1.45, -4.0, -3.0, 'fire bottle'], [-10.8, -8.2, 0, 1.8, -6.8, -5.2, 'tow tractor'], [-8.7, -7.7, 0, 1.1, 1.1, 1.7, 'tool chest'],
  ];
  for (const [x, z] of AF.lights) o.push([x - 0.8, x + 0.8, 0, 10.4, z - 0.25, z + 0.25, 'floodlight']);
  for (const [x, z, w] of AF.sheds) o.push([x - w / 2 - 0.3, x + w / 2 + 0.3, 0, 4.3, z - 4.3, z + 4.3, 'shed']);
  return o;
}
void INK;
