// ENGINE kit "himachal": a Himachal hill town in the style of a Kullu-valley resort town (Manali-like). CatchMyCash original design:
// no real buildings, temples, hotels or brands are copied; shop and hotel names are invented.
//   Bazaar : a stone-paved street on a terrace above the river. Kath-kuni houses (alternating stone + deodar-wood courses, slate
//            roofs, carved wooden balconies) and modern guesthouses (pastel render, steel balconies, coloured tin roofs); shops with
//            woollens, shawls, a café, trekking gear, handicrafts, bakery, spices. Momo stall (steamer + steam), apple stall,
//            prayer flags over the street, a parapet with a milestone.
//   Valley : retaining wall, a glacial river with rapids and boulders, a suspension footbridge with prayer flags, a far slope with
//            apple orchards, deodar forest and houses; houses stacked up the hill behind the bazaar; a wooden pagoda temple among
//            giant deodars at the west end.
//   Peaks  : a 3D ring of Himalayan mountains (snow above ~70 m model), clouds on their flanks, deep blue sky.
// Distant geometry (terrain, forest, peaks, hill houses) has fog: false and its own baked aerial haze, so the valley stays readable
// past the engine fog (far 120 m). Scale: real dimensions x 0.68 (characters 1.4 m). World layout (rendered instead of the town):
//   street (people at y 0): x -58..42, z -1.6..6.2    buildings: front z -1.6, back z -11    parapet z 6.2..6.75
//   river: water y -6.5, z 12..24 (flows to +x)       bridge: x 15, z 6.75..34      temple: (-47, 0, -7)    hill behind: z < -11
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {lookToon as toon, LOOK_SKY, type Tod} from '../../look/look';
import {drawWood, drawMatcap, INK} from '../../look/draw';
import type {V3} from '../../core/clock';

export const HIM = {
  street: {x0: -58, x1: 42, z0: -1.6, z1: 6.2}, front: -1.6, back: -11, parapet: [6.2, 6.75] as [number, number],
  river: {y: -6.5, z0: 12, z1: 24}, bridge: {x: 15, z0: 6.75, z1: 34, w: 1.3}, temple: [-47, -7] as [number, number],
  momo: [-5.6, 3.3] as [number, number], apples: [10.8, 3.6] as [number, number], milestone: [-40, 5.55] as [number, number],
  flags: [-21, 2.0, 25] as number[], deodars: [[-40, -13, 14], [-57, -2.5, 15], [-53, -15, 16], [-45, -18, 13], [37, -4, 12]] as [number, number, number][],
  g: 2.2, fl: 2.0,   // ground-floor (shop) height, upper-floor height (3.2 m / 2.95 m real)
};
/** buildings west to east: [x0, width, kind, shop sign, tagline, board, letters, interior, hotel name, roof colour] */
export const BLDS: [number, number, 'kath' | 'hotel', string, string, string, string, number, string, string][] = [
  [-35, 8, 'kath', 'HIMALAYAN WOOLLENS', 'SWEATERS · CAPS · SOCKS', '#7a2a2a', '#ffe7a8', 0, '', ''],
  [-27, 9, 'hotel', 'TREK & RENT', 'JACKETS · BOOTS · TENTS', '#1f4f7a', '#ffffff', 3, 'HOTEL SNOW VIEW', '#2a6ab8'],
  [-18, 7, 'kath', 'KULLU SHAWL HOUSE', 'HANDLOOM · PURE WOOL', '#2f5a3a', '#f6e2a0', 1, '', ''],
  [-11, 9, 'hotel', 'PINE CAFE', 'COFFEE · CAKES · MAGGI', '#5a3a22', '#ffd890', 2, 'APPLE VALLEY STAY', '#3f9a4a'],
  [-2, 7, 'kath', 'SILVER & STONES', 'HANDICRAFTS', '#2a2a3a', '#e6e6f0', 4, '', ''],
  [5, 9, 'hotel', 'HILL BAKERY', 'BREAD · COOKIES · PIES', '#c8542a', '#fff3dc', 5, 'HOTEL DEODAR', '#c8342a'],
  [14, 7, 'kath', 'MOUNTAIN SPICES', 'SAFFRON · TEA · HONEY', '#8a5a1a', '#fff0c0', 6, '', ''],
  [21, 9, 'hotel', 'SNOWLINE TREKS', 'GUIDES · CAMPS · RAFTING', '#1d6a6a', '#ffffff', 3, 'RIVERSIDE INN', '#1f8a8a'],
];

const FONT = '"Archivo Black", Impact, sans-serif';
const hasDoc = typeof document !== 'undefined';
const canvas = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
const tex = (c: HTMLCanvasElement, rep = false) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const R = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const smooth = (u: number) => { const k = clamp(u); return k * k * (3 - 2 * k); };

// ======================================================================= ground (one function for the mesh, the houses and the trees)
const hash = (x: number, y: number) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vnoise = (x: number, y: number) => { const xi = Math.floor(x), yi = Math.floor(y), u = smooth(x - xi), v = smooth(y - yi);
  const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; };
const fbm = (x: number, y: number, o = 4) => { let s = 0, a = 0.5, f = 1, n = 0; for (let i = 0; i < o; i++) { s += vnoise(x * f, y * f) * a; n += a; a *= 0.5; f *= 2.03; } return s / n; };
/** the mountain ring: grows from r 105 m to full height at r ~235 m, lower along the river axis (the valley continues) */
function mountain(x: number, z: number) {
  const r = Math.hypot(x, z), th = Math.atan2(z, x), t = smooth((r - 105) / 130); if (t <= 0) return 0;
  const ridge = 0.5 + 0.22 * Math.sin(3 * th + 0.7) + 0.14 * Math.sin(5 * th + 2.1) + 0.1 * Math.abs(Math.sin(9 * th + 0.3));
  const peaks = 1 - Math.abs(fbm(x * 0.008 + 10, z * 0.008, 4) * 2 - 1), rough = fbm(x * 0.012, z * 0.012, 5);
  return 118 * t * (0.45 * ridge + 0.38 * peaks + 0.3 * rough) * (1 - 0.5 * Math.exp(-(((z - 18) / 70) ** 2)));
}
/** ground height (m) at x, z: street terrace 0, river bed -7.2, far slope up to ~40, hill behind the bazaar up to ~40, then the peaks */
export function himGround(x: number, z: number) {
  let y: number;
  if (z <= -11) y = Math.min((-11 - z) * 0.5, 40) + (fbm(x * 0.05, z * 0.05) - 0.5) * 4 * clamp((-11 - z) / 12);
  else if (z <= 6.2) y = 0;
  else if (z <= 7.6) y = -6.3 * (z - 6.2) / 1.4;
  else if (z <= 11.5) y = -6.3 + (fbm(x * 0.3, z * 0.3) - 0.5) * 0.3;
  else if (z <= 24.5) y = -7.2;
  else if (z <= 27) y = -6.3;
  else if (z <= 40) y = -6.3 + (z - 27) * 0.95;
  else y = 6.05 + Math.min(z - 40, 80) * 0.42 + (fbm(x * 0.03, z * 0.03) - 0.5) * 8 * clamp((z - 40) / 20);
  return y + mountain(x, z);
}

