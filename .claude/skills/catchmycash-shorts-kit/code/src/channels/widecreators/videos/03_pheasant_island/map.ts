// "The island that changes country every six months" (Pheasant Island, France / Spain): camera path + overlays. Every
// time comes from a word of the real voice (timeline.ts), so a new voice take re-times the whole video. Places are
// [lon, lat]; the outlines come from OpenStreetMap (places.ts), the rest is noted in facts.md. C3.5: the estimated points
// were re-traced on the owner's Earth Studio frames (scripts/map_trace.ts).
import {aim, wordAt, offset, type CamKey, type LonLat} from '../../../../engine/map/geo';
import type {Item, MapSpec} from '../../../../engine/map/spec';
import type {Track} from '../../../../engine/map/geo';
import TRACK from './ges/track.json';    // Earth Studio's camera for every frame (scripts/map_track.ts), C3.5
import MOTION from './ges/motion.json';  // per-frame change of the footage (engine/tools/ges_motion.py)
import {WORDS, SHOT_REAL as B, END_REAL} from './timeline';
import {ISLAND, BORDER_E, BORDER_W, FRANCE_SIDE, SPAIN_SIDE, BAY, RIVER, RIVER_N} from './places';

const w = wordAt(WORDS);

// ---- places ----
const C: LonLat = [-1.76545, 43.34285];                       // the island's middle (OSM outline)
const AXIS = 75;                                               // the island's long axis (bearing, deg), from its outline
const ISLAND_N: LonLat = ISLAND[8], ISLAND_S: LonLat = ISLAND[3];
// C3.5: the boats (1659) and the crowns (1660) come along the border river, on the water: France upstream in the north
// channel, Spain downstream in the south channel (points traced on footage frame 330; the first guesses, 175 m and 120 m
// off the island, lay on roofs in Hendaye and Irun)
const FR_WATER: LonLat[] = [[-1.763048, 43.343884], [-1.763968, 43.343512], ISLAND_N];
const ES_WATER: LonLat[] = [[-1.767903, 43.342285], [-1.766523, 43.342397], ISLAND_S];
const RIVER_LBL: LonLat = offset(ISLAND[0], 250, 110);         // on the river just downstream of the island
const FRANCE_LBL: LonLat = [-1.7610, 43.3530];                 // Hendaye
const SPAIN_LBL: LonLat = [-1.7720, 43.3380];                  // Irun
const SAN_SEB: LonLat = [-1.9812, 43.3183];                    // San Sebastián (city centre; on the coast in footage frame 1340)
const BAYONNE: LonLat = [-1.4750, 43.4929];                    // Bayonne (city centre; by the Adour in footage frame 1340)
// C3.5, for US viewers: an American football field (120 × 53 1/3 yd with the end zones = 109.7 × 48.8 m) at the same scale,
// on the Spanish bank just south of the island, along its axis (v1–v4 drew a soccer pitch, 105 × 68 m)
const YD = 0.9144, HL = 60 * YD, HW = 80 / 3 * YD, GL = 50 * YD;   // half length, half width, goal line from the middle
const PITCH_C = offset(C, AXIS + 90, 98);
const corner = (a: number, b: number) => offset(offset(PITCH_C, AXIS, a), AXIS + 90, b);
const FIELD: LonLat[] = [corner(-HL, -HW), corner(HL, -HW), corner(HL, HW), corner(-HL, HW)];
const END_W: LonLat[] = [corner(-HL, -HW), corner(-GL, -HW), corner(-GL, HW), corner(-HL, HW)];
const END_E: LonLat[] = [corner(GL, -HW), corner(HL, -HW), corner(HL, HW), corner(GL, HW)];
// the goal lines and every 10-yard line, drawn as one zig-zag so they trace in one stroke
const YARD_LINES: LonLat[] = Array.from({length: 11}, (_, k) => { const a = -GL + k * 10 * YD, s = k % 2 ? 1 : -1; return [corner(a, s * HW), corner(a, -s * HW)]; }).flat();
const PAIR_MID = offset(C, AXIS + 90, 80);                     // between the island and the pitch (both clear the captions)

