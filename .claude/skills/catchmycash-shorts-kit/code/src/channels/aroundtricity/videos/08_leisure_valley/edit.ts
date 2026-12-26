// The edit's data: one table for the whole reel. All numbers are frames of the reel (30 fps); the story is the kit's 1,740 frames (story/05_Timeline.csv, compared in check.ts).
// The version with the follow card puts the card (150 frames) before the last 12 frames, which are the twelve frames before the opening picture, so both versions loop.
// Blender's scene frame IS the reel frame (only the hook's files, letter o, count 100 more). 3D frames: PUBLIC_DIR/model_v1/<letter><frame>.jpg; flying petals and the turning stands have a transparent ground (.webp).
// The hook of draft v1 (rose photo, three paintings, the photo that falls back; the kit's first 8 s) is commit 4254888; the owner wanted more curiosity (26 December 2026).
export type Seg = {id: string; a: number; b: number; kind: 'photo' | 'art' | 'model' | 'map' | 'card'; src: string};
export const CARD = 1728, STORY = 1740, CARD_LEN = 150;
export const LIFT = 100, modelFrame = (src: string, f: number) => src === 'o' ? (f >= CARD ? f - STORY : f) + LIFT : f;                    // the file of a 3D frame; the last twelve frames of the reel are the hook's frames -12 to -1
// the hook: what stands on the picture, and the beats of the 3D shot (blender/build_lid.py; check.ts compares): the lid hits the table, the gap opens, it closes, the camera stands over the Rose Garden
export const HOOK = {small: 'Chandigarh ke', big: ['NEECHE', 'KYA HAI?'], ask: [-9, 104], stop: [105, 139], word: 'RUKO!', hint: [140, 215], sign: 'HINT', slam: 118, gap: 152, shut: 214, land: 237, dissolve: [234, 240],
  vo: 'Chandigarh ko utha kar dekhein, toh neeche kya milega? Ruko! Pehle ek hint: wahan log roz walk karte hain!'} as const;
export const SEGS: Seg[] = [
  {id: 'O01', a: 0, b: 240, kind: 'model', src: 'o'},           // one shot: the city opens like a lid, light comes out; "Ruko!", it falls shut; the hint: people walk down there; the dive ends on the first picture of map 01
  {id: 'E01', a: 240, b: 330, kind: 'map', src: '01_Rose'},
  {id: 'E02', a: 330, b: 420, kind: 'map', src: '02_Shanti'},
  {id: 'E03', a: 420, b: 510, kind: 'map', src: '03_Fragrance'},
  {id: 'E04', a: 510, b: 720, kind: 'map', src: '04_Valley'},
  {id: 'M01', a: 720, b: 960, kind: 'model', src: 'v'},          // the same land as a model, same camera; the city sinks in a wave, the valley stays
  {id: 'I04', a: 960, b: 1056, kind: 'art', src: 'monsoon'},
  {id: 'I05', a: 1056, b: 1140, kind: 'model', src: 'e'},        // instead of the kit's still 05_Model_Detail (modern houses): rain cuts the valley, while the voice says "mitti kat-ti gayi"
  {id: 'P03', a: 1140, b: 1200, kind: 'photo', src: 'corbusier'},
  {id: 'M02', a: 1200, b: 1320, kind: 'model', src: 'v'},
  {id: 'D01', a: 1320, b: 1431, kind: 'model', src: 'v'},        // the kit's Corridor.png as a 3D view: Sector 1
  {id: 'P04', a: 1431, b: 1503, kind: 'photo', src: 'photo_boug'},
  {id: 'D02', a: 1503, b: 1668, kind: 'model', src: 'v'},        // the kit's Two_Starts.png as a 3D view: Sector 3, then Sector 53
  {id: 'I06', a: 1668, b: 1728, kind: 'art', src: 'walk'},
  {id: 'O02', a: 1728, b: 1740, kind: 'model', src: 'o'},       // the closed city begins to open: frame 0 follows
];
export const segAt = (f: number) => SEGS.find((s) => f >= s.a && f < s.b) ?? SEGS[SEGS.length - 1];
// petals, leaves or blossoms fly past and the picture changes inside the band: cut frame, scene letter, the frame of that scene that belongs to the cut, direction (1 = left to right). From -17 to 17 the picture is
// free of petals at both ends; the last one belongs to the 58 s version, where only 11 frames are left after the cut: from there it runs 17/11 as fast
export const SWEEPS: {cut: number; s: string; at: number; dir: 1 | -1; from: number; to: number; fast?: number}[] = [
  {cut: 1431, s: 'b', at: 100, dir: -1, from: -17, to: 17}, {cut: 1503, s: 'b', at: 100, dir: -1, from: -17, to: 17}, {cut: 1728, s: 'p', at: 136, dir: 1, from: -17, to: 11, fast: 17 / 11},
];
export const flyAt = (q: (typeof SWEEPS)[number], f: number) => q.at + (f > q.cut && q.fast ? Math.round((f - q.cut) * q.fast) : f - q.cut);                  // the scene frame of a sweep at reel frame f

