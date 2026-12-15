// 01 world: the places of "The jet that landed itself", each in its own ZONE far apart (the camera's far plane is 450 m, so a
// shot only ever sees its own zone; set.tsx mounts only the zone of the current shot). Original designs, scale real x 0.68.
//   farm   (0, 0, 0)      snow-covered wheat field, barbed-wire fences, gravel road z 38 with poles, a farmstead at (-95, -75),
//                         the slide furrow from the touchdown point to the jet's resting point, winter ridges (sky.tsx 'winter')
//   air    (6000, 300, 0) nothing but the jets, cloud wisps and the high dome (sky.tsx HighDome)
//   mtn    (0, 0, -6000)  a snowy clearing ringed by forested slopes (Gary's landing + the snowmobiles)
//   museum (-6000, 0, 0)  a hall: polished floor, the jet on display, stanchions, a plaque, tall windows
//   base   (0, 0, 6000)   the 90 showcase airfield, mounted with an offset (set.tsx)
// Story props: parachute, pilot figure (hanging / standing / waving), ejection seat with rocket, snowmobile, snow puffs, flurries.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon as toon} from '../../../../engine/look/look';
import type {JetMats} from '../../../../engine/objects/vehicles/air/fighter-jet/fighterJet';
type V3 = [number, number, number];
type Box = [number, number, number, number, number, number, string];

export const Z = {farm: [0, 0, 0] as V3, air: [6000, 300, 0] as V3, mtn: [0, 0, -6000] as V3, museum: [-6000, 0, 0] as V3, base: [0, 0, 6000] as V3};
export const FARM = {road: 38, house: [-95, 0, -75] as V3, fences: [-40, 28] as [number, number], car: [-22, 0, 38.6] as V3};
const hasDoc = typeof document !== 'undefined';
const R = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const canvas = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
const tex = (c: HTMLCanvasElement, rep = false) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const smooth = (u: number) => { const k = Math.max(0, Math.min(1, u)); return k * k * (3 - 2 * k); };

