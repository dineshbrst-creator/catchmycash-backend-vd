// LIBRARY · REGISTRY: the one catalogue of every reusable asset in the kit. Every new character, wardrobe style, environment
// or object gets an entry here (scripts/catalog.ts checks the file + exports exist and writes the skill's global/CATALOG.md + channels/).
// id scheme: <type>.<name>  e.g. char.owner, style.himachal, env.rail-station, obj.steam-train, obj.fighter-jet
// origin: 'original' = made for CatchMyCash (yours outright) · 'kit-derived' = restyled from the starter kit (check its terms before selling)
import {STYLES} from './wardrobe';
import {CHANNELS} from './channels';

export type AssetType = 'character' | 'style' | 'environment' | 'object';
export type Asset = {
  id: string; type: AssetType; category: string; name: string; desc: string;
  /** source file (from shorts/src/engine) and the exports a video uses */
  file: string; exports: string[];
  tags: string[]; region: string; era: string; channels: string[];
  status: 'ready' | 'beta' | 'planned'; origin: 'original' | 'kit-derived'; version: string;
  /** preview image in the skill's global/previews/ (null = not rendered yet) */
  preview: string | null;
  /** size in metres at kit scale (characters are 1.4 m tall) */
  size?: string;
};

const CAST: [string, string, string][] = [   // who, role, look
  ['owner', 'shop owner / hero', 'fedora, suit, apron, glasses, moustache'], ['lady', 'young mother', 'cloche, polka-dot dress'],
  ['worker', 'labourer', 'flat cap, overalls, big arms'], ['granny', 'grandmother', 'bun, shawl dress'], ['dandy', 'young man', 'boater, vest'],
  ['miss', 'young woman', 'bob, dress'], ['shopgal', 'shop assistant', 'cloche, dress'], ['gent', 'businessman', 'fedora, suit, glasses'],
  ['tyke', 'kid', 'cap, striped shirt, shorts'], ['tinker', 'old inventor', 'fedora, suit, glasses, moustache'], ['parson', 'preacher', 'dark suit'],
  ['cowpoke', 'rancher', 'wide hat, vest, moustache'], ['officer', 'police / conductor', 'peaked cap, uniform'], ['barkeep', 'bartender', 'vest, apron'],
  ['fixer', 'mechanic', 'cap, overalls'], ['tycoon', 'rich banker', 'top fedora, grey suit, moustache'],
];
const characters: Asset[] = CAST.map(([who, role, look]) => ({
  id: `char.${who}`, type: 'character', category: 'people', name: who, desc: `${role} — ${look}`, file: 'chars/charparts.ts', exports: ['LOOKS', 'SHAPES'],
  tags: ['2d', 'rigged', 'expressions', 'lip-sync'], region: 'any', era: '1870s–1950s', channels: ['*'], status: 'ready', origin: 'kit-derived', version: '1.0',
  preview: 'cast_plain.jpg', size: who === 'tyke' ? '0.9 m' : '1.4 m'}));

const styles: Asset[] = Object.values(STYLES).map((s) => ({
  id: `style.${s.id}`, type: 'style', category: 'wardrobe', name: s.name, desc: s.note, file: 'library/wardrobe.ts', exports: ['STYLES', 'applyStyle'],
  tags: ['wardrobe', 'regional'], region: s.region, era: 'any', channels: Object.values(CHANNELS).filter((c) => c.style === s.id).map((c) => c.id),
  status: 'ready', origin: s.origin, version: s.version, preview: `cast_${s.id}.jpg`}));

