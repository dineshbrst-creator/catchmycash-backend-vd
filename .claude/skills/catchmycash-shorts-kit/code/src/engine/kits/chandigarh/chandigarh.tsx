// ENGINE kit "chandigarh": a Chandigarh-style sector market, its plaza, the market road, a roundabout (chowk) and a flowering
// avenue running to the Shivalik hills. CatchMyCash original design: no real shop names, brands or monuments are copied.
//   Market : a 10-bay three-storey "SCO" row (shop-cum-office) in exposed board-form concrete: deep brise-soleil grids, brick jali
//            screens, painted bays with chhajja sunshades, an arcade (verandah) on square piers with ceiling fans, kota-stone floor,
//            shop signboards on the fascia, lit shop interiors, rolling shutters, water tanks + mumties on the roof.
//   Plaza  : terracotta / sand paving, a square fountain, a chai cart under a striped umbrella (steam), raised tree planters,
//            concrete benches, street lights, bollards, bins, a sector sign; black-and-yellow kerbs.
//   Streets: market road with markings + zebra crossing, roundabout with a marigold ring and an abstract concrete sculpture,
//            the avenue (amaltas = golden shower trees) running to the hills, gulmohar on the east road, a park with jacaranda.
//   Around : government-style brick houses, big trees above the roofline, painted sky with the Shivalik ridges.
// Same style as the other kits: flat toon materials (look.ts), procedural canvas textures, ink outlines from the ink pass.
// Scale: real dimensions x 0.68 (characters 1.4 m). World layout (rendered instead of the town; no other set is drawn with it):
//   market row x -29.6..29.6, back z -12.5, shopfronts z -3.4, arcade piers z -1.05, upper facade z -1.0, roof 8.65 (parapet 9.2)
//   plaza top y 0: x -32..34, z -3.4..9.0 (arcade floor z -3.4..-0.8)       road (y -0.14) z 9.15..15.15, footpath z 15.15..17.5 (y 0)
//   chowk centre x 46, z 12.15: island r 5 (top y 0), ring road r 5..11       avenue x 43..49 (runs to -z and +z), park x < -34
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {lookToon as toon, LOOK_SKY, type Tod} from '../../look/look';
import {drawMatcap, drawPlaque, drawAsphalt, INK} from '../../look/draw';
import type {V3} from '../../core/clock';

export const CHD = {
  x0: -29.6, bay: 5.92, bays: 10, back: -12.5, shop: -3.4, pier: -1.05, face: -1.0, g: 3.0, fl1: 3.6, fl2: 6.05, roof: 8.5, parapet: 9.2,
  plaza: {x0: -32, x1: 34, z0: -3.4, z1: 9.0}, road: {z0: 9.15, z1: 15.15, y: -0.14}, walk: {z0: 15.15, z1: 17.5},
  chowk: {x: 46, z: 12.15, r: 5, ring: 11}, avenue: {x0: 43, x1: 49},
  /** plaza furniture (chandigarhData.ts mirrors it) */
  fountain: [-12, 4.6] as [number, number], chai: [9, 3.6] as [number, number], planters: [[-22.5, 5.6, 0], [22.5, 5.6, 1]] as [number, number, number][],
  benches: [[-17.2, 7.7], [15.6, 7.7]] as [number, number][], lamps: [-27, -15.5, 16.5, 28], bins: [-6.5, 5.5], sign: [31.4, 7.6] as [number, number],
};
/** the shops, west to east: [sign, tagline, board colour, letter colour, interior kind, upper-floor style] */
export const SHOPS: [string, string, string, string, number, number][] = [
  ['MOTI SWEETS', 'PURE GHEE · SINCE 1966', '#c8322a', '#ffe08a', 0, 0], ['CITY BOOK DEPOT', 'BOOKS · MAPS · STATIONERY', '#2a4f9a', '#ffffff', 1, 2],
  ['NEW STYLE TAILORS', 'SUITS · KURTAS · ALTERATIONS', '#2f6b4a', '#f6ecd0', 2, 1], ['SUNRISE CHEMIST', '24 HOURS', '#ffffff', '#1f7a4a', 3, 0],
  ['CHAI & MORE', 'SNACKS · LASSI · COFFEE', '#f2b234', '#5a1e14', 4, 2], ['GOLDEN JEWELLERS', 'GOLD · SILVER · DIAMONDS', '#5a1e3a', '#f2c860', 5, 0],
  ['MOBILE ZONE', 'PHONES · REPAIRS', '#1d2a44', '#5fd0f0', 6, 1], ['FRESH BAKERS', 'CAKES · BREAD · PATTIES', '#e86a3a', '#fff6e0', 7, 2],
  ['TRICITY OPTICALS', 'EYE TESTING', '#f4ead6', '#2a4f9a', 1, 0], ['JUICE CORNER', 'FRESH · COLD', '#3f9a4a', '#fff3a0', 4, 1],
];

const FONT = '"Archivo Black", Impact, sans-serif';
const hasDoc = typeof document !== 'undefined';
const canvas = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
const tex = (c: HTMLCanvasElement, rep = false) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const R = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const rep = (t: THREE.Texture, x: number, y: number) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(x, y); return t; };