// ---------------- painters
/** snow over wheat stubble, 1 tile = 6 m (1024 px ≈ 6 mm/px), seamless: blue hollows, wind ripples, stubble rows, sparkles */
function paintSnow() {
  const N = 1024, [c, g] = canvas(N, N), rnd = R(7); g.fillStyle = '#e6eaf0'; g.fillRect(0, 0, N, N);
  const wrap = (x: number, y: number, r: number, draw: (x: number, y: number) => void) => { for (const dx of [0, N, -N]) for (const dy of [0, N, -N]) { const X = x + dx, Y = y + dy; if (X > -r && X < N + r && Y > -r && Y < N + r) draw(X, Y); } };
  for (let i = 0; i < 220; i++) { const x = rnd() * N, y = rnd() * N, r = 30 + rnd() * 110, dark = rnd() > 0.45, a = 0.18 + rnd() * 0.22;
    wrap(x, y, r, (X, Y) => { const rg = g.createRadialGradient(X, Y, 0, X, Y, r); rg.addColorStop(0, dark ? `rgba(196,208,224,${a})` : `rgba(250,251,253,${a})`); rg.addColorStop(1, 'rgba(230,234,240,0)'); g.fillStyle = rg; g.fillRect(X - r, Y - r, 2 * r, 2 * r); }); }
  for (let i = 0; i < 900; i++) { const x = rnd() * N, y = rnd() * N, l = 40 + rnd() * 120, an = 0.18 + (rnd() - 0.5) * 0.12;   // wind ripples: lit edge + blue lee
    wrap(x, y, l, (X, Y) => { g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,.35)'; g.beginPath(); g.moveTo(X, Y); g.lineTo(X + Math.cos(an) * l, Y + Math.sin(an) * l); g.stroke();
      g.strokeStyle = 'rgba(176,192,214,.22)'; g.beginPath(); g.moveTo(X, Y + 3); g.lineTo(X + Math.cos(an) * l, Y + 3 + Math.sin(an) * l); g.stroke(); }); }
  for (let row = 0; row < 24; row++) {                                       // stubble rows every 0.25 m (tile / 24), along x
    const y0 = (row + 0.5) * (N / 24);
    for (let x = rnd() * 6; x < N; x += 5 + rnd() * 9) { if (rnd() < 0.35) continue; const y = y0 + (rnd() - 0.5) * 8, h = 2 + rnd() * 4;
      wrap(x, y, 8, (X, Y) => { g.fillStyle = 'rgba(150,160,184,.35)'; g.fillRect(X + 1, Y + 1, 2.5, h + 2); g.fillStyle = `rgba(${170 + rnd() * 30 | 0},${140 + rnd() * 20 | 0},${86 + rnd() * 20 | 0},${0.55 + rnd() * 0.35})`; g.fillRect(X, Y - h, 2, h); }); }
  }
  for (let i = 0; i < 2500; i++) { const x = rnd() * N, y = rnd() * N; g.fillStyle = `rgba(255,255,255,${0.5 + rnd() * 0.5})`; g.fillRect(x, y, 1.5, 1.5); }   // sparkle
  return tex(c, true);
}
/** gravel road packed with snow: two darker wheel tracks; 1 tile = 8 m along the road */
function paintRoad() {
  const [c, g] = canvas(256, 512), rnd = R(5); g.fillStyle = '#c9ccd0'; g.fillRect(0, 0, 256, 512);
  for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '120,116,112' : '245,247,250'},${0.15 + rnd() * 0.3})`; g.fillRect(rnd() * 256, rnd() * 512, 2, 2); }
  for (const x of [70, 186]) { const gr = g.createLinearGradient(x - 26, 0, x + 26, 0); gr.addColorStop(0, 'rgba(120,118,116,0)'); gr.addColorStop(0.5, 'rgba(120,118,116,.45)'); gr.addColorStop(1, 'rgba(120,118,116,0)'); g.fillStyle = gr; g.fillRect(x - 26, 0, 52, 512); }
  return tex(c, true);
}
/** round parachute gores: 8 orange / white panels around (u) */
function paintChute() {
  const [c, g] = canvas(512, 64); for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#f2efe8' : '#e8762e'; g.fillRect(i * 32, 0, 32, 64); }
  g.fillStyle = 'rgba(0,0,0,.12)'; for (let i = 0; i < 16; i++) g.fillRect(i * 32, 0, 2, 64); return tex(c);
}
/** museum floor: large polished tiles with a soft sheen */
function paintFloor() {   // v2: one 4 m tile per repeat (v1 stretched one tile over the whole hall: a flat, glaring pale floor)
  const [c, g] = canvas(512, 512), rnd = R(9); g.fillStyle = '#7a776f'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '235,230,220' : '40,40,44'},${0.03 + rnd() * 0.05})`; g.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 4, 2 + rnd() * 4); }
  g.strokeStyle = 'rgba(36,36,40,.6)'; g.lineWidth = 5; g.strokeRect(0, 0, 512, 512);
  g.strokeStyle = 'rgba(230,225,215,.18)'; g.lineWidth = 2; g.strokeRect(5, 5, 502, 502);
  const t = tex(c, true); t.repeat.set(16, 12.5); return t;   // 4 m tiles on the 64 x 50 m floor
}
const FONT = '"Archivo Black", Impact, sans-serif';
/** the museum plaque (original text) */
function paintPlaque() {
  const [c, g] = canvas(1024, 640); g.fillStyle = '#1f2a36'; g.fillRect(0, 0, 1024, 640); g.strokeStyle = '#c9a45a'; g.lineWidth = 10; g.strokeRect(18, 18, 988, 604);
  g.fillStyle = '#f2ead8'; g.textAlign = 'center'; g.font = `900 84px ${FONT}`; g.fillText('THE JET THAT', 512, 150); g.fillText('LANDED ITSELF', 512, 250);
  g.fillStyle = '#c9a45a'; g.fillRect(312, 290, 400, 6);
  g.fillStyle = '#e6e0d2'; g.font = '600 40px sans-serif';
  ['Montana  ·  2 February 1970', 'The pilot ejected from a flat spin.', 'The empty jet recovered and', 'belly-landed in a snowy field.'].forEach((t, i) => g.fillText(t, 512, 370 + i * 62));
  return tex(c);
}
/** banner over the hall (original) */
function paintBanner() {
  const [c, g] = canvas(1024, 256); g.fillStyle = '#26364a'; g.fillRect(0, 0, 1024, 256); g.fillStyle = '#f2ead8'; g.textAlign = 'center'; g.font = `900 110px ${FONT}`; g.fillText('HALL OF FLIGHT', 512, 168); return tex(c);
}

// ---------------- geometry builders
const GEO = {box: new THREE.BoxGeometry(1, 1, 1), sph: new THREE.SphereGeometry(1, 16, 12), cyl: new THREE.CylinderGeometry(1, 1, 1, 14), cone: new THREE.ConeGeometry(1, 1, 10),
  chute: new THREE.SphereGeometry(1, 32, 10, 0, Math.PI * 2, 0, 0.42 * Math.PI), plane: new THREE.PlaneGeometry(1, 1), disc: new THREE.CircleGeometry(1, 24),
  cyl3: new THREE.CylinderGeometry(1, 1, 1, 3).rotateY(Math.PI / 2)};   // triangular prism: apex at +x, base at x -0.5, z +-0.866