// ---- camera (look-at keys; heading 0 = north up; plan with Earth Studio's lens, fovV 20) ----
const WHERE_C: LonLat = [-1.7680, 43.3411];                    // the island high enough that Irun's label clears the captions
const SWAP_C = offset(C, 0, 60);                               // the island sits a little below the wheel
// between San Sebastián and Bayonne, turned 45° so the two cities sit one above the other (the line between them runs at 65°)
const TODAY_C: LonLat = offset([-1.7281, 43.4056], 225, 11300);
const keys: CamKey[] = [
  {t: 0, lat: C[1], lon: C[0], alt: 4_000_000},                                     // France and Spain, the Bay of Biscay
  aim(1.45, C, 1500, 0, 0, 'io'),                                                    // dive straight onto the island
  aim(B.where - 0.1, C, 1350, 0, 28),                                                // slow push, tilting up
  aim(w('border') + 0.2, WHERE_C, 13000, 0, 0),                                      // the border river, France and Spain
  aim(B.swap - 0.05, WHERE_C, 12400, 0, 0),
  aim(w('february') + 0.7, SWAP_C, 2300, 0, 0),                                      // back down under the wheel
  aim(B.closed - 0.05, SWAP_C, 2150, 0, 0),
  aim(w('closed') + 0.4, C, 1300, 0, 0),
  aim(w('whole') - 0.05, C, 1250, 0, 0),
  aim(w('football') + 0.35, PAIR_MID, 1500, 0, 0),                                   // the island and a pitch side by side
  aim(B.why - 0.05, PAIR_MID, 1450, 0, 0),
  aim(B.war - 0.05, C, 2400, 330, 40),                                               // rise and tilt: "but why?"
  aim(w('twentyfour', B.war) + 0.3, C, 2200, 345, 42),                               // slow orbit through the history
  aim(w('neutral') - 0.05, C, 2100, 350, 40),
  aim(w('middle') + 0.2, C, 3000, 0, 22),                                            // both banks: neutral ground in between
  aim(B.talks - 0.05, C, 1500, 0, 24),
  aim(B.wedding - 0.05, C, 1300, 20, 40),
  aim(w('kings') + 0.1, C, 2000, 0, 25),
  aim(B.today - 0.05, C, 1600, 0, 30),
  aim(w('naval') - 0.05, C, 1700, 0, 0),
  aim(w('san') - 0.1, TODAY_C, 280_000, 45, 0),                                      // the coast: San Sebastián and Bayonne
  aim(B.loop - 0.05, TODAY_C, 272_000, 45, 0),
  aim(w('french', B.loop) + 0.1, SWAP_C, 2300, 0, 0),                                // back to the island (loop)
  aim(END_REAL, SWAP_C, 2100, 0, 0),
];

