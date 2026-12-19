// "Morni Hills: do lakes, ek pahadi aur ek mystery" (Hinglish, aroundtricity 02, C3.1).
// The camera is the OWNER's Google Earth Studio project (ges/morni_twin_lakes_owner.esp, 58 s, 1,741 frames), rendered with
// the owner's KML burned in (lake outlines, labels, the hill marker, the city markers). So the overlays here add motion,
// big readable words and the explainer graphics, and never draw a second outline fill.
// Every overlay time comes from a word of the real voice (timeline.ts); the footage clock maps the voice onto the
// owner's camera beats (pull-out, dive, the hop over the hill, the pull-back, the orbit, the return).
import {contentClock, offset, trackPose, wordAt, type CamKey, type LonLat, type Track} from '../../../../engine/map/geo';
import TRACK from './ges/track.json';    // Earth Studio's camera for every frame (scripts/map_track.ts)
import MOTION from './ges/motion.json';  // per-frame change of the footage (engine/tools/ges_motion.py)
import type {Item, MapSpec} from '../../../../engine/map/spec';
import {WORDS, END_REAL} from './timeline';
import {BADA, CHHOTA, BADA_C, CHHOTA_C, HILL, CHANDIGARH, PANCHKULA, MORNI, BADA_SHORE, CHHOTA_SHORE} from './places';

const w = wordAt(WORDS);
const TR = TRACK as Track;

// ---- the footage clock: [video t, footage t] anchors on the owner's camera beats ----
// footage beats (from the .esp): hold on both lakes 0-4.5 s; pull out to 176 km 4.5-9.5; wide hold to 11.5; dive onto Bada
// 11.5-15.5; Bada 15.5-19.1; hop over the hill 19.1-24.9; Chhota to 28.0; pull back to both lakes 28.0-31.5; tilt and orbit
// round the hill 31.5-42.0 (the hill stays at the same pixel from 34.5); back to straight down 42.0-49.5; settle onto the
// first frame (a loop) 49.5-58.0
const ANCHORS: [number, number][] = [[0, 0],
  [w('raaz') - 0.05, 4.5],             // v3: the pull-out starts on "...raaz abhi tak nahi khula" (v1/v2: on "Aakhir kaise?")
  [w('panchkula', 6) - 0.1, 9.5],      // the whole region by "Panchkula" (Chandigarh is on screen from "kilometre")
  [w('mystery') + 0.05, 11.5],         // "...yeh mystery." -> the dive
  [15.3, 15.5],                        // over Bada
  [w('hogi') + 0.55, 19.1],            // after "boating bhi ki hogi." -> the hop over the hill
  [w('taal', 23) - 0.15, 24.9],        // "Chhota Tikkar Taal" lands on Chhota
  [w('dono', 24) - 0.05, 28.0],        // "Dono ke beech..." -> pull back until both lakes show
  [w('hairani') + 0.45, 31.5],
  [w('possibility') - 0.1, 34.4],      // the tilt, slowly, under "Haryana Tourism ke mutabik... ek jaisa"
  [w('lekin', 42) - 0.05, 42.0],       // the orbit under the theory
  [w('agli') - 0.05, 49.5],            // back to straight down under "abhi confirm nahi"
  [END_REAL, 57.95]];                  // settle on the loop frame
const CLOCK = contentClock(ANCHORS, MOTION as number[], 30);