/** the snow field: one vertex every 4 m, macro colour (drifts, blue hollows, brighter crests) multiplies the detail map */
function snowField(size: number, step: number, tile: number, h?: (x: number, z: number) => number) {
  const n = Math.round(size / step), g = new THREE.PlaneGeometry(size, size, n, n).rotateX(-Math.PI / 2), pos = g.attributes.position as THREE.BufferAttribute, uv = g.attributes.uv as THREE.BufferAttribute, col: number[] = [];
  const r = R(21), waves = Array.from({length: 8}, (_, i) => ({kx: (r() - 0.5) * 0.1 / (1 + i * 0.5), kz: (r() - 0.5) * 0.1 / (1 + i * 0.5), p: r() * 7, a: 1 / (1 + i * 0.5)}));
  const nz = (x: number, z: number) => { let s = 0, k = 0; for (const w of waves) { s += w.a * Math.sin(w.kx * x + w.kz * z + w.p); k += w.a; } return s / k; };
  const blue = new THREE.Color('#d2dcea'), c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i); uv.setXY(i, x / tile, z / tile); if (h) pos.setY(i, h(x, z));
    const v = nz(x, z), v2 = nz(x * 3.1, z * 3.1); c.setRGB(1, 1, 1).lerp(blue, Math.max(0, -v) * 0.55).multiplyScalar(1 + 0.04 * v2); col.push(c.r, c.g, c.b); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
/** instanced boxes / cones from a list of [x, y, z, sx, sy, sz, ry] */
const Inst: React.FC<{g: THREE.BufferGeometry; m: THREE.Material; list: number[][]; sh?: boolean}> = ({g, m, list, sh = true}) => {
  const mesh = useMemo(() => { const im = new THREE.InstancedMesh(g, m, list.length), o = new THREE.Object3D();
    list.forEach((l, i) => { o.position.set(l[0], l[1], l[2]); o.scale.set(l[3], l[4], l[5]); o.rotation.set(0, l[6] ?? 0, 0); o.updateMatrix(); im.setMatrixAt(i, o.matrix); });
    im.castShadow = sh; im.receiveShadow = true; return im; }, [g, m, list]);
  return <primitive object={mesh} />;
};
/** pine: three stacked cones + snow on the upper side of each tier */
const pineList = (pts: [number, number, number, number][]) => { const g: number[][] = [], s: number[][] = [], t: number[][] = [];
  for (const [x, y, z, h] of pts) { t.push([x, y + h * 0.12, z, h * 0.04, h * 0.24, h * 0.04]);
    for (let k = 0; k < 3; k++) { const yy = y + h * (0.22 + k * 0.24), r = h * (0.3 - k * 0.07), hh = h * (0.42 - k * 0.06); g.push([x, yy + hh / 2, z, r, hh, r, k]); s.push([x, yy + hh * 0.62, z, r * 0.72, hh * 0.5, r * 0.72, k]); } }
  return {g, s, t}; };

