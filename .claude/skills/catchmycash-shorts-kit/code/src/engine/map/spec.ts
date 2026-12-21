// MAP ENGINE: what a map video's `map.ts` describes. Times are in seconds of the voice (timeline.ts WORDS), and places
// are [lon, lat]. Screen sizes are in pixels of the 1080×1920 master (the Preview composition scales everything by 0.5).
import type {CamKey, Ground, LonLat, Track} from './geo';
import type {IconName} from './icons';

export type Tone = 'red' | 'white' | 'gold' | 'blue' | 'green' | 'purple' | 'orange' | 'cyan';   // cyan: C3.1
type Span = {from: number; to: number};
export type Item = Span & (
  | {k: 'region'; ring: LonLat[]; color: Tone; label?: string; labelAt?: LonLat; dim?: number; dimTo?: number; opacity?: number; pulse?: number}   // pulse: heartbeats per second; dimTo (C3.5): the dim fades out from this time (0.6 s)
  | {k: 'pin'; at: LonLat; label?: string}
  | {k: 'route'; path: LonLat[]; color?: Tone; label?: string; labelAt?: LonLat; width?: number; dash?: boolean;
      movers?: {icon: IconName; from: number; to: number; reverse?: boolean}[];
      // C3.1 (all optional): arc = metres above (+, a hop over a hill) or below (-, an underground channel) the ground,
      // sin-shaped along the path; flow = glowing dots running along the path (speed in path lengths per second, default
      // 0.45); caps = end ticks (a ruler)
      arc?: number; flow?: number; flowSpeed?: number; caps?: boolean}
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
  // ---- C3.1 (extras.tsx) ----
  // rings on the ground spreading out from `at` (radius r metres), like a drop on still water
  | {k: 'ripple'; at: LonLat; r: number; n?: number; period?: number; color?: Tone}
  // water-level gauges: glass tubes that fill to `level` (0-1); `eqAt` draws the equal-level line and the "=" badge;
  // a bar with `at` gets a leader line to that place on the map; x = the tubes' centres (px), y / h = the tubes' top / height
  | {k: 'gauge'; bars: {label: string; tone: Tone; at?: LonLat}[]; level: number; eqAt?: number; eqText?: string; x?: number[]; y?: number; h?: number}
  // an animated cross-section card: two lake basins with the same water level, a hill between, soil and rock layers;
  // cracks draw at `crackAt`, water drops run through them from `flowAt`, a "?" at `askAt`; layer labels at their words
  | {k: 'section'; left: {label: string; tone: Tone}; right: {label: string; tone: Tone}; title?: string; crackAt: number; flowAt: number; askAt?: number;
      soilAt?: number; rockAt?: number; labels?: {soil: string; rock: string; crack: string}; y?: number}
  // a rubber stamp that slams onto the screen
  | {k: 'stamp'; text: string; y?: number; tone?: Tone; rot?: number; plate?: boolean}   // plate (C3.5): a cream backing, for busy imagery
  // a glass card: a badge icon + a line of text (+ a smaller line), optionally a bouncing arrow under it
  | {k: 'note'; icon: IconName; text: string; sub?: string; y?: number; tone?: Tone; arrow?: boolean}
  // ---- C3.4 (extras.tsx) ----
  // a 12-month wheel split between two owners: months are positions 0-12 clockwise from the top (0 = 1 January,
  // 1 = 1 February…); owner `a` holds split[0] → split[1], owner `b` the rest. `paint` = the times each owner's half
  // paints itself (over `dur` s; a time before `from` = already painted). `hand` = [time, position] waypoints (eased);
  // the hub shows the flag of the owner under the hand and flips when it crosses. `now` puts a TODAY tag on the rim.
  | {k: 'calendar'; a: {label: string; sub?: string; tone: Tone; icon: IconName}; b: {label: string; sub?: string; tone: Tone; icon: IconName};
      split?: [number, number]; paint: [number, number]; dur?: number; hand: [number, number][]; now?: {pos: number; at: number; text: string};
      y?: number; r?: number; pills?: boolean}
  // ---- C3.7 (extras.tsx) ----
  // a journey progress bar under the captions: the stops (badge icon + label) light up in turn at their `at`; a water drop
  // rides above the bar and runs to each stop in the `run` s before it lights; at `done` every stop glows together
  | {k: 'journey'; stops: {icon: IconName; label: string; tone: Tone; at: number}[]; y?: number; w?: number; run?: number; done?: number}
  // a follow card: the channel's badge, handle and two lines, and a big Follow button that a finger taps at `tapAt` (a ripple,
  // the button turns into "FOLLOWING ✓", the bell rings)
  | {k: 'follow'; handle: string; text: string; sub?: string; icon: IconName; tone?: Tone; button?: string; done?: string; tapAt: number; y?: number}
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
  // C3.7: 'footage' = the camera keys are in footage time (they describe what Earth Studio rendered, before a longer voice
  // was mapped onto it with ges.clock); scripts/map_cues.ts then moves its camera sounds through the clock. Default: voice time
  keysIn?: 'footage';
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
