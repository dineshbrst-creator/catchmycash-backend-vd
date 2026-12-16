// "The town that lives in one building" (Whittier, Alaska): camera path + overlays. Every time comes from a word of the
// real voice (timeline.ts), so a new voice take re-times the whole video. Places are [lon, lat]; see facts.md.
// v3: places are TRACED on the Earth Studio frames (scripts/map_trace.ts: the pixel on a named frame -> [lon, lat]); the
// frame each one comes from is noted. One estimate is left (the far tunnel portal, off screen in every frame).
import {aim, wordAt, offset, type CamKey, type LonLat, type Track} from '../../../../engine/map/geo';
import TRACK from './ges/track.json';   // Earth Studio's camera for every frame (scripts/map_track.ts)
import type {Item, MapSpec} from '../../../../engine/map/spec';
import {WORDS, SHOT_REAL as B, END_REAL} from './timeline';

const w = wordAt(WORDS);

// ---- places ----
const TOWER: LonLat = [-148.6861, 60.77225];                 // Begich Towers (Wikipedia); on the building in frame 90
const TOWN: LonLat = [-148.6800, 60.7745];
const HARBOR: LonLat = [-148.56, 60.80];                     // Passage Canal
// The v2 camera keys aimed at these first guesses; they stay so the keys still describe the rendered footage.
const SCHOOL_V2: LonLat = offset(TOWER, 160, 170), BUCKNER_V2: LonLat = [-148.6790, 60.7752];
// traced (v3)
const TOWER_RING: LonLat[] = [[-148.686382, 60.772509], [-148.685830, 60.772509], [-148.685122, 60.772440], [-148.684878, 60.772371],
  [-148.684942, 60.772126], [-148.685341, 60.772019], [-148.685650, 60.772026], [-148.686022, 60.772101], [-148.686357, 60.772101],
  [-148.686575, 60.772264]];                                 // frame 90 (3.0 s, 760 m, straight down): roofs + the facades the photo shows
const TOWER_C: LonLat = [-148.6857, 60.77227];               // its middle
const TOWER_S: LonLat = [-148.68606, 60.77199];              // its south side (frame 690)
const SCHOOL: LonLat = [-148.68629, 60.77164];               // Whittier School, the dark roof just south (frame 690)
const BUCKNER: LonLat = [-148.6751, 60.7746];                // Buckner Building (Wikipedia, Alaska DEC); on the building in frame 930
const BUCKNER_RING: LonLat[] = [[-148.674410, 60.775412], [-148.673712, 60.774947], [-148.673735, 60.774526], [-148.674335, 60.774636],
  [-148.674822, 60.774343], [-148.674972, 60.774123], [-148.675572, 60.773903], [-148.676360, 60.774050], [-148.676360, 60.774196],
  [-148.675647, 60.774764], [-148.674860, 60.775185]];       // frame 930 (31.0 s, 2.2 km)