// camera keys (for the gates and the sound cues: whooshes on the big moves, wind on the wide shots): Earth Studio's own
// camera at each anchor, read back from track.json
const R = Math.PI / 180;
const keyAt = (t: number, ft: number): CamKey => {
  const ps = trackPose(TR, Math.round(ft * 30)), [x, y, z] = ps.C, r = Math.hypot(x, y, z), lat = Math.asin(z / r) / R, lon = Math.atan2(y, x) / R;
  const up = [x / r, y / r, z / r], east = [-Math.sin(lon * R), Math.cos(lon * R), 0];
  const north = [-Math.sin(lat * R) * Math.cos(lon * R), -Math.sin(lat * R) * Math.sin(lon * R), Math.cos(lat * R)];
  const dot = (a: number[], b: number[]) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const tilt = Math.acos(Math.max(-1, Math.min(1, -dot(ps.D, up)))) / R, head = ((Math.atan2(dot(ps.U, east), dot(ps.U, north)) / R) + 360) % 360;
  return {t, lat, lon, alt: r - TR.earthR, head, tilt};
};
const keys: CamKey[] = ANCHORS.map(([t, ft]) => keyAt(t, ft));

// ---- helpers ----
const around = (c: LonLat, bearings: number[], m: number) => bearings.map((b) => offset(c, b, m));
const BADA_N: LonLat = [77.0800, 30.6578], CHHOTA_S: LonLat = [77.0763, 30.6606];   // inside each lake, on the hill side
const BOAT_PATH: LonLat[] = [[77.0786, 30.6559], [77.0797, 30.6567], [77.0810, 30.6566], [77.0820, 30.6561]];   // across Bada
// the drive, drawn as a smooth curve through the towns (not the real road): Chandigarh -> Panchkula -> into the hills -> Morni
const DRIVE: LonLat[] = [CHANDIGARH, [76.815, 30.716], PANCHKULA, [76.905, 30.690], [76.960, 30.700], [77.020, 30.703], [77.060, 30.695], MORNI];
const END = END_REAL - 0.02;
const BADA_LOW = offset(BADA_C, 180, 160);   // inside Bada, south of the caption line
const tb = w('taal', 23);   // "Chhota Tikkar Taal."

