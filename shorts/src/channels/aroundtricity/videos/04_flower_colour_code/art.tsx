// The reel's own drawn elements: the sector sign plate, the two botanical symbols and the paper badge. No stock icons.
import React from 'react';
export const CREAM = '#F6EFE2', INK = '#23262B', GOLD = '#F2B705', PINK = '#EC4D86', LEAF = '#5E7F3A';
export const FONT = 'Poppins, sans-serif';
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x: number) => { const u = clamp(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const mix = (a: number, b: number, u: number) => a + (b - a) * u;
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
// a small settle: 0 -> 1 with one soft overshoot
export const settle = (x: number) => { const u = clamp(x); return u >= 1 ? 1 : 1 - Math.exp(-5.2 * u) * Math.cos(6.4 * u) * (1 - u); };
const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
export const blend = (a: string, b: string, u: number) => { const A = hex(a), B = hex(b); return `rgb(${A.map((x, i) => Math.round(mix(x, B[i], clamp(u)))).join(',')})`; };

// A small enamel sector plate, 250 x 196 before scaling, centred on (x, y). `u` colours it (0 cream .. 1 colour).
export const Plate: React.FC<{n: string; x: number; y: number; s?: number; rot?: number; u?: number; col?: string; o?: number; label?: string}> = ({n, x, y, s = 1, rot = 0, u = 0, col = GOLD, o = 1, label = 'SECTOR'}) =>
  <div style={{position: 'absolute', left: x - 125, top: y - 98, width: 250, height: 196, transform: `scale(${s}) rotate(${rot}deg)`, opacity: o, borderRadius: 22, background: blend(CREAM, col, u), boxShadow: '0 16px 34px rgba(0,0,0,.42), 0 3px 6px rgba(0,0,0,.35)', fontFamily: FONT, color: INK, textAlign: 'center'}}>
    <div style={{position: 'absolute', inset: 9, borderRadius: 15, border: `5px solid ${INK}`}} />
    {[26, 224].map((l) => <div key={l} style={{position: 'absolute', left: l - 6, top: 92, width: 12, height: 12, borderRadius: 6, background: INK, opacity: 0.75}} />)}
    <div style={{position: 'absolute', left: 0, right: 0, top: 23, fontWeight: 700, fontSize: 24, letterSpacing: 6, paddingLeft: 6}}>{label}</div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 36, fontWeight: 800, fontSize: 118, lineHeight: '148px', letterSpacing: -3}}>{n}</div>
  </div>;

// ---- hand-drawn symbols in a 200 x 200 box: `d` draws the pencil line (0..1), the colour washes in behind it
const seg = (d: number, a: number, b: number) => clamp((d - a) / (b - a));
const Ink: React.FC<{p: string; u: number; w?: number; c?: string}> = ({p, u, w = 5, c = INK}) => u <= 0 ? null :
  <path d={p} pathLength={1} strokeDasharray={`${u} 1.2`} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" />;
// five loose petals around (x, y)
const petals = (x: number, y: number, r: number, rot: number, fat = 0.62) => Array.from({length: 5}, (_, i) => {
  const a = rot + (i * 2 * Math.PI) / 5, ux = Math.cos(a), uy = Math.sin(a), px = -uy, py = ux, j = 1 + 0.10 * Math.sin(i * 2.3 + rot * 5), R = r * j, w = r * fat;
  const P = (l: number, s: number) => `${(x + ux * l + px * s).toFixed(1)} ${(y + uy * l + py * s).toFixed(1)}`;
  return `M${P(r * 0.12, 0)}C${P(r * 0.3, -w)} ${P(R * 0.95, -w * 0.95)} ${P(R, -w * 0.1)}C${P(R * 0.98, w * 0.9)} ${P(r * 0.35, w)} ${P(r * 0.12, 0)}`;
});
// Amaltas: one hanging bunch, open flowers above and round buds towards the tip
const BUNCH: [number, number, number, number][] = [[72, 48, 23, 0.3], [122, 52, 24, 1.1], [92, 82, 25, 2.0], [134, 92, 21, 0.8], [66, 98, 20, 1.6], [104, 120, 20, 0.1]];
const BUDS: [number, number, number][] = [[84, 142, 8.5], [118, 148, 8], [98, 162, 7], [108, 178, 5.5]];
export const Amaltas: React.FC<{d: number; col?: string}> = ({d, col = GOLD}) => <g>
  <Ink p="M58 14C80 10 104 14 104 36C104 70 92 104 101 140C104 156 106 168 108 184" u={seg(d, 0, 0.3)} w={4.5} c={LEAF} />
  <Ink p="M62 14C48 6 34 10 24 22C40 28 54 26 62 14" u={seg(d, 0.05, 0.25)} w={4.5} c={LEAF} /><Ink p="M108 26C124 8 142 8 156 16C146 32 126 36 108 26" u={seg(d, 0.1, 0.3)} w={4.5} c={LEAF} />
  {BUNCH.map(([x, y, r, a], i) => { const u = seg(d, 0.18 + i * 0.09, 0.44 + i * 0.09); return u <= 0 ? null : <g key={i}>{petals(x, y, r, a).map((p, k) => <g key={k}><path d={p} fill={col} opacity={smooth(u * 1.3 - 0.2)} /><Ink p={p} u={u} w={2.6} /></g>)}<circle cx={x} cy={y} r={3.4 * u} fill="#9A5A00" /></g>; })}
  {BUDS.map(([x, y, r], i) => { const u = seg(d, 0.68 + i * 0.05, 0.84 + i * 0.05); return <ellipse key={i} cx={x} cy={y} rx={r * u} ry={r * 1.25 * u} fill={col} stroke={INK} strokeWidth={2.6 * u} />; })}
