// ENGINE kit "saloon" (video 02, 1879 Dayton): saloon interior + street front, the NCR front, a steamship deck and engine
// room with the propeller-turn counter, the inventor's workshop, and the hero prop: Ritty's Incorruptible Cashier.
// Same style as the grocery kit: flat toon materials (look.ts), procedural canvas textures, dark ink outlines from the ink pass.
// World layout (no two sets overlap, all clear of the downtown solids):
//   saloon interior  x -4..4,   z -10..4   (front wall / street facade at z 4.12, the old grocery slot)
//   workshop         x 9.6..14.4, z -14.6..-9.4       engine room  x -14.4..-9.6, z -14.6..-9.4
//   ship deck        x -17..-5,  z 9..15  (rendered instead of the town; deck floor at y = 0)
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon as toon} from '../../look/look';
import {drawWood, drawWallpaper, drawBrick, drawMatcap, drawTin, drawPlaque, drawClock, drawCalendar, drawBulb, drawCoin, drawInterior, drawDay, drawPegboard, INK} from '../../look/draw';
import {pop, ease, type V3} from '../../core/clock';

const FONT = '"Archivo Black", Impact, sans-serif';
const hasDoc = typeof document !== 'undefined';
const canvas = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
const tex = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };

// ---------- painters ----------
/** the Cashier's big customer dial: cream face, 0-95 cents around the rim, brass ring */
function paintCashDial() {
  const [c, g] = canvas(256, 256); g.beginPath(); g.arc(128, 128, 122, 0, 7); g.fillStyle = '#fbf3e0'; g.fill(); g.lineWidth = 12; g.strokeStyle = '#b8864e'; g.stroke();
  g.beginPath(); g.arc(128, 128, 112, 0, 7); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
  g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 19px ${FONT}`;
  for (let i = 0; i < 20; i++) { const a = (i / 20) * Math.PI * 2; g.fillText(String(i * 5), 128 + Math.sin(a) * 90, 128 - Math.cos(a) * 90);
    g.beginPath(); g.moveTo(128 + Math.sin(a) * 104, 128 - Math.cos(a) * 104); g.lineTo(128 + Math.sin(a) * 112, 128 - Math.cos(a) * 112); g.lineWidth = 3; g.stroke(); }
  g.font = `900 15px ${FONT}`; g.fillStyle = '#b2391f'; g.fillText('CENTS', 128, 96);
  return tex(c);
}
/** pop-up amount tabs (atlas of 5): 5¢ 10¢ 25¢ 50¢ $1 */
const TABS = ['5¢', '10¢', '25¢', '50¢', '$1'];
function paintTabs() {
  const [c, g] = canvas(640, 128); TABS.forEach((t, i) => { const x = i * 128; g.fillStyle = '#fbf3e0'; g.fillRect(x, 0, 128, 128); g.lineWidth = 10; g.strokeStyle = INK; g.strokeRect(x + 5, 5, 118, 118);
    g.fillStyle = '#b2391f'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 ${t.length > 2 ? 52 : 64}px ${FONT}`; g.fillText(t, x + 64, 68); });
  return tex(c);
}
/** the engine-room counter: iron face with a needle dial and a 5-digit drum window (redrawn when the count changes) */
function paintCounter(n: number, c0?: HTMLCanvasElement) {
  const c = c0 ?? canvas(256, 256)[0], g = c.getContext('2d')!; g.clearRect(0, 0, 256, 256);
  g.fillStyle = '#2e3a44'; g.fillRect(0, 0, 256, 256); g.lineWidth = 12; g.strokeStyle = '#b8864e'; g.strokeRect(6, 6, 244, 244);
  g.beginPath(); g.arc(128, 104, 70, 0, 7); g.fillStyle = '#fbf3e0'; g.fill(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
  g.fillStyle = INK; for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; g.save(); g.translate(128 + Math.sin(a) * 56, 104 - Math.cos(a) * 56); g.fillRect(-3, -6, 6, 12); g.restore(); }
  g.font = `900 14px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('REVOLUTIONS', 128, 140);
  g.fillStyle = '#16161c'; g.fillRect(40, 186, 176, 48); const s = String(Math.floor(n) % 100000).padStart(5, '0');
  for (let i = 0; i < 5; i++) { g.fillStyle = '#fbf3e0'; g.fillRect(46 + i * 34, 191, 30, 38); g.fillStyle = INK; g.font = `900 30px ${FONT}`; g.fillText(s[i], 61 + i * 34, 212); }
  return c;
}
function paintSea() {
  const [c, g] = canvas(512, 512); g.fillStyle = '#2f6f86'; g.fillRect(0, 0, 512, 512); let k = 7; const r = () => ((k = (k * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 260; i++) { const x = r() * 512, y = r() * 512, w = 14 + r() * 40; g.strokeStyle = r() > 0.5 ? 'rgba(220,240,240,.55)' : 'rgba(20,50,70,.35)'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + w / 2, y - 6, x + w, y); g.stroke(); }
  const t = tex(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(30, 30); return t;
}
function paintSeaSky() {
  const [c, g] = canvas(64, 512), gr = g.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#6f8fd0'); gr.addColorStop(0.45, '#e8b0a0'); gr.addColorStop(0.62, '#f8cf8a'); gr.addColorStop(0.7, '#f2a860'); gr.addColorStop(1, '#f2a860');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 512); return tex(c);
}
/** a shop window full of brass registers (NCR show room) */
function paintShowroom() {
  const [c, g] = canvas(512, 384); g.fillStyle = '#3a2a22'; g.fillRect(0, 0, 512, 384); const gr = g.createRadialGradient(256, 180, 20, 256, 180, 300); gr.addColorStop(0, 'rgba(255,210,140,.75)'); gr.addColorStop(1, 'rgba(255,210,140,0)'); g.fillStyle = gr; g.fillRect(0, 0, 512, 384);
  for (let row = 0; row < 2; row++) for (let i = 0; i < 4; i++) { const x = 40 + i * 116, y = 70 + row * 150;
    g.fillStyle = '#7a3b22'; g.fillRect(x, y + 70, 90, 40); g.fillStyle = '#d9a84a'; g.fillRect(x + 8, y + 10, 74, 62); g.beginPath(); g.arc(x + 45, y + 40, 22, 0, 7); g.fillStyle = '#fbf3e0'; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); g.strokeRect(x + 8, y + 10, 74, 62); g.strokeRect(x, y + 70, 90, 40);
    g.fillStyle = '#5a3a1a'; g.fillRect(x - 6, y + 110, 102, 10); }
  return tex(c);
}

// ---------- materials ----------
export const useSaloonMats = () => useMemo(() => {
  const wd = (c: string, o: any = {}, rx = 1, ry = 1) => { const t = drawWood(c, o); t.repeat.set(rx, ry); return toon({map: t}); };
  const plq = (l: [string, number, string?][], o: any = {}) => toon({map: drawPlaque(l, o), emissive: '#3a2410'});
  const mc = (k: 'chrome' | 'brass') => new THREE.MeshMatcapMaterial({matcap: drawMatcap(k)});
  const wp = drawWallpaper(1.333); wp.repeat.set(5, 1); const wpS = drawWallpaper(2); wpS.repeat.set(8, 1);
  const floor = drawWood('#9a6a3e', {planks: 6, seed: 31}); floor.repeat.set(3, 6);
  const tin = drawTin(); tin.repeat.set(8, 14);
  const brick = drawBrick('#8a3a24', '#c8b490'); brick.repeat.set(8.2, 8);
  const ship = drawWood('#c9a26a', {planks: 8, seed: 41}); ship.repeat.set(4, 2);
  const wall = drawWood('#8a6a48', {planks: 6, vertical: true, seed: 17}); wall.repeat.set(3, 1);
  const peg = drawPegboard();
  const cvs = hasDoc ? paintCounter(0) : null as any, counterT = hasDoc ? tex(cvs) : null as any;
  return {
    floor: toon({map: floor}), wall: toon({map: wp}), wallS: toon({map: wpS}), tin: toon({map: tin}), roof: toon({color: '#4a4650'}),
    bar: wd('#6e3420', {planks: 3, seed: 21}), barTop: toon({color: '#3e1e12'}), barP: wd('#8d4a2a', {planks: 2, seed: 22}), wood: wd('#a86f3e', {planks: 4, seed: 1}), woodD: wd('#5e3020', {planks: 3, seed: 2}),
    brass: mc('brass'), chrome: mc('chrome'), iron: toon({color: '#2e2a33'}), cream: toon({color: '#f4ecd2'}), red: toon({color: '#c8432a'}), green: toon({color: '#2e5a4a'}), teal: toon({color: '#2f6f73'}),
    mirror: new THREE.MeshBasicMaterial({color: new THREE.Color(0.72, 0.78, 0.8)}),
    bottles: ['#5a7a3a', '#7a3b22', '#c98a2a', '#3f6a4a', '#8a2a2a', '#d9b060'].map((c) => toon({color: c})),
    lamp: new THREE.MeshBasicMaterial({color: new THREE.Color(1.9, 1.5, 0.9)}),
    glassNight: new THREE.MeshBasicMaterial({color: new THREE.Color(0.32, 0.38, 0.62)}), glassWarm: new THREE.MeshBasicMaterial({map: drawInterior(), color: new THREE.Color(1.15, 1.0, 0.8)}),
    glassDay: new THREE.MeshBasicMaterial({map: drawDay(), color: new THREE.Color(1.2, 1.15, 1.05)}),
    facade: toon({map: brick}), trim: toon({color: '#f2e3c0'}), stone: toon({color: '#d8cdb4'}), stoneD: toon({color: '#b8ad98'}),
    sign: plq([["RITTY'S", 2.2, '#f6e7b4'], ['SALOON  ·  DAYTON, OHIO', 0.8, '#e9b64a']], {w: 1024, h: 300, bg: '#5a2418', border: '#e9b64a', inner: '#f6e7b4', rivets: true}),
    signIn: plq([["RITTY'S", 2, '#f6e7b4'], ['FINE WHISKEY  ·  COLD BEER', 0.7, '#e9b64a']], {w: 1024, h: 300, bg: '#27493f', border: '#e9b64a', rivets: true}),
    dayton: plq([['DAYTON', 1, '#f2e3c0'], ['OHIO', 1, '#e9b64a']], {w: 512, h: 384, bg: '#2f6f73', border: '#f2e3c0'}),
    ncr: plq([['THE NATIONAL', 1, '#f6e7b4'], ['CASH REGISTER CO.', 1.3, '#e9b64a']], {w: 1024, h: 340, bg: '#1f2a3a', border: '#e9b64a', inner: '#f6e7b4', rivets: true}),
    plate: plq([["RITTY'S", 1, '#3a2410'], ['INCORRUPTIBLE', 1.1, '#3a2410'], ['CASHIER', 1.1, '#3a2410']], {w: 512, h: 256, bg: '#e9c46a', border: '#3a2410'}),
    showroom: new THREE.MeshBasicMaterial({map: hasDoc ? paintShowroom() : null, color: new THREE.Color(1.1, 1.0, 0.9)}),
    clock: toon({map: drawClock()}), cal: [1, 2, 3].map((d) => toon({map: drawCalendar(d)})),
    cashDial: toon({map: hasDoc ? paintCashDial() : null}), tabs: hasDoc ? paintTabs() : null as any, counterT, counterC: cvs, counterN: {v: -1},
    bulb: new THREE.MeshBasicMaterial({map: drawBulb(), transparent: true, alphaTest: 0.3, side: THREE.DoubleSide}),
    coin: new THREE.MeshBasicMaterial({map: drawCoin(), transparent: true, alphaTest: 0.5, side: THREE.DoubleSide}),
    paper: toon({color: '#fbf3e0', side: THREE.DoubleSide}), smoke: new THREE.MeshBasicMaterial({color: '#d8d0c8', transparent: true, opacity: 0.75, depthWrite: false}),
    deck: toon({map: ship}), hull: toon({color: '#1f2a3a'}), hullR: toon({color: '#b2391f'}), stack: toon({color: '#c8432a'}), white: toon({color: '#f4f0e6'}),
    sea: new THREE.MeshBasicMaterial({map: hasDoc ? paintSea() : null, fog: false}), seaSky: new THREE.MeshBasicMaterial({map: hasDoc ? paintSeaSky() : null, side: THREE.BackSide, fog: false}),
    shipWall: toon({color: '#4a5a66'}), pipe: toon({color: '#8a6a48'}), boiler: toon({color: '#3a3a46'}), glow: new THREE.MeshBasicMaterial({color: new THREE.Color(2.2, 1.0, 0.4)}),
    workWall: toon({map: wall}), peg: toon({map: peg}), felt: toon({color: '#2f5a3a'}),
  };
}, []);
export type SaloonMats = ReturnType<typeof useSaloonMats>;

// ---------- primitives ----------
const box = new THREE.BoxGeometry(1, 1, 1), cyl = new THREE.CylinderGeometry(1, 1, 1, 16), plane = new THREE.PlaneGeometry(1, 1), circ = new THREE.CircleGeometry(1, 32), sph = new THREE.SphereGeometry(1, 14, 10);
const cone = new THREE.CylinderGeometry(0.3, 1, 1, 18, 1, true), dome = new THREE.SphereGeometry(1, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2);
const M: React.FC<{g?: THREE.BufferGeometry; m: THREE.Material; p: V3; s: V3 | number; r?: V3; sh?: boolean; rc?: boolean}> = ({g = box, m, p, s, r, sh = true, rc = true}) =>
  <mesh geometry={g} material={m} position={p} scale={s as any} rotation={r} castShadow={sh} receiveShadow={rc} />;
const Tb: React.FC<{a: V3; b: V3; r?: number; m: THREE.Material}> = ({a, b, r = 0.012, m}) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), len = d.length(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return <mesh geometry={cyl} material={m} position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} quaternion={q} scale={[r, len, r]} castShadow />;
};
const Pendant: React.FC<{m: SaloonMats; p: V3}> = ({m, p}) => (
  <group position={p}>
    <M m={m.iron} g={cyl} p={[0, 0.35, 0]} s={[0.008, 0.7, 0.008]} sh={false} rc={false} />
    <M m={m.green} g={cone} p={[0, 0.1, 0]} s={[0.42, 0.2, 0.42]} sh={false} rc={false} />
    <M m={m.lamp} g={sph} p={[0, -0.03, 0]} s={0.075} sh={false} rc={false} />
  </group>
);
const Win: React.FC<{m: SaloonMats; p: V3; ry?: number; w: number; h: number; glass: THREE.Material; frame?: THREE.Material}> = ({m, p, ry = 0, w, h, glass, frame}) => {
  const fm = frame ?? m.trim, t = 0.08;
  return (<group position={p} rotation={[0, ry, 0]}>
    <M m={glass} g={plane} p={[0, 0, 0.005]} s={[w, h, 1]} sh={false} rc={false} />
    <M m={fm} p={[0, h / 2 + t / 2, 0.04]} s={[w + 2 * t, t, 0.09]} /><M m={fm} p={[0, -h / 2 - t / 2, 0.04]} s={[w + 2 * t, t, 0.09]} />
    <M m={fm} p={[-w / 2 - t / 2, 0, 0.04]} s={[t, h, 0.09]} /><M m={fm} p={[w / 2 + t / 2, 0, 0.04]} s={[t, h, 0.09]} />
    <M m={fm} p={[0, 0, 0.03]} s={[0.035, h, 0.05]} sh={false} /><M m={fm} p={[0, 0, 0.03]} s={[w, 0.035, 0.05]} sh={false} />
  </group>);
};
const Table: React.FC<{m: SaloonMats; p: V3}> = ({m, p}) => (
  <group position={p}>
    <M m={m.wood} g={cyl} p={[0, 0.58, 0]} s={[0.5, 0.05, 0.5]} /><M m={m.woodD} g={cyl} p={[0, 0.29, 0]} s={[0.06, 0.56, 0.06]} /><M m={m.woodD} g={cyl} p={[0, 0.03, 0]} s={[0.28, 0.05, 0.28]} />
    <M m={m.bottles[2]} g={cyl} p={[0.12, 0.7, 0.05]} s={[0.035, 0.18, 0.035]} /><M m={m.cream} g={cyl} p={[-0.15, 0.65, -0.08]} s={[0.04, 0.09, 0.04]} />
  </group>
);
export const Chair: React.FC<{m: SaloonMats; p: V3; ry?: number}> = ({m, p, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <M m={m.wood} p={[0, 0.46, 0]} s={[0.42, 0.05, 0.42]} />{[[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]].map(([x, z], i) => <M key={i} m={m.woodD} p={[x, 0.22, z]} s={[0.04, 0.44, 0.04]} />)}
    <M m={m.woodD} p={[0, 0.75, -0.19]} s={[0.42, 0.5, 0.04]} />
  </group>
);

// ---------- the hero prop: Ritty's Incorruptible Cashier ----------
/** cash state: key = index of the key held down (-1 none), k = press depth 0..1, amt = dial position in cents, tab = index of the shown amount tab (-1 none), tabK = pop 0..1, ring = bell shake 0..1 */
export type CashP = {p: V3; ry?: number; sc?: number; key?: number; k?: number; amt?: number; tab?: number; tabK?: number; ring?: number};
export const Cashier: React.FC<{m: SaloonMats; c: CashP}> = ({m, c}) => {
  const tabs = useMemo(() => TABS.map((_, i) => { const t = m.tabs.clone(); t.repeat.set(0.2, 1); t.offset.set(i * 0.2, 0); t.needsUpdate = true; return new THREE.MeshBasicMaterial({map: t}); }), [m]);
  const ang = -((c.amt ?? 0) / 100) * Math.PI * 2, ring = c.ring ?? 0;
  return (
    <group position={c.p} rotation={[0, c.ry ?? 0, 0]} scale={c.sc ?? 1}>
      {/* wooden cabinet + drawerless base */}
      <M m={m.bar} p={[0, 0.09, 0]} s={[0.56, 0.18, 0.38]} /><M m={m.barTop} p={[0, 0.185, 0]} s={[0.6, 0.02, 0.42]} />
      {/* key bank: a sloped brass deck with 5 keys (5c .. $1) */}
      <M m={m.brass} p={[0, 0.24, 0.1]} s={[0.54, 0.08, 0.2]} r={[-0.35, 0, 0]} />
      {[0, 1, 2, 3, 4].map((i) => { const dn = c.key === i ? 0.035 * (c.k ?? 0) : 0, x = -0.2 + i * 0.1;
        return <group key={i} position={[x, 0.29 - dn, 0.15]}><M m={m.iron} g={cyl} p={[0, 0, 0]} s={[0.008, 0.07, 0.008]} sh={false} /><M m={m.cream} g={cyl} p={[0, 0.04, 0]} s={[0.032, 0.018, 0.032]} /><M m={m.iron} g={cyl} p={[0, 0.03, 0]} s={[0.035, 0.006, 0.035]} sh={false} /></group>; })}
      {/* brass tower with the big customer dial */}
      <M m={m.brass} p={[0, 0.48, -0.05]} s={[0.46, 0.44, 0.22]} />
      <M m={m.brass} g={cyl} p={[0, 0.5, 0.065]} s={[0.2, 0.02, 0.2]} r={[Math.PI / 2, 0, 0]} />
      <M m={m.cashDial} g={circ} p={[0, 0.5, 0.077]} s={[0.18, 0.18, 1]} sh={false} />
      <group position={[0, 0.5, 0.082]} rotation={[0, 0, ang]}><M m={m.red} p={[0, 0.07, 0]} s={[0.014, 0.15, 0.004]} sh={false} /></group>
      <M m={m.iron} g={circ} p={[0, 0.5, 0.086]} s={[0.018, 0.018, 1]} sh={false} />
      {/* name plate */}
      <M m={m.plate} p={[0, 0.09, 0.196]} s={[0.4, 0.12, 0.012]} sh={false} />
      {/* crown, pop-up tab window and bell */}
      <M m={m.brass} p={[0, 0.72, -0.05]} s={[0.5, 0.04, 0.26]} /><M m={m.iron} p={[0, 0.8, -0.05]} s={[0.3, 0.12, 0.12]} />
      {(c.tab ?? -1) >= 0 && <mesh geometry={plane} material={tabs[c.tab!]} position={[0, 0.8 + 0.12 * ease(c.tabK ?? 1), 0.012]} scale={[0.16 * pop(c.tabK ?? 1), 0.12 * pop(c.tabK ?? 1), 1]} />}
      <group position={[0.18, 0.76, -0.05]} rotation={[0, 0, Math.sin(ring * 40) * 0.35 * ring]}><M m={m.brass} g={dome} p={[0, 0.0, 0]} s={0.06} /><M m={m.iron} g={sph} p={[0, 0.07, 0]} s={0.012} /></group>
      <M m={m.brass} g={sph} p={[-0.18, 0.78, -0.05]} s={0.035} />
      {/* side crank */}
      <Tb a={[0.23, 0.4, -0.05]} b={[0.32, 0.4, -0.05]} r={0.012} m={m.brass} /><M m={m.red} g={sph} p={[0.33, 0.4, -0.05]} s={0.025} />
    </group>
  );
};
/** the cigar box till that came up short */
const CigarBox: React.FC<{m: SaloonMats; p: V3; open?: number}> = ({m, p, open = 1}) => (
  <group position={p}>
    <M m={m.red} p={[0, 0.05, 0]} s={[0.3, 0.1, 0.2]} /><M m={m.cream} p={[0, 0.101, 0]} s={[0.26, 0.005, 0.16]} sh={false} />
    <group position={[0, 0.1, -0.1]} rotation={[-1.9 * open, 0, 0]}><M m={m.red} p={[0, 0, 0.1]} s={[0.3, 0.015, 0.2]} /></group>
    {[[-0.05, 0.04], [0.06, -0.03], [0.0, 0.01]].map(([x, z], i) => <mesh key={i} geometry={plane} material={m.coin} position={[x, 0.106 + i * 0.003, z]} rotation={[-Math.PI / 2, 0, i]} scale={0.06} />)}
  </group>
);

// ---------- saloon interior ----------
export type SaloonS = {chairs?: [number, number, number][]; cigar?: boolean; cash?: CashP | null; cal?: number; coin?: V3 | null; bulb?: {p: V3; k: number} | null; papers?: V3 | null};
export const Saloon: React.FC<{m: SaloonMats; s: SaloonS}> = ({m, s}) => {
  const pend: V3[] = [[0, 2.95, -10 + 0.0], [0, 2.95, -6], [0, 2.95, -2], [0, 2.95, 1.5]];
  return (
    <group>
      {/* shell */}
      <M m={m.floor} g={plane} p={[0, 0, -3]} s={[8, 14, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
      <M m={m.wall} p={[0, 1.8, -10]} s={[8, 3.6, 0.1]} />
      <M m={m.wallS} p={[-4, 1.8, -3]} s={[0.1, 3.6, 14]} /><M m={m.wallS} p={[4, 1.8, -3]} s={[0.1, 3.6, 14]} />
      <M m={m.wall} p={[-2.6, 1.8, 4]} s={[2.8, 3.6, 0.1]} /><M m={m.wall} p={[2.6, 1.8, 4]} s={[2.8, 3.6, 0.1]} /><M m={m.wall} p={[0, 3.1, 4]} s={[2.4, 1.0, 0.1]} />
      <M m={m.tin} g={plane} p={[0, 3.6, -3]} s={[8, 14, 1]} r={[Math.PI / 2, 0, 0]} sh={false} rc={false} />
      {[-9, -6, -3, 0, 3].map((z) => <M key={z} m={m.woodD} p={[0, 3.5, z]} s={[8, 0.2, 0.26]} sh={false} rc={false} />)}
      <M m={m.roof} p={[0, 3.72, -3]} s={[8.2, 0.2, 14.4]} sh={false} />
      {pend.map((p, i) => <Pendant key={i} m={m} p={p} />)}
      <M m={m.woodD} p={[-3.95, 0.07, -3]} s={[0.1, 0.14, 14]} sh={false} /><M m={m.woodD} p={[3.95, 0.07, -3]} s={[0.1, 0.14, 14]} sh={false} />
      {/* night windows in the side walls, warm glass in the front */}
      <Win m={m} p={[-3.93, 1.75, -2.0]} ry={Math.PI / 2} w={1.3} h={1.3} glass={m.glassNight} /><Win m={m} p={[3.93, 1.75, -1.0]} ry={-Math.PI / 2} w={1.3} h={1.3} glass={m.glassNight} />
      <Win m={m} p={[-2.4, 1.5, 3.94]} ry={Math.PI} w={2.0} h={1.5} glass={m.glassNight} /><Win m={m} p={[2.4, 1.5, 3.94]} ry={Math.PI} w={2.0} h={1.5} glass={m.glassNight} />
      {/* back bar: cabinet, mirror, bottle shelves, sign */}
      <M m={m.bar} p={[0, 0.37, -9.7]} s={[7.0, 0.74, 0.5]} /><M m={m.barTop} p={[0, 0.76, -9.68]} s={[7.1, 0.05, 0.56]} />
      <M m={m.mirror} g={plane} p={[0, 1.55, -9.94]} s={[4.2, 1.3, 1]} sh={false} rc={false} />
      {[-3.3, -2.15, 2.15, 3.3].map((x) => <M key={x} m={m.woodD} p={[x, 1.85, -9.88]} s={[0.14, 1.7, 0.12]} />)}
      {[1.05, 1.45, 1.85].map((y) => <group key={y}><M m={m.woodD} p={[-2.75, y, -9.8]} s={[1.0, 0.04, 0.3]} /><M m={m.woodD} p={[2.75, y, -9.8]} s={[1.0, 0.04, 0.3]} />
        {[-3.1, -2.9, -2.7, -2.5, 2.45, 2.65, 2.85, 3.05].map((x, i) => <M key={x} m={m.bottles[(i + Math.round(y * 10)) % 6]} g={cyl} p={[x, y + 0.14, -9.8]} s={[0.05, 0.24, 0.05]} />)}</group>)}
      {[-1.6, -1.2, -0.8, 0.8, 1.2, 1.6].map((x, i) => <M key={x} m={m.bottles[i % 6]} g={cyl} p={[x, 0.91, -9.75]} s={[0.05, 0.26, 0.05]} />)}
      <M m={m.woodD} p={[0, 2.3, -9.82]} s={[7.0, 0.12, 0.35]} /><M m={m.signIn} p={[0, 2.75, -9.92]} s={[2.4, 0.62, 0.04]} sh={false} />
      <M m={m.dayton} p={[-3.93, 2.7, -6.5]} s={[0.04, 0.6, 0.8]} sh={false} />
      <M m={m.clock} g={circ} p={[3.9, 2.5, -6.0]} s={[0.25, 0.25, 1]} r={[0, -Math.PI / 2, 0]} sh={false} rc={false} />
      {s.cal && <group position={[-1.3, 2.05, -9.9]}><M m={m.cal[s.cal - 1]} p={[0, 0, 0]} s={[0.36, 0.45, 0.03]} /><M m={m.iron} g={sph} p={[0, 0.25, 0.02]} s={0.018} /></group>}
      {/* the bar: front panels, top, brass foot rail, beer taps */}
      <M m={m.bar} p={[0, 0.35, -6.5]} s={[6.4, 0.7, 0.7]} /><M m={m.barTop} p={[0, 0.725, -6.5]} s={[6.56, 0.05, 0.84]} />
      {Array.from({length: 13}, (_, i) => <M key={i} m={m.barP} p={[-3.0 + i * 0.5, 0.36, -6.14]} s={[0.4, 0.48, 0.03]} />)}
      <Tb a={[-3.2, 0.12, -6.0]} b={[3.2, 0.12, -6.0]} r={0.02} m={m.brass} />
      {[-1.7, -1.5, -1.3].map((x) => <group key={x}><Tb a={[x, 0.75, -6.75]} b={[x, 0.98, -6.75]} r={0.016} m={m.brass} /><M m={m.cream} g={cyl} p={[x, 1.04, -6.75]} s={[0.018, 0.1, 0.018]} /></group>)}
      {[[-0.4, -6.3], [2.2, -6.35], [2.5, -6.6]].map(([x, z], i) => <M key={i} m={m.cream} g={cyl} p={[x, 0.8, z]} s={[0.035, 0.1, 0.035]} />)}
      {s.cigar && <CigarBox m={m} p={[-2.2, 0.75, -6.55]} />}
      {s.cash && <Cashier m={m} c={s.cash} />}
      {/* tables + chairs */}
      <Table m={m} p={[-2.5, 0, -2.2]} /><Table m={m} p={[2.5, 0, -1.6]} />
      {(s.chairs ?? []).map(([x, z, ry], i) => <Chair key={i} m={m} p={[x, 0, z]} ry={ry} />)}
      {/* story props */}
      {s.coin && <mesh geometry={plane} material={m.coin} position={s.coin} scale={0.09} />}
      {s.papers && <group position={s.papers}><M m={m.paper} p={[0, 0, 0]} s={[0.22, 0.28, 0.01]} /><M m={m.paper} p={[0.02, 0.01, 0.012]} s={[0.22, 0.28, 0.01]} r={[0, 0, 0.08]} /></group>}
      {s.bulb && <mesh geometry={plane} material={m.bulb} position={s.bulb.p} scale={0.4 * pop(s.bulb.k)} />}
    </group>
  );
};
/** the saloon (or NCR) street front at z 4.12, x -4..4 */
export const Front: React.FC<{m: SaloonMats; ncr?: boolean}> = ({m, ncr}) => {
  const wall = ncr ? m.stone : m.facade, trim = ncr ? m.stoneD : m.trim;
  return (<group>
    {[-1, 1].map((sx) => <group key={sx}><M m={wall} p={[sx * 2.65, 4.0, 4.12]} s={[2.9, 8.0, 0.12]} /><M m={ncr ? m.stoneD : m.green} p={[sx * 2.65, 0.3, 4.22]} s={[2.9, 0.6, 0.1]} /></group>)}
    <M m={wall} p={[0, 5.3, 4.12]} s={[2.4, 5.4, 0.12]} />
    <Win m={m} p={[-2.4, 1.6, 4.2]} w={2.0} h={1.7} glass={ncr ? m.showroom : m.glassWarm} frame={ncr ? m.iron : m.woodD} />
    <Win m={m} p={[2.4, 1.6, 4.2]} w={2.0} h={1.7} glass={ncr ? m.showroom : m.glassWarm} frame={ncr ? m.iron : m.woodD} />
    {[-2.6, 0, 2.6].map((x) => <Win key={x} m={m} p={[x, 6.0, 4.2]} w={1.1} h={1.5} glass={m.glassWarm} frame={trim} />)}
    {/* doorway: warm interior + bat-wing doors (saloon) / glass door (NCR) */}
    <M m={m.glassWarm} g={plane} p={[0, 1.3, 4.05]} s={[2.3, 2.6, 1]} sh={false} rc={false} />
    {!ncr && [-1, 1].map((sx) => <group key={sx} position={[sx * 1.1, 0, 4.2]}><M m={m.wood} p={[-sx * 0.52, 1.2, 0]} s={[1.0, 1.0, 0.05]} />{[0.85, 1.55].map((y) => <M key={y} m={m.woodD} p={[-sx * 0.52, y, 0.03]} s={[1.0, 0.06, 0.03]} sh={false} />)}</group>)}
    {ncr && <M m={m.iron} p={[0, 1.3, 4.18]} s={[2.4, 2.6, 0.04]} />}
    {ncr && <M m={m.showroom} g={plane} p={[0, 1.45, 4.21]} s={[1.6, 1.9, 1]} sh={false} rc={false} />}
    <M m={trim} p={[0, 2.62, 4.22]} s={[2.5, 0.1, 0.12]} />
    {[-4.0, 4.0].map((x) => <M key={x} m={trim} p={[x, 4.0, 4.23]} s={[0.3, 8.0, 0.18]} />)}
    <M m={trim} p={[0, 4.46, 4.26]} s={[8.4, 0.14, 0.22]} /><M m={trim} p={[0, 8.1, 4.26]} s={[8.6, 0.25, 0.4]} />
    <M m={m.iron} p={[0, 3.6, 4.2]} s={[ncr ? 5.6 : 4.2, ncr ? 1.2 : 1.05, 0.05]} /><M m={ncr ? m.ncr : m.sign} p={[0, 3.6, 4.235]} s={[ncr ? 5.4 : 4.0, ncr ? 1.1 : 0.95, 0.05]} />
    {!ncr && [-1.5, 1.5].map((x) => <group key={x}><Tb a={[x, 2.9, 4.22]} b={[x, 2.9, 4.55]} r={0.012} m={m.iron} /><M m={m.iron} p={[x, 2.75, 4.55]} s={[0.14, 0.24, 0.14]} /><M m={m.lamp} g={sph} p={[x, 2.75, 4.55]} s={0.06} sh={false} rc={false} /></group>)}
    {!ncr && <><M m={m.woodD} p={[0, 0.03, 4.6]} s={[2.7, 0.06, 0.8]} /><group position={[-3.4, 0, 4.9]}><M m={m.woodD} p={[0, 0.5, 0]} s={[0.5, 1.0, 0.5]} r={[0, 0.3, 0]} /></group></>}
  </group>);
};

// ---------- workshop (x 12, z -6) ----------
export type WorkS = {phase: number; t: number};   // phase 1 falls apart, 2 smokes, 3 rings; t = local time in the phase (s)
export const Workshop: React.FC<{m: SaloonMats; w: WorkS; cash: CashP}> = ({m, w, cash}) => (
  <group position={[12, 0, -12]}>
    <M m={m.floor} g={plane} p={[0, 0, 0]} s={[4.8, 5.2, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
    <M m={m.workWall} p={[0, 1.6, -2.6]} s={[4.8, 3.2, 0.1]} /><M m={m.workWall} p={[-2.4, 1.6, 0]} s={[0.1, 3.2, 5.2]} /><M m={m.workWall} p={[2.4, 1.6, 0]} s={[0.1, 3.2, 5.2]} />
    <M m={m.woodD} p={[0, 3.15, 0]} s={[4.8, 0.12, 0.2]} sh={false} />
    <M m={m.peg} g={plane} p={[-0.8, 1.85, -2.54]} s={[2.2, 1.1, 1]} sh={false} />
    <Win m={m} p={[1.3, 2.0, -2.54]} w={0.9} h={0.8} glass={m.glassNight} frame={m.woodD} />
    {/* back bench with tools */}
    <group position={[-0.6, 0, -2.15]}><M m={m.wood} p={[0, 0.88, 0]} s={[2.3, 0.07, 0.6]} />{[[-1.05, -0.25], [1.05, -0.25], [-1.05, 0.25], [1.05, 0.25]].map(([x, z], i) => <M key={i} m={m.woodD} p={[x, 0.42, z]} s={[0.09, 0.84, 0.09]} />)}
      <M m={m.iron} p={[-0.8, 0.99, 0.1]} s={[0.16, 0.14, 0.16]} />{[-0.3, -0.1, 0.1].map((x) => <M key={x} m={m.brass} g={cyl} p={[x, 0.95, 0.05]} s={[0.06, 0.02, 0.06]} r={[Math.PI / 2, 0, 0]} />)}</group>
    {/* failed machines pile in the corner */}
    {w.phase >= 2 && <group position={[1.8, 0, -1.6]}><M m={m.bar} p={[0, 0.15, 0]} s={[0.4, 0.3, 0.3]} r={[0, 0.3, 0.2]} /><M m={m.brass} g={cyl} p={[0.1, 0.35, 0.1]} s={[0.08, 0.02, 0.08]} r={[1, 0, 0]} /></group>}
    {w.phase >= 3 && <group position={[1.6, 0, -0.9]}><M m={m.barP} p={[0, 0.17, 0]} s={[0.45, 0.34, 0.32]} r={[0, -0.4, 0]} /><M m={m.iron} p={[0.05, 0.38, 0]} s={[0.2, 0.08, 0.2]} /></group>}
    {/* work table in front (machine on it) */}
    <group position={[0, 0, 0.1]}><M m={m.wood} p={[0, 0.6, 0]} s={[1.3, 0.06, 0.65]} />{[[-0.58, -0.27], [0.58, -0.27], [-0.58, 0.27], [0.58, 0.27]].map(([x, z], i) => <M key={i} m={m.woodD} p={[x, 0.29, z]} s={[0.07, 0.58, 0.07]} />)}</group>
    {w.phase === 1 && <Proto1 m={m} t={w.t} />}
    {w.phase === 2 && <Proto2 m={m} t={w.t} />}
    {w.phase >= 3 && <Cashier m={m} c={{...cash, p: [0, 0.63, 0.1]}} />}
    <group position={[0.3, 2.45, 0.4]}><M m={m.green} g={cone} p={[0, 0, 0]} s={[0.4, 0.2, 0.4]} sh={false} rc={false} /><M m={m.lamp} g={sph} p={[0, -0.1, 0]} s={0.08} sh={false} rc={false} /></group>
  </group>
);
/** prototype 1: a crude box that falls apart (parts fly off after 0.4 s) */
const Proto1: React.FC<{m: SaloonMats; t: number}> = ({m, t}) => {
  const u = Math.max(0, t - 0.4), fall = (dx: number, dz: number, h: number) => [dx * u * 0.9, Math.max(-h, 0.0 + 1.6 * u - 4.9 * u * u * 0.6), dz * u * 0.9] as V3;
  const P = (b: V3, d: V3): V3 => [b[0] + d[0], b[1] + d[1], b[2] + d[2]];
  return (<group position={[0, 0.63, 0.1]}>
    <M m={m.barP} p={[0, 0.12, 0]} s={[0.44, 0.24, 0.3]} />
    <M m={m.barP} p={P([0, 0.3, 0], fall(0.0, 0.2, 0.3))} s={[0.36, 0.12, 0.26]} r={[u * 2, 0, u]} />
    <M m={m.brass} g={cyl} p={P([0.12, 0.42, 0.05], fall(0.5, 0.3, 0.42))} s={[0.07, 0.02, 0.07]} r={[Math.PI / 2 + u * 5, 0, 0]} />
    <M m={m.brass} g={cyl} p={P([-0.1, 0.42, 0.05], fall(-0.6, 0.2, 0.42))} s={[0.06, 0.02, 0.06]} r={[Math.PI / 2, u * 4, 0]} />
    <M m={m.iron} p={P([0, 0.48, 0], fall(0.2, -0.2, 0.48))} s={[0.04, 0.1, 0.04]} r={[0, 0, u * 6]} />
  </group>);
};
/** prototype 2: a taller box that jams and puffs smoke */
const Proto2: React.FC<{m: SaloonMats; t: number}> = ({m, t}) => (
  <group position={[0, 0.63, 0.1]}>
    <group rotation={[0, 0, Math.sin(t * 40) * 0.02 * Math.min(1, t * 2)]}>
      <M m={m.bar} p={[0, 0.14, 0]} s={[0.5, 0.28, 0.34]} /><M m={m.iron} p={[0, 0.4, -0.02]} s={[0.4, 0.26, 0.22]} /><M m={m.cream} g={circ} p={[0, 0.42, 0.095]} s={[0.08, 0.08, 1]} sh={false} />
    </group>
    {Array.from({length: 6}, (_, i) => { const a = (t * 0.8 + i / 6) % 1; return t > 0.3 && <mesh key={i} geometry={sph} material={m.smoke} position={[Math.sin(i * 2.3) * 0.1 + a * 0.1, 0.55 + a * 0.9, Math.cos(i * 1.7) * 0.06]} scale={0.05 + a * 0.14} />; })}
  </group>
);

// ---------- steamship engine room (x -12, z -6) ----------
export const EngineRoom: React.FC<{m: SaloonMats; turns: number; bulb?: {p: V3; k: number} | null}> = ({m, turns, bulb}) => {
  if (m.counterN.v !== Math.floor(turns)) { m.counterN.v = Math.floor(turns); paintCounter(11800 + turns, m.counterC); m.counterT.needsUpdate = true; }
  const rot = turns * Math.PI * 2;
  return (
    <group position={[-12, 0, -12]}>
      <M m={m.deck} g={plane} p={[0, 0, 0]} s={[4.8, 5.2, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
      <M m={m.shipWall} p={[0, 1.6, -2.6]} s={[4.8, 3.2, 0.1]} /><M m={m.shipWall} p={[-2.4, 1.6, 0]} s={[0.1, 3.2, 5.2]} /><M m={m.shipWall} p={[2.4, 1.6, 0]} s={[0.1, 3.2, 5.2]} />
      {[-1.8, -0.6, 0.6, 1.8].map((x) => <M key={x} m={m.iron} p={[x, 1.6, -2.53]} s={[0.08, 3.2, 0.04]} sh={false} />)}
      {/* rivet rows */}
      {[0.6, 1.6, 2.6].map((y) => Array.from({length: 12}, (_, i) => <M key={y + '-' + i} m={m.iron} g={sph} p={[-2.2 + i * 0.4, y, -2.54]} s={0.018} sh={false} />))}
      {/* propeller shaft along x, turning */}
      <group position={[0, 0.55, -1.7]} rotation={[rot, 0, 0]}>
        <M m={m.chrome} g={cyl} p={[0, 0, 0]} s={[0.12, 4.8, 0.12]} r={[0, 0, Math.PI / 2]} />
        {[-1.2, 0.0, 1.2].map((x) => <M key={x} m={m.iron} g={cyl} p={[x, 0, 0]} s={[0.2, 0.1, 0.2]} r={[0, 0, Math.PI / 2]} />)}
        <M m={m.red} p={[0.35, 0.16, 0]} s={[0.06, 0.12, 0.06]} />
      </group>
      {[-1.8, 1.8].map((x) => <M key={x} m={m.iron} p={[x, 0.27, -1.7]} s={[0.3, 0.55, 0.4]} />)}
      {/* the counter: a brass box on the shaft housing with the needle dial + digit drums */}
      <group position={[0.35, 1.0, -1.7]}>
        <Tb a={[0, -0.6, 0]} b={[0, -0.12, 0]} r={0.03} m={m.brass} />
        <M m={m.brass} p={[0, 0.12, 0]} s={[0.5, 0.5, 0.2]} /><mesh geometry={plane} material={useMemo(() => toon({map: m.counterT}), [m])} position={[0, 0.12, 0.102]} scale={[0.44, 0.44, 1]} />
        <group position={[0, 0.17, 0.106]} rotation={[0, 0, -rot * 0.1]}><M m={m.red} p={[0, 0.05, 0]} s={[0.012, 0.1, 0.004]} sh={false} /></group>
      </group>
      {/* boiler with fire glow, pipes, gauges */}
      <group position={[-1.6, 0, -1.4]}><M m={m.boiler} g={cyl} p={[0, 1.1, 0]} s={[0.62, 2.2, 0.62]} /><M m={m.glow} p={[0, 0.5, 0.62]} s={[0.4, 0.3, 0.02]} sh={false} rc={false} /><M m={m.iron} p={[0, 0.5, 0.625]} s={[0.5, 0.4, 0.01]} sh={false} /></group>
      <Tb a={[-1.6, 2.2, -1.4]} b={[-1.6, 3.2, -1.4]} r={0.12} m={m.pipe} />
      <Tb a={[-2.3, 2.6, -2.0]} b={[2.3, 2.6, -2.0]} r={0.07} m={m.pipe} /><Tb a={[-2.3, 2.3, -2.3]} b={[2.3, 2.3, -2.3]} r={0.05} m={m.brass} />
      {[1.3, 1.8].map((x) => <group key={x} position={[x, 2.0, -2.5]}><M m={m.brass} g={cyl} p={[0, 0, 0.02]} s={[0.12, 0.04, 0.12]} r={[Math.PI / 2, 0, 0]} /><M m={m.cream} g={circ} p={[0, 0, 0.045]} s={[0.1, 0.1, 1]} sh={false} /></group>)}
      <group position={[0.5, 2.7, 0.3]}><M m={m.iron} g={cone} p={[0, 0, 0]} s={[0.3, 0.16, 0.3]} sh={false} rc={false} /><M m={m.lamp} g={sph} p={[0, -0.08, 0]} s={0.07} sh={false} rc={false} /></group>
      <M m={m.roof} p={[0, 3.25, 0]} s={[4.9, 0.1, 5.3]} sh={false} />
      {bulb && <mesh geometry={plane} material={m.bulb} position={[bulb.p[0] + 12, bulb.p[1], bulb.p[2] + 12]} scale={0.4 * pop(bulb.k)} />}
    </group>
  );
};

// ---------- steamship deck at sea (x -11, z 12) ----------
export const Ship: React.FC<{m: SaloonMats; f: number}> = ({m, f}) => (
  <group>
    <mesh geometry={plane} material={m.sea} position={[-11, -1.6, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[600, 600, 1]} />
    <mesh geometry={useMemo(() => new THREE.CylinderGeometry(220, 220, 160, 48, 1, true), [])} material={m.seaSky} position={[-11, 40, 12]} />
    <group position={[-11, 0, 12]} rotation={[0, 0, Math.sin(f * 0.04) * 0.006]}>
      <M m={m.deck} g={plane} p={[0, 0, 0]} s={[12, 6, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
      <M m={m.hull} p={[0, -0.85, 0]} s={[12.2, 1.6, 6.2]} /><M m={m.hullR} p={[0, -1.55, 0]} s={[12.25, 0.2, 6.25]} sh={false} />
      {/* rails: back (z = -2.9) and front (z = +2.9) */}
      {[-2.9, 2.9].map((z) => <group key={z}><Tb a={[-6, 1.0, z]} b={[6, 1.0, z]} r={0.03} m={m.white} /><Tb a={[-6, 0.55, z]} b={[6, 0.55, z]} r={0.02} m={m.white} />
        {Array.from({length: 13}, (_, i) => <Tb key={i} a={[-6 + i, 0, z]} b={[-6 + i, 1.0, z]} r={0.02} m={m.white} />)}</group>)}
      {/* deckhouse + funnel + lifeboat */}
      <M m={m.white} p={[3.4, 1.1, -0.6]} s={[3.0, 2.2, 2.4]} /><M m={m.woodD} p={[3.4, 2.25, -0.6]} s={[3.2, 0.1, 2.6]} />
      {[2.4, 3.4, 4.4].map((x) => <Win key={x} m={m} p={[x, 1.3, 0.61]} w={0.6} h={0.6} glass={m.glassWarm} frame={m.woodD} />)}
      <M m={m.stack} g={cyl} p={[3.4, 4.2, -0.8]} s={[0.55, 3.8, 0.55]} /><M m={m.iron} g={cyl} p={[3.4, 6.2, -0.8]} s={[0.58, 0.4, 0.58]} />
      {Array.from({length: 5}, (_, i) => { const a = ((f / 30) * 0.25 + i / 5) % 1; return <mesh key={i} geometry={sph} material={m.smoke} position={[3.4 - a * 3, 6.6 + a * 2.2, -0.8 - a]} scale={0.4 + a * 1.0} />; })}
      <group position={[-3.5, 1.5, -2.4]}><M m={m.white} p={[0, 0, 0]} s={[2.2, 0.4, 0.7]} /><M m={m.red} p={[0, 0.22, 0]} s={[2.2, 0.04, 0.72]} sh={false} /></group>
      {[-4.4, -2.6].map((x) => <Tb key={x} a={[x, 0, -2.6]} b={[x, 1.9, -2.6]} r={0.04} m={m.iron} />)}
      {[-1.0, 0.6].map((x) => <M key={x} m={m.woodD} p={[x, 0.25, -2.4]} s={[0.5, 0.5, 0.5]} />)}
    </group>
  </group>
);

