// "The town that lives in one building" (Whittier, Alaska): camera path + overlays. Every time comes from a word of the
// real voice (timeline.ts), so a new voice take re-times the whole video. Places are [lon, lat]; see facts.md.
// Coordinates marked EST are estimates for the stand-in preview: they are re-traced on the Google Earth frames.
import {aim, wordAt, offset, type CamKey, type LonLat} from '../../../../engine/map/geo';
import type {Item, MapSpec} from '../../../../engine/map/spec';
import {WORDS, SHOT_REAL as B, END_REAL} from './timeline';

const w = wordAt(WORDS);

// ---- places ----
const TOWER: LonLat = [-148.6861, 60.77225];                 // Begich Towers (Wikipedia / aroundus)
const TOWN: LonLat = [-148.6800, 60.7745];
const SCHOOL: LonLat = offset(TOWER, 160, 170);              // EST: the school, joined to the tower by a tunnel
const BUCKNER: LonLat = [-148.6790, 60.7752];                // EST: the Buckner Building
const PORTAL_W: LonLat = [-148.7125, 60.7738];               // EST: tunnel portal, Whittier side
const PORTAL_E: LonLat = [-148.7850, 60.7858];               // EST: tunnel portal, Bear Valley side (4.1 km)
const HARBOR: LonLat = [-148.56, 60.80];                     // Passage Canal
const rect = (c: LonLat, len: number, wid: number, bearing: number): LonLat[] => {
  const a = offset(c, bearing, len / 2), b = offset(c, bearing + 180, len / 2);
  return [offset(a, bearing + 90, wid / 2), offset(a, bearing - 90, wid / 2), offset(b, bearing - 90, wid / 2), offset(b, bearing + 90, wid / 2)];
};
const TOWER_RING = rect(TOWER, 95, 34, 62);                  // EST footprint: three joined towers in a row
const BUCKNER_RING = rect(BUCKNER, 150, 46, 70);             // EST footprint
const TOWN_RING: LonLat[] = [[-148.7020, 60.7712], [-148.6905, 60.7700], [-148.6720, 60.7716], [-148.6590, 60.7745], [-148.6600, 60.7772],
  [-148.6760, 60.7778], [-148.6930, 60.7768], [-148.7050, 60.7745]];   // EST: the built-up strip between the mountains and the shore
// (C2.5 v1: the hand-drawn Passage Canal outline did not match the coast; the harbour is now a pin + anchor at the town)
const CANAL: LonLat[] = [[-148.705, 60.7775], [-148.64, 60.786], [-148.55, 60.799], [-148.46, 60.812], [-148.38, 60.826], [-148.37, 60.842],
  [-148.46, 60.829], [-148.55, 60.815], [-148.64, 60.801], [-148.70, 60.7905]];   // EST: Passage Canal, the fjord
const TUNNEL: LonLat[] = [PORTAL_W, [-148.735, 60.7765], [-148.760, 60.7815], PORTAL_E];

