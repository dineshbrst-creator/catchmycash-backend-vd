// OBJECT obj.fighter-jet: the "Kestrel", an ORIGINAL single-seat, single-engine light multirole jet (CatchMyCash design: no real
// aircraft is copied; invented emblem, side number and colours; no national insignia, no real livery, no third-party marks).
// Real size of the class it stands for (light single-engine fighter): 15.0 m long, 9.6 m span, 4.9 m tall -> model x 0.68.
// Parts: lofted fuselage (superellipse sections) with leading-edge root extensions, two side intakes, a one-piece bubble canopy
// hinged at the rear (opens), pilot (helmet, dark visor, flight suit, can look and wave), ejection-seat headrest, HUD, mid wing
// with flaperons, all-moving tailplanes, fin with rudder, ventral fins, nozzle with petals, afterburner flame (core, halo, shock
// diamonds, turbine glow), tricycle gear that folds forward (doors follow), wing-tip + under-wing missiles (optional), boarding
// ladder (optional), navigation lights + beacon, panel lines, side number, emblem.
// Frames: see fighterJetData.ts (local origin = ground under the main wheels, nose to -x, port wing to +z).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {lookToon as toon} from '../../../../look/look';
import {drawMatcap, INK} from '../../../../look/draw';
import {JET} from './fighterJetData';
export {JET, jetWorld, jetMatrix, fighterJetSolids, type JetPose} from './fighterJetData';
type V3 = [number, number, number];

/** props. Every animated input is a plain number driven by the story (no internal state). */
export type JetP = {
  p: V3; yaw?: number; pitch?: number; roll?: number;   // pose (see JetPose)
  f: number;                 // frame (flame flicker, beacon)
  gear?: number;             // 1 down (default), 0 up; doors follow
  ab?: number;               // engine: 0 off, 0.1..0.35 hot nozzle glow (military power), 0.35..1 afterburner flame
  canopy?: number;           // 0 closed (default), 1 open (about 48 deg)
  roll_m?: number;           // metres rolled on the ground (wheel spin)
  flap?: number;             // 0..1 flaperons down (take-off)
  ctl?: {pitch?: number; roll?: number; yaw?: number};   // control surfaces -1..1 (tailplanes, flaperons, rudder)
  missiles?: boolean;        // wing-tip + under-wing missiles (default true)
  ladder?: boolean;          // boarding ladder on the port side (parked only)
  pilot?: {look?: number; wave?: number; on?: boolean};  // head yaw (rad, + = to port), wave 0..1 (raised arm, needs an open canopy)
  lights?: boolean;          // navigation lights + beacon (default true)
  burnLight?: number;        // v1.1: strength of the afterburner's orange light on the jet and the ground (default 1, 0 = none)
  canopyOff?: boolean;       // v1.2: canopy jettisoned (not drawn; draw a flying one with JetCanopy)
  seat?: boolean;            // v1.2: ejection seat in the cockpit (default true; false = ejected: no seat, no pilot)
};

const hasDoc = typeof document !== 'undefined';
const FONT = '"Archivo Black", Impact, sans-serif';
const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const smooth = (u: number) => { const k = clamp(u); return k * k * (3 - 2 * k); };
const canvas = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
const tex = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const R = (s: number) => () => ((s = (s * 16807) % 2147483647) / 2147483647);

// ======================================================================= geometry helpers
/** section: x, half-width (z), half-height (y), centre y, superellipse exponent (2 = ellipse, higher = squarer) */
type St = [number, number, number, number, number];
/** smooth resample of key sections (cubic Hermite per value, x linear) so the hull has no kinks */
function resample(st: St[], per: number): St[] {
  const out: St[] = [];
  const tan = (k: number, j: number, dx: number) => { const p = st[Math.max(0, k - 1)], q = st[Math.min(st.length - 1, k + 1)]; return (q[j] - p[j]) / (q[0] - p[0]) * dx; };
  for (let i = 0; i < st.length - 1; i++) {
    const a = st[i], b = st[i + 1], dx = b[0] - a[0];
    for (let s = 0; s < per; s++) {
      const t = s / per, t2 = t * t, t3 = t2 * t, h00 = 2 * t3 - 3 * t2 + 1, h10 = t3 - 2 * t2 + t, h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
      const row = [a[0] + dx * t] as unknown as St;
      for (let j = 1; j < 5; j++) row[j] = h00 * a[j] + h10 * tan(i, j, dx) + h01 * b[j] + h11 * tan(i + 1, j, dx);
      row[1] = Math.max(0.004, row[1]); row[2] = Math.max(0.004, row[2]); out.push(row);
    }
  }
  out.push(st[st.length - 1]); return out;
}
/** lofted hull through sections. uv: u = (x - U0) / (U1 - U0), v = angle / 2pi from the bottom (0) via port (0.25), top (0.5), starboard (0.75).
 *  Material groups: 0 = hull, 1 = caps (front cap first). */