// ======================================================================= painters
/** kath-kuni wall: courses of dry stone between deodar beams, beam ends showing. 1 tile = 1 m (wood 0.12 m, stone 0.34 m) */
function paintKathKuni() {
  const [c, g] = canvas(256, 256), rnd = R(5);
  for (let band = 0; band < 2; band++) { const y0 = band * 128;
    g.fillStyle = '#8a5a34'; g.fillRect(0, y0, 256, 30); g.fillStyle = 'rgba(255,220,170,.18)'; g.fillRect(0, y0, 256, 5); g.fillStyle = 'rgba(40,18,6,.35)'; g.fillRect(0, y0 + 26, 256, 4);
    for (let k = 0; k < 7; k++) { g.strokeStyle = 'rgba(40,18,6,.25)'; g.lineWidth = 1.5; g.beginPath(); const yy = y0 + 6 + rnd() * 18; g.moveTo(0, yy); g.lineTo(256, yy + (rnd() - 0.5) * 3); g.stroke(); }
    g.fillStyle = '#9b958a'; g.fillRect(0, y0 + 30, 256, 98);
    for (let r = 0; r < 4; r++) for (let x = -20; x < 256;) { const w = 26 + rnd() * 34, h = 20 + rnd() * 4, v = Math.floor(120 + rnd() * 60);
      g.fillStyle = `rgb(${v + 10},${v + 4},${v - 8})`; g.beginPath(); g.roundRect(x + 2, y0 + 32 + r * 24, w - 3, h, 6); g.fill();
      g.fillStyle = 'rgba(255,255,255,.12)'; g.fillRect(x + 4, y0 + 33 + r * 24, w - 8, 3); x += w; }
  }
  return tex(c, true);
}
/** slate roof: overlapping grey stone slabs in rows. 1 tile = 1 m */
function paintSlate() {
  const [c, g] = canvas(256, 256), rnd = R(12); g.fillStyle = '#4a4c54'; g.fillRect(0, 0, 256, 256);
  for (let r = 0; r < 8; r++) for (let i = -1; i < 6; i++) { const x = i * 48 + (r % 2) * 24, y = r * 32, v = Math.floor(96 + rnd() * 40);
    g.fillStyle = `rgb(${v - 6},${v},${v + 10})`; g.beginPath(); g.moveTo(x + 2, y); g.lineTo(x + 46, y); g.lineTo(x + 46, y + 24); g.lineTo(x + 24, y + 31); g.lineTo(x + 2, y + 24); g.closePath(); g.fill();
    g.fillStyle = 'rgba(255,255,255,.12)'; g.fillRect(x + 4, y + 2, 40, 3); g.strokeStyle = 'rgba(30,30,40,.5)'; g.lineWidth = 1.5; g.stroke(); }
  return tex(c, true);
}
/** corrugated tin: ribs down the slope, a little rust and fading. 1 tile = 1 m */
function paintTin(base: string, seed: number) {
  const [c, g] = canvas(128, 128), rnd = R(seed); g.fillStyle = base; g.fillRect(0, 0, 128, 128);
  for (let x = 0; x < 128; x += 8) { g.fillStyle = 'rgba(255,255,255,.22)'; g.fillRect(x, 0, 2, 128); g.fillStyle = 'rgba(0,0,0,.2)'; g.fillRect(x + 5, 0, 3, 128); }
  for (let i = 0; i < 8; i++) { g.fillStyle = `rgba(${rnd() > 0.6 ? '140,70,30' : '255,255,255'},.08)`; g.fillRect(rnd() * 128, rnd() * 128, 6 + rnd() * 20, 4 + rnd() * 30); }
  g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, 0, 128, 2);
  return tex(c, true);
}
/** stone paving (big irregular slabs). 1 tile = 2 m */
function paintPaving() {
  const [c, g] = canvas(512, 512), rnd = R(31); g.fillStyle = '#6a6660'; g.fillRect(0, 0, 512, 512);
  for (let r = 0; r < 6; r++) for (let x = 0; x < 512;) { const w = 60 + rnd() * 70, y = r * 85.33, v = Math.floor(150 + rnd() * 40);
    g.fillStyle = `rgb(${v},${v - 4},${v - 12})`; g.beginPath(); g.roundRect(x + 3, y + 3, Math.min(w, 512 - x) - 6, 79, 8); g.fill();
    for (let k = 0; k < 40; k++) { g.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,.07)' : 'rgba(40,30,20,.08)'; g.fillRect(x + rnd() * w, y + rnd() * 80, 3, 3); }
    g.fillStyle = 'rgba(255,255,255,.14)'; g.fillRect(x + 8, y + 5, w - 16, 3); x += w; }
  return tex(c, true);
}
/** rubble stone wall (retaining wall, plinths). 1 tile = 1 m */
function paintRubble(base = 150, seed = 8) {
  const [c, g] = canvas(256, 256), rnd = R(seed); g.fillStyle = '#4a463e'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 70; i++) { const x = rnd() * 256, y = rnd() * 256, rx = 14 + rnd() * 18, ry = 9 + rnd() * 10, v = Math.floor(base - 20 + rnd() * 40);
    for (const [dx, dy] of [[0, 0], [256, 0], [-256, 0], [0, 256], [0, -256]]) { g.fillStyle = `rgb(${v + 6},${v},${v - 10})`; g.beginPath(); g.ellipse(x + dx, y + dy, rx, ry, rnd() * 0.4, 0, 7); g.fill();
      g.fillStyle = 'rgba(255,255,255,.12)'; g.beginPath(); g.ellipse(x + dx - 2, y + dy - ry * 0.45, rx * 0.7, 2.5, 0, 0, 7); g.fill(); } }
  return tex(c, true);
}
/** guesthouse render, pastel, with a soft dirt line at the bottom */
function paintRender(base: string, seed: number) {
  const [c, g] = canvas(256, 256), rnd = R(seed); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 30; i++) { const x = rnd() * 256, y = rnd() * 256, r = 20 + rnd() * 50, gr = g.createRadialGradient(x, y, 2, x, y, r);
    gr.addColorStop(0, `rgba(${rnd() > 0.5 ? '255,255,250' : '80,60,50'},.06)`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); }
  return tex(c, true);
}
/** glacial river: milky turquoise with white foam streaks (the texture scrolls along x) */
function paintRiver() {
  const [c, g] = canvas(512, 256), rnd = R(44); const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, '#5ea8b8'); gr.addColorStop(0.5, '#78c2cc'); gr.addColorStop(1, '#5ea8b8'); g.fillStyle = gr; g.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 260; i++) { const x = rnd() * 512, y = rnd() * 256, w = 20 + rnd() * 90; g.strokeStyle = `rgba(255,255,255,${0.25 + rnd() * 0.5})`; g.lineWidth = 1 + rnd() * 3;
    g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + w * 0.3, y - 3, x + w * 0.6, y + 3, x + w, y); g.stroke(); if (x + w > 512) { g.beginPath(); g.moveTo(x - 512, y); g.lineTo(x + w - 512, y); g.stroke(); } }
  return tex(c, true);
}
/** shop interior by kind (0 woollens, 1 shawls, 2 café, 3 trek gear, 4 handicrafts, 5 bakery, 6 spices) */
function paintShop(kind: number, seed: number) {
  const [c, g] = canvas(512, 256), rnd = R(seed);
  g.fillStyle = ['#e8d6b8', '#efe0c4', '#e9d2b0', '#dfe6ee', '#e6dccc', '#f6e4c8', '#efdcb4'][kind]; g.fillRect(0, 0, 512, 256);
  const lamp = g.createRadialGradient(256, 0, 10, 256, 0, 300); lamp.addColorStop(0, 'rgba(255,240,200,.5)'); lamp.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = lamp; g.fillRect(0, 0, 512, 256);
  const C = ['#c8342a', '#2a6ab8', '#f2b234', '#3f9a4a', '#8a3a8a', '#e86a3a', '#1d2a44', '#f4ead6'];
  if (kind === 1) { for (let i = 0; i < 12; i++) { const x = 16 + i * 41, base = C[i % 8]; g.fillStyle = base; g.fillRect(x, 20, 34, 170);
      for (let b = 0; b < 4; b++) { g.fillStyle = C[(i + b + 3) % 8]; g.fillRect(x, 150 - b * 10, 34, 5); g.fillRect(x, 40 + b * 10, 34, 4); }
      g.strokeStyle = 'rgba(36,23,38,.4)'; g.lineWidth = 2; g.strokeRect(x, 20, 34, 170); } }
  else for (let r = 0; r < 4; r++) { const y = 26 + r * 46; g.fillStyle = '#7a5032'; g.fillRect(14, y + 34, 484, 6);
    for (let x = 20; x < 490;) { const w = kind === 6 ? 18 : 22 + rnd() * 20, h = kind === 0 ? 10 + rnd() * 18 : 14 + rnd() * 18;
      g.fillStyle = kind === 6 ? ['#f2b234', '#c8542a', '#8a5a1a', '#d8c070'][Math.floor(rnd() * 4)] : C[Math.floor(rnd() * 8)];
      if (kind === 3 && r < 2) { g.fillRect(x, y - 6, w, 40); g.fillStyle = 'rgba(0,0,0,.2)'; g.fillRect(x + w / 2 - 1, y - 6, 2, 40); }
      else { g.fillRect(x, y + 34 - h, w, h); if (kind === 0) { g.fillStyle = 'rgba(255,255,255,.25)'; g.fillRect(x, y + 34 - h + 3, w, 2); } }
      g.strokeStyle = 'rgba(36,23,38,.35)'; g.lineWidth = 1.5; g.strokeRect(x, y + 34 - h, w, h); x += w + 4; } }
  g.fillStyle = '#6a4630'; g.fillRect(40, 204, 432, 52); g.fillStyle = 'rgba(255,255,255,.25)'; g.fillRect(40, 204, 432, 5);
  if (kind === 2 || kind === 5) for (let i = 0; i < 12; i++) { g.fillStyle = ['#f4d090', '#c87a3a', '#f8e8d0'][i % 3]; g.beginPath(); g.ellipse(70 + i * 32, 222, 12, 8, 0, 0, 7); g.fill(); }
  g.fillStyle = '#5a3a4a'; g.beginPath(); g.arc(380, 150, 14, 0, 7); g.fill(); g.fillRect(362, 162, 36, 42);
  g.lineWidth = 6; g.strokeStyle = INK; g.strokeRect(0, 0, 512, 256);
  return tex(c);
}
function paintSign(name: string, tag: string, bg: string, fg: string) {
  const [c, g] = canvas(1024, 128); g.fillStyle = bg; g.fillRect(0, 0, 1024, 128);
  const sh = g.createLinearGradient(0, 0, 0, 128); sh.addColorStop(0, 'rgba(255,255,255,.18)'); sh.addColorStop(0.5, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(0,0,0,.18)'); g.fillStyle = sh; g.fillRect(0, 0, 1024, 128);
  g.lineWidth = 5; g.strokeStyle = fg; g.strokeRect(10, 10, 1004, 108);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 60px ${FONT}`; const w = g.measureText(name).width, sx = Math.min(1, 900 / w);
  g.save(); g.translate(512, 54); g.scale(sx, 1); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillText(name, 3, 4); g.fillStyle = fg; g.fillText(name, 0, 0); g.restore();
  if (tag) { g.font = `900 18px ${FONT}`; g.fillStyle = fg; g.fillText(tag, 512, 102); }
  g.lineWidth = 6; g.strokeStyle = INK; g.strokeRect(0, 0, 1024, 128); return tex(c);
}
function paintMilestone(town: string, km: number) {
  const [c, g] = canvas(256, 320); g.fillStyle = '#f6f2e6'; g.fillRect(0, 0, 256, 320); g.fillStyle = '#f2c230'; g.fillRect(0, 0, 256, 120);
  g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 44px ${FONT}`; const w = g.measureText(town).width; g.save(); g.translate(128, 190); g.scale(Math.min(1, 220 / w), 1); g.fillText(town, 0, 0); g.restore();
  g.font = `900 64px ${FONT}`; g.fillText(String(km), 128, 260); g.lineWidth = 6; g.strokeStyle = INK; g.strokeRect(0, 0, 256, 320); return tex(c);
}
/** stall boards */
function paintBoard(lines: [string, number][], bg: string, fg: string) {
  const [c, g] = canvas(512, 192); g.fillStyle = bg; g.fillRect(0, 0, 512, 192); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = fg;
  lines.forEach(([t, s], i) => { g.font = `900 ${s}px ${FONT}`; const w = g.measureText(t).width; g.save(); g.translate(256, 192 * (i + 0.5) / lines.length); g.scale(Math.min(1, 470 / w), 1); g.fillText(t, 0, 0); g.restore(); });
  g.lineWidth = 8; g.strokeStyle = INK; g.strokeRect(0, 0, 512, 192); return tex(c);
}
/** sky: deep mountain blue, high clouds; no painted hills (the peaks are 3D) */
function paintSky(SK: (typeof LOOK_SKY)['day']) {
  const [c, g] = canvas(4096, 512), rnd = R(17), gr = g.createLinearGradient(0, 0, 0, 512);
  SK.stops.forEach(([k, col]) => gr.addColorStop(k, col)); g.fillStyle = gr; g.fillRect(0, 0, 4096, 512);
  if (SK.glow) { const gl = g.createLinearGradient(0, 512 * (SK.glow[0] - 0.22), 0, 512 * (SK.glow[0] + 0.06)); gl.addColorStop(0, 'rgba(0,0,0,0)'); gl.addColorStop(0.8, SK.glow[1]); gl.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gl; g.fillRect(0, 0, 4096, 512); }
  for (let i = 0; i < 18; i++) { const x = rnd() * 4096, y = 90 + rnd() * 170, s = 0.6 + rnd() * 1.1; g.fillStyle = SK.cloud;
    for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(x + k * 34 * s, y - Math.sin((k / 5) * Math.PI) * 20 * s, 44 * s, 22 * s, 0, 0, 7); g.fill(); }
    g.fillStyle = SK.cloudShade; g.beginPath(); g.ellipse(x + 85 * s, y + 13 * s, 120 * s, 8 * s, 0, 0, 7); g.fill(); }
  return tex(c, true);
}

