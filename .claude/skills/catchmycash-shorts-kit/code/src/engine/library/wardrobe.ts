// LIBRARY · WARDROBE: clothing styles applied to the whole cast for one video (one style per video).
// A style only overrides Look fields (hat, colours, outfit...) per character; 'plain' = the edition cast as drawn.
// Call applyStyle(id) at the top of a video's set.tsx (or applyChannel from channels.ts) - before anything renders,
// because character textures are painted once and cached.
import {LOOKS, type Who, type Look} from '../chars/charparts';

export type StyleDef = {id: string; name: string; region: string; origin: 'original' | 'kit-derived'; version: string; note: string;
  /** per-character overrides; '*' applies to everyone (character entries win) */
  looks: Partial<Record<Who | '*', Partial<Look>>>};

// Kullu topi variants: wool colour + band colour + 4 pattern colours (kept varied so a crowd does not look uniform)
const TOPI = (wool: string, band: string, pat: string[]): Partial<Look> => ({hat: 'topi', hatCol: wool, hatBand: band, hatPat: pat});
const P1 = ['#d8342c', '#f2b234', '#2f8a4a', '#f4ead6'], P2 = ['#f2b234', '#f4ead6', '#d8342c', '#2a5f9a'], P3 = ['#2f8a4a', '#f2b234', '#e86a9a', '#f4ead6'];

export const STYLES: Record<string, StyleDef> = {
  plain: {id: 'plain', name: 'Plain (edition default)', region: 'plains · Chandigarh · global', origin: 'kit-derived', version: '1.0', note: 'no overrides', looks: {}},
  himachal: {id: 'himachal', name: 'Himachal · Kullu topi', region: 'mountains · Himachal Pradesh', origin: 'original', version: '1.0',
    note: 'everyone wears a Kullu topi; grey / cream / charcoal wool, green / maroon / navy woven bands',
    looks: {
      '*': TOPI('#cfc8bc', '#2f6f4a', P1),
      owner: TOPI('#5a5560', '#8a1f3a', P2), lady: TOPI('#ece6da', '#8a1f3a', P3), worker: TOPI('#cfc8bc', '#2a4a7a', P1),
      granny: TOPI('#ece6da', '#2f6f4a', P2), dandy: TOPI('#3a3a44', '#2f6f4a', P1), miss: TOPI('#ece6da', '#2a4a7a', P3),
      shopgal: TOPI('#cfc8bc', '#8a1f3a', P1), gent: TOPI('#5a5560', '#2f6f4a', P3), tyke: TOPI('#ece6da', '#8a1f3a', P1),
      tinker: TOPI('#cfc8bc', '#2a4a7a', P2), parson: TOPI('#3a3a44', '#8a1f3a', P2), cowpoke: TOPI('#cfc8bc', '#2f6f4a', P3),
      officer: TOPI('#5a5560', '#2a4a7a', P1), barkeep: TOPI('#ece6da', '#2f6f4a', P2), fixer: TOPI('#cfc8bc', '#8a1f3a', P3), tycoon: TOPI('#3a3a44', '#2a4a7a', P2),
    }},
};

let applied = 'plain';
/** apply a style to LOOKS (idempotent for the same id; switching styles inside one render is not supported) */
export function applyStyle(id: string) {
  const st = STYLES[id]; if (!st) throw new Error(`unknown wardrobe style "${id}" (have: ${Object.keys(STYLES).join(', ')})`);
  if (applied === id) return; if (applied !== 'plain') throw new Error(`style "${applied}" already applied; one style per video`);
  const all = st.looks['*'] ?? {};
  for (const who of Object.keys(LOOKS) as Who[]) Object.assign(LOOKS[who], all, st.looks[who] ?? {});
  applied = id;
}
export const currentStyle = () => applied;
