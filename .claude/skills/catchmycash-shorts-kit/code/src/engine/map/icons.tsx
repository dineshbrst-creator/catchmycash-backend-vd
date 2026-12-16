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
  moon: <path d="M62 8 A42 42 0 1 0 92 66 A34 34 0 1 1 62 8 Z" />,
};
export type IconName = keyof typeof P;
export const ICONS = Object.keys(P) as IconName[];

export const Icon: React.FC<{name: IconName; size: number; color?: string; style?: React.CSSProperties}> = ({name, size, color = '#fff', style}) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{color, fill: 'currentColor', overflow: 'visible', ...style}}>{P[name]}</svg>
);