// ======================================================================= materials
export const useHimachalMats = (opt: {town?: string; km?: number} = {}) => useMemo(() => {
  const town = opt.town ?? 'MANALI', km = opt.km ?? 2;
  const mc = (k: 'chrome' | 'brass') => new THREE.MeshMatcapMaterial({matcap: drawMatcap(k)});
  const T = (f: () => THREE.Texture, color: string, extra: THREE.MeshToonMaterialParameters = {}) => hasDoc ? toon({map: f(), ...extra}) : toon({color, ...extra});
  const nf = <M extends THREE.Material>(m: M) => { m.fog = false; return m; };
  const mats = {
    kath: T(paintKathKuni, '#8a7a6a'), slate: T(paintSlate, '#5a5c64'), paving: T(paintPaving, '#9a948a'), rubble: T(() => paintRubble(), '#8a8478'), rubbleD: T(() => paintRubble(120, 3), '#706a60'),
    tin: BLDS.map((b, i) => T(() => paintTin(b[9] || '#c8342a', 50 + i), b[9] || '#c8342a')), render: ['#f4e6c8', '#e8f0e0', '#f6d8c8', '#e0ecf4'].map((b, i) => T(() => paintRender(b, 60 + i), b)),
    wood: T(() => drawWood('#8a5a34', {planks: 4, seed: 7}), '#8a5a34'), woodD: T(() => drawWood('#5e3a20', {planks: 3, seed: 9, dark: 0.3}), '#5e3a20'), woodV: T(() => drawWood('#9a6a3c', {planks: 5, vertical: true, seed: 2}), '#9a6a3c'),
    shingle: T(() => drawWood('#6a4428', {planks: 8, seed: 21, dark: 0.35}), '#6a4428'), carve: toon({color: '#c89a5a'}), paintR: toon({color: '#b8342a'}), paintG: toon({color: '#2f7a4a'}), paintY: toon({color: '#e8b030'}), white: toon({color: '#f4f0e6'}), black: toon({color: '#2c2b30'}),
    shop: hasDoc ? BLDS.map((b, i) => new THREE.MeshBasicMaterial({map: paintShop(b[7], 70 + i), color: new THREE.Color(1.06, 1.02, 0.96)})) : [toon({color: '#e8d6b8'})],
    sign: hasDoc ? BLDS.map((b) => toon({map: paintSign(b[3], b[4], b[5], b[6]), emissive: new THREE.Color('#ffffff'), emissiveIntensity: 0.1})) : [toon({color: '#7a2a2a'})],
    hotelSign: hasDoc ? BLDS.map((b) => b[8] ? toon({map: paintSign(b[8], '', '#f6f2e6', '#2a3a5a'), emissive: new THREE.Color('#ffffff'), emissiveIntensity: 0.1}) : null) : [],
    glass: new THREE.MeshBasicMaterial({color: new THREE.Color(0.75, 0.86, 0.95), transparent: true, opacity: 0.16, depthWrite: false}),
    window: toon({color: '#3a4a5c'}, 0.6), frame: toon({color: '#f0ebe0'}), steel: mc('chrome'), brass: mc('brass'), alu: mc('chrome'),
    river: hasDoc ? nf(toon({map: paintRiver(), transparent: true, opacity: 0.94, emissive: new THREE.Color('#2a6a7a'), emissiveIntensity: 0.25})) : toon({color: '#6fb7c9'}),
    foam: nf(toon({color: '#ffffff', transparent: true, opacity: 0.8, depthWrite: false})),
    rock: ['#8c8a86', '#a09a90', '#76726c'].map((c) => toon({color: c})),
    terrain: nf(toon({vertexColors: true})), far: nf(toon({vertexColors: true})),
    deo: ['#2c5a48', '#33664f', '#244c3e', '#3d7058'].map((c) => toon({color: c})), trunk: toon({color: '#5a4436'}),
    apple: toon({color: '#d8282a'}), appleG: toon({color: '#9ac03a'}), leaf: toon({color: '#5f9a44'}), crate: T(() => drawWood('#c79a5c', {planks: 3, seed: 14}), '#c79a5c'),
    flag: ['#2a5ab8', '#f4f2ea', '#d8342c', '#2f9a4a', '#f2c230'].map((c) => toon({color: c, side: THREE.DoubleSide})),
    steam: [0.55, 0.32, 0.14].map((o) => toon({color: '#ffffff', transparent: true, opacity: o, depthWrite: false})),
    momo: toon({color: '#f6efe0'}), flame: new THREE.MeshBasicMaterial({color: new THREE.Color(0.5, 0.8, 1.8)}), gas: toon({color: '#c8342a'}, 0.5),
    cloud: nf(toon({color: '#ffffff', transparent: true, opacity: 0.85, depthWrite: false})),
    hill: {wall: ['#f4e6c8', '#e0ecf4', '#f6d8c8', '#e8f0e0', '#d8c8b0'].map((c) => nf(toon({color: c}))), roof: ['#c8342a', '#2a6ab8', '#3f9a4a', '#5a5c64', '#1f8a8a', '#a8402a'].map((c) => nf(toon({color: c}))),
      win: nf(toon({color: '#3a4a5c'})), frame: nf(toon({color: '#f4f0e6'})), rail: nf(toon({color: '#7a5032'}))},
    milestone: hasDoc ? toon({map: paintMilestone(town, km)}) : toon({color: '#f2c230'}),
    momoBoard: hasDoc ? toon({map: paintBoard([['HOT MOMOS', 64], ['VEG · CHICKEN · 60/-', 34]], '#f2c230', '#5a1e14')}) : toon({color: '#f2c230'}),
    appleBoard: hasDoc ? toon({map: paintBoard([['KULLU APPLES', 60], ['FRESH FROM THE ORCHARD', 30]], '#2f7a4a', '#fff3c0')}) : toon({color: '#2f7a4a'}),
    templeBoard: hasDoc ? toon({map: paintBoard([['DEVTA MANDIR', 56], ['REMOVE SHOES · NO PHOTO INSIDE', 24]], '#b8342a', '#fff0c0')}) : toon({color: '#b8342a'}),
    sky: {} as Record<string, THREE.Texture>,
  };
  // the whole kit is fog-free: distant parts carry their own baked haze, so near and far stay consistent past the engine fog
  const off = (v: any) => { if (v instanceof THREE.Material) v.fog = false; else if (Array.isArray(v)) v.forEach(off); else if (v && typeof v === 'object' && !(v instanceof THREE.Texture)) Object.values(v).forEach(off); };
  off(mats); return mats;
}, [opt.town, opt.km]);
export type HimMats = ReturnType<typeof useHimachalMats>;