</g>;
// Pink Cassia: three open flowers sitting along a branch, with long stamens
const BLOOMS: [number, number, number, number][] = [[62, 76, 36, 0.2], [134, 66, 34, 1.0], [104, 122, 39, 0.55]];
export const Cassia: React.FC<{d: number; col?: string}> = ({d, col = PINK}) => <g>
  <Ink p="M12 148C48 132 66 116 98 98C126 84 158 48 190 40" u={seg(d, 0, 0.25)} w={8} c="#6B5648" />
  <Ink p="M150 100C168 96 182 104 190 120C172 126 156 118 150 100" u={seg(d, 0.1, 0.3)} w={4.5} c={LEAF} /><Ink p="M40 128C30 146 32 162 44 176C56 160 54 142 40 128" u={seg(d, 0.12, 0.32)} w={4.5} c={LEAF} />
  {BLOOMS.map(([x, y, r, a], i) => { const u = seg(d, 0.2 + i * 0.17, 0.62 + i * 0.17); return u <= 0 ? null : <g key={i}>{petals(x, y, r, a, 0.66).map((p, k) => <g key={k}><path d={p} fill={k % 2 ? col : blend(col, '#ffffff', 0.45)} opacity={smooth(u * 1.3 - 0.2)} /><Ink p={p} u={u} w={3} /></g>)}
    {[-0.5, 0, 0.5].map((q, k) => <Ink key={k} p={`M${x} ${y}q${10 * Math.cos(a + q)} ${14 * Math.sin(a + q) - 8} ${r * 0.62 * Math.cos(a + q)} ${r * 0.62 * Math.sin(a + q)}`} u={seg(u, 0.6, 1)} w={3.2} c="#E89A00" />)}</g>; })}
</g>;
// the symbol on a round of cream paper
export const Badge: React.FC<{x: number; y: number; r?: number; s?: number; o?: number; children: React.ReactNode; dashed?: boolean}> = ({x, y, r = 88, s = 1, o = 1, children, dashed}) =>
  <svg width={r * 2 + 40} height={r * 2 + 40} viewBox={`${-r - 20} ${-r - 20} ${r * 2 + 40} ${r * 2 + 40}`} style={{position: 'absolute', left: x - r - 20, top: y - r - 20, transform: `scale(${s})`, opacity: o, overflow: 'visible', filter: 'drop-shadow(0 12px 18px rgba(0,0,0,.38))'}}>
    <circle r={r} fill={CREAM} />{dashed ? <circle r={r - 9} fill="none" stroke={INK} strokeWidth={4} strokeDasharray="13 11" /> : null}
    <g transform={`scale(${(r * 0.86) / 100}) translate(-100 -98)`}>{children}</g></svg>;
export const Tag: React.FC<{x: number; y: number; o?: number; size?: number; children: React.ReactNode; dark?: boolean; anchor?: 'l' | 'c'}> = ({x, y, o = 1, size = 30, children, dark, anchor = 'c'}) =>
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(${anchor === 'c' ? '-50%' : '0'},-50%)`, opacity: o, whiteSpace: 'nowrap', fontFamily: FONT, fontWeight: 600, fontSize: size, lineHeight: 1.2, color: dark ? CREAM : INK, background: dark ? 'rgba(35,38,43,.88)' : 'rgba(246,239,226,.95)', padding: `${size * 0.3}px ${size * 0.72}px`, borderRadius: size, boxShadow: '0 6px 16px rgba(0,0,0,.22)'}}>{children}</div>;