// ---- camera (look-at keys; heading 0 = north up) ----
const keys: CamKey[] = [
  {t: 0, lat: 61.2, lon: -149.6, alt: 2_600_000},                                  // all of Alaska
  aim(1.35, TOWER, 1100, 0, 0, 'io'),                                              // dive straight onto the tower
  aim(B.where - 0.15, TOWER, 760, 0, 0),
  aim(B.where + 0.9, TOWN, 5200, 0, 0),                                            // the town and its fjord
  aim(B.tower - 0.1, TOWN, 4300, 0, 0),
  aim(B.tower + 1.1, TOWER, 900, 0, 0),
  aim(w('fourteenstory') - 0.1, TOWER, 860, 0, 0),
  aim(w('fourteenstory') + 1.2, TOWER, 640, 192, 38),                                   // tilt, looking south from over the water: 14 floors + mountains
  aim(B.inside - 0.05, TOWER, 600, 186, 40),
  aim(B.school - 0.1, TOWER, 560, 160, 36),                                        // slow orbit while the inside is listed
  aim(B.school + 1.0, offset(TOWER, 160, 85), 820, 165, 20),
  aim(B.why - 0.1, offset(TOWER, 160, 85), 760, 170, 18),
  aim(B.why + 1.0, TOWER, 1500, 0, 0),
  aim(B.war - 0.05, TOWER, 1700, 0, 0),
  aim(B.war + 1.3, HARBOR, 52000, 0, 0),                                           // the secret port: the whole fjord
  aim(w('hidden') - 0.05, [-148.60, 60.797], 34000, 0, 0),
  aim(w('perfect') + 0.4, offset(TOWN, 70, 1100), 13000, 0, 0),
  aim(B.buckner - 0.05, offset(TOWN, 70, 900), 11000, 0, 0),
  aim(w('buckner') + 0.2, BUCKNER, 900, 0, 0),
  aim(w('city', B.buckner) + 0.2, BUCKNER, 820, 185, 32),
  aim(B.left - 0.05, BUCKNER, 700, 200, 40),
  aim(w('1960') + 0.6, TOWER, 1000, 0, 0),
  aim(B.tunnel - 0.05, TOWER, 900, 0, 0),
  aim(w('road') + 0.2, [-148.7485, 60.7795], 14200, 0, 0),                            // the tunnel under the mountain
  aim(B.lane - 0.05, [-148.7485, 60.7795], 13600, 0, 0),
  aim(B.night - 0.05, [-148.7485, 60.7795], 13200, 0, 0),
  aim(B.night + 1.3, [-148.706, 60.775], 6000, 0, 0),
  aim(w('stuck') - 0.1, [-148.709, 60.7742], 4600, 0, 0),
  aim(B.loop + 0.2, [-148.709, 60.7742], 4300, 0, 0),
  aim(B.loop + 1.25, TOWER, 1000, 0, 0),                                            // back to the one building (loop)
  aim(END_REAL, TOWER, 700, 12, 0),
];