function loft(st: St[], seg: number, U: [number, number], caps: [boolean, boolean] = [true, true]): THREE.BufferGeometry {
  const pos: number[] = [], uv: number[] = [], idx: number[] = [], C = seg + 1;
  const sp = (c: number, n: number) => Math.sign(c) * Math.pow(Math.abs(c), 2 / n);
  const ring = (s: St) => { const out: V3[] = []; for (let j = 0; j <= seg; j++) { const th = j / seg * Math.PI * 2; out.push([s[0], s[3] - s[2] * sp(Math.cos(th), s[4]), s[1] * sp(Math.sin(th), s[4])]); } return out; };
  st.forEach((s) => ring(s).forEach((p, j) => { pos.push(...p); uv.push((s[0] - U[0]) / (U[1] - U[0]), j / seg); }));
  for (let i = 0; i < st.length - 1; i++) for (let j = 0; j < seg; j++) { const a = i * C + j, b = a + C; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); const nHull = idx.length;
  [0, st.length - 1].forEach((k, e) => {
    if (!caps[e]) return; const s = st[k], base = pos.length / 3; pos.push(s[0], s[3], 0); uv.push((s[0] - U[0]) / (U[1] - U[0]), 0.5);
    ring(s).forEach((p, j) => { pos.push(...p); uv.push((s[0] - U[0]) / (U[1] - U[0]), j / seg); });
    for (let j = 0; j < seg; j++) e === 0 ? idx.push(base, base + 1 + j, base + 2 + j) : idx.push(base, base + 2 + j, base + 1 + j);
  });
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g.addGroup(0, nHull, 0); g.addGroup(nHull, idx.length - nHull, 1); g.computeVertexNormals(); return g;
}
/** flat plate from a polygon in (a, b), extruded `t` thick with a rounded edge; plane 'xz' (wings: b -> +z, thickness y) or 'xy' (fin) */
function plate(pts: [number, number][], t: number, plane: 'xz' | 'xy', taper?: (a: number, b: number) => number) {
  const s = new THREE.Shape(pts.map(([a, b]) => new THREE.Vector2(a, b)));
  const g = new THREE.ExtrudeGeometry(s, {depth: t, bevelEnabled: true, bevelThickness: 0.022, bevelSize: 0.022, bevelSegments: 3, curveSegments: 4});
  g.translate(0, 0, -t / 2);
  if (taper) { const p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) * taper(p.getX(i), p.getY(i))); }
  if (plane === 'xz') g.rotateX(Math.PI / 2);   // shape y -> +z (port), thickness along y
  g.computeVertexNormals(); return g;
}
/** lathe along +x: points (x, r) */
const latheX = (pts: [number, number][], seg = 28) => new THREE.LatheGeometry(pts.map(([x, r]) => new THREE.Vector2(Math.max(0.0005, r), x)), seg).rotateZ(-Math.PI / 2);

// ---- the hull (body frame: nose tip x -5.1, nozzle exit x 5.15, centre line y 0)
const U: [number, number] = [-5.1, 4.8];
const FUS: St[] = [
  [-5.10, 0.012, 0.012, -0.06, 2.0], [-4.85, 0.12, 0.12, -0.06, 2.0], [-4.40, 0.215, 0.22, -0.05, 2.0], [-3.90, 0.30, 0.31, -0.03, 2.1],
  [-3.30, 0.37, 0.385, 0.0, 2.3], [-2.60, 0.43, 0.44, 0.02, 2.5], [-1.80, 0.50, 0.46, 0.02, 2.7], [-0.90, 0.58, 0.47, 0.01, 2.9],
  [0.20, 0.62, 0.47, 0.0, 3.0], [1.40, 0.60, 0.46, 0.0, 3.0], [2.60, 0.52, 0.43, 0.01, 2.8], [3.70, 0.45, 0.40, 0.02, 2.5],
  [4.50, 0.40, 0.37, 0.02, 2.2], [4.80, 0.385, 0.36, 0.02, 2.0],
];
const SPINE: St[] = [[-1.80, 0.20, 0.20, 0.40, 2.2], [-1.0, 0.25, 0.19, 0.40, 2.3], [0.5, 0.27, 0.15, 0.41, 2.3], [2.0, 0.24, 0.11, 0.40, 2.2], [3.4, 0.16, 0.05, 0.38, 2.0]];
// side intake duct (centre z 0.6, y -0.12): inner cap -> lip -> outer skin -> blends into the fuselage
const INTAKE: St[] = [[-2.22, 0.15, 0.24, 0, 3.0], [-2.37, 0.185, 0.285, 0, 3.2], [-2.30, 0.21, 0.31, 0, 3.2], [-1.6, 0.22, 0.315, 0, 3.2], [-0.4, 0.21, 0.30, -0.01, 3.0], [0.6, 0.15, 0.24, 0.02, 2.8], [1.3, 0.04, 0.12, 0.05, 2.4]];
const G = {
  box: new THREE.BoxGeometry(1, 1, 1), sph: new THREE.SphereGeometry(1, 28, 18), cyl: new THREE.CylinderGeometry(1, 1, 1, 16),
  cylZ: new THREE.CylinderGeometry(1, 1, 1, 28).rotateX(Math.PI / 2), cylX: new THREE.CylinderGeometry(1, 1, 1, 18).rotateZ(Math.PI / 2),
  disc: new THREE.CircleGeometry(1, 32), plane: new THREE.PlaneGeometry(1, 1), torus: new THREE.TorusGeometry(1, 0.08, 8, 28),
  fus: loft(resample(FUS, 5), 48, U), spine: loft(resample(SPINE, 4), 32, U, [true, true]), intake: loft(INTAKE, 32, U),
  bubble: new THREE.SphereGeometry(1, 40, 16, 0, Math.PI * 2, 0, Math.PI / 2),   // upper half, axis y
  helmet: new THREE.SphereGeometry(1, 24, 16), visor: new THREE.SphereGeometry(1.04, 24, 12, -Math.PI * 0.42, Math.PI * 0.84, Math.PI * 0.28, Math.PI * 0.3),
  capsule: new THREE.CapsuleGeometry(1, 1, 6, 16),
  // wing + LERX (body frame x, z): leading edge root extension, swept wing, cut-out for the flaperon
  wing: plate([[-3.1, 0.34], [-2.2, 0.5], [-1.45, 0.80], [1.70, 3.20], [2.45, 3.26], [2.45, 2.72], [2.03, 2.72], [2.03, 0.80], [2.45, 0.80], [2.45, 0.42]], 0.06, 'xz',
    (_a, b) => 1.25 - 0.6 * clamp((b - 0.42) / 2.84)),
  flaperon: plate([[0, 0.81], [0.4, 0.81], [0.4, 2.70], [0, 2.70]], 0.035, 'xz'),
  stab: plate([[-0.75, 0.0], [0.30, 1.55], [0.75, 1.60], [0.95, 0.0]], 0.045, 'xz', (_a, b) => 1.15 - 0.45 * clamp(b / 1.6)),
  fin: plate([[2.55, 0.30], [4.20, 2.08], [4.72, 2.08], [4.72, 1.87], [4.42, 1.87], [4.42, 0.52], [4.95, 0.52], [4.95, 0.30]], 0.05, 'xy'),
  rudder: plate([[0, 0.53], [0.47, 0.53], [0.31, 1.86], [0, 1.86]], 0.03, 'xy'),
  ventral: plate([[0, 0], [0.75, 0], [0.75, -0.26], [0.35, -0.26]], 0.02, 'xy'),
  nozzle: latheX([[4.70, 0.36], [4.76, 0.378], [5.05, 0.335], [5.16, 0.305], [5.16, 0.275], [5.0, 0.275], [4.88, 0.215]], 18),
  burnRing: latheX([[5.0, 0.338], [5.1, 0.318], [5.16, 0.306]], 18),
  missile: latheX([[0, 0.0], [0.06, 0.03], [0.16, 0.052], [0.25, 0.058], [1.9, 0.058], [1.97, 0.05], [1.97, 0.0]], 16),
  flame: latheX([[0, 0.25], [0.06, 0.265], [0.3, 0.215], [0.65, 0.11], [1, 0.0]], 20),
  core: latheX([[0, 0.19], [0.2, 0.16], [0.55, 0.07], [1, 0.0]], 16),
  };