// ---------------- materials
export const useWorldMats = () => useMemo(() => {
  const T = (f: () => THREE.Texture, color: string, extra: THREE.MeshToonMaterialParameters = {}) => hasDoc ? toon({map: f(), ...extra}) : toon({color, ...extra});
  return {
    snow: T(paintSnow, '#e6eaf0', {vertexColors: true}), road: T(paintRoad, '#c9ccd0'), floor: T(paintFloor, '#7a776f', {}, ), plaque: T(paintPlaque, '#1f2a36'), banner: T(paintBanner, '#26364a'),
    chute: hasDoc ? toon({map: paintChute(), side: THREE.DoubleSide}) : toon({color: '#e8762e', side: THREE.DoubleSide}),
    post: toon({color: '#4a3e34'}), wire: toon({color: '#55565c'}), barn: toon({color: '#9c3b30'}), barnD: toon({color: '#5e2420'}), trimW: toon({color: '#efeae0'}),
    house: toon({color: '#e4ded2'}), roofSnow: toon({color: '#f1f3f6'}), roofD: toon({color: '#5a4a44'}), win: toon({color: '#33435a'}), silo: toon({color: '#9aa4ae'}, 0.4),
    bark: toon({color: '#4b3d34'}), pine: toon({color: '#2f4a3c'}), pineSnow: toon({color: '#eef1f5'}), furrow: toon({color: '#c6d0de'}), berm: toon({color: '#f4f6f9'}),
    wall: toon({color: '#d9d4ca'}), wallD: toon({color: '#b9b2a6'}), ceil: toon({color: '#3a3f48'}), glassW: new THREE.MeshBasicMaterial({color: new THREE.Color(1.15, 1.2, 1.28)}),
    rope: toon({color: '#8c1f2a'}), visor: toon({color: '#1e2630'}, 0.8), brass: toon({color: '#c9a45a'}, 0.5), lines: new THREE.MeshBasicMaterial({color: '#6a6a70'}),
    sled: toon({color: '#c8342a'}, 0.4), sled2: toon({color: '#2c5d8a'}, 0.4), sledD: toon({color: '#26262c'}), shield: new THREE.MeshBasicMaterial({color: '#bcd4ea', transparent: true, opacity: 0.45, depthWrite: false}),
    flame: new THREE.MeshBasicMaterial({color: new THREE.Color(2.4, 1.3, 0.5), transparent: true, opacity: 0.9, depthWrite: false}),
    puff: [0.75, 0.5, 0.25].map((o) => toon({color: '#f4f6fa', transparent: true, opacity: o, depthWrite: false})),
    smoke: [0.6, 0.38, 0.18].map((o) => toon({color: '#b8bcc4', transparent: true, opacity: o, depthWrite: false})),
    flake: new THREE.MeshBasicMaterial({color: '#ffffff', transparent: true, opacity: 0.85, depthWrite: false}),
  };
}, []);
export type WM = ReturnType<typeof useWorldMats>;
const M: React.FC<{g?: THREE.BufferGeometry; m: THREE.Material; p?: V3; s?: V3 | number; r?: V3; sh?: boolean}> = ({g = GEO.box, m, p, s, r, sh = true}) =>
  <mesh geometry={g} material={m} position={p} scale={s as any} rotation={r} castShadow={sh} receiveShadow />;

