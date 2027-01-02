// "Dhanas Lake" v2 (the short one): two tilted camera flights for Google Earth Studio, one .esp each (330 pictures).
//   npx tsx src/channels/aroundtricity/videos/11_dhanas_lake/v2/build_esp.ts   ->  v2/ges/*.esp, KEYFRAMES.csv, plan_*.json
// Lens: Earth Studio's default, 20° vertical. Times: voice take v2c.
import {aim, type Cam, type LonLat} from '../../../../../engine/map/geo';
import {rampEase} from '../../../../../engine/map/shots';
import {RAFT, SECTOR9_MID} from '../places';
export const LAKE = 368, CITY = 383;           // ground in Earth Studio: terrain data + 24 m (fitted on earlier renders of this channel)
const mix = (a: number, b: number, u: number) => a + (b - a) * u, geo = (a: number, b: number, u: number) => a * Math.pow(b / a, u);
const look = (at: LonLat, range: number, head: number, tilt: number, ground: number): Cam => { const k = aim(0, at, range, ((head % 360) + 360) % 360, tilt); return {lat: k.lat, lon: k.lon, alt: k.alt + ground, head: k.head ?? 0, tilt: k.tilt ?? 0}; };
export type Flight = {name: string; frames: number; cam: (f: number) => Cam; notes: [number, string][]};
const dive = rampEase(.16, .62, .25), fly = rampEase(.3, .42);
export const FLIGHTS: Flight[] = [
  // from high above the city down to the plant; the view turns and tilts, then circles on slowly
  {name: '01_Lake_Dive', frames: 130, notes: [[0, 'straight down on Chandigarh, 7 km wide, already moving'], [50, 'diving, turning, tilting'], [96, 'arrived: the plant in the middle, seen at a slant'], [129, 'still circling slowly']],
    cam: (f) => { const u = dive(f / 96); return look(RAFT, geo(35400, 1750, u) * Math.pow(.9982, f), mix(102, 24, u) - f * .11, mix(0, 50, Math.pow(u, 1.5)), LAKE); }},
  // behind the plant, then over the roofs to Sector 9
  {name: '02_Lake_to_Sector9', frames: 200, notes: [[0, 'the plant, seen towards the city'], [8, 'the flight starts'], [62, 'high: lake and city in one picture'], [120, 'arrived over Sector 9'], [199, 'still pushing in slowly']],
    cam: (f) => { const u = fly((f - 8) / 112), v = rampEase(.25, .3)((f - 8) / 100), at: LonLat = [mix(RAFT[0], SECTOR9_MID[0], u), mix(RAFT[1], SECTOR9_MID[1], u)];
      return look(at, geo(1900, 8800, v) * (1 + 2.9 * Math.sin(Math.PI * Math.pow(u, .8)) ** 2) * Math.pow(.9990, f), 124 + 10 * u - f * .03, mix(52, 42, u), mix(LAKE, CITY, u)); }},
];