// canopy frame: sill ring + a bow, tubes on the ellipsoid (centre (0,0,0) in the canopy group, radii CAN)
const CAN = {c: [-2.55, 0.38] as [number, number], r: [0.98, 0.46, 0.32] as V3, hinge: [-1.6, 0.47] as [number, number]};
const ellipseTube = (pts: THREE.Vector3[], r: number) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false), 48, r, 8, false);
const SILL = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({length: 48}, (_, i) => { const a = Math.PI * 2 * (i / 48); return new THREE.Vector3(Math.cos(a) * CAN.r[0], 0.006, Math.sin(a) * CAN.r[2]); }), true), 96, 0.022, 8, true);
// rear frame of the bubble (where it meets the spine): a short arch near the back
const BOW = ellipseTube(Array.from({length: 25}, (_, i) => { const a = Math.PI * (i / 24), x = 0.8, k = Math.sqrt(1 - (x / CAN.r[0]) ** 2);
  return new THREE.Vector3(x, Math.sin(a) * CAN.r[1] * k + 0.005, Math.cos(a) * CAN.r[2] * k * 1.02); }), 0.03);

// ======================================================================= painters
/** fuselage skin, 4096 x 1024: counter-shaded greys, dark anti-glare panel, radome, panel lines + rivets, side number both sides */
function paintSkin(num: string) {
  const W = 4096, H = 1024, [c, g] = canvas(W, H), rnd = R(7), X = (x: number) => (x - U[0]) / (U[1] - U[0]) * W;
  // v: bottom 0 -> port 0.25 -> top 0.5 -> starboard 0.75; canvas y = (1 - v) * H : top y 512, port y 768, starboard y 256
  const gr = g.createLinearGradient(0, 0, 0, H);
  [[0, '#b4c2d2'], [0.14, '#aab8c8'], [0.28, '#8a98ac'], [0.4, '#74849a'], [0.5, '#68788e'], [0.6, '#74849a'], [0.72, '#8a98ac'], [0.86, '#aab8c8'], [1, '#b4c2d2']]
    .forEach(([o, col]) => gr.addColorStop(o as number, col as string));
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  // v1.1: panel-to-panel tone variation (real jets are never one flat grey) + faint wear on the leading panels
  for (let i = 0; i < 90; i++) { const x = rnd() * W, y = rnd() * H, w = 120 + rnd() * 420, h = 60 + rnd() * 200; g.fillStyle = rnd() > 0.5 ? `rgba(255,255,255,${0.03 + rnd() * 0.05})` : `rgba(30,34,48,${0.03 + rnd() * 0.05})`; g.fillRect(x, y, w, h); }
  // radome (slightly darker, soft joint)
  g.fillStyle = '#7f8a97'; g.fillRect(0, 0, X(-4.42), H); g.fillStyle = 'rgba(36,23,38,.55)'; g.fillRect(X(-4.42) - 2, 0, 4, H);
  // anti-glare panel on top in front of the canopy, pointed at the front
  g.fillStyle = '#3e4452'; g.beginPath(); g.moveTo(X(-4.25), 512); g.lineTo(X(-3.75), 512 - 150); g.lineTo(X(-3.3), 512 - 165); g.lineTo(X(-3.3), 512 + 165); g.lineTo(X(-3.75), 512 + 150); g.closePath(); g.fill();
  // spine walkway shade behind the canopy
  g.fillStyle = 'rgba(70,80,96,.35)'; g.fillRect(X(-1.6), 512 - 70, X(3.6) - X(-1.6), 140);
  // panel lines: frames (vertical) + longerons (horizontal), access hatches, rivet rows
  g.strokeStyle = 'rgba(36,23,38,.42)'; g.lineWidth = 3;
  for (const x of [-4.42, -3.62, -2.85, -1.85, -0.95, 0.2, 1.35, 2.55, 3.65, 4.45]) { g.beginPath(); g.moveTo(X(x), 0); g.lineTo(X(x), H); g.stroke(); }
  for (const y of [150, 352, 672, 874]) { g.beginPath(); g.moveTo(X(-4.42), y); g.lineTo(W, y); g.stroke(); }
  const hatch = (x0: number, x1: number, y0: number, y1: number) => { g.strokeRect(X(x0), y0, X(x1) - X(x0), y1 - y0); g.fillStyle = 'rgba(36,23,38,.35)'; for (const [hx, hy] of [[X(x0) + 8, y0 + 8], [X(x1) - 8, y0 + 8], [X(x0) + 8, y1 - 8], [X(x1) - 8, y1 - 8]]) { g.beginPath(); g.arc(hx, hy, 3, 0, 7); g.fill(); } };
  for (const yy of [[700, 820], [204, 324]]) { hatch(-2.75, -2.05, yy[0], yy[1]); hatch(0.4, 1.15, yy[0] - 20, yy[1] - 40); hatch(2.75, 3.4, yy[0] + 10, yy[1] - 10); }
  hatch(-0.6, 0.0, 440, 584); hatch(1.6, 2.3, 450, 574);
  g.fillStyle = 'rgba(36,23,38,.28)';
  for (const y of [150, 352, 672, 874]) for (let x = X(-4.3); x < W; x += 26) { g.beginPath(); g.arc(x, y + 9, 1.8, 0, 7); g.fill(); }
  for (const x of [-3.62, -1.85, 0.2, 2.55]) for (let y = 12; y < H; y += 24) { g.beginPath(); g.arc(X(x) + 9, y, 1.8, 0, 7); g.fill(); }
  // subtle streaks (exhaust soot at the tail, faint grime)
  for (let i = 0; i < 140; i++) { const x = X(2.8 + rnd() * 2.0), y = rnd() * H; g.fillStyle = `rgba(60,55,64,${0.03 + rnd() * 0.05})`; g.fillRect(x, y, 60 + rnd() * 160, 2 + rnd() * 3); }
  // side number + small stencil (port reads normally; starboard drawn rotated 180 deg so it reads from -z)
  const label = (cy: number, flip: boolean) => {
    g.save(); g.translate(X(-3.95), cy); if (flip) g.rotate(Math.PI); g.scale(0.79, 1);
    g.fillStyle = '#2c3240'; g.font = `900 120px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(num, 0, 0);
    g.font = `700 30px ${FONT}`; g.fillStyle = '#3a4050'; g.fillText('KESTREL  KS-1', 30, 92); g.restore();
    g.save(); g.translate(X(-2.95), cy + (flip ? 80 : -80)); if (flip) g.rotate(Math.PI); g.scale(0.79, 1);   // rescue arrow + text (generic safety stencil)
    g.fillStyle = '#d2542a'; g.beginPath(); g.moveTo(-60, -10); g.lineTo(20, -10); g.lineTo(20, -24); g.lineTo(52, 0); g.lineTo(20, 24); g.lineTo(20, 10); g.lineTo(-60, 10); g.closePath(); g.fill();
    g.font = `700 22px ${FONT}`; g.textAlign = 'left'; g.fillText('RESCUE', -60, -30); g.restore();
  };
  label(760, false); label(264, true);
  return tex(c);
}
/** emblem: hexagon badge, teal field, orange kestrel-wing chevron, white rim (original; alpha cut-out) */
function paintEmblem() {
  const [c, g] = canvas(512, 512); g.translate(256, 256);
  const hex = (r: number) => { g.beginPath(); for (let i = 0; i < 6; i++) { const a = Math.PI / 6 + i * Math.PI / 3; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); };
  hex(236); g.fillStyle = '#f4f1ea'; g.fill(); hex(236); g.lineWidth = 12; g.strokeStyle = INK; g.stroke();
  hex(196); g.fillStyle = '#1f6f78'; g.fill();
  g.fillStyle = '#f08a2a'; g.beginPath(); g.moveTo(-150, -30); g.quadraticCurveTo(-40, -10, 0, 70); g.quadraticCurveTo(40, -10, 150, -30); g.lineTo(110, 10); g.quadraticCurveTo(40, 20, 0, 120); g.quadraticCurveTo(-40, 20, -110, 10); g.closePath(); g.fill();
  g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
  g.fillStyle = '#f4f1ea'; g.beginPath(); g.moveTo(0, -120); g.lineTo(26, -40); g.lineTo(0, -10); g.lineTo(-26, -40); g.closePath(); g.fill(); g.stroke();
  return tex(c);
}
/** fin flash: orange-teal sweep + kestrel head + tail code (alpha cut-out). 1024 x 512 = 2.4 x 1.2 m */
function paintFin(num: string) {
  const [c, g] = canvas(1024, 512);
  g.fillStyle = '#1f6f78'; g.beginPath(); g.moveTo(330, 60); g.lineTo(760, 60); g.lineTo(560, 300); g.lineTo(130, 300); g.closePath(); g.fill();
  g.fillStyle = '#f08a2a'; g.beginPath(); g.moveTo(560, 300); g.lineTo(760, 60); g.lineTo(840, 60); g.lineTo(640, 300); g.closePath(); g.fill();
  g.lineWidth = 7; g.strokeStyle = INK; g.beginPath(); g.moveTo(330, 60); g.lineTo(840, 60); g.lineTo(640, 300); g.lineTo(130, 300); g.closePath(); g.stroke();
  // kestrel head in profile (beak to the left)
  g.save(); g.translate(430, 180); g.fillStyle = '#f4f1ea'; g.beginPath(); g.moveTo(-70, 0); g.quadraticCurveTo(-40, -70, 40, -60); g.quadraticCurveTo(110, -40, 90, 40); g.lineTo(20, 90); g.quadraticCurveTo(-20, 30, -70, 0); g.closePath(); g.fill(); g.lineWidth = 6; g.stroke();
  g.fillStyle = '#f2c860'; g.beginPath(); g.moveTo(-70, 0); g.lineTo(-100, 14); g.lineTo(-62, 22); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = INK; g.beginPath(); g.arc(-10, -18, 11, 0, 7); g.fill(); g.restore();
  g.fillStyle = '#2c3240'; g.font = `900 92px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(`KS-${num}`, 470, 400);
  return tex(c);
}
/** soft radial glow (afterburner bloom sprite) */
function paintGlow() {
  const [c, g] = canvas(128, 128), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,.55)'); gr.addColorStop(0.6, 'rgba(255,255,255,.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return tex(c);
}
/** smoked-gold canopy glass matcap */
function paintGlass() {
  const [c, g] = canvas(256, 256), gr = g.createLinearGradient(0, 0, 0, 256);
  [[0, '#d8ecff'], [0.35, '#8fb4d0'], [0.5, '#3a4a5c'], [0.7, '#6a5a3a'], [1, '#c8a860']].forEach(([o, col]) => gr.addColorStop(o as number, col as string));
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  const hl = g.createRadialGradient(90, 80, 2, 90, 80, 60); hl.addColorStop(0, 'rgba(255,255,255,.95)'); hl.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = hl; g.fillRect(0, 0, 256, 256);
  return tex(c);
}

// ======================================================================= materials
export const useFighterJetMats = (opt: {num?: string} = {}) => useMemo(() => {
  const num = opt.num ?? '07';
  const add = (r: number, g: number, b: number, o: number) => new THREE.MeshBasicMaterial({color: new THREE.Color(r, g, b), transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false});
  const skin = hasDoc ? toon({map: paintSkin(num)}, 1.0) : toon({color: '#929eac'}, 1.0);
  return {
    skin, top: toon({color: '#6c7c90'}, 1.0), side: toon({color: '#8696aa'}, 1.0), under: toon({color: '#b4c2d2'}, 0.7), dark: toon({color: '#3e4452'}),
    inlet: toon({color: '#2a2a34'}), metal: toon({color: '#5a5660'}, 0.6), burnt: toon({color: '#6a5a58', side: THREE.DoubleSide}, 0.6), bronze: toon({color: '#9a7a4a'}, 0.8),
    bay: toon({color: '#d8d6cc'}), chrome: new THREE.MeshMatcapMaterial({matcap: drawMatcap('chrome')}),
    tyre: toon({color: '#2c2a30'}), hub: toon({color: '#e9e7e0'}),
    glass: hasDoc ? new THREE.MeshMatcapMaterial({matcap: paintGlass(), transparent: true, opacity: 0.62, depthWrite: false, side: THREE.DoubleSide})
      : new THREE.MeshBasicMaterial({color: '#7a9ab4', transparent: true, opacity: 0.62, depthWrite: false}),
    hud: new THREE.MeshBasicMaterial({color: new THREE.Color(0.5, 1.0, 0.7), transparent: true, opacity: 0.35, depthWrite: false, side: THREE.DoubleSide}),
    frame: toon({color: '#3a404c'}, 0.5), tub: toon({color: '#2e323c'}), seat: toon({color: '#3a3a40'}), seatY: toon({color: '#e8c040'}),
    helmet: toon({color: '#f1efe8'}, 0.6), stripe: toon({color: '#f08a2a'}), visor: new THREE.MeshMatcapMaterial({matcap: drawMatcap('brass')}),
    suit: toon({color: '#5f6a48'}), glove: toon({color: '#2c2a30'}), mask: toon({color: '#6a6e78'}),
    missile: toon({color: '#efeee8'}, 0.5), band: toon({color: '#f08a2a'}), seeker: new THREE.MeshMatcapMaterial({matcap: drawMatcap('chrome')}), rail: toon({color: '#7d8896'}),
    ladder: toon({color: '#e8c040'}), ladderD: toon({color: '#3a3640'}),
    emblem: hasDoc ? toon({map: paintEmblem(), alphaTest: 0.5, side: THREE.DoubleSide}) : toon({color: '#1f6f78'}),
    finArt: hasDoc ? toon({map: paintFin(num), alphaTest: 0.5, transparent: false}) : toon({color: '#1f6f78'}),
    red: new THREE.MeshBasicMaterial({color: new THREE.Color(2.4, 0.25, 0.2)}), green: new THREE.MeshBasicMaterial({color: new THREE.Color(0.3, 2.2, 0.6)}),
    white: new THREE.MeshBasicMaterial({color: new THREE.Color(2.2, 2.2, 2.0)}), lens: toon({color: '#5a3030'}),
    landing: new THREE.MeshBasicMaterial({color: new THREE.Color(2.6, 2.4, 1.9)}),
    // afterburner (additive, no depth write -> no ink)
    flame: add(3.0, 1.5, 0.45, 0.9), halo: add(1.3, 0.6, 1.3, 0.36), coreM: add(3.2, 2.7, 1.9, 1.0), diamond: add(3.2, 2.5, 1.6, 0.9),
    burst: new THREE.SpriteMaterial({map: hasDoc ? paintGlow() : null, color: new THREE.Color(1.6, 0.8, 0.3), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false}),
    trail: new THREE.MeshBasicMaterial({color: '#ffffff', vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide}),
    glow: new THREE.MeshBasicMaterial({color: new THREE.Color(2.6, 1.2, 0.4), toneMapped: false}), cold: toon({color: '#2a2630'}),
  };
}, [opt.num]);
export type JetMats = ReturnType<typeof useFighterJetMats>;

// ======================================================================= parts
type MP = {g?: THREE.BufferGeometry; m: THREE.Material | THREE.Material[]; p?: V3; s?: V3 | number; r?: V3; sh?: boolean};
const M: React.FC<MP> = ({g = G.box, m, p, s, r, sh = true}) => <mesh geometry={g} material={m} position={p} scale={s as any} rotation={r} castShadow={sh} receiveShadow />;
/** cylinder between two points */
const Tb: React.FC<{a: V3; b: V3; r: number; m: THREE.Material}> = ({a, b, r, m}) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), len = d.length(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return <mesh geometry={G.cyl} material={m} position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} quaternion={q} scale={[r, len, r]} castShadow />;
};
const Wheel: React.FC<{m: JetMats; r: number; w: number; a: number}> = ({m, r, w, a}) => (
  <group rotation={[0, 0, a]}>
    <M g={G.cylZ} m={m.tyre} s={[r, r, w]} />
    <M g={G.cylZ} m={m.hub} s={[r * 0.62, r * 0.62, w + 0.012]} />
    <M g={G.cylZ} m={m.metal} s={[r * 0.2, r * 0.2, w + 0.03]} />
    {[0, 1, 2, 3, 4].map((k) => <M key={k} m={m.metal} p={[Math.cos(k * 1.2566) * r * 0.4, Math.sin(k * 1.2566) * r * 0.4, 0]} s={[0.025, 0.025, w + 0.02]} sh={false} />)}
  </group>
);
/** main leg (port s=+1 / starboard -1): hinge (body 1.0, -0.15, s*0.62), folds forward; splay 26 deg tucks in as it folds */
const MainGear: React.FC<{m: JetMats; s: number; g: number; a: number}> = ({m, s, g, a}) => {
  const L = 0.966, splay = Math.atan2(0.43, 0.865) * smooth(g * 1.4 - 0.4), fold = -(1 - g) * Math.PI / 2 * 0.98;
  return (<group position={[JET.mx, -0.15, s * 0.62]} rotation={[0, 0, fold]}>
    <group rotation={[-s * splay, 0, 0]}>
      <M g={G.cyl} m={m.bay} p={[0, -0.24, 0]} s={[0.07, 0.48, 0.07]} />
      <M g={G.cyl} m={m.chrome} p={[0, -0.62, 0]} s={[0.05, 0.34, 0.05]} />
      <M m={m.bay} p={[0.09, -0.55, 0]} s={[0.04, 0.22, 0.03]} r={[0, 0, 0.35]} />{/* torque link */}
      <M m={m.bay} p={[0, -L, -s * 0.05]} s={[0.12, 0.08, 0.06]} />
      <group position={[0, -L, s * 0.06]} rotation={[s * splay, 0, 0]}><Wheel m={m} r={JET.wheelR} w={0.16} a={a / JET.wheelR} /></group>
      <M m={m.under} p={[-0.02, -0.42, s * 0.085]} s={[0.36, 0.6, 0.018]} />{/* strut door */}
    </group>
  </group>);
};
const NoseGear: React.FC<{m: JetMats; g: number; a: number; lit: boolean}> = ({m, g, a, lit}) => {
  const L = 0.94, fold = -(1 - g) * Math.PI / 2 * 0.98;
  return (<group position={[-2.7, -0.15, 0]} rotation={[0, 0, fold]}>
    <M g={G.cyl} m={m.bay} p={[0, -0.25, 0]} s={[0.055, 0.5, 0.055]} />
    <M g={G.cyl} m={m.chrome} p={[0, -0.62, 0]} s={[0.04, 0.3, 0.04]} />
    <M m={m.bay} p={[0, -L + 0.05, 0]} s={[0.05, 0.1, 0.2]} />
    {[-1, 1].map((k) => <M key={k} m={m.bay} p={[0, -L, k * 0.09]} s={[0.07, 0.07, 0.025]} />)}
    <group position={[0, -L, 0]}><Wheel m={m} r={JET.noseWheelR} w={0.12} a={a / JET.noseWheelR} /></group>
    <M g={G.disc} m={lit ? m.landing : m.lens} p={[-0.075, -0.4, 0]} r={[0, -Math.PI / 2, 0]} s={0.035} sh={false} />
    <M m={m.bay} p={[-0.06, -0.4, 0]} s={[0.05, 0.09, 0.09]} />
  </group>);
};
/** a gear door: hinge line along x at (x, y, z); hangs down when open (d 1), flush with the belly when shut (d 0) */
const Door: React.FC<{m: JetMats; x0: number; x1: number; y: number; z: number; w: number; s: number; d: number}> = ({m, x0, x1, y, z, w, s, d}) => (
  <group position={[(x0 + x1) / 2, y, z]} rotation={[-s * (Math.PI / 2 - 0.1) * d, 0, 0]}>
    <M m={m.under} p={[0, -0.01, -s * w / 2]} s={[x1 - x0, 0.02, w]} />
  </group>
);
const Missile: React.FC<{m: JetMats; p: V3}> = ({m, p}) => (
  <group position={p}>
    <M g={G.missile} m={m.missile} />
    <M g={G.sph} m={m.seeker} p={[0.02, 0, 0]} s={[0.05, 0.028, 0.028]} sh={false} />
    <M g={G.cylX} m={m.band} p={[0.32, 0, 0]} s={[0.06, 0.0605, 0.0605]} sh={false} />
    {[0, 1, 2, 3].map((k) => { const a = Math.PI / 4 + k * Math.PI / 2; return <React.Fragment key={k}>
      <M m={m.missile} p={[1.8, Math.sin(a) * 0.1, Math.cos(a) * 0.1]} s={[0.24, 0.016, 0.11]} r={[-a, 0, 0]} />
      <M m={m.missile} p={[0.42, Math.sin(a) * 0.075, Math.cos(a) * 0.075]} s={[0.12, 0.016, 0.06]} r={[-a, 0, 0]} />
    </React.Fragment>; })}
  </group>
);
/** afterburner, attached at the nozzle exit (body x 5.16): length grows with ab; deterministic flicker from f */
const Burner: React.FC<{m: JetMats; ab: number; f: number}> = ({m, ab, f}) => {
  if (ab <= 0.01) return null;
  const burn = smooth((ab - 0.3) / 0.7), fl = 1 + 0.05 * Math.sin(f * 1.9) + 0.035 * Math.sin(f * 4.3 + 1.1);
  return (<group position={[5.12, 0.02, 0]}>
    {burn > 0.01 && <>
      <M g={G.flame} m={m.halo} s={[(1.2 + 3.6 * burn) * fl * 1.12, 1.2 * (0.6 + 0.4 * burn), 1.2 * (0.6 + 0.4 * burn)]} sh={false} />
      <M g={G.flame} m={m.flame} s={[(0.9 + 3.1 * burn) * fl, 0.58 + 0.45 * burn, 0.58 + 0.45 * burn]} sh={false} />
      <M g={G.core} m={m.coreM} s={[(0.5 + 1.6 * burn) / fl, 0.55 + 0.5 * burn, 0.55 + 0.5 * burn]} sh={false} />
      {[0, 1, 2, 3, 4].map((k) => { const sc = burn * (1 - k * 0.15) * (0.95 + 0.08 * Math.sin(f * 2.7 + k)); return sc < 0.02 ? null :
        <M key={k} g={G.sph} m={m.diamond} p={[(0.36 + k * 0.5) * (0.6 + 0.4 * burn), 0, 0]} s={[0.12 * sc, 0.09 * sc, 0.09 * sc]} sh={false} />; })}
      <sprite material={m.burst} position={[0.3, 0, 0]} scale={(0.7 + 1.1 * burn) * fl} />
    </>}
  </group>);
};
/** pilot in the seat (body frame): helmet with orange stripe, dark visor, mask, suit; head turns (look), right... port arm waves */
const Pilot: React.FC<{m: JetMats; look: number; wave: number; f: number}> = ({m, look, wave, f}) => {
  const up = smooth(wave), sw = Math.sin(f * 0.42) * 0.35 * up;
  return (<group position={[-2.28, 0, 0]}>
    <M g={G.capsule} m={m.suit} p={[0.02, 0.44, 0]} s={[0.12, 0.07, 0.19]} />
    <M g={G.cyl} m={m.suit} p={[0, 0.575, 0]} s={[0.045, 0.06, 0.045]} />
    <group position={[0, 0.68, 0]} rotation={[0, look, 0]}>
      <M g={G.helmet} m={m.helmet} s={[0.125, 0.12, 0.115]} />
      <M g={G.helmet} m={m.stripe} s={[0.127, 0.122, 0.03]} p={[0.0, 0.004, 0]} sh={false} />
      <M g={G.visor} m={m.visor} s={[0.124, 0.118, 0.114]} p={[-0.004, 0, 0]} sh={false} />
      <M g={G.capsule} m={m.mask} p={[-0.11, -0.065, 0]} s={[0.03, 0.02, 0.035]} r={[0, 0, 0.5]} />
      <Tb a={[-0.12, -0.08, 0]} b={[-0.02, -0.16, 0.06]} r={0.012} m={m.dark} />
    </group>
    {up > 0.01 && <group position={[0.0, 0.53, 0.17]} rotation={[Math.PI - (Math.PI - 0.35) * up, 0, 0.15]}>
      <M g={G.cyl} m={m.suit} p={[0, 0.12, 0]} s={[0.055, 0.24, 0.055]} />
      <group position={[0, 0.24, 0]} rotation={[sw - 0.2, 0, 0]}>
        <M g={G.cyl} m={m.suit} p={[0, 0.1, 0]} s={[0.048, 0.2, 0.048]} />
        <M g={G.sph} m={m.glove} p={[0, 0.22, 0]} s={[0.058, 0.07, 0.05]} />
      </group>
    </group>}
  </group>);
};