// what the picture is, always on screen, also in the clean version; the kit's own words
export const CHIPS: [number, number, string][] = [
  [0, 240, '3D ILLUSTRATION'], [240, 420, 'SECTOR 16'], [420, 510, 'SECTOR 36'], [510, 672, 'CHANDIGARH'], [672, 720, 'CHANDIGARH / LEISURE VALLEY'],
  [720, 960, '3D ILLUSTRATION'], [960, 1056, 'KALPANA / MONSOON'], [1056, 1140, 'ILLUSTRATION / CROSS SECTION'], [1140, 1200, 'PORTRAIT / 1964'], [1200, 1431, '3D ILLUSTRATION'], [1431, 1503, 'PHOTO / BOUGAINVILLEA'], [1503, 1668, '3D ILLUSTRATION'],
  [1668, 1728, 'ILLUSTRATION'], [1728, 1740, '3D ILLUSTRATION'],
];
export const NOTES: [number, number, string][] = [[884, 960, 'Gehraai badha kar dikhayi'], [1056, 1140, 'Gehraai badha kar dikhayi']];   // "the depth is shown larger than it is"
export const HANDLE = [1668, 1728] as const;

// the three gardens: symbol (0 rose, 1 footbridge, 2 white flowers), name, when the symbol lands, flies to the title row, and when the name is said
export type Garden = {shot: string; start: number; toy: 0 | 1 | 2; name: string; park: 'rose' | 'shanti' | 'fragrance'; col: string; pop: number; fly: [number, number]; title: number; size: number};
export const GARDENS: Garden[] = [
  {shot: '01_Rose', start: 240, toy: 0, name: 'Rose Garden', park: 'rose', col: '#FF86C0', pop: 1, fly: [27, 42], title: 40, size: 74},
  {shot: '02_Shanti', start: 330, toy: 1, name: 'Shanti Kunj', park: 'shanti', col: '#FFA061', pop: -3, fly: [8, 20], title: 15, size: 74},
  {shot: '03_Fragrance', start: 420, toy: 2, name: 'Garden of Fragrance', park: 'fragrance', col: '#FFE070', pop: 1, fly: [24, 39], title: 37, size: 60},
];
// the wide view: six markers, top to bottom; side = where the label stands
export const MARKS: {id: string; n: string; toy?: 0 | 1 | 2; name: string; sector: string; col: string; at: number; side: 1 | -1}[] = [
  {id: 'rajendra', n: '1', name: 'Rajendra Park', sector: 'Sector 1', col: '#2FD07C', at: 595, side: 1},
  {id: 'bougainvillea', n: '3', name: 'Bougainvillea\nGarden', sector: 'Sector 3', col: '#4DB4FF', at: 599, side: -1},
  {id: 'rose', n: '16', toy: 0, name: 'Rose Garden', sector: 'Sector 16', col: '#FF86C0', at: 605, side: 1},
  {id: 'shanti', n: '16', toy: 1, name: 'Shanti Kunj', sector: 'Sector 16', col: '#FFA061', at: 608, side: -1},
  {id: 'fragrance', n: '36', toy: 2, name: 'Garden of\nFragrance', sector: 'Sector 36', col: '#FFE070', at: 615, side: 1},
  {id: 'edge53', n: '53', name: 'Sector 53', sector: 'Chandigarh ka kinara', col: '#FFB52E', at: 622, side: -1},
];
// one headline at a time, y 292-392
export const HEADS: {a: number; b: number; t: string; col?: string}[] = [
  {a: 726, b: 786, t: 'Isi raaste se kyun?'},
  {a: 1276, b: 1318, t: 'Ek chhota sa twist!', col: 'gold'},
  {a: 1471, b: 1503, t: 'N-Choe ki shuruaat?', col: 'blue'},
];
// a headline with a coloured line under it: where something starts
export const SIGNS: {a: number; b: number; t: string; sub: string; col: string}[] = [
  {a: 1326, b: 1428, t: 'Green belt yahaan se', sub: 'Sector 1 • Rajendra Park', col: '#18A862'},
  {a: 1510, b: 1590, t: 'N-Choe yahaan se', sub: 'Sector 3 • Bougainvillea Garden', col: '#2E97E8'},
];
// small labels that stay beside the 3D coins: from, to, coin, side, text
export const TAGS: {a: number; b: number; p: 'coin1' | 'coin3' | 'coin53'; side: 1 | -1; t: string; sub: string; col: string; r: number}[] = [
  {a: 1512, b: 1668, p: 'coin1', side: -1, t: 'Green belt', sub: 'Sector 1', col: '#2FD07C', r: 64},
  {a: 1532, b: 1668, p: 'coin3', side: 1, t: 'N-Choe', sub: 'mausami dhaara', col: '#4DB4FF', r: 64},
  {a: 1633, b: 1668, p: 'coin53', side: 1, t: 'Sector 53 tak', sub: 'Leisure Valley', col: '#FFB52E', r: 56},
];
export const BEAT = {fade: [1665, 1672], pinch: [514, 556], belt: [590, 622], km: [626, 648], name: 672, slab: [698, 717], ghaati: [905, 928], portrait: [1140, 1200], tap: CARD + 113, out: CARD + 136} as const;
// what happens inside the 3D scenes (set in blender/build_*.py; check.ts compares): the city sinks and comes back, the soil goes, a number coin lands
export const SCENE = {sink: 838, soil: 1059, back: 1217, coin1: 1368, coin3: 1521, coin53: 1637} as const;

// the kit's own timeline (05_Timeline.csv): in frame, exclusive out frame
export const KIT: [number, number][] = [[0, 36], [36, 84], [84, 126], [126, 168], [168, 240], [240, 330], [330, 420], [420, 510], [510, 720], [720, 960], [960, 1080], [1080, 1140], [1140, 1200], [1200, 1320], [1320, 1431], [1431, 1503], [1503, 1668], [1668, 1728], [1728, 1740]];
export const MOVED: Record<number, number> = {1080: 1056};          // one cut comes 24 frames earlier, because "Mitti" is said at 1058
