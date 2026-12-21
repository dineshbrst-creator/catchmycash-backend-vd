// MAP ENGINE: original flat icons (drawn here for CatchMyCash; no third-party icon sets, no emoji art).
// Each icon is drawn in a 100×100 box in a single colour (currentColor), so it can sit on a badge or stand alone.
import React from 'react';

const P: Record<string, React.ReactNode> = {
  person: <><circle cx="50" cy="20" r="13" /><path d="M30 40 Q50 32 70 40 L74 70 L64 70 L62 96 L53 96 L52 72 L48 72 L47 96 L38 96 L36 70 L26 70 Z" /></>,
  police: <path d="M50 6 L86 18 Q86 62 50 94 Q14 62 14 18 Z M50 28 L55 42 L70 42 L58 51 L62 66 L50 57 L38 66 L42 51 L30 42 L45 42 Z" fillRule="evenodd" />,
  mail: <path d="M10 24 H90 V78 H10 Z M14 28 L50 56 L86 28 Z" fillRule="evenodd" />,
  cart: <><path d="M6 14 H22 L32 62 H80 L90 28 H28" fill="none" stroke="currentColor" strokeWidth="8" strokeLinejoin="round" /><path d="M30 30 H86 L78 56 H36 Z" /><circle cx="38" cy="78" r="8" /><circle cx="74" cy="78" r="8" /></>,
  washer: <path d="M16 8 H84 V92 H16 Z M50 34 A24 24 0 1 0 50.01 34 Z M24 16 H40 V24 H24 Z M70 16 A4 4 0 1 0 70.01 16 Z" fillRule="evenodd" />,
  cityhall: <path d="M50 6 L92 30 H8 Z M14 36 H86 V42 H14 Z M20 46 H30 V80 H20 Z M38 46 H48 V80 H38 Z M52 46 H62 V80 H52 Z M70 46 H80 V80 H70 Z M10 84 H90 V94 H10 Z" />,
  school: <path d="M50 8 L58 8 L58 20 L50 20 Z M48 6 H52 V30 H48 Z M50 26 L90 50 V94 H62 V70 H38 V94 H10 V50 Z M44 46 A6 6 0 1 0 56 46 A6 6 0 1 0 44 46 Z" fillRule="evenodd" />,
  film: <path d="M8 26 H92 V86 H8 Z M14 32 V40 H22 V32 Z M14 72 V80 H22 V72 Z M78 32 V40 H86 V32 Z M78 72 V80 H86 V72 Z M30 32 V80 H70 V32 Z M8 8 L86 4 L88 16 L10 20 Z" fillRule="evenodd" />,
  bowling: <path d="M50 4 C60 4 62 18 58 28 C56 34 56 36 60 44 C70 62 66 84 58 96 H42 C34 84 30 62 40 44 C44 36 44 34 42 28 C38 18 40 4 50 4 Z M40 22 H60 V26 H40 Z" fillRule="evenodd" />,
  jail: <path d="M8 8 H92 V92 H8 Z M14 14 V86 H24 V14 Z M34 14 V86 H44 V14 Z M56 14 V86 H66 V14 Z M76 14 V86 H86 V14 Z" fillRule="evenodd" />,
  car: <path d="M8 60 L14 44 Q18 36 28 34 L44 20 Q48 16 56 16 H70 Q78 16 82 24 L88 36 Q94 40 94 48 V64 H82 A10 10 0 0 0 62 64 H38 A10 10 0 0 0 18 64 H8 Z M48 24 L38 34 H58 V24 Z M64 24 V34 H80 L76 26 Q74 24 70 24 Z M28 58 A8 8 0 1 0 28.01 58 Z M72 58 A8 8 0 1 0 72.01 58 Z" fillRule="evenodd" />,
  train: <><path d="M6 28 H76 Q92 28 96 48 L96 76 H6 Z M14 36 V52 H32 V36 Z M40 36 V52 H58 V36 Z M66 36 V52 H86 Q84 40 76 36 Z" fillRule="evenodd" /><rect x="4" y="62" width="94" height="5" opacity="0.5" /><circle cx="22" cy="84" r="8" /><circle cx="44" cy="84" r="8" /><circle cx="66" cy="84" r="8" /><circle cx="86" cy="84" r="8" /></>,
  clock: <><path d="M50 6 A44 44 0 1 0 50.01 6 Z M50 16 A34 34 0 1 1 49.99 16 Z" fillRule="evenodd" /><path d="M46 22 H54 V50 L70 62 L65 68 L46 54 Z" /></>,
  snow: <g stroke="currentColor" strokeWidth="8" strokeLinecap="round"><path d="M50 6 V94 M12 28 L88 72 M12 72 L88 28" /><path d="M40 12 L50 22 L60 12 M40 88 L50 78 L60 88" fill="none" /></g>,
  anchor: <><circle cx="50" cy="14" r="9" fill="none" stroke="currentColor" strokeWidth="7" /><path d="M46 22 H54 V84 Q72 82 80 64 L72 62 L86 50 L90 70 L84 66 Q74 92 50 94 Q26 92 16 66 L10 70 L14 50 L28 62 L20 64 Q28 82 46 84 Z M34 34 H66 V42 H34 Z" /></>,
  tower: <path d="M22 4 H78 V96 H22 Z M30 12 V20 H40 V12 Z M46 12 V20 H54 V12 Z M60 12 V20 H70 V12 Z M30 28 V36 H40 V28 Z M46 28 V36 H54 V28 Z M60 28 V36 H70 V28 Z M30 44 V52 H40 V44 Z M46 44 V52 H54 V44 Z M60 44 V52 H70 V44 Z M30 60 V68 H40 V60 Z M46 60 V68 H54 V60 Z M60 60 V68 H70 V60 Z M42 80 V96 H58 V80 Z" fillRule="evenodd" />,
  lock: <path d="M28 44 V30 A22 22 0 0 1 72 30 V44 H82 V94 H18 V44 Z M38 44 H62 V30 A12 12 0 0 0 38 30 Z M46 62 A6 6 0 1 0 54 62 L54 78 H46 Z" fillRule="evenodd" />,
  heart: <path d="M50 92 C24 72 6 54 6 32 A22 22 0 0 1 50 20 A22 22 0 0 1 94 32 C94 54 76 72 50 92 Z" />,
  lungs: <><path d="M46 4 H54 V38 L68 50 L63 55 L50 45 L37 55 L32 50 L46 38 Z" /><path d="M30 26 Q10 38 7 68 Q5 94 24 94 Q41 94 42 76 V50 Q42 30 30 26 Z" /><path d="M70 26 Q90 38 93 68 Q95 94 76 94 Q59 94 58 76 V50 Q58 30 70 26 Z" /></>,
  brain: <path d="M50 14 C40 5 23 9 21 22 C9 24 4 38 11 47 C3 58 10 74 23 73 C27 86 43 90 50 81 C57 90 73 86 77 73 C90 74 97 58 89 47 C96 38 91 24 79 22 C77 9 60 5 50 14 Z M48.5 18 V80 H51.5 V18 Z M24 40 Q34 34 40 42 L38 45 Q33 39 26 44 Z M76 40 Q66 34 60 42 L62 45 Q67 39 74 44 Z M22 58 Q32 52 40 60 L38 63 Q31 56 24 62 Z M78 58 Q68 52 60 60 L62 63 Q69 56 76 62 Z" fillRule="evenodd" />,
  hand: <path d="M28 52 V22 A6 6 0 0 1 40 22 V46 H42 V12 A6 6 0 0 1 54 12 V46 H56 V16 A6 6 0 0 1 68 16 V50 H70 V28 A6 6 0 0 1 82 28 V62 Q82 94 52 95 Q34 95 26 82 L10 58 A6 6 0 0 1 19 50 L28 60 Z" />,
  court: <><path d="M48 10 H52 V84 H48 Z M26 84 H74 V92 H26 Z M12 20 H88 V26 H12 Z M44 6 H56 V14 H44 Z" /><path d="M6 58 Q18 72 30 58 Z M70 58 Q82 72 94 58 Z" /><path d="M18 26 L8 58 M18 26 L28 58 M82 26 L72 58 M82 26 L92 58" stroke="currentColor" strokeWidth="3" fill="none" /></>,
  tree: <path d="M50 4 C70 4 84 18 82 36 C93 44 90 64 74 68 H56 V95 H44 V68 H26 C10 64 7 44 18 36 C16 18 30 4 50 4 Z" />,
  flower: <><circle cx="50" cy="20" r="14" /><circle cx="68" cy="33" r="14" /><circle cx="61" cy="54" r="14" /><circle cx="39" cy="54" r="14" /><circle cx="32" cy="33" r="14" /><circle cx="50" cy="38" r="8" fill="#000" opacity="0.3" /><path d="M48 60 H52 V96 H48 Z M52 80 Q64 68 74 72 Q66 84 52 84 Z" /></>,
  moon: <path d="M62 8 A42 42 0 1 0 92 66 A34 34 0 1 1 62 8 Z" />,
  // ---- C3.1 (Morni twin lakes) ----
  // the two lakes as lettered badges (the owner's KMZ icon idea: a letter over waves), redrawn as vectors
  lake1: <><text x="50" y="60" textAnchor="middle" fontFamily='"Archivo Black", sans-serif' fontSize="62">1</text>
    <path d="M14 74 Q23 66 32 74 T50 74 T68 74 T86 74 M14 88 Q23 80 32 88 T50 88 T68 88 T86 88" fill="none" stroke="currentColor" strokeWidth="6.5" strokeLinecap="round" /></>,
  lake2: <><text x="50" y="60" textAnchor="middle" fontFamily='"Archivo Black", sans-serif' fontSize="62">2</text>
    <path d="M14 74 Q23 66 32 74 T50 74 T68 74 T86 74 M14 88 Q23 80 32 88 T50 88 T68 88 T86 88" fill="none" stroke="currentColor" strokeWidth="6.5" strokeLinecap="round" /></>,
  mountain: <path d="M2 86 L34 28 L48 52 L64 30 L98 86 Z M34 28 L26 43 L31 40 L35 46 L40 40 Z M64 30 L57 42 L62 39 L66 45 L71 41 Z" fillRule="evenodd" />,
  question: <text x="50" y="88" textAnchor="middle" fontFamily='"Archivo Black", sans-serif' fontSize="96">?</text>,
  boat: <><path d="M6 58 H94 Q88 80 72 82 H28 Q12 80 6 58 Z" /><path d="M30 58 V30 Q50 22 70 30 V58 H62 V36 Q50 31 38 36 V58 Z" />
    <path d="M78 46 L96 92" stroke="currentColor" strokeWidth="5" strokeLinecap="round" /><ellipse cx="93" cy="88" rx="5" ry="8" transform="rotate(-22 93 88)" /></>,
  drop: <path d="M50 4 C50 4 16 46 16 66 A34 34 0 0 0 84 66 C84 46 50 4 50 4 Z M32 64 Q30 78 42 86 Q30 84 27 70 Z" fillRule="evenodd" />,
  eye: <path d="M2 50 Q50 2 98 50 Q50 98 2 50 Z M50 26 A24 24 0 1 0 50.01 26 Z M50 38 A12 12 0 1 1 49.99 38 Z" fillRule="evenodd" />,
  chat: <path d="M10 12 H90 Q96 12 96 18 V64 Q96 70 90 70 H44 L22 90 L26 70 H10 Q4 70 4 64 V18 Q4 12 10 12 Z M28 34 A7 7 0 1 0 28.01 34 Z M50 34 A7 7 0 1 0 50.01 34 Z M72 34 A7 7 0 1 0 72.01 34 Z" fillRule="evenodd" />,
  doc: <path d="M18 4 H62 L84 26 V96 H18 Z M62 4 V26 H84 Z M30 42 H72 V50 H30 Z M30 58 H72 V66 H30 Z M30 74 H58 V82 H30 Z" fillRule="evenodd" />,
  arrowdown: <path d="M40 6 H60 V56 H82 L50 94 L18 56 H40 Z" />,
  // ---- C3.4 (Pheasant Island) ----
  // national flags in their own colours (they ignore the icon colour): France's tricolour; Spain's red-yellow-red without the arms
  flagFR: <g><rect x="4" y="20" width="31" height="60" fill="#0055a4" /><rect x="35" y="20" width="30" height="60" fill="#ffffff" /><rect x="65" y="20" width="31" height="60" fill="#ef4135" />
    <rect x="4" y="20" width="92" height="60" fill="none" stroke="rgba(0,0,0,.25)" strokeWidth="2.5" /></g>,
  flagES: <g><rect x="4" y="20" width="92" height="15" fill="#aa151b" /><rect x="4" y="35" width="92" height="30" fill="#f1bf00" /><rect x="4" y="65" width="92" height="15" fill="#aa151b" />
    <rect x="4" y="20" width="92" height="60" fill="none" stroke="rgba(0,0,0,.25)" strokeWidth="2.5" /></g>,
  crown: <path d="M8 30 L30 52 L50 16 L70 52 L92 30 L84 78 H16 Z M16 84 H84 V94 H16 Z M50 4 A7 7 0 1 0 50.01 4 Z M8 20 A6 6 0 1 0 8.01 20 Z M92 20 A6 6 0 1 0 92.01 20 Z" />,
  ring: <><path d="M50 30 A32 32 0 1 0 50.01 30 Z M50 42 A20 20 0 1 1 49.99 42 Z" fillRule="evenodd" /><path d="M36 6 H64 L72 16 L50 34 L28 16 Z" /></>,
  swords: <><path d="M14 6 L24 4 L76 64 L70 70 Z" /><path d="M86 6 L76 4 L24 64 L30 70 Z" /><path d="M62 66 L78 82 L74 86 L58 70 Z M38 66 L22 82 L26 86 L42 70 Z" />
    <circle cx="80" cy="88" r="7" /><circle cx="20" cy="88" r="7" /></>,
  // ---- C3.5 (Pheasant Island on the footage, for US viewers) ----
  // an American football: a tilted ball with the lace cut out and a stripe near each tip
  football: <path transform="rotate(-35 50 50)" fillRule="evenodd" d="M4 50 C18 16 82 16 96 50 C82 84 18 84 4 50 Z M30 48 H70 V53 H30 Z M37 42 H41 V59 H37 Z M45 42 H49 V59 H45 Z M53 42 H57 V59 H53 Z M61 42 H65 V59 H61 Z M17 33 L21 31 L21 69 L17 67 Z M83 33 L79 31 L79 69 L83 67 Z" />,
  // ---- C3.6 (Chandigarh's drinking-water journey) ----
  // a dam seen from the side: the reservoir against the upright face, the sloped wall, a little water below it
  dam: <><path d="M40 14 H56 L76 92 H40 Z" /><path d="M4 36 Q10 31 16 36 T28 36 T38 36 V92 H4 Z" opacity="0.6" /><path d="M78 86 Q84 81 90 86 T98 86 V92 H78 Z" opacity="0.6" /></>,
  // a pump: the round casing with its eye, the outlet pipe on top, a base
  pump: <><path fillRule="evenodd" d="M40 32 A26 26 0 1 0 40.01 32 Z M40 49 A9 9 0 1 1 39.99 49 Z" /><path d="M40 22 H92 V36 H62 Q56 30 40 32 Z" /><path d="M8 88 H92 V96 H8 Z M24 78 H56 V90 H24 Z" /></>,
  // a water-treatment filter: a funnel with filter layers cut out, a drop coming out of it
  filter: <><path fillRule="evenodd" d="M6 8 H94 L62 46 V66 H38 V46 Z M22 18 H78 L74 23 H26 Z M30 29 H70 L66 34 H34 Z" /><path d="M50 72 C50 72 40 84 40 89 A10 10 0 0 0 60 89 C60 84 50 72 50 72 Z" /></>,
  // a house with a door and two windows
  house: <path fillRule="evenodd" d="M50 6 L96 46 H84 V94 H16 V46 H4 Z M42 64 H58 V94 H42 Z M24 52 H36 V64 H24 Z M64 52 H76 V64 H64 Z" />,
  // a kitchen tap with a drop falling from the spout
  tap: <><path d="M4 26 H14 V50 H4 Z M14 30 H54 Q74 30 74 50 V60 H60 V52 Q60 44 52 44 H14 Z M30 18 H42 V30 H30 Z M20 10 H52 V18 H20 Z" /><path d="M67 68 C67 68 58 80 58 85 A9 9 0 0 0 76 85 C76 80 67 68 67 68 Z" /></>,
  // a tube well: the pump head on its pipe, the ground, the water far below
  well: <><path d="M32 6 H68 V28 H32 Z M68 12 H90 V20 H68 Z M45 28 H55 V80 H45 Z" /><path d="M4 46 H40 V52 H4 Z M60 46 H96 V52 H60 Z" opacity="0.6" />
    <path d="M8 88 Q19 81 30 88 T52 88 T74 88 T96 88" fill="none" stroke="currentColor" strokeWidth="6" strokeLinecap="round" /></>,
  // C3.7: a canal in cross-section (two sloped banks, the water with waves); a bell (updates); a finger that taps
  canal: <><path d="M2 26 H20 L32 74 H68 L80 26 H98 V34 H86 L74 84 H26 L14 34 H2 Z" />
    <path d="M24 48 Q31 42 38 48 T52 48 T66 48 T78 48 L70 72 H30 Z" opacity="0.65" /></>,
  bell: <path fillRule="evenodd" d="M50 4 A7 7 0 0 1 57 11 V15 C71 19 79 31 79 46 V64 L90 77 V82 H10 V77 L21 64 V46 C21 31 29 19 43 15 V11 A7 7 0 0 1 50 4 Z M38 86 H62 A12 12 0 0 1 38 86 Z" />,
  pointer: <path d="M38 10 A9 9 0 0 1 56 10 V46 L58 45 A8 8 0 0 1 70 51 L72 50 A8 8 0 0 1 84 57 L86 56 A8 8 0 0 1 96 63 V80 C96 91 88 98 76 98 H56 C46 98 40 94 34 86 L14 60 A8 8 0 0 1 27 50 L38 62 Z" />,
};
export type IconName = keyof typeof P;
export const ICONS = Object.keys(P) as IconName[];

export const Icon: React.FC<{name: IconName; size: number; color?: string; style?: React.CSSProperties}> = ({name, size, color = '#fff', style}) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{color, fill: 'currentColor', overflow: 'visible', ...style}}>{P[name]}</svg>
);