// ---------------- FARM
/** a gable-roof building: walls w x h x d, roof slabs covered in snow */
const House: React.FC<{m: WM; p: V3; w: number; h: number; d: number; ry?: number; wall: THREE.Material; barn?: boolean}> = ({m, p, w, h, d, ry = 0, wall, barn}) => {
  const pitch = barn ? 0.72 : 0.6, half = d / 2 + 0.4, run = half / Math.cos(pitch), gx = Math.tan(pitch) * (d / 2) / 1.5;
  return (<group position={p} rotation={[0, ry, 0]}>
    <M m={wall} p={[0, h / 2, 0]} s={[w, h, d]} />
    {[1, -1].map((s) => <group key={s} position={[0, h + Math.tan(pitch) * half / 2, s * half / 2]} rotation={[s * pitch, 0, 0]}>
      <M m={m.roofD} p={[0, -0.12, 0]} s={[w + 0.8, 0.2, run]} /><M m={m.roofSnow} p={[0, 0.02, 0]} s={[w + 0.7, 0.14, run - 0.1]} /></group>)}
    {/* gable: a triangular prism (apex rotated up), base on the wall top, apex under the ridge */}
    <mesh geometry={GEO.cyl3} material={wall} position={[0, h + 0.5 * gx, 0]} rotation={[0, 0, Math.PI / 2]} scale={[gx, w - 0.02, (d / 2) / 0.866]} castShadow />
    {barn ? <><M m={m.barnD} p={[w / 2 + 0.03, h * 0.42, 0]} s={[0.06, h * 0.84, d * 0.42]} /><M m={m.trimW} p={[w / 2 + 0.07, h * 0.42, 0]} s={[0.04, 0.16, d * 0.42]} /></>
      : [-0.3, 0.3].map((k) => <M key={k} m={m.win} p={[w / 2 + 0.02, h * 0.55, k * d]} s={[0.05, h * 0.3, d * 0.16]} />)}
  </group>);
};
const BareTree: React.FC<{m: WM; p: V3; h: number; seed: number}> = ({m, p, h, seed}) => { const r = R(seed); return (<group position={p}>
  <M g={GEO.cyl} m={m.bark} p={[0, h * 0.3, 0]} s={[h * 0.035, h * 0.6, h * 0.035]} />
  {Array.from({length: 7}, (_, i) => { const a = r() * 6.3, t = 0.4 + r() * 0.5, l = h * (0.25 + r() * 0.25);
    return <mesh key={i} geometry={GEO.cyl} material={m.bark} position={[Math.cos(a) * l * 0.35, h * t + l * 0.35, Math.sin(a) * l * 0.35]} rotation={[Math.sin(a) * 0.8, 0, -Math.cos(a) * 0.8]} scale={[h * 0.012, l, h * 0.012]} castShadow />; })}
</group>); };
/** the field + its surroundings. `furrow` = [x0, x1] of the slide groove (or null) */
export const FarmSet: React.FC<{m: WM; furrow: [number, number] | null}> = ({m, furrow}) => {
  const d = useMemo(() => {
    const field = snowField(900, 4, 6);
    const posts: number[][] = [], wires: number[][] = [];
    for (const z of FARM.fences) { for (let x = -440; x <= 440; x += 3.6) posts.push([x, 0.42, z, 0.07, 0.84, 0.07]); for (const y of [0.32, 0.55, 0.78]) wires.push([0, y, z, 880, 0.012, 0.012]); }
    for (let z = -40; z <= 28; z += 3.6) posts.push([-150, 0.42, z, 0.07, 0.84, 0.07]); for (const y of [0.32, 0.55, 0.78]) wires.push([-150, y, -6, 0.012, 0.012, 68]);
    const poles: number[][] = []; for (let x = -440; x <= 440; x += 46) poles.push([x, 3.4, FARM.road + 5, 0.13, 6.8, 0.13]);
    const arms = poles.map((p) => [p[0], 6.4, p[2], 0.08, 0.08, 1.6]);
    const r = R(77), pts: [number, number, number, number][] = [];
    for (let i = 0; i < 46; i++) pts.push([FARM.house[0] - 40 + r() * 95, 0, FARM.house[2] - 30 - r() * 22, 7 + r() * 6]);       // windbreak behind the farmstead
    for (let i = 0; i < 70; i++) { const x = -420 + r() * 840, z = -170 - r() * 160; pts.push([x, 0, z, 8 + r() * 9]); }            // far tree line
    for (let i = 0; i < 40; i++) { const x = -420 + r() * 840, z = 95 + r() * 150; pts.push([x, 0, z, 7 + r() * 8]); }              // behind the road
    return {field, posts, wires, poles, arms, pines: pineList(pts)};
  }, []);
  const H = FARM.house;
  return (<group>
    <mesh geometry={d.field} material={m.snow} receiveShadow />
    <mesh geometry={GEO.plane} material={m.road} rotation={[-Math.PI / 2, 0, Math.PI / 2]} position={[0, 0.03, FARM.road]} scale={[6, 900, 1]} receiveShadow />
    <Inst g={GEO.box} m={m.post} list={d.posts} /><Inst g={GEO.box} m={m.wire} list={d.wires} sh={false} />
    <Inst g={GEO.cyl} m={m.post} list={d.poles} /><Inst g={GEO.box} m={m.post} list={d.arms} />
    <Inst g={GEO.cone} m={m.pine} list={d.pines.g} /><Inst g={GEO.cone} m={m.pineSnow} list={d.pines.s} /><Inst g={GEO.cyl} m={m.bark} list={d.pines.t} />
    <House m={m} p={[H[0], 0, H[2]]} w={14} h={6.4} d={9.5} ry={0.12} wall={m.barn} barn />
    <House m={m} p={[H[0] + 26, 0, H[2] + 4]} w={9} h={4.6} d={6.6} ry={0.08} wall={m.house} />
    <M g={GEO.cyl} m={m.silo} p={[H[0] - 12, 5.4, H[2] - 3]} s={[2.4, 10.8, 2.4]} /><M g={GEO.sph} m={m.roofSnow} p={[H[0] - 12, 10.8, H[2] - 3]} s={[2.45, 1.4, 2.45]} />
    {[[H[0] + 40, 0, H[2] + 14, 9, 3], [H[0] + 14, 0, H[2] + 20, 7, 4], [-30, 0, 60, 8, 5], [44, 0, 58, 7, 6], [120, 0, 62, 9, 8]].map((t, i) => <BareTree key={i} m={m} p={[t[0], t[1], t[2]]} h={t[3]} seed={t[4]} />)}
    {furrow && furrow[1] - furrow[0] > 0.5 && <group>
      <mesh geometry={GEO.plane} material={m.furrow} rotation={[-Math.PI / 2, 0, 0]} position={[(furrow[0] + furrow[1]) / 2, 0.02, 0]} scale={[furrow[1] - furrow[0], 2.0, 1]} receiveShadow />
      {[-1.25, 1.25].map((z) => <mesh key={z} geometry={GEO.cyl} material={m.berm} rotation={[0, 0, Math.PI / 2]} position={[(furrow[0] + furrow[1]) / 2, 0.02, z]} scale={[0.32, furrow[1] - furrow[0], 0.5]} receiveShadow castShadow />)}
    </group>}
  </group>);
};
export const farmSolids = (): Box[] => {
  const H = FARM.house, c = FARM.car;
  return [[H[0] - 7.5, H[0] + 7.5, 0, 11, H[2] - 5.5, H[2] + 5.5, 'barn'], [H[0] + 21, H[0] + 31, 0, 8, H[2] + 0.5, H[2] + 7.5, 'farmhouse'],
    [H[0] - 14.5, H[0] - 9.5, 0, 12, H[2] - 5.5, H[2] - 0.5, 'silo'], [c[0] - 2.3, c[0] + 2.3, 0, 1.66, c[2] - 1.0, c[2] + 1.0, 'sheriff car']];
};