const sets: Asset[] = [
  {id: 'env.market', type: 'environment', category: 'retail', name: 'Corner market', desc: 'grocery shop interior + front: shelves, counter, register, carts, ads',
    file: 'kits/grocery/store.tsx', exports: ['useMats', 'Set', 'Cart', 'Extras'], tags: ['interior', 'shop'], region: 'western town', era: '1930s', channels: ['global'],
    status: 'ready', origin: 'kit-derived', version: '1.0', preview: null},
  {id: 'env.downtown', type: 'environment', category: 'street', name: 'Downtown street', desc: 'two-sided main street: storefronts, signs, lamps, clock, hydrants, far skyline',
    file: 'kits/downtown/town.tsx', exports: ['Town', 'StreetClock'], tags: ['exterior', 'street', 'city'], region: 'western town', era: '1930s', channels: ['global'],
    status: 'ready', origin: 'kit-derived', version: '1.0', preview: null},
  {id: 'env.saloon', type: 'environment', category: 'interior', name: 'Saloon + street front', desc: 'bar, back bar, tables, chairs, pendants; facade; NCR front variant',
    file: 'kits/saloon/saloon.tsx', exports: ['useSaloonMats', 'Saloon', 'Front', 'Chair'], tags: ['interior', 'bar'], region: 'western town', era: '1870s–1900s', channels: ['global'],
    status: 'ready', origin: 'original', version: '1.0', preview: null},
  {id: 'env.workshop', type: 'environment', category: 'interior', name: "Inventor's workshop", desc: 'pegboard, work table, tools, the build-up of a machine',
    file: 'kits/saloon/saloon.tsx', exports: ['Workshop'], tags: ['interior', 'workshop'], region: 'any', era: '1870s–1930s', channels: ['global'],
    status: 'ready', origin: 'original', version: '1.0', preview: null},
  {id: 'env.steamship', type: 'environment', category: 'transport', name: 'Steamship deck + engine room', desc: 'deck with rails, funnel, smoke, sea + sky; engine room with turn counter',
    file: 'kits/saloon/saloon.tsx', exports: ['Ship', 'EngineRoom'], tags: ['ship', 'sea'], region: 'any', era: '1870s–1920s', channels: ['global'],
    status: 'ready', origin: 'original', version: '1.0', preview: null},
  {id: 'env.rail-station', type: 'environment', category: 'transport', name: 'Countryside railway station', desc: 'platforms, canopy, depot, water tower, signal, telegraph, barn, wind pump, hills, sky',
    file: 'kits/rail/rail.tsx', exports: ['Station', 'Track', 'useRailMats'], tags: ['exterior', 'railway', 'countryside'], region: 'any', era: '1870s–1930s', channels: ['*'],
    status: 'ready', origin: 'original', version: '2.0', preview: 'env_rail-station.jpg', size: 'platform 44 × 6 m'},
  {id: 'env.chandigarh', type: 'environment', category: 'city', name: 'Chandigarh sector market + chowk', desc: 'SCO market row (board-form concrete, brise-soleil, brick jali, arcade, signboards, lit shops), plaza with fountain + chai cart, market road, roundabout with sculpture, amaltas avenue, gulmohar, jacaranda park, brick houses, Shivalik sky',
    file: 'kits/chandigarh/chandigarh.tsx', exports: ['Chandigarh', 'useChandigarhMats', 'ChdTree', 'CHD', 'SHOPS'], tags: ['exterior', 'city', 'india', 'market', 'roundabout', 'trees'], region: 'plains · Chandigarh', era: 'modern', channels: ['plain'],
    status: 'ready', origin: 'original', version: '1.0', preview: 'env_chandigarh.jpg', size: 'market row 59 × 11 m, plaza 66 × 12 m, chowk r 11 m'},
  {id: 'env.himachal', type: 'environment', category: 'mountain', name: 'Himachal hill town (Kullu valley)', desc: 'hill bazaar on a river terrace: kath-kuni houses (stone + deodar courses, slate roofs, carved balconies), guesthouses with tin roofs, shops, momo + apple stalls, prayer flags, parapet + milestone; glacial river, suspension footbridge, pagoda temple, deodars, orchards, hill houses, 3D snow peaks',
    file: 'kits/himachal/himachal.tsx', exports: ['Himachal', 'useHimachalMats', 'Deodar', 'HIM', 'BLDS', 'himGround'], tags: ['exterior', 'mountains', 'india', 'market', 'river', 'temple', 'trees', 'snow'], region: 'mountains · Himachal', era: 'modern', channels: ['himachal'],
    status: 'ready', origin: 'original', version: '1.0', preview: 'env_himachal.jpg', size: 'street 100 × 7.8 m, river 12 m, peaks ring r 105–345 m'},
];

const objects: Asset[] = [
  {id: 'obj.steam-train', type: 'object', category: 'vehicles/rail', name: 'Steam train (4-4-0 + tender + coaches)',
    desc: 'real 4-4-0 proportions ×0.68; live wheels, rods, smoke, bell, steam; lettering + number configurable; N coaches',
    file: 'kits/rail/rail.tsx', exports: ['Train', 'Steam', 'useRailMats', 'coachX', 'trainLength'], tags: ['vehicle', 'animated', 'hero'], region: 'any', era: '1870s–1930s', channels: ['*'],
    status: 'ready', origin: 'original', version: '2.0', preview: 'obj_steam-train.jpg', size: 'loco 6.8 m, coach 10.2 m'},
  {id: 'obj.cash-register', type: 'object', category: 'machines', name: "Ritty's Incorruptible Cashier", desc: 'brass cash register: keys, dial, pop-up tabs, bell; animated presses',
    file: 'kits/saloon/saloon.tsx', exports: ['Cashier'], tags: ['machine', 'animated', 'hero'], region: 'any', era: '1879', channels: ['*'],
    status: 'ready', origin: 'original', version: '1.0', preview: null, size: '0.5 m'},
  {id: 'obj.car', type: 'object', category: 'vehicles/road', name: 'Street car (1930s)', desc: 'drivable car with passengers, parked or moving',
    file: 'kits/downtown/street.tsx', exports: ['Car'], tags: ['vehicle', 'animated'], region: 'any', era: '1930s', channels: ['global'],
    status: 'ready', origin: 'kit-derived', version: '1.0', preview: null},
  {id: 'obj.fighter-jet', type: 'object', category: 'vehicles/air', name: 'Fighter jet "Kestrel"', size: '10.3 x 6.6 x 3.3 m',
    desc: 'original single-seat light multirole jet: folding gear + doors, afterburner (flame, halo, shock diamonds, glow + ground light), wing-tip vapour trails, opening bubble canopy with a waving pilot, missiles optional, ladder, lights, control surfaces; moving-prop camera helpers',
    file: 'objects/vehicles/air/fighter-jet/fighterJet.tsx', exports: ['FighterJet', 'useFighterJetMats', 'VapourTrail', 'JetCanopy', 'JET_CANOPY', 'JET', 'jetWorld', 'fighterJetSolids'], tags: ['vehicle', 'aircraft', 'animated'], region: 'any', era: 'modern', channels: ['global'],
    status: 'ready', origin: 'original', version: '1.2', preview: 'obj_fighter-jet.jpg'},
];

export const ASSETS: Asset[] = [...characters, ...styles, ...sets, ...objects];
export const asset = (id: string) => { const a = ASSETS.find((x) => x.id === id); if (!a) throw new Error(`unknown asset ${id}`); return a; };
