// ENGINE kit "rail": a hero steam train and a countryside station. CatchMyCash edition, original design.
//   Train  : 4-4-0 style locomotive (balloon stack + smoke, brass domes / bell / bands, box headlamp, cowcatcher,
//            red spoked drivers with live crank pins, side rods and main rods), coal tender, N clerestory coaches with lit windows.
//   Station: low platform (people stand at y = 0), canopy with scalloped valance + clock, benches, baggage cart,
//            milk churns, gas lamps, flower barrels, nameboards; depot across the track with a deep hip roof and a hanging lantern;
//            water tower, semaphore signal, telegraph poles, barn + wind pump, trees, rolling hills, painted sky.
// Same style as the other kits: flat toon materials (look.ts), procedural canvas textures, ink outlines from the ink pass.
// World layout (rendered instead of the town; no other set is drawn with it):
//   track centre z = RAIL.z (3.0), rail top y = RAIL.y (-0.3), ground (grass) y = -0.7
//   near platform x -22..22, z 4.45..10.5 (top y 0)      far platform x -10..10, z -0.2..1.65 (top y 0)
//   depot x -6..6, z -4.6..-0.2 (roof eaves to z 1.75)   water tower x 14, z -1.6     signal x -16, z 1.0
// The train runs along x; its FRONT is at `x` and it faces -x (arrives from the right of a camera on the platform).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon as toon, LOOK_SKY, type Tod} from '../../look/look';
import {drawWood, drawBrick, drawMatcap, drawPlaque, drawClock, drawInterior, INK} from '../../look/draw';
import type {V3} from '../../core/clock';

export const RAIL = {y: -0.3, z: 3.0, ground: -0.7, gauge: 0.49};   // gauge = half of 4' 8.5" x 0.68
/** near-platform furniture layout (railData.ts mirrors it): canopy centre x, benches, lamps, barrels, cart, churns, nameboard */
export const PLAT = {canopy: 12, benches: [9, 15], lamps: [-19, -12, 19], barrels: [7.95, 16.95, -11.2], cart: [18, 7.4] as [number, number], churns: -16.6, board: -15.5};
const FONT = '"Archivo Black", Impact, sans-serif';
const hasDoc = typeof document !== 'undefined';
const canvas = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
const tex = (c: HTMLCanvasElement, rep = false) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const R = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);