// ---- overlays ----
const items: Item[] = [
  // hook
  {k: 'region', ring: TOWER_RING, color: 'red', from: 1.15, to: B.where + 0.1, dim: 0.35},
  {k: 'pin', at: TOWER, from: 1.0, to: B.where + 0.1},
  {k: 'title', from: 1.45, to: B.where, y: 300, lines: [{t: 'A WHOLE TOWN', c: 'white'}, {t: 'IN ONE', c: 'gold'}, {t: 'BUILDING', c: 'red'}]},
  // where
  {k: 'region', ring: TOWN_RING, color: 'blue', from: w('whittier') - 0.25, to: B.tower + 0.3, label: 'Whittier, Alaska', labelAt: offset(TOWN, 0, 380)},
  {k: 'counter', a: 0, b: 270, suffix: 'people', from: w('270') - 0.1, to: B.tower + 0.2, y: 330, run: 0.8},
  // tower
  {k: 'people', n: 10, hi: 8, from: w('eight') - 0.1, to: w('fourteenstory') - 0.05, y: 300, caption: '8 out of 10'},
  {k: 'region', ring: TOWER_RING, color: 'red', from: w('tower', B.tower) - 0.1, to: B.school + 1.0, dim: 0.4, label: 'Begich Towers', labelAt: offset(TOWER, 0, -10)},
  {k: 'tag', text: '14 floors', from: w('fourteenstory'), to: B.inside, y: 520},
  // inside
  {k: 'chips', at: TOWER, from: w('police') - 0.15, to: B.school - 0.05, dy: -560, icons: ['police', 'mail', 'cart', 'washer', 'cityhall'],
    labels: ['Police', 'Post office', 'Store', 'Laundromat', 'City office'],
    times: [w('police'), w('post'), w('grocery'), w('laundromat'), w('city')].map((x) => x - 0.12)},
  // school
  {k: 'route', path: [TOWER, offset(TOWER, 160, 90), SCHOOL], color: 'gold', dash: true, width: 12, from: w('underground') - 0.2, to: B.why + 0.3,
    label: 'Underground tunnel', labelAt: offset(TOWER, 200, 110), movers: [{icon: 'person', from: w('kids'), to: w('outside') + 0.3}]},
  {k: 'icon', name: 'school', at: SCHOOL, from: w('school') - 0.05, to: B.why + 0.3, size: 130, dy: -40},
  {k: 'title', from: w('without') - 0.05, to: B.why - 0.05, y: 300, size: 92, lines: [{t: 'NEVER GO', c: 'white'}, {t: 'OUTSIDE', c: 'gold'}]},
  // why
  {k: 'title', from: B.why + 0.05, to: B.war - 0.05, y: 360, size: 130, lines: [{t: 'BUT', c: 'white'}, {t: 'WHY?', c: 'red'}]},
  // war
  {k: 'title', from: w('secret') - 0.1, to: w('hidden') - 0.1, y: 300, lines: [{t: 'SECRET', c: 'red'}, {t: 'ARMY PORT', c: 'white'}]},
  {k: 'pin', at: TOWN, from: w('hidden') - 0.1, to: B.buckner + 0.2, label: 'Ice-free harbor'},
  {k: 'icon', name: 'anchor', at: TOWN, from: w('harbor') - 0.1, to: B.buckner + 0.2, size: 120, dx: 150, dy: -40},
  {k: 'title', from: w('war') - 0.05, to: w('secret') - 0.15, y: 300, size: 120, lines: [{t: 'WORLD', c: 'white'}, {t: 'WAR II', c: 'gold'}]},
  // buckner
  {k: 'region', ring: BUCKNER_RING, color: 'purple', from: w('giant') - 0.05, to: B.left - 0.05, dim: 0.4, label: 'Buckner Building', labelAt: offset(BUCKNER, 0, -5)},
  {k: 'title', from: w('city', B.buckner) - 0.05, to: w('movie') - 0.05, y: 300, size: 96, lines: [{t: '"A CITY UNDER', c: 'white'}, {t: 'ONE ROOF"', c: 'gold'}]},
  {k: 'chips', at: BUCKNER, from: w('movie') - 0.15, to: B.left - 0.05, dy: -560, icons: ['film', 'bowling', 'jail'], labels: ['Theater', 'Bowling', 'Jail'],
    times: [w('movie'), w('bowling'), w('jail')].map((x) => x - 0.12)},
  // left
  {k: 'year', text: '1960', from: w('army', B.left) - 0.1, to: w('took') - 0.05, y: 560},
  {k: 'region', ring: TOWER_RING, color: 'red', from: w('took') - 0.2, to: B.tunnel + 0.1, dim: 0.35},
  {k: 'counter', a: 0, b: 196, suffix: 'apartments', from: w('196') - 0.1, to: B.tunnel + 0.1, y: 330, run: 0.8},
  // tunnel
  {k: 'title', from: w('strangest') - 0.1, to: w('road') + 0.35, y: 320, size: 120, lines: [{t: 'HOW DO YOU', c: 'white'}, {t: 'GET IN?', c: 'gold'}]},
  {k: 'route', path: TUNNEL, color: 'gold', dash: true, width: 14, from: w('road') - 0.45, to: B.night + 0.5, label: '2.5-mile tunnel', labelAt: [-148.748, 60.7720],
    movers: [{icon: 'car', from: w('cars'), to: w('cars') + 2.0}, {icon: 'train', from: w('trains'), to: w('trains') + 2.2, reverse: true}]},
  {k: 'pin', at: PORTAL_W, from: w('road') + 0.5, to: B.night + 2.2},
  {k: 'title', from: w('longest') - 0.1, to: B.lane - 0.05, y: 300, size: 92, lines: [{t: 'LONGEST', c: 'gold'}, {t: 'HIGHWAY TUNNEL', c: 'white'}, {t: 'IN NORTH AMERICA', c: 'white'}]},
  // lane
  {k: 'tag', text: '1 lane', from: w('single') - 0.05, to: B.night - 0.05, y: 430},
  {k: 'tag', text: 'switches every 30 min', from: w('switches') - 0.05, to: B.night - 0.05, y: 560},
  // night
  {k: 'night', from: w('night') - 0.2, to: B.loop + 0.6},
  {k: 'sign', text: 'CLOSED', at: PORTAL_W, from: w('closes') - 0.05, to: B.loop + 0.3, dy: -30},
  {k: 'title', from: w('stuck') - 0.05, to: B.loop - 0.05, y: 300, size: 120, lines: [{t: 'STUCK', c: 'red'}, {t: 'UNTIL MORNING', c: 'white'}]},
  // loop
  {k: 'region', ring: TOWER_RING, color: 'red', from: B.loop + 0.9, to: END_REAL + 1, dim: 0.35, label: 'Same building', labelAt: offset(TOWER, 0, -10)},
  {k: 'pin', at: TOWER, from: B.loop + 1.0, to: END_REAL + 1},
  {k: 'people', n: 10, hi: 10, from: B.loop + 0.05, to: END_REAL + 1, y: 300},
];

export const MAP: MapSpec = {fovV: 35, keys, items, title: 'whittier_one_building_v2'};