// ---------------- MOUNTAIN clearing (local coordinates; set.tsx places it at Z.mtn)
const mtnH = (x: number, z: number) => { const r = Math.hypot(x, z), a = Math.atan2(z, x), k = Math.max(0, r - 48) / 300;
  return Math.pow(k, 1.5) * (120 + 50 * Math.sin(a * 3 + 1) + 25 * Math.sin(a * 7)) + (k > 0 ? 2.5 * Math.sin(x * 0.05) * Math.sin(z * 0.06) * Math.min(1, k * 8) : 0); };
export const MountainSet: React.FC<{m: WM}> = ({m}) => {
  const d = useMemo(() => {
    const ground = snowField(820, 4, 6, mtnH), r = R(91), pts: [number, number, number, number][] = [];
    for (let i = 0; i < 520; i++) { const a = r() * Math.PI * 2, rr = 52 + Math.pow(r(), 0.8) * 300, x = Math.cos(a) * rr, z = Math.sin(a) * rr;
      if (Math.sin(a * 5 + rr * 0.02) < -0.55) continue; pts.push([x, mtnH(x, z) - 0.2, z, 6 + r() * 8]); }
    return {ground, pines: pineList(pts)};
  }, []);
  return (<group>
    <mesh geometry={d.ground} material={m.snow} receiveShadow />
    <Inst g={GEO.cone} m={m.pine} list={d.pines.g} /><Inst g={GEO.cone} m={m.pineSnow} list={d.pines.s} /><Inst g={GEO.cyl} m={m.bark} list={d.pines.t} />
  </group>);
};

// ---------------- MUSEUM hall (local; jet on display at the local origin, nose to -x)
export const MUS = {w: 64, d: 34, h: 12, back: -16, plaque: [-7.5, 0, 6.5] as V3};
export const MuseumSet: React.FC<{m: WM}> = ({m}) => {
  const {w, d, h, back} = MUS, front = back + d;
  const posts: [number, number][] = []; for (let x = -8; x <= 6; x += 2.8) posts.push([x, 4.8], [x, -4.8]); for (const z of [-2, 2]) posts.push([-8, z], [6.0, z]);
  return (<group>
    <mesh geometry={GEO.plane} material={m.floor} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, back + (d + 16) / 2]} scale={[w, d + 16, 1]} receiveShadow />   {/* v2: runs 16 m past the open front, under the camera */}
    <M m={m.wall} p={[0, h / 2, back]} s={[w, h, 0.4]} sh={false} />
    {[-1, 1].map((s) => <M key={s} m={m.wall} p={[s * w / 2, h / 2, back + d / 2]} s={[0.4, h, d]} sh={false} />)}
    <M m={m.ceil} p={[0, h, back + d / 2]} s={[w, 0.3, d]} sh={false} />
    {Array.from({length: 7}, (_, i) => <M key={i} m={m.ceil} p={[-w / 2 + 4 + i * 9.3, h - 0.6, back + d / 2]} s={[0.35, 0.9, d]} sh={false} />)}
    {Array.from({length: 6}, (_, i) => <mesh key={i} geometry={GEO.plane} material={m.glassW} position={[-w / 2 + 6 + i * 10.4, 6.2, back + 0.22]} scale={[6.4, 7.6, 1]} />)}
    <mesh geometry={GEO.plane} material={m.banner} position={[0, 10.6, back + 0.25]} scale={[12, 3, 1]} />
    <M m={m.wallD} p={[0, 0.4, back + 0.3]} s={[w, 0.8, 0.2]} sh={false} />
    {posts.map(([x, z], i) => <group key={i}><M g={GEO.cyl} m={m.brass} p={[x, 0.45, z]} s={[0.05, 0.9, 0.05]} /><M g={GEO.cyl} m={m.brass} p={[x, 0.02, z]} s={[0.16, 0.04, 0.16]} /></group>)}
    {[4.8, -4.8].map((z) => <M key={z} m={m.rope} p={[-1.0, 0.82, z]} s={[14, 0.04, 0.04]} />)}
    {[-8, 6].map((x) => <M key={x} m={m.rope} p={[x, 0.82, 0]} s={[0.04, 0.04, 9.6]} />)}
    <group position={MUS.plaque} rotation={[0, 0.35, 0]}>
      <M g={GEO.cyl} m={m.brass} p={[0, 0.5, 0]} s={[0.05, 1.0, 0.05]} />
      <mesh geometry={GEO.plane} material={m.plaque} position={[0, 1.08, 0.02]} rotation={[-0.45, 0, 0]} scale={[1.1, 0.69, 1]} />
    </group>
    {front && null}
  </group>);
};
export const museumSolids = (o: V3): Box[] => [[o[0] + MUS.plaque[0] - 0.08, o[0] + MUS.plaque[0] + 0.08, 0, 0.9, o[2] + MUS.plaque[2] - 0.08, o[2] + MUS.plaque[2] + 0.08, 'plaque post']];

