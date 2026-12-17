// MAP ENGINE: what a map video's `map.ts` describes. Times are in seconds of the voice (timeline.ts WORDS), and places
// are [lon, lat]. Screen sizes are in pixels of the 1080×1920 master (the Preview composition scales everything by 0.5).
import type {CamKey, Ground, LonLat, Track} from './geo';
import type {IconName} from './icons';

export type Tone = 'red' | 'white' | 'gold' | 'blue' | 'green' | 'purple' | 'orange';
type Span = {from: number; to: number};
export type Item = Span & (
  | {k: 'region'; ring: LonLat[]; color: Tone; label?: string; labelAt?: LonLat; dim?: number; opacity?: number; pulse?: number}   // pulse: heartbeats per second
  | {k: 'pin'; at: LonLat; label?: string}
  | {k: 'route'; path: LonLat[]; color?: Tone; label?: string; labelAt?: LonLat; width?: number; dash?: boolean;
      movers?: {icon: IconName; from: number; to: number; reverse?: boolean}[]}
  | {k: 'label'; at: LonLat; text: string; size?: number; dy?: number}
  | {k: 'title'; lines: {t: string; c: Tone; strikeAt?: number}[]; y?: number; size?: number}
  | {k: 'year'; text: string; y?: number}
  | {k: 'counter'; a: number; b: number; prefix?: string; suffix?: string; y?: number; size?: number; run?: number}
  | {k: 'chips'; icons: IconName[]; labels?: string[]; times?: number[]; at: LonLat; step?: number; dy?: number}
  | {k: 'people'; n: number; hi: number; y?: number; caption?: string}
  | {k: 'tag'; text: string; at?: LonLat; y?: number; dy?: number}
  | {k: 'night'}
  | {k: 'sign'; text: string; at: LonLat; dy?: number}
  | {k: 'icon'; name: IconName; at: LonLat; size?: number; dx?: number; dy?: number; pulse?: number; color?: Tone}
);

// Re-timing the Earth Studio footage without re-rendering it (needs ges.track): from `from` to `to` (s), show source frames
// frames[0] → frames[1] (eased out, so a moving shot settles), then hold; meanwhile push in digitally from zoom[0] to zoom[1]
// while the ground point `focus` glides to screen pixel `dst`. The overlays follow the same frame and push. The last `fade`
// seconds cross-dissolve back into the normal footage. Keep zoom ≤ 1.3: it enlarges the frame's pixels.
export type Retime = {from: number; to: number; frames: [number, number]; settle: number; zoom?: [number, number]; focus?: LonLat;
  dst?: [number, number]; fade?: number};

export type MapSpec = {
  fovV: number;                       // vertical field of view of the camera (deg); must match Earth Studio's
  keys: CamKey[];                     // the camera path (also written to the Earth Studio project)
  items: Item[];
  // Earth Studio frames public/<dir>/<prefix><NNNN>.<ext>, and its 3D-tracking camera (scripts/map_track.ts): with a track
  // the overlays use Earth Studio's camera for every frame instead of the keys
  // `clock` (C2.10): anchor pairs [video t, footage t] when the voice runs at another pace than the footage was planned on
  // (see clockAt in geo.ts); retime segments are in footage time
  // `motion` (C2.10): per-frame change from engine/tools/ges_motion.py; with it, fast frames are never blended (and
  // contentClock in geo.ts can put a clock's stretch on the slow frames only)
  ges?: {dir: string; prefix: string; digits: number; ext: 'jpeg' | 'jpg' | 'png'; track?: Track; retime?: Retime[]; clock?: [number, number][]; motion?: number[]};
  title: string;                      // the Earth Studio project name
  // the stand-in map (before the footage): the lon/lat box of Natural Earth land to draw ([west, south, east, north]), plus
  // optional street lines and coloured areas (e.g. from OpenStreetMap) so a city reads as a city
  // the ground height under the overlays (m above sea level; default 0): needed inland, see Ground in geo.ts (C2.9)
  ground?: Ground;
  // the overlay look (C2.10): 'classic' (default, MapVideo.tsx) or 'clean' (clean.tsx: glow borders, pill labels, badge
  // icons, karaoke captions, scrims)
  look?: 'classic' | 'clean';
  // the music bed for scripts/map_cues.ts (file in the video's audio/, gain in dB before ducking); default music_v1.mp3 at -10
  bed?: {file: string; gain: number};
  standin?: {box?: number[]; lines?: LonLat[][]; areas?: {ring: LonLat[]; color: string}[]};
};