// ======================================================================= painters
/** exposed board-form concrete (beton brut): plank lines, tie holes, soft rain streaks. 1 tile = 2 m */
function paintConcrete(base = '#bdb4a6', seed = 3) {
  const [c, g] = canvas(512, 512), rnd = R(seed); g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 32) { g.fillStyle = `rgba(${rnd() > 0.5 ? '255,250,240' : '70,60,55'},${0.04 + rnd() * 0.06})`; g.fillRect(0, y, 512, 32);
    g.fillStyle = 'rgba(60,50,48,.22)'; g.fillRect(0, y, 512, 2); g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(0, y + 2, 512, 1); }
  for (let i = 0; i < 2600; i++) { const v = rnd(); g.fillStyle = v > 0.5 ? 'rgba(255,255,255,.08)' : 'rgba(40,30,30,.08)'; g.fillRect(rnd() * 512, rnd() * 512, 2, 2); }
  for (let x = 64; x < 512; x += 128) for (let y = 48; y < 512; y += 128) { g.fillStyle = 'rgba(50,40,40,.35)'; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); }
  for (let i = 0; i < 9; i++) { const x = rnd() * 512, w = 6 + rnd() * 18, gr = g.createLinearGradient(0, 0, 0, 200 + rnd() * 250);
    gr.addColorStop(0, 'rgba(60,52,50,.18)'); gr.addColorStop(1, 'rgba(60,52,50,0)'); g.fillStyle = gr; g.fillRect(x, 0, w, 512); }
  return tex(c, true);
}
/** honeycomb brick jali: staggered bricks with dark see-through gaps. 1 tile = 0.7 m (brick 0.155 m = 0.23 m x 0.68) */
function paintJali() {
  const [c, g] = canvas(256, 256), rnd = R(9); g.fillStyle = '#3a2626'; g.fillRect(0, 0, 256, 256);
  for (let r = 0; r < 8; r++) for (let i = -1; i < 5; i++) {
    const x = i * 64 + (r % 2) * 32 + 4, y = r * 32 + 4, v = rnd() * 0.12;
    g.fillStyle = '#a9543a'; g.fillRect(x, y, 56, 24); g.fillStyle = `rgba(${rnd() > 0.5 ? '255,220,190' : '60,20,10'},${v})`; g.fillRect(x, y, 56, 24);
    g.fillStyle = 'rgba(255,230,200,.25)'; g.fillRect(x, y, 56, 3); g.fillStyle = 'rgba(40,12,8,.3)'; g.fillRect(x, y + 21, 56, 3);
    g.strokeStyle = 'rgba(36,23,38,.55)'; g.lineWidth = 2; g.strokeRect(x, y, 56, 24);
  }
  return tex(c, true);
}
/** plaza paving: big terracotta + sand slabs in a framed grid. 1 tile = 2 m */
function paintPlaza() {
  const [c, g] = canvas(512, 512), rnd = R(14); g.fillStyle = '#d9c3a0'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const t = (i + j) % 2, v = (rnd() - 0.5) * 0.08;
    g.fillStyle = t ? '#c98a62' : '#e4d1ae'; g.fillRect(i * 128 + 3, j * 128 + 3, 122, 122);
    g.fillStyle = v > 0 ? `rgba(255,250,240,${v})` : `rgba(60,40,30,${-v})`; g.fillRect(i * 128 + 3, j * 128 + 3, 122, 122); }
  for (let i = 0; i < 2600; i++) { g.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,.12)' : 'rgba(60,40,30,.1)'; g.fillRect(rnd() * 512, rnd() * 512, 2, 2); }
  g.strokeStyle = 'rgba(36,23,38,.4)'; g.lineWidth = 4; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, 512); g.moveTo(0, i * 128); g.lineTo(512, i * 128); g.stroke(); }
  return tex(c, true);
}
/** polished kota stone (arcade floor): grey-green squares with soft sheen. 1 tile = 1.2 m */
function paintKota() {
  const [c, g] = canvas(256, 256), rnd = R(4); g.fillStyle = '#b4bca4'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { const v = (rnd() - 0.5) * 0.1; g.fillStyle = v > 0 ? `rgba(255,255,250,${v})` : `rgba(40,50,40,${-v})`; g.fillRect(i * 128, j * 128, 128, 128);
    const gr = g.createLinearGradient(i * 128, j * 128, i * 128 + 128, j * 128 + 128); gr.addColorStop(0, 'rgba(255,255,255,.12)'); gr.addColorStop(0.5, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(i * 128, j * 128, 128, 128); }
  g.strokeStyle = 'rgba(36,23,38,.35)'; g.lineWidth = 2; g.strokeRect(0, 0, 256, 256); g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 256); g.moveTo(0, 128); g.lineTo(256, 128); g.stroke();
  return tex(c, true);
}
/** painted kerb: black / yellow blocks. 1 tile = 1.2 m (two blocks) */
function paintKerb() {
  const [c, g] = canvas(128, 32); g.fillStyle = '#2b2a30'; g.fillRect(0, 0, 64, 32); g.fillStyle = '#f2c230'; g.fillRect(64, 0, 64, 32);
  g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(0, 0, 128, 4); g.strokeStyle = 'rgba(36,23,38,.6)'; g.lineWidth = 2; g.strokeRect(0, 0, 64, 32); g.strokeRect(64, 0, 64, 32);
  return tex(c, true);
}
function paintPavers(base = '#c8bfae') {
  const [c, g] = canvas(256, 256), rnd = R(7); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let r = 0; r < 8; r++) for (let i = -1; i < 5; i++) { const x = i * 64 + (r % 2) * 32, v = (rnd() - 0.5) * 0.12;
    g.fillStyle = v > 0 ? `rgba(255,250,240,${v})` : `rgba(60,50,40,${-v})`; g.fillRect(x + 2, r * 32 + 2, 60, 28); g.strokeStyle = 'rgba(36,23,38,.3)'; g.lineWidth = 2; g.strokeRect(x + 1, r * 32 + 1, 62, 30); }
  return tex(c, true);
}
function paintGrass() {
  const [c, g] = canvas(512, 512), rnd = R(77); g.fillStyle = '#76a646'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? 'rgba(255,255,200,.05)' : 'rgba(30,60,10,.05)'; g.fillRect(0, i * 64, 512, 64); }
  for (let i = 0; i < 1400; i++) { const x = rnd() * 512, y = rnd() * 512; g.strokeStyle = rnd() > 0.5 ? 'rgba(40,80,20,.35)' : 'rgba(200,230,120,.35)'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 4, y - 6 - rnd() * 6); g.stroke(); }
  return tex(c, true);
}
/** painted plaster for the painted bays */
function paintRender(base: string, seed: number) {
  const [c, g] = canvas(256, 256), rnd = R(seed); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 40; i++) { const x = rnd() * 256, y = rnd() * 256, r = 20 + rnd() * 50, gr = g.createRadialGradient(x, y, 2, x, y, r);
    gr.addColorStop(0, `rgba(${rnd() > 0.5 ? '255,255,250' : '80,60,50'},.07)`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); }
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(70,55,50,.12)'); gr.addColorStop(0.3, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  return tex(c, true);
}
/** office windows behind the facades: dark glass, frames, curtains in a few colours, a lit lamp here and there */
function paintOffice(seed: number) {
  const [c, g] = canvas(512, 256), rnd = R(seed); g.fillStyle = '#3a4656'; g.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 4; i++) { const x = i * 128, cur = ['#d9a441', '#c95a4a', '#e8e0c8', '#6a9ad0', '#9ac07a'][Math.floor(rnd() * 5)];
    const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#5a7090'); gr.addColorStop(1, '#2e3848'); g.fillStyle = gr; g.fillRect(x + 8, 8, 112, 240);
    if (rnd() < 0.7) { g.fillStyle = cur; g.fillRect(x + 8, 8, 28 + rnd() * 30, 240); g.fillStyle = 'rgba(0,0,0,.15)'; for (let k = 0; k < 4; k++) g.fillRect(x + 14 + k * 9, 8, 3, 240); }
    if (rnd() < 0.3) { g.fillStyle = 'rgba(255,230,160,.85)'; g.fillRect(x + 70, 40, 30, 14); }
    g.fillStyle = 'rgba(255,255,255,.18)'; g.beginPath(); g.moveTo(x + 60, 8); g.lineTo(x + 90, 8); g.lineTo(x + 40, 248); g.lineTo(x + 10, 248); g.fill();
    g.strokeStyle = '#e8e2d6'; g.lineWidth = 6; g.strokeRect(x + 8, 8, 112, 240); g.beginPath(); g.moveTo(x + 64, 8); g.lineTo(x + 64, 248); g.stroke();
    g.strokeStyle = INK; g.lineWidth = 2; g.strokeRect(x + 5, 5, 118, 246); }
  return tex(c);
}
/** shop interior seen through the glass, by kind (0 sweets, 1 books, 2 tailor, 3 chemist, 4 cafe, 5 jeweller, 6 phones, 7 bakery) */
function paintShop(kind: number, seed: number) {
  const [c, g] = canvas(512, 256), rnd = R(seed);
  const wall = ['#f4e2c0', '#e9dcc4', '#f0e6d6', '#eef4ee', '#f6e2c4', '#3a1e2e', '#e6eef6', '#f8e4cc'][kind];
  g.fillStyle = wall; g.fillRect(0, 0, 512, 256);
  const lamp = g.createRadialGradient(256, 0, 10, 256, 0, 300); lamp.addColorStop(0, 'rgba(255,250,220,.45)'); lamp.addColorStop(1, 'rgba(255,250,220,0)'); g.fillStyle = lamp; g.fillRect(0, 0, 512, 256);
  const cols = [['#f2b234', '#e86a3a', '#f4e8c8', '#e8434a', '#7ac04a'], ['#2a5f9a', '#c8432a', '#3f9a4a', '#f2b234', '#5a3a6a'], ['#c8432a', '#2a4f9a', '#f2c860', '#3f7a5a', '#e88aa0'],
    ['#ffffff', '#3f9a6a', '#e8434a', '#6ab0e0', '#f2c860'], ['#8a5a32', '#f4e8c8', '#3f7a3a', '#e86a3a', '#f2b234'], ['#f2c860', '#e9b64a', '#ffffff', '#c0c4d0', '#e8434a'],
    ['#1d2a44', '#5fd0f0', '#c0c4d0', '#e8434a', '#f2b234'], ['#f4c890', '#c87a3a', '#f8e8d0', '#e88aa0', '#8a4a2a']][kind];
  const shelf = kind === 5 ? '#5a2a3a' : '#8a6040';
  for (let r = 0; r < 4; r++) { const y = 30 + r * 46; g.fillStyle = shelf; g.fillRect(16, y + 34, 480, 6);
    for (let x = 22; x < 486;) { const w = kind === 1 ? 6 + rnd() * 8 : 14 + rnd() * 18, h = kind === 1 ? 22 + rnd() * 12 : 14 + rnd() * 16;
      g.fillStyle = cols[Math.floor(rnd() * 5)]; if (kind === 2) { g.fillRect(x, y + 4, w, 30); } else g.fillRect(x, y + 34 - h, w, h);
      g.strokeStyle = 'rgba(36,23,38,.35)'; g.lineWidth = 1.5; g.strokeRect(x, kind === 2 ? y + 4 : y + 34 - h, w, kind === 2 ? 30 : h); x += w + 3; } }
  g.fillStyle = kind === 0 || kind === 7 ? '#f6f2ea' : '#6a4a34'; g.fillRect(40, 200, 432, 56); g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(40, 200, 432, 6);
  if (kind === 0 || kind === 7) for (let i = 0; i < 18; i++) { g.fillStyle = cols[i % 5]; g.beginPath(); g.ellipse(64 + i * 22, 220, 9, 6, 0, 0, 7); g.fill(); }
  if (kind === 3) { g.fillStyle = '#2f9a5a'; g.fillRect(232, 6, 48, 16); g.fillRect(248, 0, 16, 26); }
  for (let i = 0; i < 2; i++) { const x = 80 + i * 300 + rnd() * 40; g.fillStyle = ['#6a3a4a', '#3a4a6a', '#5a5a3a'][i]; g.beginPath(); g.arc(x, 150, 14, 0, 7); g.fill(); g.fillRect(x - 18, 162, 36, 40); }
  g.lineWidth = 6; g.strokeStyle = INK; g.strokeRect(0, 0, 512, 256);
  return tex(c);
}
/** signboard: big letters, tagline, painted border, little bolts */
function paintSign(name: string, tag: string, bg: string, fg: string, no: number) {
  const [c, g] = canvas(1024, 112); g.fillStyle = bg; g.fillRect(0, 0, 1024, 112);
  const sh = g.createLinearGradient(0, 0, 0, 112); sh.addColorStop(0, 'rgba(255,255,255,.18)'); sh.addColorStop(0.5, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(0,0,0,.15)'); g.fillStyle = sh; g.fillRect(0, 0, 1024, 112);
  g.lineWidth = 5; g.strokeStyle = fg; g.strokeRect(9, 9, 1006, 94);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 56px ${FONT}`;
  const w = g.measureText(name).width, sx = Math.min(1, 860 / w); g.save(); g.translate(512, 48); g.scale(sx, 1);
  g.fillStyle = 'rgba(0,0,0,.25)'; g.fillText(name, 3, 4); g.fillStyle = fg; g.fillText(name, 0, 0); g.restore();
  g.font = `900 17px ${FONT}`; g.fillStyle = fg; g.fillText(tag, 512, 89);
  g.font = `900 15px ${FONT}`; g.textAlign = 'left'; g.fillText(`SCO ${40 + no}`, 24, 89);
  g.fillStyle = 'rgba(200,200,210,.9)'; [[20, 20], [1004, 20], [20, 92], [1004, 92]].forEach(([x, y]) => { g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill(); });
  g.lineWidth = 6; g.strokeStyle = INK; g.strokeRect(0, 0, 1024, 112);
  return tex(c);
}
function paintShutter() {
  const [c, g] = canvas(128, 256); g.fillStyle = '#8c96a0'; g.fillRect(0, 0, 128, 256);
  for (let y = 0; y < 256; y += 8) { g.fillStyle = 'rgba(255,255,255,.22)'; g.fillRect(0, y, 128, 3); g.fillStyle = 'rgba(30,30,40,.25)'; g.fillRect(0, y + 6, 128, 2); }
  return tex(c, true);
}
/** chai-cart umbrella: 12 wedges (cone UVs wrap u around the circumference) */
function paintUmbrella() {
  const [c, g] = canvas(512, 64); for (let i = 0; i < 12; i++) { g.fillStyle = i % 2 ? '#f6f0e0' : '#d8342c'; g.fillRect(i * (512 / 12), 0, 512 / 12 + 1, 64); }
  g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(0, 54, 512, 10); return tex(c);
}
/** chowk sky: LOOK gradient, a few clouds, and the Shivalik ridges: three bands of soft forested hills on the horizon */
function paintSky(SK: (typeof LOOK_SKY)['day']) {
  const [c, g] = canvas(4096, 512), rnd = R(11), gr = g.createLinearGradient(0, 0, 0, 512);
  SK.stops.forEach(([k, col]) => gr.addColorStop(k, col)); g.fillStyle = gr; g.fillRect(0, 0, 4096, 512);
  if (SK.glow) { const gl = g.createLinearGradient(0, 512 * (SK.glow[0] - 0.22), 0, 512 * (SK.glow[0] + 0.06)); gl.addColorStop(0, 'rgba(0,0,0,0)'); gl.addColorStop(0.8, SK.glow[1]); gl.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gl; g.fillRect(0, 0, 4096, 512); }
  for (let i = 0; i < 22; i++) { const x = rnd() * 4096, y = 110 + rnd() * 160, s = 0.6 + rnd() * 1.2; g.fillStyle = SK.cloud;
    for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(x + k * 34 * s, y - Math.sin((k / 5) * Math.PI) * 20 * s, 44 * s, 24 * s, 0, 0, 7); g.fill(); }
    g.fillStyle = SK.cloudShade; g.beginPath(); g.ellipse(x + 85 * s, y + 14 * s, 120 * s, 9 * s, 0, 0, 7); g.fill(); }
  const golden = !!SK.glow;
  const bands: [number, string, number, number][] = golden
    ? [[392, 'rgba(150,110,150,.75)', 78, 1], [414, 'rgba(120,96,130,.85)', 58, 2], [432, 'rgba(96,90,110,.95)', 40, 3]]
    : [[392, 'rgba(126,152,196,.80)', 82, 1], [414, 'rgba(98,136,150,.90)', 60, 2], [433, 'rgba(78,118,100,.97)', 42, 3]];
  for (const [base, col, amp, k] of bands) { g.fillStyle = col; g.beginPath(); g.moveTo(0, 512); let x = 0;
    while (x <= 4096) { const p = Math.sin(x * 0.0021 * k + base) * 0.45 + Math.sin(x * 0.0063 + base * 2) * 0.3 + Math.sin(x * 0.019 + k) * 0.15 + Math.sin(x * 0.05) * 0.06; g.lineTo(x, base - amp * (0.45 + 0.55 * p)); x += 8; }
    g.lineTo(4096, 512); g.closePath(); g.fill();
    if (k === 3) for (let i = 0; i < 1600; i++) { const x = rnd() * 4096, y = base - amp * 0.3 + rnd() * 70; g.fillStyle = rnd() > 0.5 ? 'rgba(40,80,50,.35)' : 'rgba(150,190,140,.25)'; g.beginPath(); g.arc(x, y, 2 + rnd() * 3, 0, 7); g.fill(); } }
  return tex(c, true);
}

// ======================================================================= materials
export const useChandigarhMats = (opt: {sector?: number} = {}) => useMemo(() => {
  const sector = opt.sector ?? 17;
  const mc = (k: 'chrome' | 'brass') => new THREE.MeshMatcapMaterial({matcap: drawMatcap(k)});
  const conc = (r: number, base?: string, seed?: number) => hasDoc ? toon({map: rep(paintConcrete(base, seed), r, r)}) : toon({color: base ?? '#bdb4a6'});
  return {
    conc: conc(1), concS: conc(0.5), concD: conc(1, '#a39a8e', 5), concL: conc(1, '#cfc7b8', 8),
    jali: hasDoc ? toon({map: rep(paintJali(), 1, 1), side: THREE.DoubleSide}) : toon({color: '#a9543a'}),
    paint: ['#f1e2c4', '#e7b48a', '#f2d58a', '#cfe0d6'].map((b, i) => hasDoc ? toon({map: rep(paintRender(b, 20 + i), 1, 1)}) : toon({color: b})),
    office: hasDoc ? [1, 2, 3].map((s) => toon({map: paintOffice(s * 13)})) : [toon({color: '#3a4656'})],
    dark: toon({color: '#2c3440'}), recess: toon({color: '#4a4f58'}),
    plaza: hasDoc ? toon({map: paintPlaza()}) : toon({color: '#d9c3a0'}), kota: hasDoc ? toon({map: paintKota()}) : toon({color: '#b4bca4'}),
    kerb: hasDoc ? toon({map: paintKerb()}) : toon({color: '#f2c230'}), pavers: hasDoc ? toon({map: paintPavers()}) : toon({color: '#c8bfae'}),
    asphalt: hasDoc ? toon({map: drawAsphalt('#5a5c66')}) : toon({color: '#5a5c66'}), ringA: hasDoc ? toon({map: drawAsphalt('#5a5c66')}) : toon({color: '#5a5c66'}),
    grass: hasDoc ? toon({map: rep(paintGrass(), 120, 120)}) : toon({color: '#76a646'}), grassS: hasDoc ? toon({map: rep(paintGrass(), 3, 3)}) : toon({color: '#76a646'}),
    lineW: toon({color: '#f4f2ea'}), lineY: toon({color: '#f2c230'}),
    shop: hasDoc ? SHOPS.map((s, i) => new THREE.MeshBasicMaterial({map: paintShop(s[4], 40 + i), color: new THREE.Color(1.08, 1.03, 0.96)})) : [toon({color: '#f4e2c0'})],
    sign: hasDoc ? SHOPS.map((s, i) => toon({map: paintSign(s[0], s[1], s[2], s[3], i + 1), emissive: new THREE.Color('#ffffff'), emissiveIntensity: 0.12})) : [toon({color: '#c8322a'})],
    shutter: hasDoc ? toon({map: rep(paintShutter(), 1, 1)}) : toon({color: '#8c96a0'}),
    frame: toon({color: '#3a3f48'}), glass: new THREE.MeshBasicMaterial({color: new THREE.Color(0.75, 0.86, 0.95), transparent: true, opacity: 0.16, depthWrite: false}),
    steel: mc('chrome'), brass: mc('brass'), white: toon({color: '#f4f0e6'}), black: toon({color: '#2c2b30'}), tank: toon({color: '#2e2d34'}, 0.6),
    green: toon({color: '#2f6b4a'}), lampHead: new THREE.MeshBasicMaterial({color: new THREE.Color(1.6, 1.55, 1.35)}),
    water: toon({color: '#6ab8d8', transparent: true, opacity: 0.88, emissive: new THREE.Color('#2a6a8a'), emissiveIntensity: 0.25}),
    jet: new THREE.MeshBasicMaterial({color: new THREE.Color(0.92, 0.97, 1.0), transparent: true, opacity: 0.7, depthWrite: false}),
    steam: [0.6, 0.35, 0.15].map((o) => toon({color: '#ffffff', transparent: true, opacity: o, depthWrite: false})),
    wood: toon({color: '#9a6238'}), woodD: toon({color: '#6a3c22'}), cart: toon({color: '#2f7a9a'}), cartD: toon({color: '#245a74'}), chai: toon({color: '#c48a4a'}),
    umbrella: hasDoc ? toon({map: paintUmbrella(), side: THREE.DoubleSide}) : toon({color: '#d8342c', side: THREE.DoubleSide}),
    flame: new THREE.MeshBasicMaterial({color: new THREE.Color(0.5, 0.8, 1.8)}),
    houseBrick: toon({color: '#b0603e'}), houseConc: toon({color: '#d8cfc0'}),
    trunk: toon({color: '#6a5040'}), trunkL: toon({color: '#8a7060'}),
    leaf: ['#4f8a3e', '#5f9a44', '#3f7a3a', '#6aa84a', '#2f6a3a'].map((c) => toon({color: c})),
    bloom: {amaltas: ['#f6c81a', '#f2d84a', '#e8b010'], gulmohar: ['#e8402a', '#f06a2a', '#d02a24'], jacaranda: ['#9a80d8', '#b39ce6', '#8468c4'], neem: ['#5f9a44', '#4f8a3e', '#6aa84a']} as Record<string, string[]>,
    bloomM: {} as Record<string, THREE.Material[]>,
    bloomFlower: [toon({color: '#e0447e'}), toon({color: '#f06aa0'})],   // bougainvillea on the far hedge
    marigold: [toon({color: '#f28a1a'}), toon({color: '#f6b81a'}), toon({color: '#d8342c'})],
    sectorSign: hasDoc ? toon({map: drawPlaque([[`SECTOR ${sector}`, 1.5, '#ffffff'], ['MARKET · PLAZA', 0.7, '#f2d58a']], {w: 768, h: 300, bg: '#2f6b4a', border: '#ffffff'})}) : toon({color: '#2f6b4a'}),
    dirSign: hasDoc ? toon({map: drawPlaque([[`SECTOR ${sector + 5}  >`, 0.9, '#ffffff'], [`<  SECTOR ${sector - 1}`, 0.9, '#ffffff'], ['^  LAKE ROAD', 0.9, '#f2d58a']], {w: 768, h: 420, bg: '#2f6b4a', border: '#ffffff'})}) : toon({color: '#2f6b4a'}),
    sky: {} as Record<string, THREE.Texture>,
  };
}, [opt.sector]);
export type ChdMats = ReturnType<typeof useChandigarhMats>;
const bloomMats = (m: ChdMats, k: string) => (m.bloomM[k] ??= m.bloom[k].map((c) => toon({color: c})));

// ======================================================================= primitives
const box = new THREE.BoxGeometry(1, 1, 1), cyl = new THREE.CylinderGeometry(1, 1, 1, 20), cylZ = new THREE.CylinderGeometry(1, 1, 1, 24).rotateX(Math.PI / 2);
const plane = new THREE.PlaneGeometry(1, 1), circ = new THREE.CircleGeometry(1, 40), sph = new THREE.SphereGeometry(1, 16, 12), cone = new THREE.ConeGeometry(1, 1, 24, 1, true);
const lathe = (pts: [number, number][], seg = 24) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), seg);
const KETTLE = lathe([[0.001, 0], [0.11, 0], [0.13, 0.05], [0.13, 0.14], [0.09, 0.2], [0.05, 0.22], [0.06, 0.25], [0.001, 0.26]]);
const CUP = lathe([[0.001, 0], [0.028, 0], [0.036, 0.09], [0.033, 0.09], [0.025, 0.01], [0.001, 0.01]], 12);
const M: React.FC<{g?: THREE.BufferGeometry; m: THREE.Material | THREE.Material[]; p: V3; s: V3 | number; r?: V3; sh?: boolean; rc?: boolean}> = ({g = box, m, p, s, r, sh = true, rc = true}) =>
  <mesh geometry={g} material={m} position={p} scale={s as any} rotation={r} castShadow={sh} receiveShadow={rc} />;
const Tb: React.FC<{a: V3; b: V3; r?: number; m: THREE.Material; sh?: boolean}> = ({a, b, r = 0.012, m, sh = true}) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), len = d.length(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return <mesh geometry={cyl} material={m} position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} quaternion={q} scale={[r, len, r]} castShadow={sh} />;
};
/** a ground strip (plane lying flat) from (x0, z0) to (x1, z1) at height y, texture repeated per `tile` metres */
const Strip: React.FC<{m: THREE.Material; x0: number; x1: number; z0: number; z1: number; y: number}> = ({m, x0, x1, z0, z1, y}) =>
  <M m={m} g={plane} p={[(x0 + x1) / 2, y, (z0 + z1) / 2]} s={[x1 - x0, z1 - z0, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />;
/** planar-UV box: textures keep their world size (tile metres) on every face */
function uvBox(w: number, h: number, d: number, tile: number) {
  const gm = new THREE.BoxGeometry(w, h, d), uv = gm.attributes.uv, pos = gm.attributes.position, nrm = gm.attributes.normal;
  for (let i = 0; i < uv.count; i++) { const nx = Math.abs(nrm.getX(i)), ny = Math.abs(nrm.getY(i)), x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    if (ny > 0.5) uv.setXY(i, x / tile, z / tile); else if (nx > 0.5) uv.setXY(i, z / tile, y / tile); else uv.setXY(i, x / tile, y / tile); }
  return gm;
}
/** tiled plane: UVs in metres / tile so a repeating texture keeps its real size */
const TP: React.FC<{m: THREE.Material; p: V3; w: number; h: number; tile: number; r?: V3}> = ({m, p, w, h, tile, r}) => {
  const g = useMemo(() => { const gm = new THREE.PlaneGeometry(w, h), uv = gm.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / tile, uv.getY(i) * h / tile); return gm; }, [w, h, tile]);
  return <mesh geometry={g} material={m} position={p} rotation={r} castShadow receiveShadow />;
};
const UB: React.FC<{m: THREE.Material; c: V3; s: V3; tile?: number; sh?: boolean}> = ({m, c, s, tile = 2, sh = true}) => {
  const g = useMemo(() => uvBox(s[0], s[1], s[2], tile), [s[0], s[1], s[2], tile]);
  return <mesh geometry={g} material={m} position={c} castShadow={sh} receiveShadow />;
};

// ======================================================================= trees (merged per tree: trunk + leaves + blooms)
// kinds: amaltas (golden shower, hanging yellow racemes), gulmohar (flame tree, wide umbrella crown), jacaranda (lavender), neem (dense green)
type TreeKind = 'amaltas' | 'gulmohar' | 'jacaranda' | 'neem';
const BLOB = new THREE.IcosahedronGeometry(1, 1);
const TREE_CACHE = new Map<string, {trunk: THREE.BufferGeometry; leaf: THREE.BufferGeometry[]; bloom: THREE.BufferGeometry[]}>();
export function treeGeo(kind: TreeKind, v: number) {
  const key = kind + v; if (TREE_CACHE.has(key)) return TREE_CACHE.get(key)!;
  const r = R(101 + v * 17 + kind.length * 5), tr: THREE.BufferGeometry[] = [], lf: THREE.BufferGeometry[][] = [[], []], bl: THREE.BufferGeometry[][] = [[], [], []];
  const put = (arr: THREE.BufferGeometry[], g: THREE.BufferGeometry, p: V3, s: V3, rot = 0) => arr.push(g.clone().applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(rot, r() * 6.28, 0)), new THREE.Vector3(...s))));
  const limb = (a: V3, b: V3, rad: number) => { const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), len = d.length();
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
    tr.push(new THREE.CylinderGeometry(rad * 0.7, rad, len, 7).applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), q, new THREE.Vector3(1, 1, 1)))); };
  const H = {amaltas: 3.0, gulmohar: 2.3, jacaranda: 2.6, neem: 2.8}[kind], spread = {amaltas: 1.5, gulmohar: 2.6, jacaranda: 2.0, neem: 1.8}[kind];
  limb([0, 0, 0], [0, H, 0], kind === 'neem' ? 0.24 : 0.2);
  const nL = kind === 'gulmohar' ? 5 : 4, tips: V3[] = [];
  for (let i = 0; i < nL; i++) { const a = (i / nL) * 6.28 + r() * 0.6, d = spread * (0.6 + r() * 0.4), tip: V3 = [Math.cos(a) * d, H + (kind === 'gulmohar' ? 0.9 : 1.6) + r() * 0.8, Math.sin(a) * d];
    limb([0, H - 0.2, 0], tip, 0.09); tips.push(tip); }
  if (kind === 'gulmohar') {        // wide flat umbrella: flattened blobs, flame blossoms all over the top
    for (let i = 0; i < 14; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 3.0; put(lf[i % 2], BLOB, [Math.cos(a) * d, H + 1.3 + r() * 0.5 - d * 0.12, Math.sin(a) * d], [1.25 + r() * 0.5, 0.55 + r() * 0.2, 1.25 + r() * 0.5]); }
    for (let i = 0; i < 70; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 3.3; put(bl[i % 3], BLOB, [Math.cos(a) * d, H + 1.75 + r() * 0.35 - d * 0.14, Math.sin(a) * d], [0.42 + r() * 0.25, 0.22 + r() * 0.1, 0.42 + r() * 0.25]); }
  } else if (kind === 'amaltas') {  // upright oval crown, long yellow racemes hanging all round
    for (let i = 0; i < 10; i++) { const a = r() * 6.28, d = r() * 1.5, y = H + 1.2 + r() * 2.6; put(lf[i % 2], BLOB, [Math.cos(a) * d, y, Math.sin(a) * d], [1.1 + r() * 0.4, 0.95 + r() * 0.3, 1.1 + r() * 0.4]); }
    for (let i = 0; i < 26; i++) { const a = r() * 6.28, d = 1.2 + r() * 0.9, y = H + 1.0 + r() * 3.0; put(bl[i % 3], BLOB, [Math.cos(a) * d, y, Math.sin(a) * d], [0.55 + r() * 0.3, 0.45 + r() * 0.2, 0.55 + r() * 0.3]); }
    for (let i = 0; i < 90; i++) { const a = r() * 6.28, d = 1.4 + r() * 1.0, y = H + 0.6 + r() * 3.4; put(bl[i % 3], BLOB, [Math.cos(a) * d, y, Math.sin(a) * d], [0.1, 0.36 + r() * 0.2, 0.1]); }
  } else if (kind === 'jacaranda') { // airy rounded crown, mostly lavender
    for (let i = 0; i < 8; i++) { const a = r() * 6.28, d = r() * 2.0; put(lf[i % 2], BLOB, [Math.cos(a) * d, H + 1.6 + r() * 1.5, Math.sin(a) * d], [0.95 + r() * 0.4, 0.75 + r() * 0.2, 0.95 + r() * 0.4]); }
    for (let i = 0; i < 40; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 2.6; put(bl[i % 3], BLOB, [Math.cos(a) * d, H + 1.5 + r() * 2.0, Math.sin(a) * d], [0.6 + r() * 0.35, 0.45 + r() * 0.2, 0.6 + r() * 0.35]); }
  } else {                           // neem: dense round green crown
    for (let i = 0; i < 13; i++) { const a = r() * 6.28, d = r() * 2.0; put(lf[i % 2], BLOB, [Math.cos(a) * d, H + 1.5 + r() * 2.8, Math.sin(a) * d], [1.2 + r() * 0.5, 1.0 + r() * 0.3, 1.2 + r() * 0.5]); }
    for (let i = 0; i < 12; i++) { const a = r() * 6.28, d = 1.4 + r() * 0.8; put(bl[i % 3], BLOB, [Math.cos(a) * d, H + 2.0 + r() * 2.2, Math.sin(a) * d], [0.7, 0.6, 0.7]); }
  }
  const mg = (a: THREE.BufferGeometry[]) => { const ok = a.map((g) => (g.index ? g.toNonIndexed() : g)); ok.forEach((g) => { g.deleteAttribute('uv'); }); return mergeGeometries(ok)!; };
  const out = {trunk: mg(tr), leaf: lf.map(mg), bloom: bl.map(mg)};
  TREE_CACHE.set(key, out); return out;
}
export const ChdTree: React.FC<{m: ChdMats; p: V3; kind: TreeKind; s?: number; v?: number; f?: number}> = ({m, p, kind, s = 1, v = 0, f = 0}) => {
  const g = treeGeo(kind, v % 3), bm = bloomMats(m, kind), sway = Math.sin(f * 0.04 + p[0] * 0.7 + p[2]) * 0.012;
  return (<group position={p} scale={s} rotation={[sway, (p[0] * 13.7 + p[2] * 7.1) % 6.28, -sway]}>
    <mesh geometry={g.trunk} material={m.trunk} castShadow receiveShadow />
    {g.leaf.map((gg, i) => <mesh key={i} geometry={gg} material={m.leaf[(i + v) % 5]} castShadow receiveShadow />)}
    {g.bloom.map((gg, i) => <mesh key={i} geometry={gg} material={bm[i]} castShadow receiveShadow />)}
  </group>);
};

// ======================================================================= the market row
/** one bay of the SCO row, local x = 0 at the bay centre. style 0 = brise-soleil grid, 1 = brick jali, 2 = painted with chhajjas */
const Bay: React.FC<{m: ChdMats; i: number; f: number}> = ({m, i, f}) => {
  const W = CHD.bay, s = SHOPS[i], st = s[5], x = CHD.x0 + W * (i + 0.5), zf = CHD.face, U = CHD.fl1, T = CHD.roof, H2 = T - U;
  const shutter = i === 3 ? 0.9 : i === 8 ? 1.6 : 0;   // rolling shutter pulled down (m)
  return (<group position={[x, 0, 0]}>
    {/* shopfront: lit interior, glass, frame, door, shutter box */}
    <M m={m.shop[i]} g={plane} p={[0, 1.4, CHD.shop + 0.02]} s={[W - 0.5, 2.6, 1]} sh={false} />
    <M m={m.glass} g={plane} p={[0, 1.4, CHD.shop + 0.12]} s={[W - 0.5, 2.6, 1]} sh={false} rc={false} />
    {[-W / 2 + 0.3, -0.7, 0.7, W / 2 - 0.3].map((xx) => <M key={xx} m={m.frame} p={[xx, 1.4, CHD.shop + 0.1]} s={[0.07, 2.7, 0.08]} />)}
    <M m={m.frame} p={[0, 0.12, CHD.shop + 0.1]} s={[W - 0.5, 0.24, 0.1]} /><M m={m.frame} p={[0, 2.18, CHD.shop + 0.1]} s={[W - 0.5, 0.06, 0.08]} />
    <M m={m.concD} p={[0, 2.85, CHD.shop + 0.15]} s={[W - 0.4, 0.34, 0.22]} />
    {shutter > 0 && <M m={m.shutter} g={plane} p={[0, 2.7 - shutter / 2, CHD.shop + 0.2]} s={[W - 0.5, shutter, 1]} sh={false} />}
    {/* arcade ceiling + fan */}
    <M m={m.concL} g={plane} p={[0, CHD.g - 0.001, (CHD.shop + zf) / 2]} s={[W, zf - CHD.shop + 0.3, 1]} r={[Math.PI / 2, 0, 0]} sh={false} />
    <group position={[0, CHD.g, -2.2]}>
      <Tb a={[0, 0, 0]} b={[0, -0.32, 0]} r={0.015} m={m.white} />
      <group position={[0, -0.36, 0]} rotation={[0, f * 0.45 + i, 0]}>
        <M m={m.white} g={cyl} p={[0, 0, 0]} s={[0.09, 0.08, 0.09]} />
        {[0, 1, 2].map((k) => <M key={k} m={m.white} p={[Math.cos(k * 2.094) * 0.42, 0, Math.sin(k * 2.094) * 0.42]} s={[0.66, 0.012, 0.11]} r={[0, -k * 2.094, 0.05]} sh={false} />)}
      </group>
    </group>
    {/* fascia + signboard */}
    <M m={m.conc} p={[0, (CHD.g + U) / 2, zf + 0.12]} s={[W, U - CHD.g, 0.25]} />
    <M m={m.sign[i]} g={plane} p={[0, 3.3, zf + 0.26]} s={[W - 0.6, 0.48, 1]} sh={false} />
    {[-1, 1].map((k) => <M key={k} m={m.steel} p={[k * (W / 2 - 0.42), 3.3, zf + 0.255]} s={[0.04, 0.52, 0.02]} sh={false} />)}
    {/* upper floors */}
    {st === 0 && <>
      <M m={m.office[i % 3]} g={plane} p={[0, (U + T) / 2, zf - 0.55]} s={[W, H2, 1]} sh={false} />
      {[0, 1, 2, 3, 4].map((k) => <M key={k} m={m.conc} p={[-W / 2 + 0.06 + k * (W - 0.12) / 4, (U + T) / 2, zf - 0.25]} s={[0.12, H2, 0.62]} />)}
      {[U, (U + CHD.fl2) / 2 + 0.25, CHD.fl2, (CHD.fl2 + T) / 2 + 0.25].map((y, k) => <M key={k} m={m.conc} p={[0, y + 0.06, zf - 0.25]} s={[W, 0.12, 0.62]} />)}
    </>}
    {st === 1 && <>
      <M m={m.recess} g={plane} p={[0, (U + T) / 2, zf - 0.5]} s={[W, H2, 1]} sh={false} />
      <TP m={m.jali} p={[0, (U + CHD.fl2) / 2, zf - 0.08]} w={W - 1.2} h={CHD.fl2 - U - 0.2} tile={0.7} />
      <TP m={m.jali} p={[0, (CHD.fl2 + T) / 2, zf - 0.08]} w={W - 1.2} h={T - CHD.fl2 - 0.2} tile={0.7} />
      {[-1, 1].map((k) => <M key={k} m={m.conc} p={[k * (W / 2 - 0.3), (U + T) / 2, zf - 0.25]} s={[0.6, H2, 0.5]} />)}
      {[U, CHD.fl2, T].map((y) => <M key={y} m={m.conc} p={[0, y + 0.05, zf - 0.22]} s={[W, 0.16, 0.56]} />)}
    </>}
    {st === 2 && <>
      <M m={m.paint[i % 4]} p={[0, (U + T) / 2, zf - 0.25]} s={[W, H2, 0.5]} />
      {[U + 0.35, CHD.fl2 + 0.35].map((y) => [-1.4, 1.4].map((xx) => <group key={y + '' + xx} position={[xx, y, zf]}>
        <M m={m.office[(i + Math.round(xx)) % 3]} g={plane} p={[0, 0.85, 0.005]} s={[1.6, 1.5, 1]} sh={false} />
        <M m={m.conc} p={[0, 1.72, 0.24]} s={[2.0, 0.08, 0.5]} />
        <M m={m.conc} p={[0, -0.02, 0.05]} s={[1.8, 0.08, 0.14]} />
      </group>))}
      <group position={[1.4, U + 0.05, zf + 0.25]}><M m={m.white} p={[0, 0, 0]} s={[0.7, 0.5, 0.3]} /><M m={m.dark} g={circ} p={[0.1, 0, 0.152]} s={0.17} sh={false} /></group>
    </>}
    {/* parapet + roof clutter */}
    <M m={m.conc} p={[0, T + 0.35, zf - 0.15]} s={[W, 0.7, 0.3]} />
    {i % 3 === 0 && <group position={[1.2, T, -5]}>
      {[[-0.6, 0], [0.6, 0.2]].map(([xx, zz], k) => <group key={k} position={[xx, 0.7, zz]}><M m={m.tank} g={cyl} p={[0, 0.45, 0]} s={[0.45, 0.9, 0.45]} />
        {[0.15, 0.45, 0.75].map((y) => <M key={y} m={m.black} g={cyl} p={[0, y, 0]} s={[0.465, 0.05, 0.465]} sh={false} />)}<M m={m.tank} g={cyl} p={[0, 0.95, 0]} s={[0.2, 0.06, 0.2]} /></group>)}
      <M m={m.steel} p={[0, 0.35, 0.1]} s={[2.2, 0.06, 1.4]} />{[[-1, -0.6], [1, -0.6], [-1, 0.7], [1, 0.7]].map(([a, b], k) => <M key={k} m={m.steel} p={[a, 0.17, b]} s={[0.06, 0.34, 0.06]} sh={false} />)}
    </group>}
    {i % 4 === 1 && <M m={m.concL} p={[0.5, T + 1.25, -7]} s={[2.4, 2.5, 3.2]} />}
    {i % 5 === 2 && <group position={[-1.5, T + 0.9, -3.4]} rotation={[0.5, 0.6, 0]}><mesh geometry={sph} material={m.white} scale={[0.45, 0.45, 0.12]} castShadow /></group>}
  </group>);
};

/** the whole market row: bays, piers, slabs, side walls, back */
const Market: React.FC<{m: ChdMats; f: number}> = ({m, f}) => {
  const L = CHD.bay * CHD.bays, x1 = CHD.x0 + L;
  return (<group>
    {SHOPS.map((_, i) => <Bay key={i} m={m} i={i} f={f} />)}
    {Array.from({length: CHD.bays + 1}, (_, k) => CHD.x0 + k * CHD.bay).map((x) => <group key={x}>
      <UB m={m.conc} c={[x, CHD.g / 2, CHD.pier]} s={[0.46, CHD.g, 0.46]} tile={2} />
      <M m={m.concD} p={[x, 0.06, CHD.pier]} s={[0.56, 0.12, 0.56]} />
    </group>)}
    {/* shops volume behind the glass + upper volume + roof slab */}
    <UB m={m.concD} c={[0, CHD.g / 2, (CHD.shop + CHD.back) / 2 - 0.02]} s={[L, CHD.g, CHD.shop - CHD.back - 0.04]} />
    <UB m={m.conc} c={[0, (CHD.fl1 + CHD.roof) / 2, (CHD.face - 0.6 + CHD.back) / 2]} s={[L, CHD.roof - CHD.fl1, CHD.face - 0.6 - CHD.back]} />
    <UB m={m.conc} c={[0, CHD.g + 0.3, (CHD.face + CHD.back) / 2]} s={[L, 0.6, CHD.face - CHD.back]} />
    <UB m={m.concL} c={[0, CHD.roof + 0.07, (CHD.face + CHD.back) / 2]} s={[L + 0.2, 0.14, CHD.face - CHD.back + 0.2]} />
    <M m={m.conc} p={[0, CHD.roof + 0.35, CHD.back + 0.15]} s={[L, 0.7, 0.3]} />
    {[CHD.x0, x1].map((x, k) => <group key={k}>
      <UB m={m.conc} c={[x + (k ? 0.15 : -0.15), (CHD.roof + 0.7) / 2, (CHD.face + CHD.back) / 2]} s={[0.3, CHD.roof + 0.7, CHD.face - CHD.back]} />
      <TP m={m.jali} p={[x + (k ? 0.31 : -0.31), 5.6, -6]} w={3.2} h={4.2} tile={0.7} r={[0, k ? Math.PI / 2 : -Math.PI / 2, 0]} />
    </group>)}
  </group>);
};

// ======================================================================= plaza furniture
const Lamp: React.FC<{m: ChdMats; p: V3; ry?: number}> = ({m, p, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <M m={m.concD} g={cyl} p={[0, 0.2, 0]} s={[0.16, 0.4, 0.16]} /><M m={m.steel} g={cyl} p={[0, 3.2, 0]} s={[0.06, 6.0, 0.06]} />
    <Tb a={[0, 6.1, 0]} b={[0, 6.35, -0.9]} r={0.04} m={m.steel} />
    <M m={m.steel} p={[0, 6.35, -1.2]} s={[0.26, 0.1, 0.7]} /><M m={m.lampHead} p={[0, 6.29, -1.2]} s={[0.2, 0.03, 0.6]} sh={false} />
  </group>
);
const Bench: React.FC<{m: ChdMats; p: V3}> = ({m, p}) => (
  <group position={p}>{[-0.7, 0.7].map((x) => <M key={x} m={m.concD} p={[x, 0.2, 0]} s={[0.2, 0.4, 0.5]} />)}<M m={m.concL} p={[0, 0.44, 0]} s={[2.0, 0.1, 0.56]} /></group>
);
const Planter: React.FC<{m: ChdMats; p: V3; kind: TreeKind; v: number; f: number}> = ({m, p, kind, v, f}) => (
  <group position={p}>
    <M m={m.concL} g={cyl} p={[0, 0.23, 0]} s={[1.25, 0.46, 1.25]} /><M m={m.grassS} g={circ} p={[0, 0.47, 0]} s={1.12} r={[-Math.PI / 2, 0, 0]} sh={false} />
    {Array.from({length: 14}, (_, k) => <M key={k} m={m.marigold[k % 3]} g={sph} p={[Math.cos(k * 0.449) * 0.95, 0.53, Math.sin(k * 0.449) * 0.95]} s={0.11} sh={false} />)}
    <ChdTree m={m} p={[0, 0.46, 0]} kind={kind} s={1.0} v={v} f={f} />
  </group>
);
const Fountain: React.FC<{m: ChdMats; p: V3; f: number}> = ({m, p, f}) => (
  <group position={p}>
    <UB m={m.concL} c={[0, 0.22, 0]} s={[3.6, 0.44, 3.6]} tile={2} />
    <M m={m.water} p={[0, 0.4, 0]} s={[3.1, 0.1, 3.1]} sh={false} />
    <M m={m.concD} p={[0, 0.6, 0]} s={[0.5, 0.5, 0.5]} />
    {[[0, 0, 1.25], [-0.9, -0.9, 0.8], [0.9, -0.9, 0.8], [-0.9, 0.9, 0.8], [0.9, 0.9, 0.8]].map(([x, z, h], k) => {
      const hh = h * (0.9 + 0.1 * Math.sin(f * 0.25 + k * 1.7));
      return <group key={k} position={[x, 0.45 + (k ? 0 : 0.4), z]}>
        <mesh geometry={cone} material={m.jet} position={[0, hh / 2, 0]} scale={[k ? 0.06 : 0.09, hh, k ? 0.06 : 0.09]} rotation={[Math.PI, 0, 0]} />
        <M m={m.jet} g={sph} p={[0, hh, 0]} s={[k ? 0.12 : 0.18, 0.06, k ? 0.12 : 0.18]} sh={false} rc={false} />
      </group>; })}
  </group>
);
/** chai cart (thela) under a striped umbrella: kettle on a stove with steam, glasses, rusk jars, a little price board */
const ChaiCart: React.FC<{m: ChdMats; p: V3; f: number}> = ({m, p, f}) => (
  <group position={p}>
    <M m={m.cart} p={[0, 0.62, 0]} s={[1.7, 0.5, 0.8]} /><M m={m.cartD} p={[0, 0.88, 0]} s={[1.8, 0.04, 0.9]} />
    <M m={m.steel} p={[0, 0.91, 0]} s={[1.7, 0.02, 0.8]} sh={false} />
    {[-1, 1].map((k) => <group key={k} position={[k * 0.55, 0.34, 0.45]}><M m={m.black} g={cylZ} p={[0, 0, 0]} s={[0.34, 0.34, 0.05]} /><M m={m.steel} g={cylZ} p={[0, 0, 0.02]} s={[0.06, 0.06, 0.06]} sh={false} /></group>)}
    <M m={m.black} g={cylZ} p={[0.55, 0.34, -0.45]} s={[0.34, 0.34, 0.05]} /><M m={m.black} g={cylZ} p={[-0.55, 0.34, -0.45]} s={[0.34, 0.34, 0.05]} />
    <Tb a={[0.85, 0.85, -0.3]} b={[1.25, 0.95, -0.3]} r={0.02} m={m.steel} /><Tb a={[0.85, 0.85, 0.3]} b={[1.25, 0.95, 0.3]} r={0.02} m={m.steel} />
    <group position={[-0.45, 0.92, 0]}>
      <M m={m.black} g={cyl} p={[0, 0.07, 0]} s={[0.17, 0.14, 0.17]} /><M m={m.flame} g={circ} p={[0, 0.145, 0]} s={0.1} r={[-Math.PI / 2, 0, 0]} sh={false} />
      <mesh geometry={KETTLE} material={m.steel} position={[0, 0.16, 0]} scale={0.8} castShadow />
      <Tb a={[0.08, 0.22, 0]} b={[0.2, 0.31, 0]} r={0.014} m={m.steel} />
      {[0, 1, 2, 3, 4, 5].map((k) => { const t = ((f + k * 9) % 54) / 54, a = 1 - t;
        return t > 0.04 && <M key={k} m={m.steam[Math.min(2, Math.floor(t * 3))]} g={sph} p={[0.21 + t * 0.12 + Math.sin(k * 2.1 + t * 4) * 0.04, 0.34 + t * 0.7, Math.cos(k * 1.3) * 0.04]} s={0.025 + t * 0.07 * a + t * 0.03} sh={false} rc={false} />; })}
    </group>
    {Array.from({length: 6}, (_, k) => <group key={k} position={[0.1 + (k % 3) * 0.12, 0.92, -0.1 + Math.floor(k / 3) * 0.14]}><mesh geometry={CUP} material={m.glass} castShadow={false} /><M m={m.chai} g={cyl} p={[0, 0.04, 0]} s={[0.026, 0.07, 0.026]} sh={false} /></group>)}
    {[0, 1].map((k) => <group key={k} position={[0.6, 0.92, -0.18 + k * 0.32]}><M m={m.glass} g={cyl} p={[0, 0.15, 0]} s={[0.1, 0.3, 0.1]} sh={false} rc={false} /><M m={m.chai} g={cyl} p={[0, 0.1, 0]} s={[0.085, 0.18, 0.085]} sh={false} /><M m={m.cart} g={cyl} p={[0, 0.31, 0]} s={[0.105, 0.04, 0.105]} sh={false} /></group>)}
    <M m={m.steel} g={cyl} p={[-0.82, 1.6, -0.36]} s={[0.025, 2.4, 0.025]} />
    <mesh geometry={cone} material={m.umbrella} position={[-0.82, 2.72, -0.36]} scale={[1.45, 0.42, 1.45]} castShadow receiveShadow />
    <M m={m.steel} g={sph} p={[-0.82, 2.95, -0.36]} s={0.05} sh={false} />
    <M m={m.white} p={[0, 0.62, 0.41]} s={[1.0, 0.36, 0.02]} sh={false} />
    <M m={m.sign[4]} g={plane} p={[0, 0.62, 0.425]} s={[0.98, 0.11, 1]} sh={false} />
  </group>
);
const Bollard: React.FC<{m: ChdMats; p: V3}> = ({m, p}) => (
  <group position={p}><M m={m.concL} g={cyl} p={[0, 0.3, 0]} s={[0.11, 0.6, 0.11]} /><M m={m.lineY} g={cyl} p={[0, 0.45, 0]} s={[0.115, 0.08, 0.115]} sh={false} /></group>
);
const Bin: React.FC<{m: ChdMats; p: V3}> = ({m, p}) => (
  <group position={p}><M m={m.green} g={cyl} p={[0, 0.42, 0]} s={[0.24, 0.7, 0.24]} /><M m={m.black} g={cyl} p={[0, 0.8, 0]} s={[0.26, 0.06, 0.26]} /><Tb a={[0, 0, 0]} b={[0, 0.1, 0]} r={0.1} m={m.steel} /></group>
);
const SignPost: React.FC<{m: ChdMats; p: V3; mat: THREE.Material; w: number; h: number; ry?: number}> = ({m, p, mat, w, h, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    {[-1, 1].map((k) => <M key={k} m={m.steel} g={cyl} p={[k * (w / 2 - 0.15), 1.3, 0]} s={[0.05, 2.6, 0.05]} />)}
    <M m={m.green} p={[0, 2.6 - h / 2 + 0.6, -0.03]} s={[w + 0.08, h + 0.08, 0.05]} />
    <M m={mat} g={plane} p={[0, 2.6 - h / 2 + 0.6, 0.002]} s={[w, h, 1]} sh={false} />
  </group>
);
/** chowk sculpture: three leaning concrete fins on a plinth holding a brass sun disc (original design) */
const Sculpture: React.FC<{m: ChdMats}> = ({m}) => (
  <group>
    <UB m={m.concL} c={[0, 0.3, 0]} s={[2.2, 0.6, 2.2]} tile={2} />
    {[0, 1, 2].map((k) => <group key={k} rotation={[0, k * 2.094, 0]}><mesh geometry={box} material={m.conc} position={[0, 2.3, 0.55]} rotation={[-0.16, 0, 0]} scale={[0.9, 3.6, 0.22]} castShadow receiveShadow /></group>)}
    <mesh geometry={cylZ} material={m.brass} position={[0, 4.25, 0]} scale={[0.62, 0.62, 0.08]} castShadow />
    <mesh geometry={cylZ} material={m.brass} position={[0, 4.25, 0]} rotation={[0, Math.PI / 2, 0]} scale={[0.62, 0.62, 0.08]} castShadow />
  </group>
);
/** government-style two-storey brick house: exposed brick, concrete frame bands, chhajjas, a jali stair screen, boundary wall */
const House: React.FC<{m: ChdMats; p: V3; ry?: number; v?: number}> = ({m, p, ry = 0, v = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <M m={m.houseBrick} p={[0, 2.7, 0]} s={[8, 5.4, 6]} />
    {[0.02, 2.7, 5.4].map((y) => <M key={y} m={m.houseConc} p={[0, y + 0.08, 0]} s={[8.1, 0.18, 6.1]} />)}
    {[-2.4, 0.8].map((x) => [0.9, 3.6].map((y) => <group key={x + '' + y} position={[x, y, 3.01]}>
      <M m={m.office[(v + Math.round(x + y)) % 3]} g={plane} p={[0, 0.6, 0]} s={[1.5, 1.2, 1]} sh={false} /><M m={m.houseConc} p={[0, 1.32, 0.25]} s={[1.9, 0.07, 0.5]} />
    </group>))}
    <TP m={m.jali} p={[3.1, 3.0, 3.02]} w={1.2} h={4.2} tile={0.7} />
    <M m={m.houseConc} p={[0, 5.75, 0]} s={[8.1, 0.5, 6.1]} />
    <M m={m.tank} g={cyl} p={[2.6, 6.5, -1.5]} s={[0.45, 0.9, 0.45]} />
    <M m={m.houseConc} p={[0, 0.55, 5.4]} s={[9, 1.1, 0.22]} /><M m={m.green} p={[2.8, 0.65, 5.45]} s={[1.4, 1.2, 0.08]} />
  </group>
);

// ======================================================================= the whole environment
/** Chandigarh sector market + streets + chowk + avenue + hills. f animates fans, fountain, chai steam, tree sway */
export const Chandigarh: React.FC<{m: ChdMats; f: number; tod: Tod}> = ({m, f, tod}) => {
  const k = tod === 'golden' ? 'golden' : 'day';
  const sky = useMemo(() => { if (!hasDoc) return null; m.sky[k] ??= (() => { const t = paintSky(LOOK_SKY[k]); t.repeat.set(1, 1); return t; })(); return m.sky[k]; }, [m, k]);
  const skyM = useMemo(() => new THREE.MeshBasicMaterial({map: sky, side: THREE.BackSide, fog: false}), [sky]);
  const capM = useMemo(() => new THREE.MeshBasicMaterial({color: LOOK_SKY[k].cap, side: THREE.DoubleSide, fog: false}), [k]);
  const asphalt = useMemo(() => { const a = m.asphalt as THREE.MeshToonMaterial; if (a.map) { a.map.repeat.set(26, 1.6); a.map.wrapS = a.map.wrapT = THREE.RepeatWrapping; } return a; }, [m]);
  const ringGeo = useMemo(() => { const g = new THREE.RingGeometry(CHD.chowk.r, CHD.chowk.ring, 64, 1); g.rotateX(-Math.PI / 2); return g; }, []);
  const islandMats = useMemo(() => [m.kerb, m.grassS, m.grassS], [m]);
  const islandGeo = useMemo(() => { const g = new THREE.CylinderGeometry(CHD.chowk.r, CHD.chowk.r, 0.16, 64); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * 26); return g; }, []);
  const scenery = useMemo(() => {
    const r = R(424), trees: {p: V3; kind: TreeKind; s: number; v: number}[] = [];
    const A = CHD.avenue, cx = CHD.chowk.x;
    for (let z = -6; z > -160; z -= 9) { trees.push({p: [A.x0 - 4.6, 0, z], kind: 'amaltas', s: 1.05 + r() * 0.2, v: Math.floor(r() * 3)}); trees.push({p: [A.x1 + 4.6, 0, z - 4.5], kind: 'amaltas', s: 1.05 + r() * 0.2, v: Math.floor(r() * 3)}); }
    for (let z = 46; z < 140; z += 9) { trees.push({p: [A.x0 - 4.6, 0, z], kind: 'amaltas', s: 1.1, v: Math.floor(r() * 3)}); trees.push({p: [A.x1 + 4.6, 0, z + 4], kind: 'amaltas', s: 1.1, v: Math.floor(r() * 3)}); }
    for (let x = 64; x < 170; x += 10) { trees.push({p: [x, 0, 5.2], kind: 'gulmohar', s: 1.0 + r() * 0.2, v: Math.floor(r() * 3)}); trees.push({p: [x + 5, 0, 20.5], kind: 'gulmohar', s: 1.0 + r() * 0.2, v: Math.floor(r() * 3)}); }
    for (let x = -40; x > -170; x -= 10) trees.push({p: [x, 0, 20.5], kind: 'gulmohar', s: 1.0 + r() * 0.2, v: Math.floor(r() * 3)});
    for (let i = 0; i < 26; i++) { const x = -38 - r() * 70, z = -40 + r() * 46; trees.push({p: [x, 0, z], kind: (['jacaranda', 'neem', 'gulmohar', 'jacaranda'] as TreeKind[])[i % 4], s: 0.95 + r() * 0.4, v: i % 3}); }
    for (let i = 0; i < 18; i++) { const x = -34 + i * 4.1 + r() * 2, z = -16 - r() * 14; trees.push({p: [x, 0, z], kind: i % 5 === 2 ? 'amaltas' : 'neem', s: 1.45 + r() * 0.4, v: i % 3}); }
    for (let i = 0; i < 14; i++) { const x = (r() < 0.5 ? -1 : 1) * (60 + r() * 80), z = -30 - r() * 80; trees.push({p: [x, 0, z], kind: 'neem', s: 1.2 + r() * 0.4, v: i % 3}); }
    void cx;
    const houses: {p: V3; ry: number}[] = [];
    for (let i = 0; i < 6; i++) houses.push({p: [62 + (i % 2) * 13, 0, -14 - Math.floor(i / 2) * 18], ry: -Math.PI / 2});
    for (let i = 0; i < 5; i++) houses.push({p: [-52 - i * 12, 0, -56 - (i % 2) * 3], ry: 0});
    return {trees, houses};
  }, []);
  const P = CHD.plaza, Rd = CHD.road, C = CHD.chowk, A = CHD.avenue;
  return (
    <group>
      <mesh geometry={useMemo(() => new THREE.CylinderGeometry(190, 190, 150, 64, 1, true), [])} material={skyM} position={[0, 55, 0]} />
      <mesh geometry={circ} material={capM} position={[0, 130, 0]} rotation={[Math.PI / 2, 0, 0]} scale={190} />
      <Strip m={m.grass} x0={-300} x1={300} z0={-300} z1={300} y={-0.16} />
      {/* plaza + arcade floor + kerbs */}
      <M m={m.concD} p={[(P.x0 + P.x1) / 2, -0.09, (P.z0 + P.z1) / 2]} s={[P.x1 - P.x0, 0.16, P.z1 - P.z0]} rc={false} />
      {(() => { const t = (m.plaza as THREE.MeshToonMaterial).map; if (t) t.repeat.set((P.x1 - P.x0) / 2, (P.z1 - CHD.pier - 0.25) / 2); return null; })()}
      <Strip m={m.plaza} x0={P.x0} x1={P.x1} z0={CHD.pier + 0.25} z1={P.z1} y={0.001} />
      {(() => { const t = (m.kota as THREE.MeshToonMaterial).map; if (t) t.repeat.set((P.x1 - P.x0) / 1.2, (CHD.pier + 0.25 - P.z0) / 1.2); return null; })()}
      <Strip m={m.kota} x0={P.x0} x1={P.x1} z0={P.z0} z1={CHD.pier + 0.25} y={0.002} />
      {(() => { const t = (m.kerb as THREE.MeshToonMaterial).map; if (t) t.repeat.set(1, 1); return null; })()}
      <UB m={m.kerb} c={[(P.x0 + P.x1) / 2, -0.07, P.z1 + 0.08]} s={[P.x1 - P.x0, 0.18, 0.3]} tile={1.2} />
      <UB m={m.kerb} c={[P.x1 + 0.15, -0.07, (P.z0 + P.z1) / 2]} s={[0.3, 0.18, P.z1 - P.z0 + 0.3]} tile={1.2} />
      <UB m={m.kerb} c={[P.x0 - 0.15, -0.07, (P.z0 + P.z1) / 2]} s={[0.3, 0.18, P.z1 - P.z0 + 0.3]} tile={1.2} />
      {/* market road (x) + markings + zebra */}
      <M m={asphalt} g={plane} p={[(-170 + C.x - C.ring + 0.6) / 2, Rd.y, (Rd.z0 + Rd.z1) / 2]} s={[C.x - C.ring + 0.6 + 170, Rd.z1 - Rd.z0, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
      <M m={m.ringA} g={plane} p={[(C.x + C.ring - 0.6 + 200) / 2, Rd.y, (Rd.z0 + Rd.z1) / 2]} s={[200 - C.x - C.ring + 0.6, Rd.z1 - Rd.z0, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
      {Array.from({length: 40}, (_, i) => -168 + i * 5).filter((x) => x < C.x - C.ring - 2 || x > C.x + C.ring + 1).map((x) => <M key={x} m={m.lineW} g={plane} p={[x, Rd.y + 0.004, (Rd.z0 + Rd.z1) / 2]} s={[2.4, 0.12, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />)}
      {[Rd.z0 + 0.25, Rd.z1 - 0.25].map((z) => <M key={z} m={m.lineW} g={plane} p={[(-170 + C.x - C.ring) / 2, Rd.y + 0.003, z]} s={[C.x - C.ring + 170, 0.1, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />)}
      {Array.from({length: 8}, (_, i) => Rd.z0 + 0.55 + i * 0.7).map((z) => <M key={z} m={m.lineW} g={plane} p={[3.2, Rd.y + 0.005, z]} s={[2.6, 0.38, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />)}
      {/* far footpath + kerb + hedge (hedge kept out of the camera zone) */}
      {(() => { const t = (m.pavers as THREE.MeshToonMaterial).map; if (t) t.repeat.set(120, 1.2); return null; })()}
      <M m={m.pavers} p={[(-170 + C.x - C.ring) / 2, -0.07, (CHD.walk.z0 + CHD.walk.z1) / 2]} s={[C.x - C.ring + 170, 0.16, CHD.walk.z1 - CHD.walk.z0]} />
      <UB m={m.kerb} c={[(-170 + C.x - C.ring) / 2, -0.07, CHD.walk.z0 + 0.12]} s={[C.x - C.ring + 170, 0.19, 0.24]} tile={1.2} />
      <M m={m.leaf[4]} p={[(-170 + C.x - C.ring - 1) / 2, 0.3, 19.0]} s={[C.x - C.ring - 1 + 170, 0.6, 0.8]} />
      {Array.from({length: 46}, (_, i) => -168 + i * 4.6).filter((x) => x < C.x - C.ring - 2).map((x, i) => <M key={x} m={i % 3 ? m.bloomFlower[i % 2] : m.marigold[0]} g={sph} p={[x, 0.62, 19.0]} s={[0.75, 0.32, 0.5]} sh={false} />)}
      {/* chowk: ring road, island, marigold ring, sculpture, direction sign */}
      <mesh geometry={ringGeo} material={m.ringA} position={[C.x, Rd.y + 0.002, C.z]} receiveShadow />
      <mesh geometry={islandGeo} material={islandMats} position={[C.x, -0.08, C.z]} castShadow receiveShadow />
      {Array.from({length: 130}, (_, i) => { const a = (i / 130) * 6.283; return <M key={i} m={m.marigold[i % 3]} g={sph} p={[C.x + Math.cos(a) * 4.35, 0.05, C.z + Math.sin(a) * 4.35]} s={[0.14, 0.11, 0.14]} sh={false} />; })}
      {Array.from({length: 100}, (_, i) => { const a = (i / 100) * 6.283 + 0.03; return <M key={i} m={m.marigold[(i + 1) % 2]} g={sph} p={[C.x + Math.cos(a) * 3.95, 0.05, C.z + Math.sin(a) * 3.95]} s={[0.13, 0.1, 0.13]} sh={false} />; })}
      <group position={[C.x, 0, C.z]}><Sculpture m={m} /></group>
      <SignPost m={m} p={[A.x0 - 1.5, 0, 1.2]} mat={m.dirSign} w={2.4} h={1.3} ry={0.5} />
      {/* avenue (z) both ways + footpaths */}
      {[[-170, C.z - C.ring + 0.6], [C.z + C.ring - 0.6, 150]].map(([a, b], i) => <group key={i}>
        <M m={m.ringA} g={plane} p={[(A.x0 + A.x1) / 2, Rd.y, (a + b) / 2]} s={[A.x1 - A.x0, b - a, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
        <M m={m.lineW} g={plane} p={[(A.x0 + A.x1) / 2, Rd.y + 0.004, (a + b) / 2]} s={[0.12, b - a, 1]} r={[-Math.PI / 2, 0, 0]} sh={false} />
        {[A.x0 - 1.4, A.x1 + 1.4].map((x) => <M key={x} m={m.pavers} p={[x, -0.07, (a + b) / 2]} s={[2.8, 0.16, b - a]} />)}
        {[A.x0 - 0.12, A.x1 + 0.12].map((x) => <UB key={x} m={m.kerb} c={[x, -0.07, (a + b) / 2]} s={[0.24, 0.19, b - a]} tile={1.2} />)}
      </group>)}
      {/* the market */}
      <Market m={m} f={f} />
      {/* plaza furniture */}
      <Fountain m={m} p={[CHD.fountain[0], 0, CHD.fountain[1]]} f={f} />
      <ChaiCart m={m} p={[CHD.chai[0], 0, CHD.chai[1]]} f={f} />
      {CHD.planters.map(([x, z, v]) => <Planter key={x} m={m} p={[x, 0, z]} kind={v ? 'gulmohar' : 'jacaranda'} v={v} f={f} />)}
      {CHD.benches.map(([x, z]) => <Bench key={x} m={m} p={[x, 0, z]} />)}
      {CHD.lamps.map((x) => <Lamp key={x} m={m} p={[x, 0, P.z1 - 0.45]} ry={Math.PI} />)}
      {CHD.bins.map((x) => <Bin key={x} m={m} p={[x, 0, P.z1 - 0.6]} />)}
      {Array.from({length: 22}, (_, i) => P.x0 + 1.5 + i * 3).filter((x) => !CHD.lamps.some((l) => Math.abs(l - x) < 1) && Math.abs(x - 3.2) > 1.6).map((x) => <Bollard key={x} m={m} p={[x, 0, P.z1 - 0.35]} />)}
      <SignPost m={m} p={[CHD.sign[0], 0, CHD.sign[1]]} mat={m.sectorSign} w={1.9} h={0.75} ry={-0.35} />
      {/* trees, houses, park path */}
      {scenery.trees.map((t, i) => <ChdTree key={i} m={m} p={t.p} kind={t.kind} s={t.s} v={t.v} f={f} />)}
      {scenery.houses.map((h, i) => <House key={i} m={m} p={h.p} ry={h.ry} v={i} />)}
      <M m={m.pavers} p={[-70, -0.12, -8]} s={[70, 0.1, 2.0]} sh={false} />
    </group>
  );
};