// ======================================================================= primitives
const box = new THREE.BoxGeometry(1, 1, 1), cyl = new THREE.CylinderGeometry(1, 1, 1, 18), cylZ = new THREE.CylinderGeometry(1, 1, 1, 20).rotateX(Math.PI / 2);
const plane = new THREE.PlaneGeometry(1, 1), circ = new THREE.CircleGeometry(1, 32), sph = new THREE.SphereGeometry(1, 14, 10), cone = new THREE.ConeGeometry(1, 1, 18);
const ico = new THREE.IcosahedronGeometry(1, 1), cone4 = new THREE.ConeGeometry(1, 1, 4, 1).rotateY(Math.PI / 4);
const M: React.FC<{g?: THREE.BufferGeometry; m: THREE.Material | THREE.Material[]; p: V3; s: V3 | number; r?: V3; sh?: boolean; rc?: boolean}> = ({g = box, m, p, s, r, sh = true, rc = true}) =>
  <mesh geometry={g} material={m} position={p} scale={s as any} rotation={r} castShadow={sh} receiveShadow={rc} />;
const Tb: React.FC<{a: V3; b: V3; r?: number; m: THREE.Material; sh?: boolean}> = ({a, b, r = 0.012, m, sh = true}) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), len = d.length(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return <mesh geometry={cyl} material={m} position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} quaternion={q} scale={[r, len, r]} castShadow={sh} />;
};
/** planar-UV box: textures keep their world size (tile metres) on every face */
function uvBox(w: number, h: number, d: number, tile: number) {
  const gm = new THREE.BoxGeometry(w, h, d), uv = gm.attributes.uv, pos = gm.attributes.position, nrm = gm.attributes.normal;
  for (let i = 0; i < uv.count; i++) { const nx = Math.abs(nrm.getX(i)), ny = Math.abs(nrm.getY(i)), x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    if (ny > 0.5) uv.setXY(i, x / tile, z / tile); else if (nx > 0.5) uv.setXY(i, z / tile, y / tile); else uv.setXY(i, x / tile, y / tile); }
  return gm;
}
const UB: React.FC<{m: THREE.Material; c: V3; s: V3; tile?: number; r?: V3; sh?: boolean}> = ({m, c, s, tile = 1, r, sh = true}) => {
  const g = useMemo(() => uvBox(s[0], s[1], s[2], tile), [s[0], s[1], s[2], tile]);
  return <mesh geometry={g} material={m} position={c} rotation={r} castShadow={sh} receiveShadow />;
};
/** gable roof over a w (x) by d (z) footprint, eaves at y0, rise h; ridge along z (gable to the street) or x. Slopes + gable ends */
const Gable: React.FC<{c: V3; w: number; d: number; h: number; along: 'x' | 'z'; roof: THREE.Material; end: THREE.Material; over?: number; tile?: number}> = ({c, w, d, h, along, roof, end, over = 0.45, tile = 1}) => {
  const span = along === 'z' ? w : d, len = (along === 'z' ? d : w) + over * 2, ang = Math.atan2(h, span / 2), Ls = Math.hypot(span / 2, h) + over;
  const tri = useMemo(() => { const s = new THREE.Shape(); s.moveTo(-span / 2, 0); s.lineTo(span / 2, 0); s.lineTo(0, h); s.closePath(); const g = new THREE.ShapeGeometry(s);
    const uv = g.attributes.uv, pos = g.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) / tile, pos.getY(i) / tile); return g; }, [span, h, tile]);
  const ry = along === 'z' ? 0 : Math.PI / 2;
  return (<group position={c} rotation={[0, ry, 0]}>
    {[-1, 1].map((k) => <group key={k} position={[k * Math.cos(ang) * Ls / 2, h - Math.sin(ang) * Ls / 2 + 0.06, 0]} rotation={[0, 0, -k * ang]}>
      <UB m={roof} c={[0, 0, 0]} s={[Ls, 0.1, len]} tile={tile} />
    </group>)}
    {[-1, 1].map((k) => <mesh key={k} geometry={tri} material={end} position={[0, 0, k * (along === 'z' ? d : w) / 2]} rotation={[0, k > 0 ? 0 : Math.PI, 0]} castShadow receiveShadow />)}
  </group>);
};

// ======================================================================= deodar (Himalayan cedar): tiers of drooping skirts, leader spire
const DEO_CACHE = new Map<number, THREE.BufferGeometry[]>();
function deodarGeo(v: number) {
  if (DEO_CACHE.has(v)) return DEO_CACHE.get(v)!;
  const r = R(300 + v * 31), parts: THREE.BufferGeometry[][] = [[], [], []];
  const tiers = 9; for (let i = 0; i < tiers; i++) { const t = i / (tiers - 1), y = 0.16 + t * 0.74, rad = 0.36 * (1 - t) ** 0.9 + 0.04;
    const g = new THREE.ConeGeometry(rad, 0.17, 9, 1, false).applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3((r() - 0.5) * 0.03, y, (r() - 0.5) * 0.03), new THREE.Quaternion().setFromEuler(new THREE.Euler((r() - 0.5) * 0.12, r() * 6, (r() - 0.5) * 0.12)), new THREE.Vector3(1, 1, 1)));
    parts[i % 3].push(g.index ? g.toNonIndexed() : g); }
  const spire = new THREE.ConeGeometry(0.05, 0.14, 7).translate(0, 0.97, 0); parts[0].push(spire.toNonIndexed());
  const out = parts.map((p) => { p.forEach((g) => g.deleteAttribute('uv')); return mergeGeometries(p)!; });
  DEO_CACHE.set(v, out); return out;
}
/** hero deodar, h = height in metres (real 30-50 m; near the street 12-16 m model) */
export const Deodar: React.FC<{m: HimMats; p: V3; h: number; v?: number; f?: number}> = ({m, p, h, v = 0, f = 0}) => {
  const g = deodarGeo(v % 3), sway = Math.sin(f * 0.03 + p[0]) * 0.006;
  return (<group position={p} rotation={[sway, (p[0] * 7.3 + p[2] * 3.1) % 6.28, -sway]}>
    <M m={m.trunk} g={cyl} p={[0, h * 0.18, 0]} s={[h * 0.022, h * 0.36, h * 0.022]} />
    <group scale={[h, h, h]}>{g.map((gg, i) => <mesh key={i} geometry={gg} material={m.deo[(i + v) % 4]} castShadow receiveShadow />)}</group>
  </group>);
};