// ======================================================================= the jet
export const FighterJet: React.FC<{m: JetMats; j: JetP}> = ({m, j}) => {
  const gear = clamp(j.gear ?? 1), ab = clamp(j.ab ?? 0), can = smooth(j.canopy ?? 0), roll = j.roll_m ?? 0, flap = clamp(j.flap ?? 0);
  const c = j.ctl ?? {}, cp = clamp(c.pitch ?? 0, -1, 1), cr = clamp(c.roll ?? 0, -1, 1), cy = clamp(c.yaw ?? 0, -1, 1);
  const lights = j.lights ?? true, beacon = lights && ((j.f % 36) < 4), miss = j.missiles ?? true, pilot = j.pilot ?? {}, on = pilot.on ?? true;
  const door = smooth(gear / 0.25);   // doors open before the legs move, shut after they are stowed
  return (
    <group position={j.p} rotation={[0, j.yaw ?? 0, 0]}>
      <group rotation={[0, 0, -(j.pitch ?? 0)]}>
        <group position={[0, JET.yc, 0]} rotation={[j.roll ?? 0, 0, 0]}>
          <group position={[-JET.mx, 0, 0]}>
            {/* hull */}
            <M g={G.fus} m={[m.skin, m.dark]} />
            <M g={G.spine} m={[m.top, m.top]} />
            {[-1, 1].map((s) => <group key={s} position={[0, -0.12, s * 0.6]} scale={[1, 1, s]}>
              <M g={G.intake} m={[m.side, m.inlet]} />
            </group>)}
            <M g={G.cylX} m={m.dark} p={[-5.25, -0.06, 0]} s={[0.3, 0.012, 0.012]} sh={false} />{/* pitot */}
            {/* wings, flaperons, tailplanes, fin, rudder, ventrals */}
            {[-1, 1].map((s) => <group key={s} scale={[1, 1, s]}>
              <M g={G.wing} m={m.top} p={[0, -0.02, 0]} />
              <group position={[2.03, -0.02, 0]} rotation={[0, 0, -(flap * 0.35 + s * cr * 0.3)]}><M g={G.flaperon} m={m.side} /></group>
              <group position={[4.05, -0.02, 0.42]} rotation={[-0.04, 0, cp * 0.3]}><M g={G.stab} m={m.top} /></group>
              <group position={[3.45, -0.36, 0.28]} rotation={[-0.45, 0, 0]}><M g={G.ventral} m={m.under} /></group>
              {/* wing-tip rail + missiles */}
              <M m={m.rail} p={[1.95, -0.02, 3.29]} s={[1.1, 0.05, 0.05]} />
              {miss && <Missile m={m} p={[0.47, -0.02, 3.36]} />}
              {miss && <><M m={m.rail} p={[0.9, -0.17, 2.0]} s={[0.9, 0.2, 0.04]} /><M m={m.rail} p={[0.95, -0.3, 2.0]} s={[1.0, 0.05, 0.06]} /><Missile m={m} p={[0.0, -0.38, 2.0]} /></>}
              {/* emblem on the intake side */}
              <group position={[-0.7, -0.12, 0.825]}><mesh geometry={G.plane} material={m.emblem} scale={0.36} /></group>
            </group>)}
            <M g={G.fin} m={m.top} />
            <group position={[4.42, 0, 0]} rotation={[0, cy * 0.35, 0]}><M g={G.rudder} m={m.side} /></group>
            {[-1, 1].map((s) => <group key={s} position={[3.94, 1.25, s * 0.052]} rotation={[0, s < 0 ? Math.PI : 0, 0]}>
              <mesh geometry={G.plane} material={m.finArt} scale={[1.3, 0.65, 1]} /></group>)}
            {/* engine nozzle + afterburner */}
            <M g={G.nozzle} m={m.burnt} p={[0, 0.02, 0]} />
            <M g={G.burnRing} m={m.bronze} p={[0, 0.02, 0]} s={[1, 1.004, 1.004]} sh={false} />
            <M g={G.disc} m={ab > 0.05 ? m.glow : m.cold} p={[4.9, 0.02, 0]} r={[0, Math.PI / 2, 0]} s={0.215} sh={false} />
            <Burner m={m} ab={ab} f={j.f} />
            <pointLight position={[6.0, 0.0, 0]} color="#ff9a48" intensity={(j.burnLight ?? 1) * 26 * smooth((ab - 0.3) / 0.7) * (1 + 0.06 * Math.sin(j.f * 1.9))} distance={18} decay={2} />
            {/* cockpit: tub, glareshield, HUD, seat, pilot, canopy */}
            <M m={m.tub} p={[-2.42, 0.39, 0]} s={[1.0, 0.14, 0.42]} sh={false} />{/* cockpit tub (its top is the cockpit floor line) */}
            <M m={m.dark} p={[-2.95, 0.5, 0]} s={[0.2, 0.06, 0.3]} />
            <mesh geometry={G.plane} material={m.hud} position={[-2.9, 0.6, 0]} rotation={[0, -Math.PI / 2, 0.35]} scale={[0.16, 0.12, 1]} />
            {(j.seat ?? true) && <M m={m.seat} p={[-2.06, 0.62, 0]} s={[0.1, 0.24, 0.24]} />}
            {(j.seat ?? true) && <M m={m.seatY} p={[-2.12, 0.76, 0]} s={[0.04, 0.025, 0.12]} sh={false} />}
            {on && (j.seat ?? true) && <Pilot m={m} look={pilot.look ?? 0} wave={(pilot.wave ?? 0) * can} f={j.f} />}
            {!j.canopyOff && <group position={[CAN.hinge[0], CAN.hinge[1], 0]} rotation={[0, 0, -0.84 * can]}>
              <group position={[CAN.c[0] - CAN.hinge[0], CAN.c[1] - CAN.hinge[1], 0]}>
                <mesh geometry={G.bubble} material={m.glass} scale={CAN.r} />
                <mesh geometry={SILL} material={m.frame} castShadow />
                <mesh geometry={BOW} material={m.frame} castShadow />
              </group>
            </group>}
            {/* landing gear + doors + bays */}
            {gear > 0.02 && <>
              {[-1, 1].map((s) => <MainGear key={s} m={m} s={s} g={gear} a={roll} />)}
              <NoseGear m={m} g={gear} a={roll} lit={lights && gear > 0.98} />
            </>}
            {[-1, 1].map((s) => <React.Fragment key={s}>
              {door > 0.02 && <Door m={m} x0={0.02} x1={1.1} y={-0.38} z={s * 0.42} w={0.24} s={-s} d={door} />}
              {door > 0.02 && <Door m={m} x0={-3.75} x1={-2.6} y={-0.36} z={s * 0.12} w={0.1} s={s} d={door} />}
            </React.Fragment>)}
            {/* lights: port red (+z), starboard green (-z), tail white, beacon */}
            {lights && <>
              <M g={G.sph} m={m.red} p={[1.78, 0.05, 3.18]} s={0.03} sh={false} />
              <M g={G.sph} m={m.green} p={[1.78, 0.05, -3.18]} s={0.03} sh={false} />
              <M g={G.sph} m={m.white} p={[4.74, 2.0, 0]} s={0.025} sh={false} />
              <M g={G.sph} m={beacon ? m.red : m.lens} p={[0.3, -0.48, 0]} s={0.035} sh={false} />
            </>}
            {/* boarding ladder on the port side, hooked on the sill */}
            {j.ladder && <group>
              {[-0.14, 0.14].map((dx) => <Tb key={dx} a={[-2.45 + dx, -JET.yc, 0.95]} b={[-2.45 + dx, 0.47, 0.34]} r={0.018} m={m.ladder} />)}
              {Array.from({length: 6}, (_, k) => { const t = (k + 0.7) / 6.5, y = -JET.yc + t * (0.47 + JET.yc), z = 0.95 - t * 0.61;
                return <M key={k} m={m.ladderD} p={[-2.45, y, z]} s={[0.3, 0.025, 0.05]} />; })}
              <M m={m.ladder} p={[-2.45, 0.5, 0.3]} s={[0.32, 0.03, 0.08]} />
            </group>}
          </group>
        </group>
      </group>
    </group>
  );
};