const TOWN_LABEL: LonLat = [-148.6800, 60.7750];             // the middle of town (frames 112-184)
const HARBOR_PIN: LonLat = [-148.64, 60.786];                // Passage Canal, the ice-free port (on screen 26.1-28.8 s)
const PORTAL_W: LonLat = [-148.7335, 60.7771];               // tunnel portal, Whittier side: the white portal at the end of the staging lanes (frame 1440)
const PORTAL_E: LonLat = offset(PORTAL_W, 262, 4050);        // EST: Bear Valley portal, 4.05 km on (off screen in every frame)
const ROAD_SIGN: LonLat = [-148.7112, 60.7762];              // the only road to the tunnel, along the shore (frame 1650)
const TUNNEL: LonLat[] = [PORTAL_W, offset(PORTAL_W, 262, 2000), PORTAL_E];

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
  aim(w('buckner') + 0.2, BUCKNER_V2, 900, 0, 0),
  aim(w('city', B.buckner) + 0.2, BUCKNER_V2, 820, 185, 32),
  aim(B.left - 0.05, BUCKNER_V2, 700, 200, 40),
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
  {k: 'label', at: TOWN_LABEL, text: 'Whittier, Alaska', from: w('whittier') + 0.05, to: B.tower + 0.3},
  {k: 'counter', a: 0, b: 270, suffix: 'people', from: w('270') - 0.1, to: B.tower + 0.2, y: 330, run: 0.8},
  // tower
  {k: 'people', n: 10, hi: 8, from: w('eight') - 0.1, to: w('fourteenstory') - 0.05, y: 300, caption: '8 out of 10'},
  {k: 'region', ring: TOWER_RING, color: 'red', from: w('tower', B.tower) - 0.1, to: B.school + 1.0, dim: 0.4, label: 'Begich Towers', labelAt: TOWER_C},
  {k: 'tag', text: '14 floors', from: w('fourteenstory'), to: B.inside, y: 520},
  // inside
  {k: 'chips', at: TOWER, from: w('police') - 0.15, to: B.school - 0.05, dy: -560, icons: ['police', 'mail', 'cart', 'washer', 'cityhall'],
    labels: ['Police', 'Post office', 'Store', 'Laundromat', 'City office'],
    times: [w('police'), w('post'), w('grocery'), w('laundromat'), w('city')].map((x) => x - 0.12)},
  // school
  {k: 'route', path: [TOWER_S, SCHOOL], color: 'gold', dash: true, width: 16, from: w('underground') - 0.2, to: B.why + 0.3,
    label: 'Underground tunnel', labelAt: offset(SCHOOL, 165, 32), movers: [{icon: 'person', from: w('kids'), to: w('outside') + 0.3}]},
  {k: 'icon', name: 'school', at: SCHOOL, from: w('school') - 0.05, to: B.why + 0.3, size: 130, dy: -40},
  {k: 'title', from: w('without') - 0.05, to: B.why - 0.05, y: 300, size: 92, lines: [{t: 'NEVER GO', c: 'white'}, {t: 'OUTSIDE', c: 'gold'}]},
  // why
  {k: 'title', from: B.why + 0.05, to: B.war - 0.05, y: 360, size: 130, lines: [{t: 'BUT', c: 'white'}, {t: 'WHY?', c: 'red'}]},
  // war
  {k: 'title', from: w('secret') - 0.1, to: w('hidden') - 0.1, y: 300, lines: [{t: 'SECRET', c: 'red'}, {t: 'ARMY PORT', c: 'white'}]},
  {k: 'pin', at: HARBOR_PIN, from: w('hidden') - 0.1, to: w('perfect') + 0.1, label: 'Ice-free harbor'},
  {k: 'icon', name: 'anchor', at: HARBOR_PIN, from: w('harbor') - 0.1, to: w('perfect') + 0.1, size: 120, dy: 130},
  {k: 'title', from: w('war') - 0.05, to: w('secret') - 0.15, y: 300, size: 120, lines: [{t: 'WORLD', c: 'white'}, {t: 'WAR II', c: 'gold'}]},
  // buckner
  {k: 'region', ring: BUCKNER_RING, color: 'purple', from: w('giant') - 0.05, to: B.left - 0.05, dim: 0.4, label: 'Buckner Building', labelAt: offset(BUCKNER, 0, 95)},
  {k: 'title', from: w('city', B.buckner) - 0.05, to: w('movie') - 0.05, y: 300, size: 96, lines: [{t: '"A CITY UNDER', c: 'white'}, {t: 'ONE ROOF"', c: 'gold'}]},
  {k: 'chips', at: BUCKNER, from: w('movie') - 0.15, to: B.left - 0.05, dy: -560, icons: ['film', 'bowling', 'jail'], labels: ['Theater', 'Bowling', 'Jail'],
    times: [w('movie'), w('bowling'), w('jail')].map((x) => x - 0.12)},
  // left
  {k: 'year', text: '1960', from: w('army', B.left) - 0.1, to: w('took') - 0.05, y: 560},
  {k: 'region', ring: TOWER_RING, color: 'red', from: w('took') - 0.2, to: B.tunnel + 0.1, dim: 0.35},
  {k: 'counter', a: 0, b: 196, suffix: 'apartments', from: w('196') - 0.1, to: B.tunnel + 0.1, y: 330, run: 0.8},
  // tunnel
  {k: 'title', from: w('strangest') - 0.1, to: w('road') + 0.35, y: 320, size: 120, lines: [{t: 'HOW DO YOU', c: 'white'}, {t: 'GET IN?', c: 'gold'}]},
  {k: 'route', path: TUNNEL, color: 'gold', dash: true, width: 14, from: w('road') - 0.45, to: B.night + 0.5, label: '2.5-mile tunnel', labelAt: offset(PORTAL_W, 262, 1000),
    movers: [{icon: 'car', from: w('cars'), to: w('cars') + 2.0}, {icon: 'train', from: w('trains'), to: w('trains') + 2.2, reverse: true}]},
  {k: 'pin', at: PORTAL_W, from: w('road') + 0.5, to: B.night + 0.4},   // the portal leaves the frame at 52.8 s
  {k: 'title', from: w('longest') - 0.1, to: B.lane - 0.05, y: 300, size: 92, lines: [{t: 'LONGEST', c: 'gold'}, {t: 'HIGHWAY TUNNEL', c: 'white'}, {t: 'IN NORTH AMERICA', c: 'white'}]},
  // lane
  {k: 'tag', text: '1 lane', from: w('single') - 0.05, to: B.night - 0.05, y: 430},
  {k: 'tag', text: 'switches every 30 min', from: w('switches') - 0.05, to: B.night - 0.05, y: 560},
  // night
  {k: 'night', from: w('night') - 0.2, to: B.loop + 0.6},
  {k: 'sign', text: 'CLOSED', at: ROAD_SIGN, from: w('closes') - 0.05, to: w('stuck') - 0.1, dy: -30},   // gives way to STUCK
  {k: 'title', from: w('stuck') - 0.05, to: B.loop - 0.05, y: 300, size: 120, lines: [{t: 'STUCK', c: 'red'}, {t: 'UNTIL MORNING', c: 'white'}]},
  // loop
  {k: 'region', ring: TOWER_RING, color: 'red', from: B.loop + 0.9, to: END_REAL + 1, dim: 0.35, label: 'Same building', labelAt: TOWER_C},
  {k: 'pin', at: TOWER, from: B.loop + 1.0, to: END_REAL + 1},
  {k: 'people', n: 10, hi: 10, from: B.loop + 0.05, to: END_REAL + 1, y: 300},
];

// The footage (v2 project, rendered by the owner): 1,805 JPEG frames in public/ges/whittier_v2/ (gitignored: 2 GB).
// Earth Studio's lens is 20.0° vertical (its tracking export), so fovV is 20, not the 35 the path was planned with.
export const MAP: MapSpec = {fovV: 20, keys, items, title: 'whittier_one_building_v2',
  ges: {dir: 'ges/whittier_v2', prefix: 'whittier_one_building_v2_', digits: 4, ext: 'jpeg', track: TRACK as Track,
    // the v2 path dived onto a first guess 200 m west of the Buckner Building, so the real building leaves the frame at 31.2 s:
    // settle on frame 930 (the building in view) and push in slowly until the army leaves, then dissolve back
    retime: [{from: 30.4, to: 38.25, frames: [912, 930], settle: 1.8, zoom: [1, 1.3], focus: BUCKNER, dst: [540, 1150], fade: 0.35}]}};