// ======================================================================= terrain, peaks, forest, hill houses (fog off, baked haze)
const HAZE = new THREE.Color('#b8cce4');
function groundColour(x: number, y: number, z: number, ny: number, out: THREE.Color) {
  const n = fbm(x * 0.06, z * 0.06, 3), snowLine = 74 + (fbm(x * 0.02 + 5, z * 0.02) - 0.5) * 26;
  if (y > snowLine && ny > 0.45) out.set('#f4f7fb').lerp(new THREE.Color('#c9d6ea'), (1 - ny) * 0.8);
  else if (y > snowLine - 8 || ny < 0.55) out.set(n > 0.5 ? '#867c70' : '#7a7268').lerp(new THREE.Color('#5a5650'), clamp((0.55 - ny) * 1.5));
  else if (y < -5.6) out.set(n > 0.5 ? '#bab4a6' : '#a8a296');
  else if (y < 24) out.set(n > 0.55 ? '#6e9846' : n > 0.4 ? '#628c40' : '#557e3a');
  else out.set(n > 0.5 ? '#3a6a44' : '#2f5a3e').lerp(new THREE.Color('#6a8a54'), clamp((y - 50) / 30) * 0.5);
  const d = Math.hypot(x, y * 0.3, z); out.lerp(HAZE, clamp((d - 55) / 420, 0, 0.5)); return out;
}
function buildTerrain() {
  const geos: THREE.BufferGeometry[] = [];
  // near grid: 2 m cells inside r 150
  const N = 160, S = 2, h = (x: number, z: number) => himGround(x, z) - (z > -12 && z < 6.4 && x > HIM.street.x0 - 1 && x < HIM.street.x1 + 1 ? 0.45 : 0);
  { const pos: number[] = [], idx: number[] = [], W = N + 1;
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const x = -160 + i * S, z = -160 + j * S; pos.push(x, h(x, z), z); }
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = j * W + i, b = a + 1, c = a + W, d = c + 1, x = -160 + (i + 0.5) * S, z = -160 + (j + 0.5) * S;
      if (Math.hypot(x, z) > 152) continue; idx.push(a, c, b, b, c, d); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); geos.push(g); }
  // ring: r 148..345, polar
  { const NR = 60, NT = 280, pos: number[] = [], idx: number[] = [];
    for (let j = 0; j <= NR; j++) for (let i = 0; i <= NT; i++) { const rr = 148 + (345 - 148) * (j / NR) ** 1.2, th = (i / NT) * Math.PI * 2, x = Math.cos(th) * rr, z = Math.sin(th) * rr; pos.push(x, h(x, z), z); }
    for (let j = 0; j < NR; j++) for (let i = 0; i < NT; i++) { const a = j * (NT + 1) + i, b = a + 1, c = a + NT + 1, d = c + 1; idx.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); geos.push(g); }
  return geos.map((g) => { const ng = g.toNonIndexed(); ng.computeVertexNormals(); const p = ng.attributes.position, n = ng.attributes.normal, col = new Float32Array(p.count * 3), c = new THREE.Color();
    for (let i = 0; i < p.count; i += 3) { // flat colour per triangle (toon facets)
      const x = (p.getX(i) + p.getX(i + 1) + p.getX(i + 2)) / 3, y = (p.getY(i) + p.getY(i + 1) + p.getY(i + 2)) / 3, z = (p.getZ(i) + p.getZ(i + 1) + p.getZ(i + 2)) / 3;
      groundColour(x, y, z, n.getY(i), c); for (let k = 0; k < 3; k++) { col[(i + k) * 3] = c.r; col[(i + k) * 3 + 1] = c.g; col[(i + k) * 3 + 2] = c.b; } }
    ng.setAttribute('color', new THREE.BufferAttribute(col, 3)); return ng; });
}
/** far forest + orchards: one merged vertex-coloured mesh (deodar cones on the slopes, round apple trees in rows) */
function buildForest() {
  const r = R(909), list: THREE.BufferGeometry[] = [], c = new THREE.Color();
  const put = (g: THREE.BufferGeometry, x: number, y: number, z: number, s: V3, col: string) => {
    const gg = g.clone().applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, r() * 6, 0)), new THREE.Vector3(...s)));
    const ng = gg.index ? gg.toNonIndexed() : gg; ng.deleteAttribute('uv'); c.set(col).lerp(HAZE, clamp((Math.hypot(x, z) - 55) / 420, 0, 0.5));
    const cols = new Float32Array(ng.attributes.position.count * 3); for (let i = 0; i < cols.length; i += 3) { cols[i] = c.r; cols[i + 1] = c.g; cols[i + 2] = c.b; }
    ng.setAttribute('color', new THREE.BufferAttribute(cols, 3)); list.push(ng); };
  const cn = new THREE.ConeGeometry(1, 1, 8, 1, true), blob = new THREE.IcosahedronGeometry(1, 0);
  const slope = (x: number, z: number) => { const e = 1.5; return Math.hypot(himGround(x + e, z) - himGround(x - e, z), himGround(x, z + e) - himGround(x, z - e)) / (2 * e); };
  let n = 0;
  for (let k = 0; k < 9000 && n < 2300; k++) {
    const x = -230 + r() * 460, z = -230 + r() * 460, d = Math.hypot(x, z); if (d > 225) continue;
    const near = z > -22 && z < 34; if (near) continue;                         // keep the bazaar, river and banks clear
    if (x < -36 && z > -26 && z < -2) continue;                                 // the temple grove has hero deodars
    const y = himGround(x, z); if (y > 66 + (fbm(x * 0.02, z * 0.02) - 0.5) * 20 || slope(x, z) > 1.1) continue;
    const orchard = z > 34 && z < 62 && Math.abs(x % 26) < 14 && y < 18;
    if (orchard) { if ((Math.round(x / 3) + Math.round(z / 3)) % 2) continue; put(blob, Math.round(x / 3) * 3, y + 1.2, Math.round(z / 3) * 3, [1.3, 1.1, 1.3], r() > 0.5 ? '#7aa84a' : '#88b050'); n++; continue; }
    if (fbm(x * 0.04 + 3, z * 0.04) < 0.42) continue;                           // clearings / meadows
    const hh = 9 + r() * 9, col = ['#2c5a48', '#33664f', '#244c3e', '#3a6a52'][Math.floor(r() * 4)];
    for (let t = 0; t < 5; t++) put(cn, x, y + hh * (0.2 + t * 0.15), z, [hh * (0.27 - t * 0.048), hh * 0.24, hh * (0.27 - t * 0.048)], col);
    n++;
  }
  return mergeGeometries(list)!;
}
const HillHouse: React.FC<{m: HimMats; p: V3; ry: number; v: number}> = ({m, p, ry, v}) => {
  const w = 5 + (v % 3), d = 4.2, fl = 1 + (v % 3 === 0 ? 1 : 0) + (v % 5 === 1 ? 1 : 0), hh = fl * 2.0 + 0.2, H = m.hill;
  return (<group position={p} rotation={[0, ry, 0]}>
    <M m={H.wall[v % 5]} p={[0, hh / 2 - 1, 0]} s={[w, hh + 2, d]} sh={false} />
    {Array.from({length: fl}, (_, k) => <group key={k}>
      {[-1, 1].map((j) => <group key={j} position={[j * w * 0.26, k * 2.0 + 1.2, d / 2 + 0.02]}><M m={H.frame} p={[0, 0, 0]} s={[1.0, 1.0, 0.04]} sh={false} rc={false} /><M m={H.win} p={[0, 0, 0.02]} s={[0.8, 0.8, 0.03]} sh={false} rc={false} /></group>)}
      {k > 0 && <M m={H.rail} p={[0, k * 2.0 + 0.35, d / 2 + 0.35]} s={[w, 0.5, 0.7]} sh={false} />}
    </group>)}
    <Gable c={[0, hh, 0]} w={w} d={d} h={1.4} along="x" roof={H.roof[v % 6]} end={H.wall[v % 5]} over={0.4} tile={4} />
  </group>);
};