// ---------------- story props
/** pilot figure for outside the jet (body frame: feet at y 0, facing +x): `hang` arms up to the risers, `wave` 0..1, `sit` seated */
export const PilotFig: React.FC<{m: WM; j: JetMats; p: V3; ry?: number; hang?: number; wave?: number; sit?: boolean; f: number}> = ({m, j, p, ry = 0, hang = 0, wave = 0, sit, f}) => {
  const sw = Math.sin(f * 0.45) * 0.4 * wave, legA = sit ? Math.PI / 2 : 0.08 * Math.sin(f * 0.1) * hang;
  return (<group position={p} rotation={[0, ry, 0]}>
    {[-0.085, 0.085].map((z) => <group key={z} position={[0, 0.66, z]} rotation={[0, 0, legA]}>
      <M g={GEO.cyl} m={j.suit} p={[0, -0.17, 0]} s={[0.062, 0.34, 0.062]} /><M g={GEO.cyl} m={j.suit} p={[0, -0.46, 0]} s={[0.052, 0.3, 0.052]} />
      <M m={j.glove} p={[0.04, -0.62, 0]} s={[0.15, 0.07, 0.08]} /></group>)}
    <M g={GEO.cyl} m={j.suit} p={[0, 0.88, 0]} s={[0.15, 0.46, 0.12]} /><M g={GEO.sph} m={j.suit} p={[0, 1.1, 0]} s={[0.15, 0.07, 0.12]} />
    <M m={j.glove} p={[0, 0.7, 0]} s={[0.25, 0.05, 0.2]} sh={false} />{[-0.07, 0.07].map((z) => <M key={z} m={j.glove} p={[0.0, 0.92, z]} s={[0.25, 0.4, 0.035]} sh={false} />)}
    <M g={GEO.cyl} m={j.suit} p={[0, 1.16, 0]} s={[0.04, 0.05, 0.04]} />
    <group position={[0, 1.27, 0]}><M g={GEO.sph} m={j.helmet} s={[0.105, 0.11, 0.1]} /><M g={GEO.sph} m={j.stripe} p={[0, 0.005, 0]} s={[0.107, 0.112, 0.025]} sh={false} />
      <M g={GEO.sph} m={m.visor} p={[0.05, 0.0, 0]} s={[0.065, 0.06, 0.085]} sh={false} /></group>
    {[-1, 1].map((s) => { const up = s > 0 ? Math.max(hang, wave) : hang, a = s * (0.2 + 2.65 * up) + (s > 0 ? sw : 0);
      return <group key={s} position={[0, 1.08, s * 0.16]} rotation={[a, 0, 0]}><M g={GEO.cyl} m={j.suit} p={[0, -0.2, 0]} s={[0.045, 0.4, 0.045]} /><M g={GEO.sph} m={j.glove} p={[0, -0.42, 0]} s={0.05} /></group>; })}
  </group>);
};
/** round parachute: canopy top at local y 0, harness point `drop` m below; open 0..1 (bloom), collapse 0..1 (lying on the snow) */
export const Parachute: React.FC<{m: WM; p: V3; open?: number; collapse?: number; drop?: number; tilt?: number}> = ({m, p, open = 1, collapse = 0, drop = 5.2, tilt = 0}) => {
  const o = smooth(open), cR = 2.8 * (0.25 + 0.75 * o), cH = 1.7 * (0.5 + 0.5 * o) * (1 - 0.92 * smooth(collapse));
  return (<group position={p} rotation={[tilt, 0, tilt * 0.6]}>
    <mesh geometry={GEO.chute} material={m.chute} position={[0, -cH, 0]} scale={[cR, cH * 1.7, cR]} castShadow />
    {collapse < 0.5 && Array.from({length: 12}, (_, i) => { const a = (i / 12) * Math.PI * 2, top = new THREE.Vector3(Math.cos(a) * cR * 0.98, -cH * 0.6, Math.sin(a) * cR * 0.98), bot = new THREE.Vector3(0, -drop, 0);
      const mid = top.clone().add(bot).multiplyScalar(0.5), len = top.distanceTo(bot), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), top.clone().sub(bot).normalize());
      return <mesh key={i} geometry={GEO.cyl} material={m.lines} position={mid.toArray()} quaternion={q} scale={[0.012, len, 0.012]} />; })}
  </group>);
};
/** ejection seat with its rocket: `burn` 0..1 flame */
export const EjectSeat: React.FC<{m: WM; j: JetMats; p: V3; rot: V3; burn: number; f: number}> = ({m, j, p, rot, burn, f}) => (<group position={p} rotation={rot}>
  <M m={j.seat} p={[0, 0.3, 0]} s={[0.5, 0.12, 0.5]} /><M m={j.seat} p={[0.24, 0.72, 0]} s={[0.1, 0.9, 0.5]} /><M m={j.seatY} p={[0.2, 1.16, 0]} s={[0.06, 0.05, 0.24]} sh={false} />
  {burn > 0.02 && <mesh geometry={GEO.cone} material={m.flame} position={[0.1, -0.35 - 0.4 * burn, 0]} rotation={[Math.PI, 0, 0]} scale={[0.16 * (1 + 0.15 * Math.sin(f * 2.1)), 1.3 * burn, 0.16]} />}
</group>);
/** snowmobile (original): hull, hood, windshield, seat, skis, track; faces +x */
export const Snowmobile: React.FC<{m: WM; p: V3; ry?: number; col?: 1 | 2}> = ({m, p, ry = 0, col = 1}) => {
  const c = col === 1 ? m.sled : m.sled2;
  return (<group position={p} rotation={[0, ry, 0]}>
    <M m={c} p={[0.15, 0.42, 0]} s={[1.5, 0.34, 0.62]} /><M m={c} p={[0.98, 0.42, 0]} s={[0.5, 0.26, 0.56]} r={[0, 0, -0.35]} />
    <mesh geometry={GEO.plane} material={m.shield} position={[0.62, 0.78, 0]} rotation={[0, -Math.PI / 2, 0.5]} scale={[0.5, 0.34, 1]} />
    <M m={m.sledD} p={[-0.35, 0.66, 0]} s={[0.9, 0.14, 0.4]} /><M m={m.sledD} p={[-0.3, 0.18, 0]} s={[1.3, 0.3, 0.42]} />
    {[-0.3, 0.3].map((z) => <group key={z}><M m={m.sledD} p={[1.0, 0.04, z]} s={[0.9, 0.04, 0.09]} /><M m={m.sledD} p={[0.95, 0.2, z]} s={[0.05, 0.32, 0.05]} /></group>)}
  </group>);
};
/** generic puff particles: list of [x, y, z, size, opacityLevel 0..2, squashY] */
export const Puffs: React.FC<{mats: THREE.Material[]; list: number[][]}> = ({mats, list}) => <>{list.map((q, i) =>
  <mesh key={i} geometry={GEO.sph} material={mats[Math.min(2, Math.max(0, q[4] | 0))]} position={[q[0], q[1], q[2]]} scale={[q[3], q[3] * (q[5] ?? 1), q[3]]} />)}</>;
/** light flurries in a 24 m box around the camera, falling 0.9 m/s with sway (deterministic per frame) */
export const Flakes: React.FC<{m: WM; cam: THREE.Vector3; f: number; n?: number}> = ({m, cam, f, n = 240}) => {
  const seeds = useMemo(() => { const r = R(5); return Array.from({length: n}, () => [r(), r(), r(), r()]); }, [n]), t = f / 30, B = 24;
  const wrapC = (v: number, c: number) => c + ((((v - c) % B) + B * 1.5) % B) - B / 2;
  return <>{seeds.map((s, i) => { const x = wrapC(s[0] * B * 40 + Math.sin(t * 0.8 + s[3] * 6) * 0.6, cam.x), y = wrapC(s[1] * B * 40 - t * (0.7 + 0.4 * s[2]), cam.y), z = wrapC(s[2] * B * 40 + 0.3 * t, cam.z);
    return <mesh key={i} geometry={GEO.sph} material={m.flake} position={[x, Math.max(0.05, y), z]} scale={0.022 + 0.018 * s[3]} />; })}</>;
};
export {GEO, R};