// ---- overlays ----
const items: Item[] = [
  // HOOK (v3, the owner's line): "Sukhna Lake toh sab jaante hain. Par Panchkula ki pahadiyon mein do lakes hain, jinka raaz
  // abhi tak nahi khula." Sukhna (every Tricity viewer knows it) on frame 0; at "Par" the hills, then the two lakes light up
  // on "do lakes", and a lock on the hill for the secret that "nahi khula"
  {k: 'title', from: 0, to: w('par') - 0.1, y: 230, size: 112, lines: [{t: 'SUKHNA LAKE', c: 'cyan'}, {t: 'SAB JAANTE HAIN', c: 'white'}]},
  {k: 'title', from: w('par') - 0.05, to: w('do') - 0.1, y: 230, size: 108, lines: [{t: 'PANCHKULA KI', c: 'white'}, {t: 'PAHADIYON MEIN', c: 'green'}]},
  {k: 'icon', name: 'mountain', at: HILL, from: w('pahadiyon') - 0.05, to: w('raaz') - 0.05, size: 118, color: 'green'},
  {k: 'region', ring: BADA, color: 'cyan', opacity: 0.06, from: w('do') - 0.1, to: 6.9},
  {k: 'region', ring: CHHOTA, color: 'gold', opacity: 0.06, from: w('lakes') - 0.1, to: 6.9},
  {k: 'icon', name: 'lake1', at: BADA_LOW, from: w('do') - 0.05, to: w('raaz') + 0.3, size: 128, color: 'cyan'},
  {k: 'icon', name: 'lake2', at: CHHOTA_C, from: w('lakes') - 0.05, to: w('raaz') + 0.3, size: 128, color: 'gold'},
  {k: 'title', from: w('do') - 0.05, to: w('jinka') - 0.1, y: 230, size: 130, lines: [{t: 'DO LAKES', c: 'cyan'}]},
  {k: 'title', from: w('jinka') - 0.05, to: 6.85, y: 230, size: 120, lines: [{t: 'RAAZ', c: 'purple'}, {t: 'NAHI KHULA', c: 'white'}]},
  {k: 'icon', name: 'lock', at: HILL, from: w('raaz') - 0.05, to: 6.95, size: 170, color: 'purple', pulse: 1.3},
  // WHERE: Chandigarh -> Morni Hills, about 45 km
  {k: 'counter', a: 0, b: 45, prefix: '~', suffix: 'km', from: w('45') - 0.1, to: w('panchkula', 6) - 0.1, y: 230, run: 0.7},
  {k: 'route', path: DRIVE, color: 'gold', width: 9, dash: true, from: w('kilometre') - 0.1, to: w('mystery') + 0.05,
    movers: [{icon: 'car', from: w('kilometre') + 0.1, to: w('hills') + 0.2}]},
  {k: 'label', at: CHANDIGARH, text: 'Chandigarh', from: w('kilometre') + 0.4, to: w('mystery') - 0.05, size: 50, dy: -46},
  {k: 'label', at: PANCHKULA, text: 'Panchkula', from: w('panchkula', 6) - 0.05, to: w('mystery') - 0.05, size: 50, dy: 46},
  {k: 'pin', at: MORNI, label: 'Morni Hills', from: w('morni') - 0.1, to: w('mystery') + 0.1},
  {k: 'title', from: w('morni') - 0.05, to: w('mystery') - 0.1, y: 230, size: 112, lines: [{t: 'MORNI HILLS', c: 'green'}]},
  {k: 'ripple', at: HILL, r: 4200, n: 3, period: 1.4, color: 'purple', from: w('chhupi') - 0.1, to: w('yeh', 12) - 0.2},
  {k: 'title', from: w('mystery') - 0.05, to: w('yeh', 12) - 0.1, y: 230, size: 130, lines: [{t: 'MYSTERY', c: 'purple'}]},
  {k: 'icon', name: 'question', at: HILL, from: w('mystery') - 0.15, to: w('yeh', 12) + 0.1, size: 150, color: 'purple', pulse: 1.3},
  // BADA: the name during the dive, then the lake, the hills all round, still water, the boats
  {k: 'title', from: w('bada') - 0.15, to: w('chaaron') - 0.07, y: 230, size: 120, lines: [{t: 'BADA', c: 'cyan'}, {t: 'TIKKAR TAAL', c: 'white'}]},
  // v2: a target ripple locks onto Bada as the dive swings it in from the corner (it is off screen at 13.6-14.1 s)
  {k: 'ripple', at: BADA_C, r: 260, n: 3, period: 1.2, color: 'cyan', from: 14.25, to: 15.5},
  {k: 'region', ring: BADA, color: 'cyan', opacity: 0.06, from: 15.0, to: w('hogi') + 0.45, label: 'Bada Tikkar Taal', labelAt: offset(BADA_C, 200, 80)},
  {k: 'icon', name: 'lake1', at: BADA_N, from: 15.25, to: w('hogi') + 0.45, size: 120, color: 'cyan'},
  ...around(BADA_C, [240, 300, 0, 60], 300).map((p, i): Item => ({k: 'icon', name: 'mountain', at: p, from: 15.1 + i * 0.12, to: w('beech') + 0.5, size: 96, color: 'green'})),
  {k: 'ripple', at: BADA_C, r: 170, n: 3, period: 1.5, color: 'cyan', from: w('shaant') - 0.1, to: w('boating') - 0.2},
  {k: 'route', path: BOAT_PATH, color: 'white', width: 5, dash: true, from: w('boating') - 0.35, to: w('hogi') + 0.45,
    movers: [{icon: 'boat', from: w('boating') - 0.3, to: w('hogi') + 0.4}]},
  // CHHOTA: hop over the hill to the other side
  {k: 'route', path: [BADA_C, HILL, CHHOTA_C], arc: 260, color: 'gold', width: 8, dash: true, from: w('hogi') + 0.5, to: tb + 0.1,
    movers: [{icon: 'eye', from: w('hogi') + 0.6, to: w('chhota') + 0.1}]},
  {k: 'icon', name: 'mountain', at: HILL, from: w('pahadi', 20) - 0.05, to: w('chhota') - 0.1, size: 110, color: 'green'},
  {k: 'title', from: w('doosri') - 0.05, to: w('chhota') - 0.12, y: 230, size: 100, lines: [{t: 'DOOSRI TARAF', c: 'white'}]},
  {k: 'region', ring: CHHOTA, color: 'gold', opacity: 0.06, from: w('chhota') - 0.15, to: w('possibility') - 0.15, label: 'Chhota Tikkar Taal', labelAt: CHHOTA_C},
  {k: 'icon', name: 'lake2', at: CHHOTA_C, from: w('chhota') - 0.05, to: w('hairani') - 0.05, size: 120, color: 'gold', dy: -118},
  {k: 'title', from: w('chhota') - 0.1, to: w('dono', 24) - 0.1, y: 230, size: 120, lines: [{t: 'CHHOTA', c: 'gold'}, {t: 'TIKKAR TAAL', c: 'white'}]},
  // "Dono ke beech bas kuch sau metre ki pahadi": both lakes come back; the ruler between the closest shores
  {k: 'region', ring: BADA, color: 'cyan', opacity: 0.06, from: w('kuch') - 0.05, to: w('possibility') - 0.15, label: 'Bada Tikkar Taal', labelAt: BADA_LOW},
  {k: 'route', path: [CHHOTA_SHORE, BADA_SHORE], color: 'white', width: 7, caps: true, from: w('kuch') - 0.15, to: w('hairani') + 0.3, label: '≈ 300 m',
    labelAt: offset([(CHHOTA_SHORE[0] + BADA_SHORE[0]) / 2, (CHHOTA_SHORE[1] + BADA_SHORE[1]) / 2], 60, 150)},
  {k: 'counter', a: 0, b: 300, prefix: '~', suffix: 'metre', from: w('sau') - 0.1, to: w('hairani') - 0.1, y: 230, run: 0.6},
  // LEVEL: the source, then the gauges fill to the same level
  {k: 'title', from: w('hairani') - 0.05, to: w('haryana') - 0.15, y: 230, size: 104, lines: [{t: 'HAIRANI KI BAAT', c: 'gold'}]},
  {k: 'note', icon: 'doc', text: 'Haryana Tourism', sub: 'ke mutabik', tone: 'gold', y: 250, from: w('haryana') - 0.1, to: w('dono', 31) - 0.1},
  {k: 'gauge', bars: [{label: 'Bada', tone: 'cyan', at: BADA_C}, {label: 'Chhota', tone: 'gold', at: CHHOTA_C}], level: 0.62, x: [180, 900], y: 700, h: 420,
    eqAt: w('ek', 32), eqText: 'EK JAISA', from: w('dono', 31) - 0.05, to: w('possibility') - 0.12},
  {k: 'title', from: w('water', 31) - 0.05, to: w('possibility') - 0.15, y: 250, size: 100, lines: [{t: 'WATER LEVEL', c: 'white'}]},
  // THEORY: x-ray under the hill, a channel that might carry the water, then the cross-section card
  {k: 'title', from: w('possibility') - 0.2, to: w('mitti') - 0.3, y: 230, size: 104, lines: [{t: 'EK POSSIBILITY', c: 'purple'}]},
  {k: 'night', from: w('pahadi', 35) - 0.2, to: w('confirm') + 0.5},
  {k: 'route', path: [BADA_N, HILL, CHHOTA_S], arc: -320, color: 'cyan', width: 10, dash: true, flow: 7, from: w('neeche') - 0.15, to: w('confirm') + 0.45},
  {k: 'icon', name: 'question', at: HILL, from: w('neeche') + 0.1, to: w('mitti') - 0.2, size: 140, color: 'purple', pulse: 1.2},
  {k: 'section', left: {label: 'Bada', tone: 'cyan'}, right: {label: 'Chhota', tone: 'gold'}, title: 'PAHADI KE NEECHE', y: 190,
    soilAt: w('mitti'), rockAt: w('chattanon'), crackAt: w('daraaron'), flowAt: w('paani', 39), askAt: w('pahunchta'),
    labels: {soil: 'Mitti', rock: 'Chattan', crack: 'Daraar'}, from: w('mitti') - 0.2, to: w('lekin', 42) - 0.15},
  // UNCONFIRMED: the channel fades under a stamp; the mystery stays
  {k: 'title', from: w('underground') - 0.1, to: w('confirm') - 0.12, y: 230, size: 100, lines: [{t: 'EXACT RAASTA?', c: 'white'}]},
  {k: 'icon', name: 'question', at: HILL, from: w('lekin', 42) + 0.1, to: w('agli') - 0.2, size: 150, color: 'purple', pulse: 1.0},
  {k: 'stamp', text: 'CONFIRM NAHI', tone: 'red', y: 520, rot: -9, from: w('confirm') - 0.05, to: w('mystery', 46) - 0.15},
  {k: 'title', from: w('mystery', 46) - 0.1, to: w('agli') - 0.12, y: 230, size: 120, lines: [{t: 'MYSTERY', c: 'purple'}, {t: 'ABHI BAAKI HAI', c: 'white'}]},
  // LOOP: look at the hill next time; have you seen both? comment
  {k: 'title', from: w('agli') - 0.05, to: w('toh', 50) - 0.1, y: 230, size: 112, lines: [{t: 'AGLI BAAR', c: 'white'}, {t: 'MORNI HILLS', c: 'green'}]},
  {k: 'ripple', at: HILL, r: 240, n: 3, period: 1.4, color: 'green', from: w('pahadi', 50) - 0.1, to: w('waise') - 0.1},
  {k: 'icon', name: 'eye', at: HILL, from: w('dhyan') - 0.1, to: w('waise') - 0.1, size: 150, color: 'green', pulse: 1.0},
  {k: 'title', from: w('toh', 50) - 0.05, to: w('waise') - 0.12, y: 230, size: 104, lines: [{t: 'DHYAN SE DEKHNA', c: 'gold'}]},
  {k: 'title', from: w('waise') - 0.05, to: w('comment') - 0.12, y: 230, size: 112, lines: [{t: 'AAPNE DEKHI?', c: 'gold'}]},
  {k: 'region', ring: BADA, color: 'cyan', opacity: 0.06, from: w('dono', 53) - 0.1, to: END},
  {k: 'region', ring: CHHOTA, color: 'gold', opacity: 0.06, from: w('dono', 53) + 0.05, to: END},
  {k: 'icon', name: 'lake1', at: BADA_LOW, from: w('lakes', 54) - 0.1, to: END, size: 128, color: 'cyan'},
  {k: 'icon', name: 'lake2', at: CHHOTA_C, from: w('lakes', 54) + 0.05, to: END, size: 128, color: 'gold'},
  {k: 'note', icon: 'chat', text: 'Comment mein batao', sub: 'Dono dekhi? Haan ya na', tone: 'gold', y: 250, from: w('comment') - 0.15, to: END},
];

export const MAP: MapSpec = {fovV: 20, keys, items, title: 'morni_twin_lakes_owner',
  // the ground under the overlays (C3.1): the lake outlines Earth Studio burned into frames 0, 540, 780, 1,140 and 1,260
  // match ours projected at 660 m within 0.4-0.6 px (median); the plains towns sit near 350 m (only seen from 170 km up)
  ground: (lon) => (lon > 77.0 ? 660 : 350),
  look: 'clean',
  bed: {file: 'music_v1.mp3', gain: -10},
  ges: {dir: 'ges/morni_v1', prefix: 'Morni_Hills_Twin_Lakes_58s_', digits: 4, ext: 'jpeg', track: TR, clock: CLOCK, motion: MOTION as number[]}};