// ---- overlays ----
const ES = {label: 'SPAIN', sub: 'FEB 1 – JUL 31', tone: 'gold' as const, icon: 'flagES' as const};
const FR = {label: 'FRANCE', sub: 'AUG 1 – JAN 31', tone: 'blue' as const, icon: 'flagFR' as const};
const aug = w('august'), feb = w('february'), feb2 = w('february', B.loop);
const items: Item[] = [
  // hook
  {k: 'region', ring: ISLAND, color: 'red', from: 1.2, to: w('border') + 0.3, dim: 0.35, dimTo: B.where + 0.2},   // C3.5: the dim lifts as the camera pulls out
  {k: 'pin', at: C, from: 1.05, to: B.where + 0.1},
  {k: 'title', from: 1.5, to: B.where - 0.05, y: 290, size: 84, lines: [{t: 'THIS ISLAND', c: 'white'}, {t: 'CHANGES COUNTRY', c: 'gold'}, {t: 'EVERY 6 MONTHS', c: 'red'}]},
  {k: 'icon', name: 'flagES', at: C, from: w('six') - 0.05, to: w('without'), size: 120, dy: -150},
  {k: 'icon', name: 'flagFR', at: C, from: w('without'), to: B.where + 0.1, size: 120, dy: -150},
  // where: the river is the border
  {k: 'label', at: RIVER_LBL, text: 'Bidasoa River', from: w('river', B.where) - 0.1, to: w('border') + 0.3},
  {k: 'route', path: BORDER_E, color: 'white', width: 9, dash: true, from: w('border') - 0.1, to: B.swap + 0.2},
  {k: 'route', path: BORDER_W, color: 'white', width: 9, dash: true, from: w('border') - 0.1, to: B.swap + 0.2},
  {k: 'region', ring: FRANCE_SIDE, color: 'blue', opacity: 0.34, from: w('france') - 0.05, to: B.swap + 0.2, label: 'FRANCE', labelAt: FRANCE_LBL},
  {k: 'region', ring: SPAIN_SIDE, color: 'gold', opacity: 0.34, from: w('spain') - 0.05, to: B.swap + 0.2, label: 'SPAIN', labelAt: SPAIN_LBL},
  {k: 'icon', name: 'flagFR', at: FRANCE_LBL, from: w('france') + 0.25, to: B.swap + 0.2, size: 110, dy: -110},
  {k: 'icon', name: 'flagES', at: SPAIN_LBL, from: w('spain') + 0.25, to: B.swap + 0.2, size: 110, dy: -110},
  {k: 'region', ring: ISLAND, color: 'red', from: w('border') + 0.2, to: B.swap + 0.3, pulse: 1.4},
  // swap: the wheel paints Spain's half, then France's; the island takes each colour as the hand passes
  {k: 'calendar', from: feb - 0.35, to: B.closed - 0.05, y: 470, paint: [feb, aug], dur: 1.1, a: ES, b: FR,
    hand: [[feb, 1], [feb + 1.1, 7], [aug, 7], [aug + 1.1, 13]]},
  {k: 'region', ring: ISLAND, color: 'gold', from: feb + 0.1, to: aug + 0.55, opacity: 0.45},
  {k: 'region', ring: ISLAND, color: 'blue', from: aug + 0.55, to: B.closed + 0.3, opacity: 0.45},
  // closed
  {k: 'note', icon: 'person', text: 'Population: 0', sub: 'nobody lives here', from: w('nobody') - 0.05, to: w('closed') - 0.1, y: 300, tone: 'red'},
  {k: 'stamp', text: 'CLOSED TO THE PUBLIC', from: w('closed') - 0.05, to: w('whole') - 0.1, y: 430, plate: true},
  {k: 'icon', name: 'lock', at: C, from: w('closed') + 0.1, to: w('whole') - 0.1, size: 120, dy: -120},
  // C3.5: the island red (as in the hook) beside a turf-green American football field; the end zones in the two countries'
  // colours; the yard lines trace in one stroke; a football on the 50
  {k: 'region', ring: ISLAND, color: 'red', from: w('whole') - 0.1, to: B.why + 0.3, label: 'Pheasant Island', labelAt: offset(C, 0, 62)},
  {k: 'region', ring: FIELD, color: 'green', opacity: 0.55, from: w('football') - 0.1, to: B.why + 0.3, label: 'Football field', labelAt: offset(PITCH_C, AXIS + 180, 100)},
  {k: 'region', ring: END_W, color: 'gold', opacity: 0.7, from: w('football') + 0.15, to: B.why + 0.3},
  {k: 'region', ring: END_E, color: 'blue', opacity: 0.7, from: w('football') + 0.15, to: B.why + 0.3},
  {k: 'route', path: YARD_LINES, color: 'white', width: 3, from: w('football') + 0.2, to: B.why + 0.3},
  {k: 'icon', name: 'football', at: PITCH_C, from: w('field') - 0.05, to: B.why + 0.3, size: 74, color: 'orange'},
  {k: 'tag', text: '≈ 1.2 football fields', from: w('field') + 0.05, to: B.why + 0.3, y: 230},
  // why
  {k: 'title', from: B.why + 0.05, to: B.war - 0.05, y: 360, size: 130, lines: [{t: 'BUT', c: 'white'}, {t: 'WHY?', c: 'red'}]},
  // war
  {k: 'year', text: '1659', from: w('1659') - 0.1, to: w('war', B.war) - 0.05, y: 520},
  {k: 'icon', name: 'swords', at: C, from: w('war', B.war) - 0.1, to: w('neutral') - 0.1, size: 130, dy: -110},
  {k: 'counter', a: 0, b: 24, suffix: 'years of war', from: w('twentyfour', B.war) - 0.15, to: w('neutral') - 0.1, y: 330, run: 0.8},
  {k: 'title', from: w('neutral') - 0.05, to: w('met') - 0.1, y: 320, size: 96, lines: [{t: 'NEUTRAL', c: 'gold'}, {t: 'GROUND', c: 'white'}]},
  {k: 'route', path: BORDER_E.slice(-4), color: 'white', width: 8, dash: true, from: w('border', B.war) - 0.2, to: B.talks + 0.3},
  {k: 'route', path: BORDER_W.slice(0, 3), color: 'white', width: 8, dash: true, from: w('border', B.war) - 0.2, to: B.talks + 0.3},
  {k: 'route', path: FR_WATER, color: 'blue', width: 10, flow: 4, from: w('met') - 0.2, to: B.talks + 0.3,
    movers: [{icon: 'boat', from: w('met'), to: w('island', B.war) + 0.2}]},
  {k: 'route', path: ES_WATER, color: 'gold', width: 10, flow: 4, from: w('met') - 0.2, to: B.talks + 0.3,
    movers: [{icon: 'boat', from: w('met') + 0.1, to: w('island', B.war) + 0.3}]},
  {k: 'region', ring: ISLAND, color: 'white', from: w('island', B.war) - 0.1, to: B.wedding + 0.2, pulse: 1.2},
  // talks
  {k: 'counter', a: 0, b: 24, suffix: 'meetings', from: w('twentyfour', B.talks) - 0.15, to: w('signed') - 0.1, y: 330, run: 0.8},
  {k: 'note', icon: 'doc', text: 'Treaty of the Pyrenees', sub: 'signed here · Nov 7, 1659', from: w('signed') - 0.1, to: B.wedding - 0.05, y: 300, tone: 'gold'},
  // wedding
  {k: 'year', text: '1660', from: w('year', B.wedding) - 0.1, to: w('kings') + 0.4, y: 520},
  {k: 'route', path: FR_WATER, color: 'blue', width: 8, flow: 4, from: w('kings') - 0.1, to: B.today,
    movers: [{icon: 'crown', from: w('kings') + 0.1, to: w('met', B.wedding) + 0.4}]},
  {k: 'route', path: ES_WATER, color: 'gold', width: 8, flow: 4, from: w('kings') - 0.1, to: B.today,
    movers: [{icon: 'crown', from: w('kings') + 0.2, to: w('met', B.wedding) + 0.5}]},
  {k: 'icon', name: 'ring', at: C, from: w('seal') - 0.05, to: B.today + 0.2, size: 130, dy: -120, pulse: 1.2, color: 'gold'},
  {k: 'title', from: w('royal') - 0.1, to: B.today - 0.05, y: 320, size: 104, lines: [{t: 'ROYAL', c: 'gold'}, {t: 'WEDDING', c: 'white'}]},
  // today
  {k: 'region', ring: ISLAND, color: 'purple', from: B.today - 0.05, to: w('naval') + 0.3},
  {k: 'icon', name: 'flagFR', at: C, from: w('both') - 0.05, to: w('naval') + 0.2, size: 104, dx: -70, dy: -170},
  {k: 'icon', name: 'flagES', at: C, from: w('both') + 0.05, to: w('naval') + 0.2, size: 104, dx: 70, dy: -170},
  {k: 'pin', at: C, from: w('commanders') + 0.2, to: B.loop + 0.2},
  {k: 'route', path: [SAN_SEB, C], color: 'gold', width: 9, dash: true, from: w('san') - 0.05, to: B.loop + 0.2, label: 'San Sebastián', labelAt: offset(SAN_SEB, 45, 8000)},
  {k: 'icon', name: 'anchor', at: SAN_SEB, from: w('san') - 0.1, to: B.loop + 0.2, size: 120, color: 'gold'},
  {k: 'route', path: [BAYONNE, C], color: 'blue', width: 9, dash: true, from: w('bayonne') - 0.1, to: B.loop + 0.2, label: 'Bayonne', labelAt: offset(BAYONNE, 45, 8000)},
  {k: 'icon', name: 'anchor', at: BAYONNE, from: w('bayonne') - 0.15, to: B.loop + 0.2, size: 120, color: 'blue'},
  {k: 'note', icon: 'anchor', text: '2 naval commanders', sub: 'take turns running it', from: w('commanders') - 0.1, to: B.loop - 0.05, y: 450, tone: 'cyan'},
  // loop: today it is French; on 1 February it changes again
  {k: 'calendar', from: B.loop - 0.05, to: END_REAL + 1, y: 470, paint: [B.loop - 5, B.loop - 5], a: ES, b: FR, pills: false,
    hand: [[w('now'), 11.58], [feb2, 11.58], [feb2 + 1.0, 13.25]], now: {pos: 11.58, at: w('now') + 0.05, text: 'TODAY'}},
  {k: 'region', ring: ISLAND, color: 'blue', from: w('french', B.loop) - 0.1, to: feb2 + 0.85, opacity: 0.45, label: 'FRANCE now', labelAt: offset(C, 0, 80)},
  {k: 'region', ring: ISLAND, color: 'gold', from: feb2 + 0.85, to: END_REAL + 1, opacity: 0.45, label: 'SPAIN from Feb 1', labelAt: offset(C, 0, 80)},
];

// v1–v3 ran on the stand-in map (Natural Earth land, plus Txingudi Bay and the river from OSM). C3.5: the owner's Earth Studio
// render of ges/pheasant_island_v1.esp (1,520 frames, same timing as our keys, so no clock) is the background from v4.
export const MAP: MapSpec = {fovV: 20, keys, items, title: 'pheasant_island_v1', look: 'clean', bed: {file: 'music_v1.mp3', gain: -11},
  standin: {box: [-12, 34, 8, 52],
    areas: [{ring: BAY, color: '#2f86a8'}, {ring: RIVER, color: '#2f86a8'}, {ring: RIVER_N, color: '#2f86a8'}, {ring: ISLAND, color: '#5e7d3d'}]},
  ges: {dir: 'ges/pheasant_v1', prefix: 'pheasant_island_v1_', digits: 4, ext: 'jpeg', track: TRACK as Track, motion: MOTION as number[]}};