// ======================================================================= street buildings
/** carved wooden balcony along the front of an upper floor: posts, rails, painted bands, a dark lattice */
const Balcony: React.FC<{m: HimMats; w: number; y: number; z: number; depth?: number; steel?: boolean}> = ({m, w, y, z, depth = 0.8, steel}) => (
  <group position={[0, y, z]}>
    <UB m={steel ? m.render[3] : m.woodD} c={[0, -0.06, depth / 2]} s={[w, 0.12, depth]} tile={1} />
    {steel ? <>
      <Tb a={[-w / 2, 0.8, depth]} b={[w / 2, 0.8, depth]} r={0.025} m={m.steel} />
      {Array.from({length: Math.round(w / 0.25)}, (_, i) => -w / 2 + 0.12 + i * 0.25).map((x) => <Tb key={x} a={[x, 0, depth]} b={[x, 0.8, depth]} r={0.012} m={m.steel} sh={false} />)}
    </> : <>
      <UB m={m.wood} c={[0, 0.42, depth - 0.03]} s={[w, 0.62, 0.05]} tile={1} />
      <M m={m.paintR} p={[0, 0.66, depth]} s={[w, 0.07, 0.03]} sh={false} /><M m={m.paintY} p={[0, 0.2, depth]} s={[w, 0.05, 0.03]} sh={false} />
      {Array.from({length: Math.round(w / 0.5)}, (_, i) => -w / 2 + 0.25 + i * 0.5).map((x) => <group key={x}><M m={m.carve} p={[x, 0.43, depth + 0.02]} s={[0.12, 0.3, 0.03]} sh={false} />
        <M m={m.woodD} g={circ} p={[x, 0.43, depth + 0.04]} s={0.05} sh={false} /></group>)}
      <UB m={m.woodD} c={[0, 0.78, depth - 0.02]} s={[w + 0.1, 0.07, 0.12]} tile={1} />
      {[-w / 2 + 0.05, w / 2 - 0.05].map((x) => <M key={x} m={m.woodD} p={[x, 1.0, depth - 0.03]} s={[0.12, 2.0, 0.12]} />)}
    </>}
  </group>
);
const Building: React.FC<{m: HimMats; i: number}> = ({m, i}) => {
  const [x0, w, kind] = BLDS[i], x = x0 + w / 2, D = HIM.front - HIM.back, zc = (HIM.front + HIM.back) / 2, G = HIM.g, F = HIM.fl;
  const floors = kind === 'hotel' ? 2 : 1, top = G + F * floors, wall = kind === 'kath' ? m.kath : m.render[i % 4];
  return (<group position={[x, 0, 0]}>
    {/* plinth + shop front */}
    <UB m={m.rubbleD} c={[0, 0.06, HIM.front + 0.2]} s={[w, 0.12, 0.4]} tile={1} />
    <M m={m.shop[i]} g={plane} p={[0, 1.15, HIM.front - 0.35]} s={[w - 1.2, 1.9, 1]} sh={false} />
    <M m={m.glass} g={plane} p={[0, 1.15, HIM.front - 0.25]} s={[w - 1.2, 1.9, 1]} sh={false} rc={false} />
    {[-(w / 2 - 0.6), -0.9, 0.9, w / 2 - 0.6].map((xx) => <M key={xx} m={m.woodD} p={[xx, 1.1, HIM.front - 0.22]} s={[0.1, 2.0, 0.1]} />)}
    <M m={m.woodD} p={[0, 0.15, HIM.front - 0.22]} s={[w - 1.2, 0.3, 0.12]} />
    {/* walls: side piers on the ground floor, upper floors full */}
    {[-1, 1].map((k) => <UB key={k} m={wall} c={[k * (w / 2 - 0.3), G / 2, zc]} s={[0.6, G, D]} tile={1} />)}
    <UB m={wall} c={[0, G / 2, zc - 0.4]} s={[w - 1.2, G, D - 0.8]} tile={1} />
    <UB m={m.woodD} c={[0, G - 0.1, zc + 0.1]} s={[w, 0.3, D + 0.2]} tile={1} />
    {/* signboard on the fascia */}
    <M m={m.woodD} p={[0, G + 0.27, HIM.front + 0.06]} s={[w - 0.3, 0.62, 0.08]} />
    <M m={m.sign[i]} g={plane} p={[0, G + 0.27, HIM.front + 0.105]} s={[w - 0.5, 0.52, 1]} sh={false} />
    <UB m={wall} c={[0, G + (top - G) / 2 + 0.05, zc]} s={[w, top - G - 0.1, D]} tile={1} />
    {kind === 'kath' ? <>
      {/* upper floor: carved balcony + small windows, slate gable to the street with a carved bargeboard */}
      <Balcony m={m} w={w} y={G + 0.6} z={HIM.front} />
      {[-w / 4, w / 4].map((xx) => <group key={xx} position={[xx, G + 1.2, HIM.front + 0.01]}><M m={m.window} p={[0, 0, 0]} s={[0.8, 0.9, 0.04]} sh={false} /><M m={m.woodD} p={[0, 0, 0.02]} s={[0.95, 1.05, 0.03]} sh={false} /><M m={m.window} p={[0, 0, 0.04]} s={[0.75, 0.85, 0.02]} sh={false} /></group>)}
      <Gable c={[0, top, zc]} w={w} d={D} h={w * 0.36} along="z" roof={m.slate} end={m.woodV} over={0.6} />
      <M m={m.carve} p={[0, top + w * 0.36 - 0.2, HIM.front + 0.62]} s={[0.12, 0.6, 0.06]} sh={false} />
    </> : <>
      {/* guesthouse: render, windows with frames, steel balconies, hotel sign, coloured tin roof with the ridge along x */}
      {[0, 1].map((fl) => <group key={fl}>
        <Balcony m={m} w={w - 0.4} y={G + fl * F + 0.15} z={HIM.front} depth={0.75} steel />
        {[-w / 4, w / 4].map((xx) => <group key={xx} position={[xx, G + fl * F + 1.05, HIM.front + 0.01]}><M m={m.frame} p={[0, 0, 0]} s={[1.3, 1.25, 0.05]} sh={false} /><M m={m.window} p={[0, 0, 0.03]} s={[1.15, 1.1, 0.02]} sh={false} /><M m={m.frame} p={[0, 0, 0.045]} s={[0.05, 1.1, 0.02]} sh={false} /></group>)}
      </group>)}
      {m.hotelSign[i] && <><M m={m.white} p={[0, top - 0.32, HIM.front + 0.06]} s={[w - 1.0, 0.5, 0.06]} /><M m={m.hotelSign[i]!} g={plane} p={[0, top - 0.32, HIM.front + 0.095]} s={[w - 1.1, 0.42, 1]} sh={false} /></>}
      <Gable c={[0, top, zc]} w={w} d={D} h={2.0} along="x" roof={m.tin[i]} end={wall} over={0.5} />
    </>}
  </group>);
};

