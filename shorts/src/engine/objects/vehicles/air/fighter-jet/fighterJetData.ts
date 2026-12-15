// OBJECT obj.fighter-jet: numbers + checker solids + pose maths for the "Kestrel" jet (no React, safe to import from stage.ts).
// Local frame of a jet: origin = ground point under the main wheels (gear down), nose to -x, y up, port wing to +z (camera side).
// The body is built in a "body frame": x from the nose tip (-5.1) to the nozzle exit (+5.15), y 0 = fuselage centre line.
// local = body + [-JET.mx, JET.yc, 0]
import * as THREE from 'three';
type V3 = [number, number, number];
type Box = [number, number, number, number, number, number, string];

export const JET = {
  scale: 0.68,                  // real metres x 0.68 (characters are 1.4 m)
  len: 10.25, span: 6.62, height: 3.33,   // model metres: nose tip to nozzle exit, wing-tip missile to missile, ground to fin tip (gear down)
  yc: 1.25,                     // fuselage centre line above the ground, gear down
  mx: 1.0,                      // body x of the main-gear axle (the local origin)
  nose: -6.1, tail: 4.15,       // local x of the nose tip / nozzle exit
  wheelR: 0.235, noseWheelR: 0.16, track: 2.1, base: 3.7,   // main / nose wheel radius, main-wheel track, wheelbase
  cockpit: [-3.28, 1.93, 0] as V3,    // local: pilot's helmet centre
  nozzle: [4.15, 1.27, 0] as V3,      // local: nozzle exit centre
  sill: 1.71,                   // cockpit sill height (ladder top)
  tips: [[1.35, 1.23, 3.42], [1.35, 1.23, -3.42]] as V3[],   // v1.1: local wing-tip points (vapour trails), port / starboard
  maxPitch: 0.16,               // rad: largest nose-up on the ground before the ventral fins touch (~9 deg)
};
/** a jet's pose. p = world position of the local origin; yaw 0 = nose to -x; pitch + = nose up (about the main wheels); roll + = left (port, +z) wing down */
export type JetPose = {p: V3; yaw?: number; pitch?: number; roll?: number};

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _v = new THREE.Vector3();
/** matrix local -> world for a pose (same hierarchy as the component: yaw, then pitch about the wheels, then roll about the fuselage axis) */
export function jetMatrix(j: JetPose) {
  const m = new THREE.Matrix4().makeTranslation(j.p[0], j.p[1], j.p[2]);
  m.multiply(_m.makeRotationY(j.yaw ?? 0));
  m.multiply(_m.makeRotationZ(-(j.pitch ?? 0)));
  m.multiply(_m.makeTranslation(0, JET.yc, 0)).multiply(_m.makeRotationX(j.roll ?? 0)).multiply(_m.makeTranslation(0, -JET.yc, 0));
  return m;
}
/** world position of a local point of a posed jet (e.g. JET.cockpit) */
export function jetWorld(j: JetPose, local: V3): V3 { _v.set(...local).applyMatrix4(jetMatrix(j)); return [_v.x, _v.y, _v.z]; }
void _q;

/** checker solids of a PARKED jet (gear down, pitch 0, roll 0), yaw 0 or PI only (boxes stay axis aligned).
 *  Parts: fuselage + intakes, canopy, wings (with tip missiles), tailplanes, fin, gear legs, ladder (optional). */
export function fighterJetSolids(p: V3, yaw = 0, ladder = false): Box[] {
  const s = Math.abs(Math.cos(yaw)) > 0.5 && Math.cos(yaw) < 0 ? -1 : 1;   // yaw PI mirrors x and z
  const B = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, n: string): Box => {
    const X = [p[0] + s * x0, p[0] + s * x1].sort((a, b) => a - b), Z = [p[2] + s * z0, p[2] + s * z1].sort((a, b) => a - b);
    return [X[0], X[1], p[1] + y0, p[1] + y1, Z[0], Z[1], n]; };
  const o: Box[] = [
    B(-6.1, 4.15, 0.78, 1.72, -0.85, 0.85, 'jet fuselage'), B(-4.55, -2.6, 1.72, 2.08, -0.32, 0.32, 'jet canopy'),
    B(-4.1, 1.45, 1.1, 1.36, -3.4, 3.4, 'jet wings'), B(2.3, 4.0, 1.12, 1.32, -2.1, 2.1, 'jet tailplane'),
    B(1.55, 3.95, 1.55, 3.33, -0.07, 0.07, 'jet fin'), B(-2.75, 2.4, 1.72, 1.87, -0.26, 0.26, 'jet spine'),
    B(-0.08, 0.08, 0, 0.8, 0.85, 1.2, 'jet main gear'), B(-0.08, 0.08, 0, 0.8, -1.2, -0.85, 'jet main gear'), B(-3.8, -3.6, 0, 0.8, -0.1, 0.1, 'jet nose gear'),
  ];
  if (ladder) o.push(B(-3.6, -3.3, 0, 1.75, 0.3, 0.95, 'jet ladder'));
  return o;
}