// ======================================================================= painters
/** spoked driving wheel: iron tyre, red rim, 14 tapered spokes, hub with brass ring; transparent between the spokes */
function paintWheel(spokes = 14, col = '#c8432a') {
  const [c, g] = canvas(512, 512), C = 128; g.scale(2, 2);
  const ring = (ro: number, ri: number, f: string) => { g.beginPath(); g.arc(C, C, ro, 0, 7); g.arc(C, C, ri, 0, 7, true); g.fillStyle = f; g.fill(); };
  ring(127, 108, '#3a3640'); ring(108, 94, col);
  g.fillStyle = 'rgba(255,255,255,.22)'; g.beginPath(); g.arc(C, C, 120, 3.6, 5.2); g.arc(C, C, 114, 5.2, 3.6, true); g.fill();
  for (let i = 0; i < spokes; i++) {
    g.save(); g.translate(C, C); g.rotate((i / spokes) * Math.PI * 2);
    g.beginPath(); g.moveTo(-8, 26); g.lineTo(8, 26); g.lineTo(5, 98); g.lineTo(-5, 98); g.closePath(); g.fillStyle = col; g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
    g.fillStyle = 'rgba(255,255,255,.25)'; g.fillRect(-2.5, 30, 2.5, 62); g.restore();
  }
  g.beginPath(); g.arc(C, C, 36, 0, 7); g.fillStyle = col; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
  g.beginPath(); g.arc(C, C, 22, 0, 7); g.fillStyle = '#e9b64a'; g.fill(); g.stroke(); g.beginPath(); g.arc(C, C, 10, 0, 7); g.fillStyle = '#3a3640'; g.fill();
  [127, 108, 94].forEach((r) => { g.beginPath(); g.arc(C, C, r - 1, 0, 7); g.lineWidth = r === 127 ? 5 : 3.5; g.strokeStyle = INK; g.stroke(); });
  return tex(c);
}
/** smokebox door: riveted iron disc, hinge straps, brass number plate */
function paintSmokebox(num: string) {
  const [c, g] = canvas(256, 256), C = 128, gr = g.createRadialGradient(100, 96, 10, C, C, 128);
  gr.addColorStop(0, '#5e5a66'); gr.addColorStop(1, '#2a2730'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  g.beginPath(); g.arc(C, C, 118, 0, 7); g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
  g.fillStyle = '#9a96a4'; for (let i = 0; i < 28; i++) { const a = (i / 28) * Math.PI * 2; g.beginPath(); g.arc(C + Math.cos(a) * 106, C + Math.sin(a) * 106, 3.5, 0, 7); g.fill(); }
  g.fillStyle = '#b8864e'; g.fillRect(40, 92, 70, 12); g.fillRect(40, 152, 70, 12); g.strokeStyle = INK; g.lineWidth = 3; g.strokeRect(40, 92, 70, 12); g.strokeRect(40, 152, 70, 12);
  g.beginPath(); g.arc(C, C, 40, 0, 7); g.fillStyle = '#e9b64a'; g.fill(); g.lineWidth = 6; g.strokeStyle = '#8a5a1a'; g.stroke(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
  g.fillStyle = '#5a1e14'; g.font = `900 ${num.length > 1 ? 40 : 52}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(num, C, C + 3);
  g.beginPath(); g.arc(196, C, 10, 0, 7); g.fillStyle = '#b8864e'; g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();   // dog handle
  return tex(c);
}
/** gold-lined livery panel with big lettering (cab side, tender side) */
function paintPanel(w: number, h: number, lines: [string, number][], bg = '#8e2a20') {
  const [c, g] = canvas(w, h); g.fillStyle = bg; g.fillRect(0, 0, w, h);
  const sh = g.createLinearGradient(0, 0, 0, h); sh.addColorStop(0, 'rgba(255,255,255,.10)'); sh.addColorStop(0.5, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(0,0,0,.18)'); g.fillStyle = sh; g.fillRect(0, 0, w, h);
  const m = h * 0.09, rr = h * 0.08; g.beginPath(); g.roundRect(m, m, w - 2 * m, h - 2 * m, rr); g.lineWidth = h * 0.035; g.strokeStyle = '#e9b64a'; g.stroke();
  g.beginPath(); g.roundRect(m * 1.6, m * 1.6, w - 3.2 * m, h - 3.2 * m, rr * 0.7); g.lineWidth = h * 0.012; g.stroke();
  g.textAlign = 'center'; g.textBaseline = 'middle'; const tot = lines.reduce((a, l) => a + l[1], 0); let y = h / 2 - (tot * h * 0.3) / 2;
  for (const [t, s] of lines) { const fs = h * 0.3 * s; y += fs / 2; g.font = `900 ${fs}px ${FONT}`;
    g.fillStyle = 'rgba(30,10,8,.55)'; g.fillText(t, w / 2 + fs * 0.05, y + fs * 0.07); g.lineWidth = fs * 0.06; g.strokeStyle = '#6a3a10'; g.strokeText(t, w / 2, y); g.fillStyle = '#f2c860'; g.fillText(t, w / 2, y); y += fs / 2; }
  g.lineWidth = 6; g.strokeStyle = INK; g.strokeRect(0, 0, w, h);
  return tex(c);
}
/** coach side: letterboard, arched lit windows with passengers, lined lower panels. Returns colour map + emissive (glass only) */
function paintCoach(name: string, num: string, seed: number) {
  const W = 2048, H = 300, [c, g] = canvas(W, H), [e, ge] = canvas(W, H), rnd = R(seed);
  g.fillStyle = '#7a2b2b'; g.fillRect(0, 0, W, H); ge.fillStyle = '#000'; ge.fillRect(0, 0, W, H);
  const sh = g.createLinearGradient(0, 0, 0, H); sh.addColorStop(0, 'rgba(255,255,255,.08)'); sh.addColorStop(1, 'rgba(0,0,0,.22)'); g.fillStyle = sh; g.fillRect(0, 0, W, H);
  g.fillStyle = '#4e1a1a'; g.fillRect(0, 8, W, 50); g.fillStyle = '#e9b64a'; g.fillRect(0, 8, W, 4); g.fillRect(0, 54, W, 4);
  g.font = `900 36px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(0,0,0,.5)'; g.fillText(name, W / 2 + 2, 36); g.fillStyle = '#f2c860'; g.fillText(name, W / 2, 34);
  const n = 14, ww = 76, gap = (W - n * ww) / (n + 1);
  for (let i = 0; i < n; i++) {
    const x = gap + i * (ww + gap), y0 = 76, y1 = 194, path = (gg: CanvasRenderingContext2D) => { gg.beginPath(); gg.moveTo(x, y1); gg.lineTo(x, y0 + ww / 2); gg.arc(x + ww / 2, y0 + ww / 2, ww / 2, Math.PI, 0); gg.lineTo(x + ww, y1); gg.closePath(); };
    const gl = g.createLinearGradient(0, y0, 0, y1); gl.addColorStop(0, '#ffe7b0'); gl.addColorStop(1, '#f0a050'); path(g); g.fillStyle = gl; g.fill();
    path(ge); const ge2 = ge.createLinearGradient(0, y0, 0, y1); ge2.addColorStop(0, '#fff0c8'); ge2.addColorStop(1, '#ffb060'); ge.fillStyle = ge2; ge.fill();
    g.save(); path(g); g.clip();
    if (rnd() < 0.7) { const hx = x + ww * (0.3 + rnd() * 0.4), hy = y1 - 42, hc = ['#5a3040', '#3a2a3a', '#6a3a2a'][Math.floor(rnd() * 3)];
      g.fillStyle = hc; g.beginPath(); g.arc(hx, hy, 14, 0, 7); g.fill(); g.fillRect(hx - 20, hy + 12, 40, 48);
      if (rnd() < 0.5) { g.fillRect(hx - 18, hy - 14, 36, 6); g.fillRect(hx - 11, hy - 28, 22, 16); } }
    g.fillStyle = '#8a3a22'; g.fillRect(x, y1 - 22, ww, 22); g.fillStyle = 'rgba(255,255,255,.4)'; g.fillRect(x, y0 + ww * 0.62, ww, 3); g.restore();
    path(g); g.lineWidth = 8; g.strokeStyle = '#f1e2bf'; g.stroke(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
    g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(x + 10, y0 + 22, 6, 60);
  }
  for (let i = 0; i < 6; i++) { const pw = (W - 70) / 6; g.lineWidth = 3.5; g.strokeStyle = '#e9b64a'; g.beginPath(); g.roundRect(35 + i * pw + 6, 214, pw - 12, 64, 10); g.stroke(); }
  g.font = `900 30px ${FONT}`; g.fillStyle = '#f2c860'; g.fillText(`No ${num}`, W / 2, 247);
  g.lineWidth = 8; g.strokeStyle = INK; g.strokeRect(0, 0, W, H);
  return {map: tex(c), em: tex(e)};
}
function paintClerestory() {
  const [c, g] = canvas(512, 32); g.fillStyle = '#4e1a1a'; g.fillRect(0, 0, 512, 32);
  for (let i = 0; i < 16; i++) { g.fillStyle = '#ffd99a'; g.fillRect(8 + i * 32, 7, 22, 18); g.lineWidth = 2; g.strokeStyle = INK; g.strokeRect(8 + i * 32, 7, 22, 18); }
  return tex(c);
}
function paintValance(a: string, b: string) {
  const [c, g] = canvas(512, 64);
  for (let i = 0; i < 16; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32 + 32, 0); g.lineTo(i * 32 + 32, 30); g.arc(i * 32 + 16, 30, 16, 0, Math.PI); g.closePath(); g.fillStyle = i % 2 ? a : b; g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); }
  g.fillStyle = 'rgba(36,23,38,.25)'; g.fillRect(0, 0, 512, 5); const t = tex(c, true); return t;
}
function paintShingles(base = '#9a3e2c') {
  const [c, g] = canvas(256, 256); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let r = 0; r < 8; r++) for (let i = -1; i < 9; i++) { const x = i * 32 + (r % 2) * 16, y = r * 32;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 18); g.arc(x + 16, y + 18, 16, Math.PI, 0, true); g.lineTo(x + 32, y); g.fillStyle = r % 3 ? 'rgba(0,0,0,.06)' : 'rgba(255,255,255,.06)'; g.fill(); g.lineWidth = 2.5; g.strokeStyle = 'rgba(36,23,38,.55)'; g.stroke(); }
  return tex(c, true);
}
function paintBoards(base = '#efe0bc') {
  const [c, g] = canvas(256, 256), rnd = R(12); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 8; i++) { g.fillStyle = `rgba(120,90,50,${0.04 + rnd() * 0.06})`; g.fillRect(i * 32, 0, 32, 256); g.fillStyle = 'rgba(36,23,38,.35)'; g.fillRect(i * 32, 0, 3, 256); g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(i * 32 + 3, 0, 2, 256); }
  return tex(c, true);
}
function paintGrass() {
  const [c, g] = canvas(512, 512), rnd = R(77); g.fillStyle = '#7aa64a'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? 'rgba(255,255,200,.05)' : 'rgba(30,60,10,.05)'; g.fillRect(0, i * 64, 512, 64); }
  for (let i = 0; i < 1400; i++) { const x = rnd() * 512, y = rnd() * 512; g.strokeStyle = rnd() > 0.5 ? 'rgba(40,80,20,.35)' : 'rgba(200,230,120,.35)'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 4, y - 6 - rnd() * 6); g.stroke(); }
  for (let i = 0; i < 40; i++) { g.fillStyle = ['#f4e8c8', '#f2c860', '#e88aa0'][i % 3]; g.beginPath(); g.arc(rnd() * 512, rnd() * 512, 2.5, 0, 7); g.fill(); }
  return tex(c, true);
}
function paintGravel() {
  const [c, g] = canvas(256, 256), rnd = R(5); g.fillStyle = '#8c8680'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 900; i++) { const v = 90 + rnd() * 90; g.fillStyle = `rgb(${v},${v - 6},${v - 12})`; g.beginPath(); g.ellipse(rnd() * 256, rnd() * 256, 2 + rnd() * 4, 1.5 + rnd() * 3, rnd() * 3, 0, 7); g.fill(); }
  return tex(c, true);
}
function paintFlags() {
  const [c, g] = canvas(256, 256), rnd = R(21); g.fillStyle = '#b9ab90'; g.fillRect(0, 0, 256, 256);
  for (let r = 0; r < 4; r++) { let x = -(r % 2) * 40; while (x < 256) { const w = 60 + rnd() * 50, v = 196 + rnd() * 22; g.fillStyle = `rgb(${v},${v - 10},${v - 32})`; g.fillRect(x + 3, r * 64 + 3, w - 6, 58); x += w; } }
  return tex(c, true);
}
function paintStaves() {
  const [c, g] = canvas(512, 256), rnd = R(8); g.fillStyle = '#9a6238'; g.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 32; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '255,220,170' : '60,30,10'},${0.06 + rnd() * 0.08})`; g.fillRect(i * 16, 0, 16, 256); g.fillStyle = 'rgba(36,23,38,.4)'; g.fillRect(i * 16, 0, 2, 256); }
  [30, 120, 210].forEach((y) => { g.fillStyle = '#3a3640'; g.fillRect(0, y, 512, 12); g.fillStyle = 'rgba(255,255,255,.2)'; g.fillRect(0, y + 2, 512, 2); });
  return tex(c, true);
}
function paintCorrugated(base = '#3d6b5a') {
  const [c, g] = canvas(256, 64); g.fillStyle = base; g.fillRect(0, 0, 256, 64);
  for (let i = 0; i < 16; i++) { g.fillStyle = 'rgba(255,255,255,.14)'; g.fillRect(i * 16, 0, 6, 64); g.fillStyle = 'rgba(0,0,0,.14)'; g.fillRect(i * 16 + 10, 0, 4, 64); }
  return tex(c, true);
}
/** countryside sky: LOOK gradient + puffy clouds + two bands of distant blue mountains at the horizon */
function paintSky(SK: (typeof LOOK_SKY)['day']) {
  const [c, g] = canvas(2048, 512), rnd = R(5), gr = g.createLinearGradient(0, 0, 0, 512);
  SK.stops.forEach(([k, col]) => gr.addColorStop(k, col)); g.fillStyle = gr; g.fillRect(0, 0, 2048, 512);
  if (SK.glow) { const gl = g.createLinearGradient(0, 512 * (SK.glow[0] - 0.22), 0, 512 * (SK.glow[0] + 0.06)); gl.addColorStop(0, 'rgba(0,0,0,0)'); gl.addColorStop(0.8, SK.glow[1]); gl.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gl; g.fillRect(0, 0, 2048, 512); }
  for (let i = 0; i < 18; i++) { const x = rnd() * 2048, y = 130 + rnd() * 170, s = 0.6 + rnd() * 1.3; g.fillStyle = SK.cloud;
    for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(x + k * 34 * s, y - Math.sin((k / 5) * Math.PI) * 20 * s, 44 * s, 26 * s, 0, 0, 7); g.fill(); } }
  const bands: [number, string, number][] = [[392, SK.skyline[0], 60], [418, SK.skyline[1], 40]];
  for (const [base, col, amp] of bands) { g.fillStyle = col; g.beginPath(); g.moveTo(0, 512); let x = 0;
    while (x <= 2048) { const p = Math.sin(x * 0.004 + base) * 0.5 + Math.sin(x * 0.011 + base * 2) * 0.3 + Math.sin(x * 0.027) * 0.2; g.lineTo(x, base - amp * (0.4 + 0.6 * p)); x += 16; }
    g.lineTo(2048, 512); g.closePath(); g.fill(); }
  return tex(c, true);
}

// ======================================================================= materials
export const useRailMats = (opt: {name?: string; num?: string; station?: string} = {}) => useMemo(() => {
  const name = opt.name ?? 'CATCHMYCASH', num = opt.num ?? '7', station = opt.station ?? 'MAPLE CREEK';
  const mc = (k: 'chrome' | 'brass') => new THREE.MeshMatcapMaterial({matcap: drawMatcap(k)});
  const rep = (t: THREE.Texture, x: number, y: number) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(x, y); return t; };
  const coaches = hasDoc ? [0, 1, 2, 3].map((i) => paintCoach(`${name}  RAILWAY`, String(12 + i), 31 + i * 7)) : [];
  const smoke = [0.8, 0.55, 0.35, 0.18].map((o) => toon({color: '#efe9e2', transparent: true, opacity: o, depthWrite: false}));
  const steam = [0.7, 0.4, 0.18].map((o) => toon({color: '#ffffff', transparent: true, opacity: o, depthWrite: false}));
  return {
    // locomotive
    boiler: toon({color: '#2b6656'}, 0.8), boilerD: toon({color: '#1f4a40'}), black: toon({color: '#2c2b30'}, 0.6), iron: toon({color: '#3a3640'}),
    red: toon({color: '#c8432a'}, 0.4), redD: toon({color: '#8e2a20'}, 0.4), redDS: toon({color: '#c8432a', side: THREE.DoubleSide}, 0.4),
    fireGlow: new THREE.MeshBasicMaterial({color: new THREE.Color(2.4, 1.1, 0.35)}), cream: toon({color: '#f1e2bf'}), brass: mc('brass'), chrome: mc('chrome'), steel: toon({color: '#c9ccd2'}, 0.8),
    lampPlate: hasDoc ? toon({map: paintPanel(384, 340, [[num, 1.7]], '#c8432a')}) : toon({color: '#f1e2bf'}),
    wheel: hasDoc ? toon({map: paintWheel(14), alphaTest: 0.5, side: THREE.DoubleSide}) : toon({color: '#c8432a'}),
    wheelS: hasDoc ? toon({map: paintWheel(10), alphaTest: 0.5, side: THREE.DoubleSide}) : toon({color: '#c8432a'}),
    smokebox: hasDoc ? toon({map: paintSmokebox(num)}) : toon({color: '#2a2630'}),
    cabSide: hasDoc ? toon({map: paintPanel(768, 384, [[num, 1.6]])}) : toon({color: '#8e2a20'}),
    tenderSide: hasDoc ? toon({map: paintPanel(1536, 376, [[name, 0.95]])}) : toon({color: '#8e2a20'}),
    coal: toon({color: '#2a2630', flatShading: true}), coalHi: toon({color: '#4a4652', flatShading: true}),
    lamp: new THREE.MeshBasicMaterial({color: new THREE.Color(2.4, 2.0, 1.3)}), lampWarm: new THREE.MeshBasicMaterial({color: new THREE.Color(2.2, 1.4, 0.6)}),
    glass: new THREE.MeshBasicMaterial({color: new THREE.Color(0.55, 0.68, 0.8)}), cabIn: toon({color: '#3a2420'}),
    smoke, steam,
    // coaches
    coach: coaches.map((p) => toon({map: p.map, emissiveMap: p.em, emissive: new THREE.Color('#ffb060'), emissiveIntensity: 0.55})),
    coachBody: toon({color: '#7a2b2b'}, 0.4), coachEnd: toon({color: '#6a2424'}), roof: toon({color: '#3a3640'}), roofL: toon({color: '#4a4652'}),
    clere: hasDoc ? toon({map: paintClerestory(), emissive: new THREE.Color('#ffb060'), emissiveIntensity: 0.25}) : toon({color: '#4e1a1a'}),
    // track
    railM: mc('chrome'), tie: toon({color: '#5e4430'}), ballast: hasDoc ? toon({map: rep(paintGravel(), 0.5, 0.5)}) : toon({color: '#8c8680'}),
    // station
    grass: hasDoc ? toon({map: rep(paintGrass(), 90, 90)}) : toon({color: '#7aa64a'}),
    flags: hasDoc ? toon({map: rep(paintFlags(), 22, 3)}) : toon({color: '#c8bca0'}), flagsF: hasDoc ? toon({map: rep(paintFlags(), 10, 1)}) : toon({color: '#c8bca0'}),
    brick: (() => { const t = drawBrick('#9a4a2e', '#d8c9a8'); t.repeat.set(44, 0.7); return toon({map: t}); })(),
    brickF: (() => { const t = drawBrick('#9a4a2e', '#d8c9a8'); t.repeat.set(20, 0.7); return toon({map: t}); })(),
    coping: toon({color: '#e8dcc0'}), green: toon({color: '#2f5a4a'}, 0.3), greenL: toon({color: '#3d7a62'}),
    wood: (() => { const t = drawWood('#a86f3e', {planks: 4, seed: 1}); return toon({map: t}); })(), woodD: (() => { const t = drawWood('#6a3c22', {planks: 3, seed: 2}); return toon({map: t}); })(),
    boards: hasDoc ? toon({map: rep(paintBoards(), 3, 1)}) : toon({color: '#efe0bc'}), wain: toon({color: '#2f5a4a'}),
    shingles: hasDoc ? toon({map: rep(paintShingles(), 6, 2)}) : toon({color: '#9a3e2c'}),
    corr: hasDoc ? toon({map: rep(paintCorrugated(), 6, 1), side: THREE.DoubleSide}) : toon({color: '#3d6b5a'}),
    valance: hasDoc ? toon({map: (() => { const t = paintValance('#f1e2bf', '#2f6b5c'); t.repeat.set(3, 1); return t; })(), transparent: true, alphaTest: 0.5, side: THREE.DoubleSide}) : toon({color: '#2f6b5c'}),
    valanceS: hasDoc ? toon({map: (() => { const t = paintValance('#f1e2bf', '#2f6b5c'); t.repeat.set(1.2, 1); return t; })(), transparent: true, alphaTest: 0.5, side: THREE.DoubleSide}) : toon({color: '#2f6b5c'}),
    staves: hasDoc ? toon({map: paintStaves()}) : toon({color: '#9a6238'}),
    nameboard: toon({map: drawPlaque([[station, 1.5, '#f6e7b4']], {w: 1024, h: 220, bg: '#2f5a4a', border: '#f6e7b4', rivets: true})}),
    tickets: toon({map: drawPlaque([['TICKETS', 1.2, '#2f5a4a']], {w: 512, h: 128, bg: '#f1e2bf', border: '#2f5a4a'})}),
    depotSign: toon({map: drawPlaque([[station, 1.3, '#f6e7b4'], ['DEPOT', 0.8, '#e9b64a']], {w: 1024, h: 300, bg: '#5a2418', border: '#e9b64a', inner: '#f6e7b4'})}),
    clock: toon({map: drawClock()}), glassWarm: new THREE.MeshBasicMaterial({map: drawInterior(), color: new THREE.Color(1.2, 1.02, 0.82)}),
    flowers: ['#e8434a', '#f2c860', '#f08ab0', '#f4f0e6'].map((c) => toon({color: c})),
    trunk: toon({color: '#6a4a30'}), leaf: ['#4f8a3e', '#5f9a44', '#3f7a3a', '#6aa84a'].map((c) => toon({color: c})), pine: toon({color: '#2f6a44'}),
    hill: ['#6f9a4a', '#5d8a52', '#7aa858', '#4f7a4a'].map((c) => toon({color: c})), barn: toon({color: '#b2391f'}), white: toon({color: '#f4f0e6'}),
    sky: {} as Record<string, THREE.Texture>,
  };
}, [opt.name, opt.num, opt.station]);
export type RailMats = ReturnType<typeof useRailMats>;

// ======================================================================= primitives
const box = new THREE.BoxGeometry(1, 1, 1), cyl = new THREE.CylinderGeometry(1, 1, 1, 20), cylX = new THREE.CylinderGeometry(1, 1, 1, 24).rotateZ(Math.PI / 2);
const cylZ = new THREE.CylinderGeometry(1, 1, 1, 28).rotateX(Math.PI / 2), plane = new THREE.PlaneGeometry(1, 1), circ = new THREE.CircleGeometry(1, 32), sph = new THREE.SphereGeometry(1, 16, 12);
const TORUS = new THREE.TorusGeometry(1, 0.1, 8, 24);
const ico = new THREE.IcosahedronGeometry(1, 0), cone = new THREE.ConeGeometry(1, 1, 18);
const lathe = (pts: [number, number][], seg = 24) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg);
const STACK = lathe([[0.17, 0], [0.19, 0.28], [0.24, 0.38], [0.44, 0.74], [0.48, 0.84], [0.46, 0.9], [0.38, 0.9], [0.3, 0.86]]);
const DOME = lathe([[0.3, 0], [0.3, 0.14], [0.28, 0.22], [0.2, 0.32], [0.1, 0.37], [0.001, 0.385]]);
const BELL = lathe([[0.001, 0.24], [0.06, 0.235], [0.09, 0.2], [0.1, 0.1], [0.13, 0.02], [0.15, 0]]);
const WHISTLE = lathe([[0.03, 0], [0.03, 0.12], [0.055, 0.14], [0.055, 0.3], [0.035, 0.32], [0.001, 0.36]]);
const CHURN = lathe([[0.17, 0], [0.17, 0.42], [0.11, 0.52], [0.09, 0.6], [0.11, 0.62], [0.11, 0.66], [0.001, 0.67]]);
const hipRoof = new THREE.CylinderGeometry(0.22, 1, 1, 4, 1).rotateY(Math.PI / 4);
const M: React.FC<{g?: THREE.BufferGeometry; m: THREE.Material; p: V3; s: V3 | number; r?: V3; sh?: boolean; rc?: boolean}> = ({g = box, m, p, s, r, sh = true, rc = true}) =>
  <mesh geometry={g} material={m} position={p} scale={s as any} rotation={r} castShadow={sh} receiveShadow={rc} />;
const Tb: React.FC<{a: V3; b: V3; r?: number; m: THREE.Material; sh?: boolean}> = ({a, b, r = 0.012, m, sh = true}) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), len = d.length(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return <mesh geometry={cyl} material={m} position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} quaternion={q} scale={[r, len, r]} castShadow={sh} />;
};
/** a box spanning two points in the x-y plane (rods), thickness t (y) and depth d (z) */
const Rod: React.FC<{a: [number, number]; b: [number, number]; z: number; t: number; d?: number; m: THREE.Material}> = ({a, b, z, t, d = 0.05, m}) => {
  const dx = b[0] - a[0], dy = b[1] - a[1];
  return <mesh geometry={box} material={m} position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z]} rotation={[0, 0, Math.atan2(dy, dx)]} scale={[Math.hypot(dx, dy) + t, t, d]} castShadow />;
};

// ======================================================================= train
// v2 proportions: a real 1870s American 4-4-0 scaled by 0.68 (characters are 1.4 m tall): 5 ft drivers on 7.5 ft centres, 4 ft boiler
// on a 7 ft centre line, 4' 8.5" gauge, 15 ft stack top, 7 ft cab, 20 ft tender, 50 ft coaches, 9 ft 2 in body width.
// The splashers are thin fenders over the drivers (only the arc above the running board shows), as on the real engines.
export const LOCO = {smoke: [1.05, 3.12] as [number, number], len: 6.2, tender: [6.45, 10.45] as [number, number]};
const FENDER = new THREE.CylinderGeometry(1, 1, 1, 24, 1, true, -Math.PI / 2, Math.PI).rotateX(-Math.PI / 2);   // upper half shell, axis z
const fenderFace = (R: number, h: number) => { const a = Math.acos(h / R), s = new THREE.Shape(); s.absarc(0, 0, R, Math.PI / 2 - a, Math.PI / 2 + a, false); s.closePath(); return new THREE.ShapeGeometry(s, 16); };
const fenderRim = (R: number, h: number) => { const a = Math.acos(h / R); return new THREE.TorusGeometry(R, 0.022, 6, 16, 2 * a).rotateZ(Math.PI / 2 - a); };

/** spoked wheel, axis z, centre (x, r) on the rail (local y = 0), spun by `a` (rad). Children rotate with it. */
const Wheel: React.FC<{m: RailMats; x: number; z: number; r: number; a: number; cap?: THREE.Material; w?: number; children?: React.ReactNode}> = ({m, x, z, r, a, cap, w = 0.1, children}) => (
  <group position={[x, r, z]} rotation={[0, 0, a]}>
    <mesh geometry={cylZ} material={[m.iron, cap ?? m.wheel, cap ?? m.wheel]} scale={[r, r, w]} castShadow />
    <mesh geometry={cylZ} material={m.iron} scale={[r * 0.97, r * 0.97, w + 0.03]} position={[0, 0, (z > 0 ? -1 : 1) * 0.02]} />{/* flange */}
    {children}
  </group>
);
/** a 2-axle truck (tender / coach) at local x, wheel radius r: wheels, arch-bar side frames, journal boxes, bolster */
const Truck: React.FC<{m: RailMats; x: number; r: number; a: number; base?: number}> = ({m, x, r, a, base = 0.72}) => {
  const G = RAIL.gauge;
  return (<group>
    {[-1, 1].map((s) => <React.Fragment key={s}>
      <Wheel m={m} x={x - base / 2} z={s * G} r={r} a={a} cap={m.wheelS} w={0.08} /><Wheel m={m} x={x + base / 2} z={s * G} r={r} a={a} cap={m.wheelS} w={0.08} />
      <M m={m.black} p={[x, r + 0.1, s * (G + 0.09)]} s={[base + 0.42, 0.05, 0.04]} /><M m={m.black} p={[x, r - 0.08, s * (G + 0.09)]} s={[base * 0.7, 0.04, 0.04]} />
      {[-1, 1].map((e) => <Tb key={e} a={[x + e * base * 0.35, r - 0.08, s * (G + 0.09)]} b={[x + e * (base / 2 + 0.05), r + 0.1, s * (G + 0.09)]} r={0.02} m={m.black} />)}
      {[-1, 1].map((e) => <M key={e} m={m.iron} p={[x + e * base / 2, r, s * (G + 0.1)]} s={[0.13, 0.12, 0.07]} />)}
      <M m={m.black} p={[x, r + 0.02, s * (G + 0.1)]} s={[0.14, 0.16, 0.07]} />
    </React.Fragment>)}
    <M m={m.black} p={[x, r + 0.17, 0]} s={[0.3, 0.1, 2 * G + 0.3]} />
  </group>);
};

/** smoke puffs (world space). xAt(frame) = front x of the train at that frame */
const Smoke: React.FC<{m: RailMats; f: number; xAt: (f: number) => number}> = ({m, f, xAt}) => {
  const out: React.ReactNode[] = [], N = 18, [sx, sy] = LOCO.smoke;
  const v = Math.abs(xAt(f) - xAt(f - 1)), P = v > 0.15 ? 2 : v > 0.03 ? 3 : 5, base = Math.floor(f / P);
  for (let j = 0; j < N; j++) {
    const te = (base - j) * P, age = f - te; if (age < 0) continue;
    const rnd = R(((te * 7919) % 100000 + 100000) % 100000 + 13), life = age / (N * P);
    // a puff leaves the stack with the train's speed, loses it fast (drag), then rises and drifts back on the breeze
    const v0 = xAt(te) - xAt(te - 1), drag = (1 - Math.exp(-age / 6)) * 6;
    const x = xAt(te) + sx + v0 * drag + age * 0.01 + (rnd() - 0.5) * 0.2, y = RAIL.y + sy + Math.pow(age, 0.75) * 0.09 + rnd() * 0.1, z = RAIL.z - age * 0.006 + (rnd() - 0.5) * 0.25;
    const s = (0.16 + Math.min(0.42, age * 0.016)) * (0.8 + rnd() * 0.4), o = Math.min(3, Math.floor(life * 4));
    out.push(<mesh key={j} geometry={sph} material={m.smoke[o]} position={[x, y, z]} scale={[s, s * 0.85, s]} />);
  }
  return <>{out}</>;
};
/** white steam bursts at a world point: start frame f0, direction dir, n puffs (each grows from small, fades out: no pop) */
export const Steam: React.FC<{m: RailMats; f: number; f0: number; at: V3; dir: V3; dur?: number; n?: number; size?: number}> = ({m, f, f0, at, dir, dur = 40, n = 8, size = 0.25}) => {
  if (f < f0 || f > f0 + dur + 30) return null;
  const out: React.ReactNode[] = [];
  for (let i = 0; i < n; i++) {
    for (let k = 0; k < 3; k++) {
      const te = f0 + ((i * 5 + k * 13) % Math.max(1, dur)), age = f - te; if (age < 0 || age > 30) continue;
      const rnd = R(i * 31 + k * 7 + 3), u = age / 30;
      const p: V3 = [at[0] + dir[0] * u * 1.6 + (rnd() - 0.5) * 0.3, at[1] + dir[1] * u * 1.6 + u * u * 0.8, at[2] + dir[2] * u * 1.6 + (rnd() - 0.5) * 0.3];
      out.push(<mesh key={i * 3 + k} geometry={sph} material={m.steam[Math.min(2, Math.floor(u * 3))]} position={p} scale={size * (0.15 + u * 1.6)} />);
    }
  }
  return <>{out}</>;
};

export type TrainP = {x: number; f: number; xAt: (f: number) => number; coaches?: number; bell?: boolean; bob?: number};
export const COACH_L = 10.2, COACH0 = 10.9, COACH_GAP = 0.5;
/** local x of coach i's start (from the loco front) */
export const coachX = (i: number) => COACH0 + i * (COACH_L + COACH_GAP);
export const trainLength = (n: number) => coachX(n) - COACH_GAP;

const Loco: React.FC<{m: RailMats; x: number; f: number; bell: boolean}> = ({m, x, f, bell}) => {
  const G = RAIL.gauge, rD = 0.52, rL = 0.26, aD = -x / rD, aL = -x / rL, rc = 0.2, L = 2.2, yC = 0.7, zC = 0.74, bY = 1.48, bR = 0.42, sR = 0.47, board = 1.03;
  const DR = [2.65, 4.2], ba = bell ? Math.sin(f * 0.42) * 0.55 : 0;
  const face = useMemo(() => fenderFace(0.585, board - rD + 0.005), []), rim = useMemo(() => fenderRim(0.6, board - rD + 0.005), []);
  return (
    <group>
      {/* bar frames, pilot beam, running boards with a narrow red valance */}
      <M m={m.black} p={[2.65, 0.72, 0]} s={[4.5, 0.36, 0.5]} />
      <M m={m.red} p={[0.42, 0.74, 0]} s={[0.14, 0.28, 1.8]} /><M m={m.brass} p={[0.345, 0.74, 0]} s={[0.012, 0.05, 1.8]} sh={false} />
      {[-1, 1].map((s) => <React.Fragment key={s}>
        <M m={m.black} p={[2.65, board, s * 0.79]} s={[4.2, 0.035, 0.34]} />
        <M m={m.red} p={[2.65, board - 0.06, s * 0.955]} s={[4.2, 0.09, 0.025]} /><M m={m.brass} p={[2.65, board + 0.005, s * 0.965]} s={[4.2, 0.016, 0.008]} sh={false} />
        {[0.9, 2.0, 3.4, 4.5].map((bx) => <M key={bx} m={m.black} p={[bx, board - 0.12, s * 0.62]} s={[0.04, 0.22, 0.2]} r={[s * 0.6, 0, 0]} sh={false} />)}
      </React.Fragment>)}
      {/* cowcatcher: fanned red slats from the beam to the tip, iron frame */}
      {Array.from({length: 13}, (_, i) => { const k = (i - 6) / 6; return <Tb key={i} a={[0.36, 0.86, k * 0.88]} b={[-0.62, 0.07, k * 0.26]} r={0.022} m={m.red} />; })}
      <Tb a={[0.36, 0.86, -0.9]} b={[0.36, 0.86, 0.9]} r={0.03} m={m.black} /><Tb a={[-0.62, 0.07, -0.28]} b={[-0.62, 0.07, 0.28]} r={0.028} m={m.black} />
      {[-1, 1].map((s) => <React.Fragment key={s}><Tb a={[0.36, 0.07, s * 0.9]} b={[-0.62, 0.07, s * 0.27]} r={0.028} m={m.black} /><Tb a={[0.36, 0.86, s * 0.9]} b={[0.36, 0.07, s * 0.9]} r={0.026} m={m.black} /></React.Fragment>)}
      <M m={m.brass} g={cylX} p={[0.22, 0.6, 0]} s={[0.3, 0.06, 0.06]} />
      {/* smokebox (front door with number), saddle, boiler with brass bands and jacket seams, handrails */}
      <M m={m.black} g={cylX} p={[0.97, bY, 0]} s={[0.95, sR, sR]} />
      <M m={m.smokebox} g={circ} p={[0.488, bY, 0]} s={sR - 0.02} r={[0, -Math.PI / 2, 0]} sh={false} />
      <M m={m.black} g={TORUS} p={[0.49, bY, 0]} s={sR} r={[0, Math.PI / 2, 0]} sh={false} />
      <M m={m.black} p={[1.35, 1.03, 0]} s={[0.66, 0.42, 1.0]} />
      <M m={m.boiler} g={cylX} p={[3.1, bY, 0]} s={[3.3, bR, bR]} />
      <M m={m.black} g={cylX} p={[1.46, bY, 0]} s={[0.04, sR - 0.01, sR - 0.01]} sh={false} />
      {[1.5, 2.35, 3.25, 4.1, 4.72].map((bx) => <M key={bx} m={m.brass} g={cylX} p={[bx, bY, 0]} s={[0.04, bR + 0.012, bR + 0.012]} sh={false} />)}
      {[1.92, 2.8, 3.68].map((bx) => <M key={bx} m={m.boilerD} g={cylX} p={[bx, bY, 0]} s={[0.012, bR + 0.004, bR + 0.004]} sh={false} />)}
      {[-1, 1].map((s) => <React.Fragment key={s}>
        <Tb a={[0.72, bY + 0.3, s * 0.5]} b={[4.72, bY + 0.3, s * 0.5]} r={0.013} m={m.brass} />
        {[0.85, 1.9, 3.0, 4.0, 4.65].map((hx) => <Tb key={hx} a={[hx, bY + 0.26, s * 0.42]} b={[hx, bY + 0.3, s * 0.5]} r={0.009} m={m.brass} />)}
        <Tb a={[1.25, bY - 0.05, s * 0.44]} b={[1.35, yC + 0.38, s * 0.66]} r={0.045} m={m.black} />{/* outside steam pipe */}
        <Tb a={[4.65, bY - 0.32, s * 0.4]} b={[1.7, board + 0.06, s * 0.6]} r={0.018} m={m.brass} />{/* injector feed */}
        <Tb a={[4.8, 1.3, s * 0.66]} b={[2.4, 1.12, s * 0.66]} r={0.014} m={m.black} />{/* reach rod */}
      </React.Fragment>)}
      {/* balloon stack, headlamp, bell, domes, whistle, sand pipes */}
      <M m={m.black} p={[1.05, bY + sR - 0.03, 0]} s={[0.42, 0.12, 0.38]} />
      <mesh geometry={STACK} material={m.black} position={[1.05, bY + sR - 0.02, 0]} scale={[1.0, 1.25, 1.0]} castShadow />
      <M m={m.brass} g={cyl} p={[1.05, 3.08, 0]} s={[0.465, 0.035, 0.465]} sh={false} />
      <M m={m.iron} g={circ} p={[1.05, 3.06, 0]} s={0.33} r={[-Math.PI / 2, 0, 0]} sh={false} />
      <group position={[0.43, bY + sR + 0.02, 0]}>
        <M m={m.black} p={[0, -0.02, 0]} s={[0.36, 0.05, 0.28]} />
        <M m={m.red} p={[0, 0.22, 0]} s={[0.4, 0.4, 0.42]} /><M m={m.black} p={[0, 0.45, 0]} s={[0.46, 0.05, 0.48]} />
        <M m={m.black} g={cyl} p={[0.02, 0.55, 0]} s={[0.05, 0.12, 0.05]} /><M m={m.brass} p={[-0.205, 0.22, 0]} s={[0.015, 0.37, 0.39]} sh={false} />
        <M m={m.lamp} g={circ} p={[-0.215, 0.22, 0]} s={0.145} r={[0, -Math.PI / 2, 0]} sh={false} />
        <M m={m.brass} g={TORUS} p={[-0.215, 0.22, 0]} s={0.155} r={[0, Math.PI / 2, 0]} sh={false} />
        {[-1, 1].map((s) => <M key={s} m={m.lampPlate} g={plane} p={[0, 0.22, s * 0.212]} s={[0.34, 0.3, 1]} r={[0, s > 0 ? 0 : Math.PI, 0]} sh={false} />)}
      </group>
      <group position={[2.05, bY + bR - 0.02, 0]}>
        <Tb a={[0, 0, -0.14]} b={[0, 0.3, -0.14]} r={0.016} m={m.brass} /><Tb a={[0, 0, 0.14]} b={[0, 0.3, 0.14]} r={0.016} m={m.brass} /><Tb a={[0, 0.3, -0.15]} b={[0, 0.3, 0.15]} r={0.016} m={m.brass} />
        <group position={[0, 0.29, 0]} rotation={[ba, 0, 0]}><mesh geometry={BELL} material={m.brass} position={[0, -0.25, 0]} scale={0.9} castShadow /></group>
      </group>
      <mesh geometry={DOME} material={m.brass} position={[2.95, bY + bR - 0.04, 0]} scale={[0.92, 1.05, 0.92]} castShadow />
      <mesh geometry={DOME} material={m.boiler} position={[3.9, bY + bR - 0.04, 0]} scale={[0.78, 0.85, 0.78]} castShadow />
      <M m={m.brass} g={cyl} p={[3.9, bY + bR + 0.02, 0]} s={[0.235, 0.04, 0.235]} sh={false} />
      {[-1, 1].map((s) => <Tb key={s} a={[3.88, bY + bR + 0.02, s * 0.18]} b={[3.55, board + 0.03, s * 0.64]} r={0.016} m={m.brass} />)}
      <mesh geometry={WHISTLE} material={m.brass} position={[4.55, bY + bR - 0.02, 0]} castShadow />
      {/* cylinders, steam chests, crosshead guides */}
      {[-1, 1].map((s) => <React.Fragment key={s}>
        <M m={m.black} g={cylX} p={[1.35, yC, s * zC]} s={[0.74, 0.22, 0.22]} />
        <M m={m.brass} g={cylX} p={[0.97, yC, s * zC]} s={[0.035, 0.225, 0.225]} sh={false} /><M m={m.brass} g={cylX} p={[1.73, yC, s * zC]} s={[0.035, 0.225, 0.225]} sh={false} />
        <M m={m.boilerD} p={[1.35, yC + 0.3, s * (zC - 0.02)]} s={[0.56, 0.16, 0.28]} /><M m={m.brass} p={[1.35, yC + 0.385, s * (zC - 0.02)]} s={[0.58, 0.012, 0.29]} sh={false} />
        <M m={m.steel} p={[2.15, yC + 0.065, s * zC]} s={[0.84, 0.022, 0.035]} sh={false} /><M m={m.steel} p={[2.15, yC - 0.065, s * zC]} s={[0.84, 0.022, 0.035]} sh={false} />
      </React.Fragment>)}
      {/* thin fenders over the drivers: shell + face + brass rim, only the arc above the running board */}
      {DR.map((wx) => [-1, 1].map((s) => <React.Fragment key={wx + '' + s}>
        <group position={[wx, rD, s * G]}>
          <mesh geometry={FENDER} material={m.redDS} scale={[0.6, 0.6, 0.14]} />
          <mesh geometry={face} material={m.redDS} position={[0, 0, s * 0.07]} />
          <mesh geometry={rim} material={m.brass} position={[0, 0, s * 0.072]} />
        </group>
      </React.Fragment>))}
      {/* leading truck */}
      {[-1, 1].map((s) => <React.Fragment key={s}>
        {[0.85, 1.6].map((wx) => <Wheel key={wx} m={m} x={wx} z={s * G} r={rL} a={aL} cap={m.wheelS} w={0.08} />)}
        <M m={m.black} p={[1.22, rL + 0.06, s * (G + 0.08)]} s={[1.05, 0.06, 0.04]} />
        {[0.85, 1.6].map((wx) => <M key={wx} m={m.iron} p={[wx, rL, s * (G + 0.09)]} s={[0.12, 0.12, 0.06]} />)}
      </React.Fragment>)}
      {/* drivers + crank pins + counterweights, side rods, main rods, crossheads */}
      {[-1, 1].map((s) => {
        const ph = s > 0 ? 0 : Math.PI / 2, th = aD + ph, px = rc * Math.cos(th), py = rc * Math.sin(th);
        const pR: [number, number] = [DR[1] + px, rD + py], pF: [number, number] = [DR[0] + px, rD + py];
        const xc = pR[0] - Math.sqrt(L * L - (pR[1] - yC) ** 2);
        return <React.Fragment key={s}>
          {DR.map((wx) => <Wheel key={wx} m={m} x={wx} z={s * G} r={rD} a={aD}>
            <M m={m.red} p={[-Math.cos(ph) * 0.29, -Math.sin(ph) * 0.29, s * 0.055]} s={[0.17, 0.34, 0.025]} r={[0, 0, ph]} sh={false} />
            <M m={m.brass} g={cylZ} p={[Math.cos(ph) * rc, Math.sin(ph) * rc, s * 0.13]} s={[0.038, 0.038, 0.18]} sh={false} />
            <M m={m.brass} g={cylZ} p={[0, 0, s * 0.065]} s={[0.06, 0.06, 0.035]} sh={false} />
          </Wheel>)}
          <Rod a={pF} b={pR} z={s * 0.64} t={0.065} d={0.03} m={m.steel} />
          <Rod a={[xc, yC]} b={pR} z={s * 0.72} t={0.07} d={0.03} m={m.steel} />
          <M m={m.steel} p={[(1.75 + xc) / 2, yC, s * zC]} s={[xc - 1.75, 0.032, 0.032]} sh={false} />
          <M m={m.brass} p={[xc, yC, s * zC]} s={[0.14, 0.1, 0.06]} />
        </React.Fragment>;
      })}
      {/* firebox between the frames + cab */}
      <M m={m.black} p={[4.0, 0.85, 0]} s={[1.6, 0.8, 0.5]} />
      <group position={[5.47, 0, 0]}>
        <M m={m.cabIn} p={[0, 1.82, 0]} s={[1.35, 1.45, 1.8]} />
        <M m={m.fireGlow} p={[-0.6, 1.4, 0]} s={[0.05, 0.22, 0.3]} sh={false} />
        <M m={m.redD} p={[0, 1.1, 0]} s={[1.5, 0.12, 1.94]} />
        {[-1, 1].map((s) => <React.Fragment key={s}>
          <M m={m.redD} p={[0, 1.53, s * 0.95]} s={[1.5, 0.76, 0.05]} />
          <M m={m.cabSide} g={plane} p={[0, 1.53, s * 0.977]} s={[1.44, 0.72, 1]} r={[0, s > 0 ? 0 : Math.PI, 0]} sh={false} />
          {[-0.7, 0, 0.7].map((px) => <M key={px} m={m.redD} p={[px, 2.22, s * 0.95]} s={[0.1, 0.62, 0.06]} />)}
          {[-0.35, 0.35].map((px) => <React.Fragment key={px}>
            <M m={m.glass} g={plane} p={[px, 2.24, s * 0.955]} s={[0.58, 0.48, 1]} r={[0, s > 0 ? 0 : Math.PI, 0]} sh={false} />
            <M m={m.redD} p={[px, 2.24, s * 0.96]} s={[0.58, 0.03, 0.02]} sh={false} /><M m={m.redD} p={[px, 2.24, s * 0.96]} s={[0.025, 0.48, 0.02]} sh={false} />
          </React.Fragment>)}
          <M m={m.redD} p={[0, 2.56, s * 0.95]} s={[1.5, 0.08, 0.06]} /><M m={m.brass} p={[0, 1.93, s * 0.982]} s={[1.5, 0.022, 0.012]} sh={false} />
          <Tb a={[0.78, 1.15, s * 0.99]} b={[0.78, 2.35, s * 0.99]} r={0.013} m={m.brass} /><Tb a={[-0.78, 1.15, s * 0.99]} b={[-0.78, 2.35, s * 0.99]} r={0.013} m={m.brass} />
          <M m={m.black} p={[0.62, 0.62, s * 0.95]} s={[0.3, 0.03, 0.22]} /><Tb a={[0.5, 0.62, s * 1.05]} b={[0.5, 1.05, s * 1.0]} r={0.012} m={m.black} /><Tb a={[0.74, 0.62, s * 1.05]} b={[0.74, 1.05, s * 1.0]} r={0.012} m={m.black} />
        </React.Fragment>)}
        <M m={m.redD} p={[-0.72, 2.2, 0]} s={[0.05, 0.72, 1.9]} />
        {[-1, 1].map((s) => <M key={s} m={m.glass} g={circ} p={[-0.75, 2.26, s * 0.62]} s={0.15} r={[0, -Math.PI / 2, 0]} sh={false} />)}
        {[-1, 1].map((s) => <M key={s} m={m.brass} g={TORUS} p={[-0.752, 2.26, s * 0.62]} s={0.16} r={[0, Math.PI / 2, 0]} sh={false} />)}
        {/* arched roof with overhang + drip rails + ridge vent */}
        <M m={m.roof} p={[0, 2.69, 0.52]} s={[1.78, 0.05, 1.08]} r={[0.17, 0, 0]} /><M m={m.roof} p={[0, 2.69, -0.52]} s={[1.78, 0.05, 1.08]} r={[-0.17, 0, 0]} />
        <M m={m.roof} g={cylX} p={[0, 2.77, 0]} s={[1.78, 0.04, 0.04]} sh={false} />
        {[-1, 1].map((s) => <M key={s} m={m.redD} p={[0, 2.6, s * 1.04]} s={[1.78, 0.04, 0.03]} sh={false} />)}
        <M m={m.black} p={[0, 2.83, 0]} s={[0.5, 0.08, 0.36]} />
      </group>
    </group>
  );
};

const Tender: React.FC<{m: RailMats; x: number}> = ({m, x}) => {
  const a = -x / 0.29, cx = (LOCO.tender[0] + LOCO.tender[1]) / 2, len = LOCO.tender[1] - LOCO.tender[0];
  return (
    <group>
      <M m={m.black} p={[cx, 0.84, 0]} s={[len, 0.18, 1.9]} />
      <M m={m.redD} p={[cx, 1.43, 0]} s={[len - 0.1, 1.0, 1.9]} />
      {[-1, 1].map((s) => <M key={s} m={m.tenderSide} g={plane} p={[cx, 1.43, s * 0.952]} s={[len - 0.16, 0.94, 1]} r={[0, s > 0 ? 0 : Math.PI, 0]} sh={false} />)}
      {[-1, 1].map((s) => <M key={s} m={m.black} p={[cx - 0.45, 2.05, s * 0.99]} s={[len - 1.0, 0.24, 0.05]} r={[s * 0.32, 0, 0]} />)}
      <M m={m.black} p={[cx - 0.45, 2.05, 0]} s={[0.05, 0.24, 1.9]} />
      <M m={m.black} p={[cx + len / 2 - 0.55, 1.97, 0]} s={[1.0, 0.07, 1.9]} />
      <M m={m.iron} g={cyl} p={[cx + len / 2 - 0.55, 2.04, 0]} s={[0.22, 0.07, 0.22]} /><M m={m.brass} g={cyl} p={[cx + len / 2 - 0.55, 2.09, 0]} s={[0.23, 0.02, 0.23]} sh={false} />
      <M m={m.black} p={[cx - 0.45, 1.94, 0]} s={[len - 1.0, 0.04, 1.88]} />
      {Array.from({length: 40}, (_, i) => { const rr = R(i * 13 + 5); const px = cx - len / 2 + 0.2 + rr() * (len - 1.4), pz = (rr() - 0.5) * 1.6, sc = 0.09 + rr() * 0.11;
        return <mesh key={i} geometry={ico} material={i % 4 ? m.coal : m.coalHi} position={[px, 1.98 + sc * 0.5 + (1 - Math.abs(pz) / 0.85) * 0.16, pz]} scale={[sc * 1.2, sc, sc]} rotation={[rr() * 3, rr() * 3, rr() * 3]} castShadow />; })}
      <Tb a={[LOCO.tender[0] + 0.12, 1.95, 0.7]} b={[LOCO.tender[0] + 0.12, 2.3, 0.7]} r={0.015} m={m.iron} />
      <mesh geometry={TORUS} material={m.iron} position={[LOCO.tender[0] + 0.12, 2.3, 0.7]} rotation={[Math.PI / 2, 0, 0]} scale={0.12} />
      <Truck m={m} x={cx - 1.25} r={0.29} a={a} /><Truck m={m} x={cx + 1.25} r={0.29} a={a} />
      <M m={m.brass} g={cylX} p={[LOCO.tender[1] + 0.12, 0.62, 0]} s={[0.24, 0.06, 0.06]} />
      {[-1, 1].map((s) => <M key={s} m={m.red} g={cyl} p={[LOCO.tender[1] - 0.08, 2.08, s * 0.82]} s={[0.06, 0.12, 0.06]} />)}
    </group>
  );
};

const Coach: React.FC<{m: RailMats; x0: number; i: number; x: number; last: boolean}> = ({m, x0, i, x, last}) => {
  const a = -x / 0.29, L = COACH_L, bx = x0 + L / 2, mat = m.coach[i % m.coach.length] ?? m.coachBody, BL = L - 0.9;
  return (
    <group>
      <M m={m.black} p={[bx, 0.9, 0]} s={[L, 0.12, 2.0]} />
      <M m={m.coachBody} p={[bx, 1.66, 0]} s={[BL, 1.38, 2.0]} />
      {[-1, 1].map((s) => <M key={s} m={mat} g={plane} p={[bx, 1.66, s * 1.004]} s={[BL - 0.04, 1.36, 1]} r={[0, s > 0 ? 0 : Math.PI, 0]} sh={false} />)}
      {[-1, 1].map((e) => <React.Fragment key={e}>
        <M m={m.coachEnd} p={[bx + e * BL / 2, 1.66, 0]} s={[0.04, 1.38, 2.0]} sh={false} />
        <M m={m.woodD} p={[bx + e * (BL / 2 + 0.005), 1.5, 0]} s={[0.04, 1.05, 0.6]} sh={false} />
        <M m={m.glassWarm} g={plane} p={[bx + e * (BL / 2 + 0.03), 1.78, 0]} s={[0.34, 0.38, 1]} r={[0, e > 0 ? Math.PI / 2 : -Math.PI / 2, 0]} sh={false} />
        {[-1, 1].map((s) => <React.Fragment key={s}>
          <Tb a={[bx + e * (L / 2 - 0.02), 0.96, s * 0.95]} b={[bx + e * (L / 2 - 0.02), 1.85, s * 0.95]} r={0.016} m={m.brass} />
          <Tb a={[bx + e * (L / 2 - 0.02), 1.6, s * 0.95]} b={[bx + e * (L / 2 - 0.02), 1.6, s * 0.4]} r={0.016} m={m.brass} />
          <Tb a={[bx + e * (L / 2 - 0.02), 1.6, s * 0.95]} b={[bx + e * (BL / 2 + 0.02), 1.6, s * 0.95]} r={0.016} m={m.brass} />
          <M m={m.black} p={[bx + e * (L / 2 - 0.22), 0.56, s * 0.98]} s={[0.36, 0.035, 0.28]} /><M m={m.black} p={[bx + e * (L / 2 - 0.22), 0.3, s * 0.98]} s={[0.36, 0.035, 0.28]} />
        </React.Fragment>)}
        <M m={m.brass} g={cylX} p={[bx + e * (L / 2 + 0.1), 0.62, 0]} s={[0.22, 0.06, 0.06]} />
      </React.Fragment>)}
      {/* lower roof + clerestory deck with its window strip and ventilators */}
      <M m={m.roofL} p={[bx, 2.42, 0.58]} s={[L, 0.06, 1.25]} r={[0.2, 0, 0]} /><M m={m.roofL} p={[bx, 2.42, -0.58]} s={[L, 0.06, 1.25]} r={[-0.2, 0, 0]} />
      <M m={m.roof} p={[bx, 2.66, 0]} s={[L - 1.5, 0.26, 0.88]} />
      {[-1, 1].map((s) => <M key={s} m={m.clere} g={plane} p={[bx, 2.66, s * 0.445]} s={[L - 1.55, 0.19, 1]} r={[0, s > 0 ? 0 : Math.PI, 0]} sh={false} />)}
      <M m={m.roofL} p={[bx, 2.83, 0.33]} s={[L - 1.3, 0.045, 0.72]} r={[0.16, 0, 0]} /><M m={m.roofL} p={[bx, 2.83, -0.33]} s={[L - 1.3, 0.045, 0.72]} r={[-0.16, 0, 0]} />
      {[1.8, 3.9, 6.0, 8.1].map((vx) => <M key={vx} m={m.black} g={cyl} p={[x0 + vx + 0.15, 2.94, 0]} s={[0.05, 0.1, 0.05]} sh={false} />)}
      {/* trucks + truss rods with queen posts */}
      <Truck m={m} x={x0 + 1.7} r={0.29} a={a} /><Truck m={m} x={x0 + L - 1.7} r={0.29} a={a} />
      {[-0.6, 0.6].map((z) => <React.Fragment key={z}>
        <Tb a={[x0 + 2.4, 0.84, z]} b={[x0 + 3.6, 0.45, z]} r={0.01} m={m.iron} /><Tb a={[x0 + 3.6, 0.45, z]} b={[x0 + L - 3.6, 0.45, z]} r={0.01} m={m.iron} /><Tb a={[x0 + L - 3.6, 0.45, z]} b={[x0 + L - 2.4, 0.84, z]} r={0.01} m={m.iron} />
        {[3.6, L - 3.6].map((qx) => <Tb key={qx} a={[x0 + qx, 0.45, z]} b={[x0 + qx, 0.84, z]} r={0.012} m={m.iron} />)}
      </React.Fragment>)}
      <M m={m.black} p={[bx, 0.68, 0]} s={[1.0, 0.3, 0.5]} />{/* brake cylinder / tool box */}
      {last && [-1, 1].map((s) => <group key={s} position={[x0 + L - 0.05, 2.1, s * 0.85]}><M m={m.black} p={[0, 0, 0]} s={[0.12, 0.18, 0.12]} /><M m={m.lampWarm} g={circ} p={[0.065, 0, 0]} s={0.045} r={[0, Math.PI / 2, 0]} sh={false} /></group>)}
    </group>
  );
};

/** the whole train. world: front at (x, RAIL.y, RAIL.z), facing -x; plus smoke */
export const Train: React.FC<{m: RailMats; t: TrainP}> = ({m, t}) => {
  const n = t.coaches ?? 3, bob = t.bob ?? 0;
  return (
    <>
      <group position={[t.x, RAIL.y, RAIL.z]}>
        <group rotation={[0, 0, bob * 0.01]} position={[0, Math.abs(bob) * 0.004, 0]}>
          <Loco m={m} x={t.x} f={t.f} bell={!!t.bell} />
          <Tender m={m} x={t.x} />
          {Array.from({length: n}, (_, i) => <Coach key={i} m={m} x0={coachX(i)} i={i} x={t.x} last={i === n - 1} />)}
        </group>
      </group>
      <Smoke m={m} f={t.f} xAt={t.xAt} />
    </>
  );
};

// ======================================================================= track
// v2: standard gauge to scale (0.98 m), 1.8 m ties every 0.42 m, rails with head / web / foot, tie plates, narrow ballast shoulder.
export const Track: React.FC<{m: RailMats; x0?: number; x1?: number}> = ({m, x0 = -140, x1 = 140}) => {
  const ties = useMemo(() => {
    const n = Math.floor((x1 - x0) / 0.42), im = new THREE.InstancedMesh(box, m.tie, n), pl = new THREE.InstancedMesh(box, m.iron, n * 2), o = new THREE.Object3D();
    for (let i = 0; i < n; i++) { const rz = ((i * 37) % 7 - 3) * 0.004; o.position.set(x0 + i * 0.42, RAIL.y - 0.145, RAIL.z); o.scale.set(0.16, 0.09, 1.8); o.rotation.set(0, rz, 0); o.updateMatrix(); im.setMatrixAt(i, o.matrix);
      for (const s of [-1, 1]) { o.position.set(x0 + i * 0.42, RAIL.y - 0.097, RAIL.z + s * RAIL.gauge); o.scale.set(0.12, 0.012, 0.16); o.rotation.set(0, 0, 0); o.updateMatrix(); pl.setMatrixAt(i * 2 + (s > 0 ? 1 : 0), o.matrix); } }
    im.receiveShadow = true; im.castShadow = false; pl.receiveShadow = true; return [im, pl];
  }, [m, x0, x1]);
  const ballast = useMemo(() => {
    const s = new THREE.Shape(); s.moveTo(-1.5, 0); s.lineTo(-1.05, 0.22); s.lineTo(1.05, 0.22); s.lineTo(1.5, 0); s.closePath();
    return new THREE.ExtrudeGeometry(s, {depth: x1 - x0, bevelEnabled: false});
  }, [x0, x1]);
  return (
    <group>
      <mesh geometry={ballast} material={m.ballast} position={[x0, RAIL.ground, RAIL.z]} rotation={[0, Math.PI / 2, 0]} receiveShadow />
      <primitive object={ties[0]} /><primitive object={ties[1]} />
      {[-1, 1].map((s) => <React.Fragment key={s}>
        <M m={m.railM} p={[(x0 + x1) / 2, RAIL.y - 0.022, RAIL.z + s * RAIL.gauge]} s={[x1 - x0, 0.044, 0.05]} sh={false} />
        <M m={m.iron} p={[(x0 + x1) / 2, RAIL.y - 0.06, RAIL.z + s * RAIL.gauge]} s={[x1 - x0, 0.04, 0.018]} sh={false} />
        <M m={m.iron} p={[(x0 + x1) / 2, RAIL.y - 0.084, RAIL.z + s * RAIL.gauge]} s={[x1 - x0, 0.012, 0.09]} sh={false} />
      </React.Fragment>)}
    </group>
  );
};

// ======================================================================= station + countryside
const Bench: React.FC<{m: RailMats; p: V3; ry?: number}> = ({m, p, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    {[-0.75, 0.75].map((x) => <React.Fragment key={x}><M m={m.green} p={[x, 0.22, 0]} s={[0.06, 0.44, 0.42]} /><M m={m.green} p={[x, 0.62, 0.2]} s={[0.06, 0.5, 0.06]} r={[-0.15, 0, 0]} /></React.Fragment>)}
    {[-0.12, 0, 0.12].map((z) => <M key={z} m={m.wood} p={[0, 0.46, z]} s={[1.7, 0.04, 0.1]} />)}
    {[0.55, 0.72].map((y) => <M key={y} m={m.wood} p={[0, y, 0.22 + (y - 0.55) * 0.15]} s={[1.7, 0.1, 0.03]} r={[-0.15, 0, 0]} />)}
  </group>
);
const GasLamp: React.FC<{m: RailMats; p: V3}> = ({m, p}) => (
  <group position={p}>
    <M m={m.green} g={cyl} p={[0, 0.12, 0]} s={[0.12, 0.24, 0.12]} /><M m={m.green} g={cyl} p={[0, 1.25, 0]} s={[0.045, 2.3, 0.045]} />
    <M m={m.brass} g={cyl} p={[0, 2.38, 0]} s={[0.07, 0.06, 0.07]} sh={false} />
    <M m={m.green} g={cyl} p={[0, 2.45, 0]} s={[0.12, 0.05, 0.12]} /><M m={m.lampWarm} p={[0, 2.62, 0]} s={[0.2, 0.3, 0.2]} sh={false} />
    <M m={m.green} g={cone} p={[0, 2.86, 0]} s={[0.2, 0.18, 0.2]} /><M m={m.green} g={sph} p={[0, 2.97, 0]} s={0.04} sh={false} />
    <M m={m.green} p={[0, 2.6, 0]} s={[0.22, 0.04, 0.22]} sh={false} />
  </group>
);
const FlowerBarrel: React.FC<{m: RailMats; p: V3; seed: number}> = ({m, p, seed}) => {
  const r = R(seed);
  return (<group position={p}>
    <M m={m.woodD} g={cyl} p={[0, 0.25, 0]} s={[0.3, 0.5, 0.3]} /><M m={m.iron} g={cyl} p={[0, 0.12, 0]} s={[0.31, 0.04, 0.31]} sh={false} /><M m={m.iron} g={cyl} p={[0, 0.4, 0]} s={[0.31, 0.04, 0.31]} sh={false} />
    <M m={m.leaf[1]} g={sph} p={[0, 0.52, 0]} s={[0.3, 0.16, 0.3]} />
    {Array.from({length: 9}, (_, i) => { const a = r() * 6.28, d = r() * 0.24; return <M key={i} m={m.flowers[i % 3]} g={sph} p={[Math.cos(a) * d, 0.62 + r() * 0.08, Math.sin(a) * d]} s={0.06} sh={false} />; })}
  </group>);
};
const Nameboard: React.FC<{m: RailMats; p: V3; w?: number}> = ({m, p, w = 2.8}) => (
  <group position={p}>
    {[-1, 1].map((s) => <M key={s} m={m.green} g={cyl} p={[s * (w / 2 - 0.1), 1.0, 0]} s={[0.05, 2.0, 0.05]} />)}
    <M m={m.green} p={[0, 1.75, 0]} s={[w + 0.12, 0.66, 0.06]} />
    <M m={m.nameboard} g={plane} p={[0, 1.75, 0.035]} s={[w, 0.6, 1]} sh={false} />
    <M m={m.nameboard} g={plane} p={[0, 1.75, -0.035]} s={[w, 0.6, 1]} r={[0, Math.PI, 0]} sh={false} />
  </group>
);
const BaggageCart: React.FC<{m: RailMats; p: V3; ry?: number}> = ({m, p, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <M m={m.wood} p={[0, 0.42, 0]} s={[1.6, 0.06, 0.8]} />
    {[-0.6, 0.6].map((x) => [-0.42, 0.42].map((z) => <M key={x + '' + z} m={m.red} g={cylZ} p={[x, 0.2, z]} s={[0.2, 0.2, 0.05]} />))}
    <Tb a={[-0.8, 0.45, 0]} b={[-1.3, 0.85, 0]} r={0.025} m={m.iron} />
    <M m={m.redD} p={[-0.3, 0.68, 0]} s={[0.8, 0.46, 0.6]} /><M m={m.brass} p={[-0.3, 0.68, 0]} s={[0.82, 0.05, 0.62]} sh={false} />
    <M m={m.green} p={[0.42, 0.62, 0.05]} s={[0.6, 0.34, 0.5]} /><M m={m.woodD} p={[0.38, 0.92, 0]} s={[0.5, 0.26, 0.4]} />
    <M m={m.cream} p={[-0.25, 1.02, 0.05]} s={[0.46, 0.22, 0.34]} /><M m={m.brass} p={[-0.25, 1.02, 0.05]} s={[0.05, 0.23, 0.35]} sh={false} />
  </group>
);
const Churns: React.FC<{m: RailMats; p: V3}> = ({m, p}) => (
  <group position={p}>{[[0, 0], [0.38, 0.1], [0.16, -0.32]].map(([x, z], i) => <mesh key={i} geometry={CHURN} material={m.chrome} position={[x, 0, z]} scale={1.05} castShadow />)}</group>
);
const Tree: React.FC<{m: RailMats; p: V3; s: number; kind: number; seed: number}> = ({m, p, s, kind, seed}) => {
  const r = R(seed);
  if (kind === 1) return (<group position={p} scale={s}>
    <M m={m.trunk} g={cyl} p={[0, 0.4, 0]} s={[0.12, 0.8, 0.12]} />
    {[0, 1, 2].map((k) => <M key={k} m={m.pine} g={cone} p={[0, 1.2 + k * 0.85, 0]} s={[1.1 - k * 0.28, 1.5 - k * 0.2, 1.1 - k * 0.28]} />)}
  </group>);
  return (<group position={p} scale={s}>
    <M m={m.trunk} g={cyl} p={[0, 0.9, 0]} s={[0.16, 1.8, 0.16]} />
    {Array.from({length: 4}, (_, k) => { const a = r() * 6.28, d = k ? 0.6 : 0; return <M key={k} m={m.leaf[(seed + k) % 4]} g={sph} p={[Math.cos(a) * d, 2.2 + r() * 0.6 + (k ? 0 : 0.4), Math.sin(a) * d]} s={0.85 + r() * 0.35} />; })}
  </group>);
};
const Gable: React.FC<{m: THREE.Material; p: V3; w: number; h: number; d: number}> = ({m, p, w, h, d}) => {
  const g = useMemo(() => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(0, h); s.lineTo(w / 2, 0); s.closePath(); const e = new THREE.ExtrudeGeometry(s, {depth: d, bevelEnabled: false}); e.translate(0, 0, -d / 2); return e; }, [w, h, d]);
  return <mesh geometry={g} material={m} position={p} castShadow receiveShadow />;
};

/** wind pump: lattice tower + turning fan (f) */
const WindPump: React.FC<{m: RailMats; p: V3; f: number}> = ({m, p, f}) => (
  <group position={p}>
    {[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b], i) => <Tb key={i} a={[a * 0.9, 0, b * 0.9]} b={[a * 0.15, 7, b * 0.15]} r={0.05} m={m.iron} />)}
    {[1.5, 3, 4.5, 6].map((y) => <M key={y} m={m.iron} p={[0, y, 0]} s={[1.8 - y * 0.22, 0.05, 1.8 - y * 0.22]} sh={false} />)}
    <group position={[0, 7.2, 0.3]} rotation={[0, 0, f * 0.05]}>
      {Array.from({length: 12}, (_, i) => <M key={i} m={i % 2 ? m.white : m.red} p={[Math.cos((i / 12) * 6.28) * 0.9, Math.sin((i / 12) * 6.28) * 0.9, 0]} s={[1.0, 0.22, 0.03]} r={[0.3, 0, (i / 12) * 6.28]} sh={false} />)}
    </group>
    <M m={m.iron} p={[0, 7.2, -0.6]} s={[0.1, 0.1, 1.4]} /><M m={m.red} p={[0, 7.3, -1.4]} s={[0.04, 0.8, 0.9]} />
  </group>
);

/** depot across the track: board-and-batten walls, bay window, hip roof with deep eaves over the far platform, lantern */
const Depot: React.FC<{m: RailMats}> = ({m}) => (
  <group>
    <M m={m.boards} p={[0, 1.65, -2.4]} s={[12, 3.3, 4.4]} />
    <M m={m.wain} p={[0, 0.45, -2.4]} s={[12.04, 0.9, 4.44]} /><M m={m.cream} p={[0, 0.92, -2.4]} s={[12.06, 0.06, 4.46]} sh={false} />
    <M m={m.green} p={[0, 3.25, -2.4]} s={[12.1, 0.12, 4.5]} sh={false} />
    {[-4.6, -3.0, 3.0, 4.6].map((x) => <group key={x} position={[x, 1.75, -0.19]}>
      <M m={m.glassWarm} g={plane} p={[0, 0, 0.01]} s={[0.72, 1.3, 1]} sh={false} />
      <M m={m.green} p={[0, 0.7, 0.03]} s={[0.9, 0.1, 0.08]} /><M m={m.green} p={[0, -0.7, 0.05]} s={[0.96, 0.08, 0.14]} />
      <M m={m.green} p={[-0.41, 0, 0.03]} s={[0.08, 1.4, 0.06]} /><M m={m.green} p={[0.41, 0, 0.03]} s={[0.08, 1.4, 0.06]} /><M m={m.green} p={[0, 0.05, 0.03]} s={[0.72, 0.05, 0.04]} sh={false} />
    </group>)}
    {[-1.7, 1.7].map((x) => <group key={x} position={[x, 0, -0.19]}>
      <M m={m.woodD} p={[0, 1.1, 0.02]} s={[0.9, 2.2, 0.04]} /><M m={m.glassWarm} g={plane} p={[0, 1.6, 0.045]} s={[0.55, 0.6, 1]} sh={false} />
      <M m={m.green} p={[0, 2.25, 0.04]} s={[1.08, 0.12, 0.08]} /><M m={m.green} p={[-0.5, 1.1, 0.04]} s={[0.08, 2.2, 0.08]} /><M m={m.green} p={[0.5, 1.1, 0.04]} s={[0.08, 2.2, 0.08]} />
      <M m={m.brass} g={sph} p={[0.33, 1.05, 0.06]} s={0.035} sh={false} />
    </group>)}
    <group position={[0, 0, 0.12]}>{/* bay window */}
      <M m={m.wain} p={[0, 0.45, 0]} s={[1.9, 0.9, 0.62]} /><M m={m.boards} p={[0, 1.65, 0]} s={[1.9, 1.5, 0.62]} /><M m={m.green} p={[0, 2.45, 0.02]} s={[2.0, 0.14, 0.7]} />
      <M m={m.glassWarm} g={plane} p={[0, 1.7, 0.315]} s={[1.3, 1.1, 1]} sh={false} />
      <M m={m.green} p={[0, 1.7, 0.33]} s={[0.06, 1.1, 0.04]} sh={false} /><M m={m.green} p={[0, 1.15, 0.33]} s={[1.42, 0.08, 0.05]} /><M m={m.green} p={[0, 2.25, 0.33]} s={[1.42, 0.08, 0.05]} />
      <M m={m.tickets} g={plane} p={[0, 2.82, -0.3]} s={[1.4, 0.36, 1]} sh={false} />
    </group>
    <M m={m.depotSign} g={plane} p={[-3.8, 2.75, -0.17]} s={[2.4, 0.7, 1]} sh={false} /><M m={m.depotSign} g={plane} p={[3.8, 2.75, -0.17]} s={[2.4, 0.7, 1]} sh={false} />
    <mesh geometry={hipRoof} material={m.shingles} position={[0, 3.0 + 0.85, -2.03]} scale={[7.3 * 1.4142, 1.7, 3.88 * 1.4142]} castShadow receiveShadow />
    <M m={m.green} p={[0, 3.0, -2.03]} s={[14.62, 0.08, 7.76]} sh={false} />
    {[-6.0, -3.6, -1.2, 1.2, 3.6, 6.0].map((x) => <Tb key={x} a={[x, 2.35, -0.22]} b={[x, 2.97, 1.0]} r={0.035} m={m.green} />)}
    <M m={m.brickF} p={[3.2, 4.4, -3.0]} s={[0.5, 1.6, 0.5]} /><M m={m.black} p={[3.2, 5.23, -3.0]} s={[0.6, 0.08, 0.6]} />
    {/* lantern under the eave (the engine's lamp glow sits on it) */}
    <group position={[0, 2.66, 1.7]}>
      <Tb a={[0, 0.34, 0]} b={[0, 0.16, 0]} r={0.012} m={m.iron} />
      <M m={m.black} g={cone} p={[0, 0.12, 0]} s={[0.13, 0.12, 0.13]} /><M m={m.lampWarm} p={[0, -0.04, 0]} s={[0.14, 0.2, 0.14]} sh={false} /><M m={m.black} p={[0, -0.15, 0]} s={[0.16, 0.03, 0.16]} sh={false} />
    </group>
  </group>
);

const WaterTower: React.FC<{m: RailMats; p: V3}> = ({m, p}) => (
  <group position={p}>
    {[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b], i) => <M key={i} m={m.woodD} p={[a * 1.0, 1.9, b * 1.0]} s={[0.2, 3.8, 0.2]} />)}
    {[[0, 1], [1, 2], [2, 3], [3, 0]].map(([i, j], k) => { const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]]; return <React.Fragment key={k}>
      <Tb a={[c[i][0], 0.3, c[i][1]]} b={[c[j][0], 3.4, c[j][1]]} r={0.04} m={m.woodD} /><Tb a={[c[j][0], 0.3, c[j][1]]} b={[c[i][0], 3.4, c[i][1]]} r={0.04} m={m.woodD} />
    </React.Fragment>; })}
    <M m={m.woodD} p={[0, 3.85, 0]} s={[3.0, 0.14, 3.0]} />
    <mesh geometry={cyl} material={m.staves} position={[0, 4.95, 0]} scale={[1.45, 2.1, 1.45]} castShadow receiveShadow />
    <M m={m.shingles} g={cone} p={[0, 6.55, 0]} s={[1.7, 1.1, 1.7]} /><M m={m.iron} g={sph} p={[0, 7.13, 0]} s={0.1} sh={false} />
    <group position={[0, 4.1, 1.3]} rotation={[0.25, 0, 0]}>
      <M m={m.iron} g={cyl} p={[0, 0, 1.0]} s={[0.12, 2.0, 0.12]} r={[Math.PI / 2, 0, 0]} />
      <M m={m.iron} g={cyl} p={[0, -0.12, 2.0]} s={[0.14, 0.24, 0.14]} />
    </group>
    <Tb a={[0, 4.1, 1.3]} b={[0, 6.2, 1.0]} r={0.015} m={m.iron} />
  </group>
);

const Signal: React.FC<{m: RailMats; p: V3; arm: number}> = ({m, p, arm}) => (
  <group position={p}>
    <M m={m.white} g={cyl} p={[0, 3.0, 0]} s={[0.09, 6.0, 0.09]} /><M m={m.black} g={cone} p={[0, 6.15, 0]} s={[0.13, 0.3, 0.13]} />
    {[0.6, 1.2, 1.8, 2.4, 3.0, 3.6, 4.2].map((y) => <M key={y} m={m.iron} p={[0, y, 0.2]} s={[0.3, 0.03, 0.03]} sh={false} />)}
    {[-0.15, 0.15].map((x) => <Tb key={x} a={[x, 0.3, 0.2]} b={[x, 4.6, 0.2]} r={0.015} m={m.iron} />)}
    <group position={[0, 5.2, 0.1]} rotation={[0, 0, arm]}>
      <M m={m.red} p={[-0.75, 0, 0]} s={[1.3, 0.22, 0.04]} /><M m={m.white} p={[-1.1, 0, 0.022]} s={[0.12, 0.2, 0.01]} sh={false} />
      <group position={[0.22, -0.1, 0]}>
        <M m={m.black} p={[0, 0, 0]} s={[0.3, 0.36, 0.04]} />
        <M m={m.flowers[0]} g={circ} p={[0.05, 0.08, 0.025]} s={0.07} sh={false} /><M m={m.leaf[2]} g={circ} p={[0.05, -0.1, 0.025]} s={0.07} sh={false} />
      </group>
    </group>
    <group position={[0.3, 4.9, 0.1]}><M m={m.black} p={[0, 0, 0]} s={[0.22, 0.3, 0.22]} /><M m={m.lampWarm} g={circ} p={[0, 0, 0.115]} s={0.06} sh={false} /></group>
  </group>
);

/** the whole countryside station (everything except the train). f animates the wind pump, signal = arm angle (0 = stop, 0.7 = clear) */
export const Station: React.FC<{m: RailMats; f: number; tod: Tod; signal?: number}> = ({m, f, tod, signal = 0.7}) => {
  const sky = useMemo(() => { if (!hasDoc) return null; const k = (tod === 'golden' ? 'golden' : 'day'); m.sky[k] ??= (() => { const t = paintSky(LOOK_SKY[k]); t.repeat.set(2, 1); return t; })(); return m.sky[k]; }, [m, tod]);
  const skyM = useMemo(() => new THREE.MeshBasicMaterial({map: sky, side: THREE.BackSide, fog: false}), [sky]);
  const capM = useMemo(() => new THREE.MeshBasicMaterial({color: LOOK_SKY[tod === 'golden' ? 'golden' : 'day'].cap, side: THREE.DoubleSide, fog: false}), [tod]);
  const scenery = useMemo(() => {
    const r = R(99), trees: {p: V3; s: number; kind: number; seed: number}[] = [];
    for (let i = 0; i < 70; i++) { const x = -80 + r() * 160, z = -10 - r() * 45; if (Math.abs(x) < 9 && z > -14) continue; if (x > 10 && x < 18 && z > -12) continue;
      trees.push({p: [x, RAIL.ground, z], s: 0.9 + r() * 0.9, kind: r() < 0.35 ? 1 : 0, seed: i}); }
    for (let i = 0; i < 22; i++) { const x = (r() < 0.5 ? -1 : 1) * (27 + r() * 40), z = 13 + r() * 30; trees.push({p: [x, RAIL.ground, z], s: 0.9 + r() * 0.8, kind: r() < 0.4 ? 1 : 0, seed: 200 + i}); }
    const hills: {p: V3; s: V3; c: number}[] = [];
    for (let i = 0; i < 16; i++) { const z = -70 - r() * 70, x = -150 + i * 20 + r() * 10; hills.push({p: [x, RAIL.ground - 4, z], s: [24 + r() * 24, 10 + r() * 12, 16 + r() * 10], c: i % 4}); }
    return {trees, hills};
  }, []);
  return (
    <group>
      <mesh geometry={useMemo(() => new THREE.CylinderGeometry(190, 190, 150, 48, 1, true), [])} material={skyM} position={[0, 55, 10]} />
      <mesh geometry={circ} material={capM} position={[0, 130, 10]} rotation={[Math.PI / 2, 0, 0]} scale={190} />
      <M m={m.grass} g={plane} p={[0, RAIL.ground, 0]} s={[600, 600, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
      {scenery.hills.map((h, i) => <M key={i} m={m.hill[h.c]} g={sph} p={h.p} s={h.s} sh={false} />)}
      {scenery.trees.map((t, i) => <Tree key={i} m={m} {...t} />)}
      <Track m={m} />
      {/* near platform */}
      <M m={m.brick} p={[0, -0.35, 7.5]} s={[44, 0.7, 6.1]} />
      <M m={m.flags} g={plane} p={[0, 0.001, 7.55]} s={[44, 5.9, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
      <M m={m.coping} p={[0, -0.03, 4.62]} s={[44.1, 0.1, 0.36]} />
      {[-1, 1].map((s) => <M key={s} m={m.coping} p={[s * 22, -0.03, 7.5]} s={[0.3, 0.1, 6.1]} />)}
      {/* canopy */}
      <group position={[PLAT.canopy, 0, 0]}>
        {[-4.5, -1.5, 1.5, 4.5].map((x) => <group key={x} position={[x, 0, 9.1]}>
          <M m={m.green} g={cyl} p={[0, 0.1, 0]} s={[0.14, 0.2, 0.14]} /><M m={m.green} g={cyl} p={[0, 1.45, 0]} s={[0.07, 2.7, 0.07]} />
          <M m={m.cream} g={cyl} p={[0, 2.82, 0]} s={[0.12, 0.08, 0.12]} sh={false} />
          <Tb a={[0, 2.3, 0]} b={[0, 2.88, -1.6]} r={0.035} m={m.green} /><Tb a={[0, 2.5, 0]} b={[0, 2.88, 0.6]} r={0.03} m={m.green} />
        </group>)}
        <M m={m.corr} p={[0, 3.0, 7.7]} s={[10.4, 0.08, 4.4]} r={[-0.07, 0, 0]} />
        <M m={m.green} p={[0, 2.9, 7.7]} s={[10.4, 0.06, 4.3]} r={[-0.07, 0, 0]} sh={false} />
        <M m={m.green} p={[0, 3.1, 5.5]} s={[10.5, 0.12, 0.06]} />
        <M m={m.valance} g={plane} p={[0, 2.83, 5.5]} s={[10.5, 0.42, 1]} sh={false} />
        {[-1, 1].map((s) => <M key={s} m={m.valanceS} g={plane} p={[s * 5.22, 2.86, 7.7]} s={[4.3, 0.42, 1]} r={[0, s * Math.PI / 2, 0]} sh={false} />)}
        <group position={[0, 2.42, 6.2]}>
          <Tb a={[0, 0.55, 0]} b={[0, 0.25, 0]} r={0.02} m={m.iron} />
          <M m={m.green} g={cylZ} p={[0, 0, 0]} s={[0.3, 0.3, 0.12]} />
          <M m={m.clock} g={circ} p={[0, 0, 0.065]} s={0.26} sh={false} /><M m={m.clock} g={circ} p={[0, 0, -0.065]} s={0.26} r={[0, Math.PI, 0]} sh={false} />
          <M m={m.brass} g={sph} p={[0, 0.32, 0]} s={0.06} sh={false} />
        </group>
      </group>
      {PLAT.benches.map((x) => <Bench key={x} m={m} p={[x, 0, 9.5]} ry={Math.PI} />)}
      <BaggageCart m={m} p={[PLAT.cart[0], 0, PLAT.cart[1]]} ry={0.25} /><Churns m={m} p={[PLAT.churns, 0, 9.3]} />
      {PLAT.barrels.map((x, i) => <FlowerBarrel key={x} m={m} p={[x, 0, 9.5]} seed={i + 3} />)}
      {PLAT.lamps.map((x) => <GasLamp key={x} m={m} p={[x, 0, 9.7]} />)}
      <Nameboard m={m} p={[PLAT.board, 0, 9.6]} />
      {/* far platform + depot */}
      <M m={m.brickF} p={[0, -0.35, 0.72]} s={[20, 0.7, 1.86]} />
      <M m={m.flagsF} g={plane} p={[0, 0.001, 0.72]} s={[20, 1.86, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
      <M m={m.coping} p={[0, -0.03, 1.5]} s={[20.1, 0.1, 0.3]} />
      <Depot m={m} />
      <Nameboard m={m} p={[-8.2, 0, 0.6]} w={2.6} /><Bench m={m} p={[6.8, 0, 0.3]} />
      <GasLamp m={m} p={[8.6, 0, 0.5]} /><GasLamp m={m} p={[-6.6, 0, 0.5]} />
      <WaterTower m={m} p={[14, RAIL.ground, -1.6]} />
      <Signal m={m} p={[-16, RAIL.ground, 1.0]} arm={signal} />
      {/* telegraph line */}
      {Array.from({length: 11}, (_, i) => -60 + i * 12).map((x) => <group key={x} position={[x, RAIL.ground, -7]}>
        <M m={m.woodD} g={cyl} p={[0, 2.8, 0]} s={[0.08, 5.6, 0.08]} /><M m={m.woodD} p={[0, 5.2, 0]} s={[0.06, 0.08, 1.2]} />
        {[-0.5, -0.2, 0.2, 0.5].map((z) => <M key={z} m={m.white} g={cyl} p={[0, 5.3, z]} s={[0.035, 0.1, 0.035]} sh={false} />)}
      </group>)}
      {[-0.5, -0.2, 0.2, 0.5].map((z) => <Tb key={z} a={[-60, RAIL.ground + 5.33, -7 + z]} b={[60, RAIL.ground + 5.33, -7 + z]} r={0.008} m={m.black} sh={false} />)}
      {/* farm: barn + wind pump + fence */}
      <group position={[-34, RAIL.ground, -26]} rotation={[0, 0.4, 0]}>
        <M m={m.barn} p={[0, 2.2, 0]} s={[7, 4.4, 9]} />
        <Gable m={m.barn} p={[0, 4.4, 0]} w={7} h={2.6} d={9} />
        <M m={m.roof} p={[-1.8, 5.75, 0]} s={[4.3, 0.12, 9.4]} r={[0, 0, 0.64]} /><M m={m.roof} p={[1.8, 5.75, 0]} s={[4.3, 0.12, 9.4]} r={[0, 0, -0.64]} />
        <M m={m.white} p={[3.51, 1.6, 0]} s={[0.04, 3.0, 3.0]} sh={false} /><M m={m.barn} p={[3.53, 1.6, 0]} s={[0.04, 2.6, 2.6]} sh={false} />
        <Tb a={[3.56, 0.3, -1.3]} b={[3.56, 2.9, 1.3]} r={0.06} m={m.white} /><Tb a={[3.56, 0.3, 1.3]} b={[3.56, 2.9, -1.3]} r={0.06} m={m.white} />
      </group>
      <WindPump m={m} p={[-24, RAIL.ground, -22]} f={f} />
      {Array.from({length: 30}, (_, i) => -50 + i * 3).map((x) => <M key={x} m={m.white} p={[x, RAIL.ground + 0.5, -12]} s={[0.1, 1.0, 0.1]} sh={false} />)}
      {[0.35, 0.75].map((y) => <M key={y} m={m.white} p={[-6.5, RAIL.ground + y, -12]} s={[87, 0.08, 0.05]} sh={false} />)}
    </group>
  );
};