// ======================================================================= street furniture
const Steam: React.FC<{m: HimMats; f: number; at: V3; n?: number; size?: number; rise?: number}> = ({m, f, at, n = 6, size = 0.08, rise = 0.8}) => (
  <group position={at}>{Array.from({length: n}, (_, k) => { const t = ((f + k * (54 / n)) % 54) / 54; return t > 0.04 &&
    <M key={k} m={m.steam[Math.min(2, Math.floor(t * 3))]} g={sph} p={[Math.sin(k * 2.1 + t * 4) * 0.06 + t * 0.1, t * rise, Math.cos(k * 1.3) * 0.05]} s={size * (0.4 + t * 1.6) * (1 - t * 0.3)} sh={false} rc={false} />; })}</group>
);
/** momo stall: wooden table under a tarp, gas stove + three-tier aluminium steamer (steam), plates of momos, chutney, board */
const MomoStall: React.FC<{m: HimMats; p: V3; f: number}> = ({m, p, f}) => (
  <group position={p}>
    <UB m={m.wood} c={[0, 0.68, 0]} s={[1.8, 0.08, 0.8]} tile={1} />
    {[[-0.82, -0.34], [0.82, -0.34], [-0.82, 0.34], [0.82, 0.34]].map(([x, z], k) => <M key={k} m={m.woodD} p={[x, 0.34, z]} s={[0.07, 0.68, 0.07]} />)}
    <M m={m.paintR} p={[0, 0.5, 0.41]} s={[1.8, 0.32, 0.02]} sh={false} />
    <M m={m.momoBoard} g={plane} p={[0, 0.5, 0.425]} s={[0.85, 0.32, 1]} sh={false} />
    <group position={[-0.45, 0.72, 0]}>
      <M m={m.black} p={[0, 0.05, 0]} s={[0.4, 0.1, 0.36]} /><M m={m.flame} g={circ} p={[0, 0.105, 0]} s={0.09} r={[-Math.PI / 2, 0, 0]} sh={false} />
      {[0, 1, 2].map((k) => <M key={k} m={m.alu} g={cyl} p={[0, 0.17 + k * 0.1, 0]} s={[0.17, 0.09, 0.17]} />)}
      <M m={m.alu} g={sph} p={[0, 0.45, 0]} s={[0.17, 0.07, 0.17]} /><M m={m.black} g={sph} p={[0, 0.52, 0]} s={0.025} sh={false} />
      <Steam m={m} f={f} at={[0.02, 0.5, 0]} n={7} size={0.06} rise={0.9} />
    </group>
    <M m={m.gas} g={cyl} p={[-0.45, 0.25, -0.15]} s={[0.13, 0.5, 0.13]} />
    {[0, 1].map((k) => <group key={k} position={[0.2 + k * 0.42, 0.73, 0.05]}><M m={m.white} g={cyl} p={[0, 0, 0]} s={[0.15, 0.015, 0.15]} sh={false} />
      {Array.from({length: 6}, (_, i) => <M key={i} m={m.momo} g={sph} p={[Math.cos(i * 1.05) * 0.075, 0.035, Math.sin(i * 1.05) * 0.075]} s={[0.035, 0.03, 0.035]} sh={false} />)}
      <M m={m.paintR} g={cyl} p={[0, 0.02, 0]} s={[0.03, 0.03, 0.03]} sh={false} /></group>)}
    {/* tarp on poles */}
    {[-0.95, 0.95].map((x) => [-0.42, 0.42].map((z) => <M key={x + '' + z} m={m.woodD} g={cyl} p={[x, 1.1 + (z < 0 ? 0.15 : 0), z]} s={[0.025, 2.2 + (z < 0 ? 0.3 : 0), 0.025]} />))}
    <M m={m.flag[0]} p={[0, 2.3, 0]} s={[2.1, 0.03, 1.05]} r={[0.14, 0, 0]} />
  </group>
);
/** apple stall: tilted crates of red and green apples, a scale, a board */
const AppleStall: React.FC<{m: HimMats; p: V3}> = ({m, p}) => {
  const apples = useMemo(() => { const r = R(5), a: [V3, number][] = []; for (let c = 0; c < 4; c++) for (let i = 0; i < 26; i++) a.push([[(c - 1.5) * 0.48 + (r() - 0.5) * 0.36, 0.74 + r() * 0.06, (r() - 0.5) * 0.36], c === 2 ? 1 : 0]); return a; }, []);
  return (<group position={p}>
    <UB m={m.wood} c={[0, 0.34, 0]} s={[2.0, 0.68, 0.7]} tile={1} />
    {[0, 1, 2, 3].map((c) => <UB key={c} m={m.crate} c={[(c - 1.5) * 0.48, 0.73, 0]} s={[0.44, 0.12, 0.42]} tile={0.5} />)}
    {apples.map(([q, g], k) => <M key={k} m={g ? m.appleG : m.apple} g={sph} p={q} s={0.045} sh={false} />)}
    <M m={m.steel} g={cyl} p={[1.15, 0.78, 0]} s={[0.12, 0.06, 0.12]} /><M m={m.paintR} p={[1.15, 0.72, 0]} s={[0.2, 0.1, 0.16]} />
    {[-0.98, 0.98].map((x) => <M key={x} m={m.woodD} g={cyl} p={[x, 1.0, -0.3]} s={[0.025, 2.0, 0.025]} />)}
    <M m={m.appleBoard} g={plane} p={[0, 1.75, -0.29]} s={[1.9, 0.7, 1]} sh={false} />
  </group>);
};
/** a string of prayer flags from a to b, sagging, fluttering */
const Flags: React.FC<{m: HimMats; a: V3; b: V3; f: number; n?: number; sag?: number}> = ({m, a, b, f, n = 28, sag = 0.9}) => {
  const pts = Array.from({length: n}, (_, i) => { const t = (i + 0.5) / n; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t] as V3; });
  const ry = Math.atan2(-(b[2] - a[2]), b[0] - a[0]);
  return (<group>
    {Array.from({length: 12}, (_, i) => { const t0 = i / 12, t1 = (i + 1) / 12, P = (t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t];
      return <Tb key={i} a={P(t0)} b={P(t1)} r={0.006} m={m.black} sh={false} />; })}
    {pts.map((q, i) => <mesh key={i} geometry={plane} material={m.flag[i % 5]} position={[q[0], q[1] - 0.13, q[2]]} rotation={[Math.sin(f * 0.2 + i * 0.9) * 0.35, ry + Math.sin(f * 0.13 + i) * 0.25, 0]} scale={[0.2, 0.24, 1]} castShadow />)}
  </group>);
};
const Milestone: React.FC<{m: HimMats; p: V3}> = ({m, p}) => (
  <group position={p}><M m={m.white} p={[0, 0.3, 0]} s={[0.42, 0.6, 0.18]} /><mesh geometry={cylZ} material={m.paintY} position={[0, 0.6, 0]} scale={[0.21, 0.21, 0.18]} castShadow />
    <M m={m.milestone} g={plane} p={[0, 0.42, -0.095]} s={[0.4, 0.5, 1]} r={[0, Math.PI, 0]} sh={false} /></group>
);
/** suspension footbridge across the river: two steel towers each side, catenary cables, hangers, plank deck, prayer flags */
const Bridge: React.FC<{m: HimMats; f: number}> = ({m, f}) => {
  const {x, z0, z1, w} = HIM.bridge, L = z1 - z0, gB = himGround(x, z1), yB = 2.6 + gB + 0.3;
  const deckY = (t: number) => -0.05 + (gB + 0.05) * t - 1.0 * Math.sin(Math.PI * t), cabY = (t: number) => 2.6 + (yB - 2.6) * t - 3.0 * 4 * t * (1 - t);
  const N = 40;
  return (<group>
    {Array.from({length: N}, (_, i) => { const t = (i + 0.5) / N, z = z0 + L * t, y = deckY(t), t2 = (i + 1.5) / N;
      return <group key={i}>
        <UB m={m.wood} c={[x, y, z]} s={[w, 0.06, L / N - 0.04]} r={[Math.atan2(deckY(Math.min(1, t2)) - y, L / N) * -1, 0, 0]} tile={1} sh={false} />
        {[-1, 1].map((k) => <Tb key={k} a={[x + k * w / 2, y, z]} b={[x + k * w / 2, y + Math.max(0.9, cabY(t) - y), z]} r={0.008} m={m.steel} sh={false} />)}
      </group>; })}
    {[-1, 1].map((k) => <group key={k}>
      {Array.from({length: 20}, (_, i) => { const ta = i / 20, tb = (i + 1) / 20, ya = Math.max(deckY(ta) + 0.9, cabY(ta)), yb = Math.max(deckY(tb) + 0.9, cabY(tb));
        return <Tb key={i} a={[x + k * w / 2, ya, z0 + L * ta]} b={[x + k * w / 2, yb, z0 + L * tb]} r={0.022} m={m.steel} />; })}
      {[z0, z1].map((z) => <group key={z}><M m={m.steel} p={[x + k * (w / 2 + 0.05), 1.3 + (z === z1 ? himGround(x, z1) + 0.3 : 0), z]} s={[0.14, 2.6, 0.14]} />
        <UB m={m.rubble} c={[x + k * (w / 2 + 0.05), (z === z1 ? himGround(x, z1) : 0) + 0.2, z]} s={[0.5, 0.4, 0.5]} /></group>)}
    </group>)}
    <M m={m.steel} p={[x, 2.6, z0]} s={[w + 0.3, 0.12, 0.12]} /><M m={m.steel} p={[x, 2.6 + himGround(x, z1) + 0.3, z1]} s={[w + 0.3, 0.12, 0.12]} />
    <Flags m={m} a={[x - w / 2, 2.55, z0]} b={[x - w / 2, 2.6 + himGround(x, z1) + 0.3, z1]} f={f} n={44} sag={1.6} />
    <Flags m={m} a={[x + w / 2, 2.55, z0]} b={[x + w / 2, 2.6 + himGround(x, z1) + 0.3, z1]} f={f + 30} n={44} sag={1.6} />
  </group>);
};
/** village temple in the pagoda style of the Kullu valley (original design): stone plinth + steps, a square wooden shrine with
 *  carved bands, three diminishing roofs of wooden shingles, a cone crown with a brass finial, bells on the eaves */
const Temple: React.FC<{m: HimMats; p: V3; f: number}> = ({m, p, f}) => (
  <group position={p}>
    <UB m={m.rubble} c={[0, 0.45, 0]} s={[6.4, 0.9, 6.4]} tile={1} />
    {[0, 1, 2].map((k) => <UB key={k} m={m.rubbleD} c={[0, 0.15 + k * 0.3, 3.2 + 0.9 - k * 0.3]} s={[2.4, 0.3, 0.6 + k * 0]} tile={1} />)}
    <UB m={m.kath} c={[0, 0.9 + 1.4, 0]} s={[4.0, 2.8, 4.0]} tile={1} />
    <M m={m.woodD} p={[0, 0.9 + 1.0, 2.02]} s={[1.1, 2.0, 0.06]} /><M m={m.paintR} p={[0, 0.9 + 1.0, 2.04]} s={[0.9, 1.8, 0.03]} sh={false} />
    <M m={m.brass} g={circ} p={[0, 0.9 + 2.15, 2.07]} s={0.18} sh={false} />
    {[0.9 + 2.8, 0.9 + 0.1].map((y) => <UB key={y} m={m.carve} c={[0, y, 0]} s={[4.15, 0.16, 4.15]} tile={1} />)}
    <M m={m.templeBoard} g={plane} p={[0, 0.9 + 3.05, 2.09]} s={[2.4, 0.36, 1]} sh={false} />
    {[[5.6, 1.2, 3.7], [4.2, 1.0, 5.2], [2.9, 1.0, 6.5]].map(([s, h, y], k) => <group key={k}>
      <mesh geometry={cone4} material={m.shingle} position={[0, y, 0]} scale={[s * 0.72, h, s * 0.72]} castShadow receiveShadow />
      {k < 2 && <UB m={m.kath} c={[0, y + h * 0.5 + 0.25, 0]} s={[s * 0.55, 0.5, s * 0.55]} tile={1} />}
      {[[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b], j) => { const sw = Math.sin(f * 0.15 + j + k) * 0.12;
        return <group key={j} position={[a * s * 0.47, y - h * 0.45, b * s * 0.47]} rotation={[sw, 0, sw]}><Tb a={[0, 0, 0]} b={[0, -0.3, 0]} r={0.006} m={m.black} sh={false} /><mesh geometry={cone} material={m.brass} position={[0, -0.38, 0]} scale={[0.07, 0.14, 0.07]} /></group>; })}
    </group>)}
    <mesh geometry={cone} material={m.woodD} position={[0, 7.4, 0]} scale={[0.6, 1.0, 0.6]} castShadow />
    <M m={m.brass} g={sph} p={[0, 8.0, 0]} s={0.16} /><M m={m.brass} g={cyl} p={[0, 8.35, 0]} s={[0.04, 0.5, 0.04]} />
    <Tb a={[2.8, 0.9, 2.8]} b={[2.8, 4.4, 2.8]} r={0.03} m={m.woodD} /><mesh geometry={plane} material={m.flag[2]} position={[3.05, 4.15, 2.8]} scale={[0.5, 0.36, 1]} rotation={[0, 0, Math.sin(f * 0.2) * 0.1]} />
  </group>
);