/** v1.1: a vapour / smoke trail through world points (newest first, e.g. a wingtip over the last frames): a tapered tube that grows
 *  in at the source and fades out at the tail (no pop). Build the points with jetWorld(pose(f - k), JET_TIPS[side]). */
export const VapourTrail: React.FC<{m: JetMats; pts: V3[]; w?: number; o?: number}> = ({m, pts, w = 0.12, o = 0.7}) => {
  const geo = useMemo(() => {
    if (pts.length < 3) return null;
    const N = pts.length, S = 8, pos: number[] = [], col: number[] = [], idx: number[] = [], up = new THREE.Vector3(0, 1, 0);
    const P = pts.map((p) => new THREE.Vector3(...p));
    for (let i = 0; i < N; i++) {
      const t = i / (N - 1), d = P[Math.min(N - 1, i + 1)].clone().sub(P[Math.max(0, i - 1)]).normalize();
      const a = new THREE.Vector3().crossVectors(d, up); if (a.lengthSq() < 1e-6) a.set(0, 0, 1); a.normalize(); const b = new THREE.Vector3().crossVectors(a, d).normalize();
      const r = w * (0.25 + 2.2 * t), al = o * smooth(t / 0.12) * (1 - smooth((t - 0.45) / 0.55));
      for (let k = 0; k < S; k++) { const th = (k / S) * Math.PI * 2, q = P[i].clone().addScaledVector(a, Math.cos(th) * r).addScaledVector(b, Math.sin(th) * r); pos.push(q.x, q.y, q.z); col.push(1, 1, 1, al); }
    }
    for (let i = 0; i < N - 1; i++) for (let k = 0; k < S; k++) { const a0 = i * S + k, a1 = i * S + (k + 1) % S; idx.push(a0, a0 + S, a1, a1, a0 + S, a1 + S); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx); return g;
  }, [pts, w, o]);
  return geo ? <mesh geometry={geo} material={m.trail} frustumCulled={false} /> : null;
};

/** v1.2: the canopy alone (glass + sill + bow), its centre at the group origin, in the jet's body axes (nose to -x). For a jettisoned
 *  canopy: place it at jetWorld(pose, JET_CANOPY) and tumble it; draw the jet with canopyOff. */
export const JET_CANOPY: V3 = [CAN.c[0] - JET.mx, CAN.c[1] + JET.yc, 0];
export const JetCanopy: React.FC<{m: JetMats}> = ({m}) => (<group>
  <mesh geometry={G.bubble} material={m.glass} scale={CAN.r} />
  <mesh geometry={SILL} material={m.frame} castShadow />
  <mesh geometry={BOW} material={m.frame} castShadow />
</group>);