// ======================================================================= the whole environment
export const Himachal: React.FC<{m: HimMats; f: number; tod: Tod}> = ({m, f, tod}) => {
  const k = tod === 'golden' ? 'golden' : 'day';
  const sky = useMemo(() => { if (!hasDoc) return null; m.sky[k] ??= paintSky(LOOK_SKY[k]); return m.sky[k]; }, [m, k]);
  const skyM = useMemo(() => new THREE.MeshBasicMaterial({map: sky, side: THREE.BackSide, fog: false}), [sky]);
  const capM = useMemo(() => new THREE.MeshBasicMaterial({color: LOOK_SKY[k].cap, side: THREE.DoubleSide, fog: false}), [k]);
  const terrain = useMemo(() => buildTerrain(), []), forest = useMemo(() => buildForest(), []);
  const skyGeo = useMemo(() => new THREE.CylinderGeometry(390, 390, 400, 64, 1, true), []);
  useMemo(() => { const tx = (m.paving as THREE.MeshToonMaterial).map; if (tx) tx.repeat.set(1, 1); }, [m]);
  const S = HIM.street, Rv = HIM.river;
  const pavGeo = useMemo(() => uvBox(S.x1 - S.x0, 0.3, S.z1 - S.z0, 2), []);
  const riverMap = (m.river as THREE.MeshToonMaterial).map; if (riverMap) { riverMap.repeat.set(30, 1); riverMap.offset.x = -f * 0.018; }
  const scen = useMemo(() => {
    const r = R(77), hill: {p: V3; ry: number; v: number}[] = [], deo: [number, number, number][] = [], rocks: {p: V3; s: V3; c: number}[] = [], clouds: V3[] = [];
    for (let i = 0; i < 16; i++) { const x = -62 + i * 6.6 + r() * 3, z = -17 - r() * 8; deo.push([x, z, 11 + r() * 6]); }
    for (let i = 0; i < 34; i++) { const x = -70 + r() * 140, z = -28 - r() * 45; hill.push({p: [x, himGround(x, z) + 0.5, z], ry: (r() - 0.5) * 0.4, v: i}); }
    for (let i = 0; i < 16; i++) { const x = -60 + r() * 140, z = 42 + r() * 40; hill.push({p: [x, himGround(x, z) + 0.5, z], ry: Math.PI + (r() - 0.5) * 0.4, v: i + 3}); }
    for (let i = 0; i < 80; i++) { const x = -90 + r() * 180, z = 8 + r() * 19, s = 0.4 + r() * 1.3; rocks.push({p: [x, himGround(x, z) + s * 0.3, z], s: [s * (1 + r() * 0.6), s * 0.7, s], c: i % 3}); }
    for (let i = 0; i < 14; i++) { const th = r() * Math.PI * 2, rr = 170 + r() * 60, x = Math.cos(th) * rr, z = Math.sin(th) * rr; clouds.push([x, himGround(x, z) * 0.55 + 10 + r() * 10, z]); }
    return {hill, rocks, clouds, deo};
  }, []);
  return (
    <group>
      <mesh geometry={skyGeo} material={skyM} position={[0, 150, 0]} />
      <mesh geometry={circ} material={capM} position={[0, 349, 0]} rotation={[Math.PI / 2, 0, 0]} scale={390} />
      {terrain.map((g, i) => <mesh key={i} geometry={g} material={m.terrain} receiveShadow />)}
      <mesh geometry={forest} material={m.far} />
      {scen.hill.map((h, i) => <HillHouse key={i} m={m} p={h.p} ry={h.ry} v={h.v} />)}
      {scen.clouds.map((c, i) => <group key={i} position={c}>{[0, 1, 2, 3].map((j) => <M key={j} m={m.cloud} g={sph} p={[j * 9 - 13, Math.sin(j * 2) * 2, Math.cos(j) * 4]} s={[11, 4.5, 8]} sh={false} rc={false} />)}</group>)}
      {/* street terrace */}
      <mesh geometry={pavGeo} material={m.paving} position={[(S.x0 + S.x1) / 2, -0.15, (S.z0 + S.z1) / 2]} receiveShadow />
      <UB m={m.paving} c={[(S.x0 + S.x1) / 2, -0.15, (HIM.back + S.z0) / 2]} s={[S.x1 - S.x0, 0.3, S.z0 - HIM.back]} tile={2} sh={false} />
      {/* parapet (gap for the bridge) + retaining wall */}
      {[[S.x0, HIM.bridge.x - 1.0], [HIM.bridge.x + 1.0, S.x1]].map(([a, b]) => <group key={a}>
        <UB m={m.rubble} c={[(a + b) / 2, 0.3, (HIM.parapet[0] + HIM.parapet[1]) / 2]} s={[b - a, 0.6, HIM.parapet[1] - HIM.parapet[0]]} tile={1} />
        {Array.from({length: Math.floor((b - a) / 1.2)}, (_, i) => a + 0.6 + i * 1.2).map((x, i) => <M key={x} m={i % 2 ? m.black : m.white} p={[x, 0.63, (HIM.parapet[0] + HIM.parapet[1]) / 2]} s={[1.2, 0.06, 0.57]} sh={false} />)}
      </group>)}
      <UB m={m.rubbleD} c={[(S.x0 + S.x1) / 2, -3.5, HIM.parapet[1] - 0.25]} s={[S.x1 - S.x0 + 40, 7.0, 0.5]} tile={1} />
      {/* river */}
      <M m={m.river} g={plane} p={[0, Rv.y, (Rv.z0 + Rv.z1) / 2]} s={[320, Rv.z1 - Rv.z0 + 1.5, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
      {scen.rocks.map((q, i) => <group key={i}>
        <M m={m.rock[q.c]} g={ico} p={q.p} s={q.s} />
        {q.p[2] > Rv.z0 && q.p[2] < Rv.z1 && <M m={m.foam} g={circ} p={[q.p[0] - q.s[0] * 0.9, Rv.y + 0.03, q.p[2]]} s={[q.s[0] * (1.3 + 0.15 * Math.sin(f * 0.4 + i)), q.s[2] * 0.9, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} rc={false} />}
      </group>)}
      <Bridge m={m} f={f} />
      {/* buildings, stalls, flags, milestone */}
      {BLDS.map((_, i) => <Building key={i} m={m} i={i} />)}
      <MomoStall m={m} p={[HIM.momo[0], 0, HIM.momo[1]]} f={f} />
      <AppleStall m={m} p={[HIM.apples[0], 0, HIM.apples[1]]} />
      {HIM.flags.map((x, i) => <group key={x}>
        <M m={m.woodD} g={cyl} p={[x + 1.5, 2.4, 6.0]} s={[0.05, 4.8, 0.05]} />
        <Flags m={m} a={[x - 1.5, HIM.g + 2.2, HIM.front + 0.05]} b={[x + 1.5, 4.7, 6.0]} f={f + i * 20} n={22} sag={0.7} />
      </group>)}
      <Milestone m={m} p={[HIM.milestone[0], 0, HIM.milestone[1]]} />
      <Temple m={m} p={[HIM.temple[0], 0, HIM.temple[1]]} f={f} />
      {[...HIM.deodars, ...scen.deo].map(([x, z, h], i) => <Deodar key={i} m={m} p={[x, himGround(x, z), z]} h={h} v={i} f={f} />)}
    </group>
  );
};
