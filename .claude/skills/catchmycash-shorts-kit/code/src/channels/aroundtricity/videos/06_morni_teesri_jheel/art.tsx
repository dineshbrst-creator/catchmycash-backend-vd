// The drawn parts of "Morni Hills ki teesri jheel": water-drop rings, the three lake slots, the name that fills in letter by letter, the ridge line, brackets, tags, the follow card.
// Palette (the brief): deep teal shadows, olive and ochre, warm off-white, one amber highlight. No stock icons, no stickers.
import React from 'react';
import {Icon} from '../../../../engine/map/icons';
import type {LonLat} from '../../../../engine/map/geo';
import {BADA, CHHOTA, SHERLA} from './places';
export const NIGHT = '#081F21', DEEP = '#0D2F31', TEAL = '#14494A', CREAM = '#F6ECD8', AMBER = '#F2B134', INK = '#10211F', WATER = '#8FC7B0';
export const FONT = 'Poppins, sans-serif', HEAD = '"Archivo Black", Poppins, sans-serif';
export type XY = {x: number; y: number};
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x: number) => { const u = clamp(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const mix = (a: number, b: number, u: number) => a + (b - a) * u;
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
export const settle = (x: number) => { const u = clamp(x); return u >= 1 ? 1 : 1 - Math.exp(-5.2 * u) * Math.cos(6.4 * u) * (1 - u); };   // 0 -> 1 with one soft overshoot
export const swing = (t: number, a = 5) => t < 0 ? 0 : a * Math.exp(-t / 16) * Math.sin(t / 4.2);                                          // degrees, dies out
const rnd = (i: number, k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
export const full: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1920};
export const Svg: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{...full, overflow: 'visible', ...style}}>{children}</svg>;
export const dOf = (P: XY[], close = false) => 'M' + P.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join('L') + (close ? 'Z' : '');
const GLOW = '0 2px 3px rgba(4,18,20,.65), 0 6px 22px rgba(4,18,20,.55)';

// shade behind words, never over the attribution (the map's logo starts at y 1735)
export const TopShade: React.FC<{o: number; h?: number; k?: number}> = ({o, h = 640, k = 0.78}) => o <= 0 ? null : <div style={{...full, height: h, opacity: o, background: `linear-gradient(rgba(8,31,33,${k}) 0%, rgba(8,31,33,${k * 0.86}) 42%, rgba(8,31,33,0) 100%)`}} />;
export const Vignette: React.FC<{o?: number}> = ({o = 1}) => <div style={{...full, opacity: o, background: 'radial-gradient(ellipse 78% 62% at 50% 47%, rgba(8,31,33,0) 62%, rgba(8,31,33,.42) 100%)'}} />;

// ---- a ring around a lake: it draws itself where a water drop lands, and two ripples run out
export const DropRing: React.FC<{c: XY; r: number; t: number; w?: number; o?: number; col?: string; far?: number}> = ({c, r, t, w = 6, o = 1, col = AMBER, far = 0.42}) => t < 0 || o <= 0 ? null : <g opacity={o}>
  {[0, 6].map((d) => { const u = clamp((t - d) / 26); return u <= 0 || u >= 1 ? null : <circle key={d} cx={c.x} cy={c.y} r={r * (0.92 + far * u)} fill="none" stroke={CREAM} strokeWidth={w * 0.55 * (1 - u) + 0.6} opacity={0.85 * (1 - u)} />; })}
  <circle cx={c.x} cy={c.y} r={r} fill="none" stroke="rgba(6,24,26,.55)" strokeWidth={w + 5} pathLength={1} strokeDasharray={`${ramp(t, 0, 15)} 1.2`} transform={`rotate(-90 ${c.x} ${c.y})`} />
  <circle cx={c.x} cy={c.y} r={r} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" pathLength={1} strokeDasharray={`${ramp(t, 0, 15)} 1.2`} transform={`rotate(-90 ${c.x} ${c.y})`} /></g>;

// ---- the lakes' own outlines as small pictures (each one scaled to fill its slot, so they are not to scale with each other)
const shape = (P: LonLat[]) => { const k = Math.cos((30.66 * Math.PI) / 180), X = P.map((p) => p[0] * k), Y = P.map((p) => -p[1]), x0 = (Math.min(...X) + Math.max(...X)) / 2, y0 = (Math.min(...Y) + Math.max(...Y)) / 2, r = Math.max(...P.map((_, i) => Math.hypot(X[i] - x0, Y[i] - y0))); return P.map((_, i) => ({x: (X[i] - x0) / r, y: (Y[i] - y0) / r})); };
export const LAKES = [shape(BADA as LonLat[]), shape(CHHOTA as LonLat[]), shape(SHERLA)];
/** three slots: the two known lakes fill up, the third stays a question. on = [bada, chhota, ?] each 0..1 */
export const Slots: React.FC<{x: number; y: number; r: number; gap: number; on: [number, number, number]; k: number; f: number; third?: 'q' | 'lake'}> = ({x, y, r, gap, on, k, f, third = 'q'}) => k <= 0 ? null : <Svg>{[0, 1, 2].map((i) => {
  const c = {x: x + (i - 1) * gap, y}, u = on[i], s = settle(clamp(k * 1.5 - i * 0.18)), q = i === 2 && third === 'q', pop = 1 + 0.16 * Math.sin(Math.PI * clamp(u)) ;
  return <g key={i} transform={`translate(${c.x} ${c.y}) scale(${s * pop})`} opacity={clamp(k * 2)}>
    <circle r={r} fill={q ? mixCol(u) : `rgba(10,40,42,${0.62 + 0.2 * u})`} stroke={u > 0.02 ? AMBER : CREAM} strokeWidth={r * 0.10} strokeDasharray={u > 0.02 ? undefined : `${r * 0.34} ${r * 0.26}`} strokeDashoffset={-f * 0.5} strokeLinecap="round" />
    {q ? <text y={r * 0.42} textAnchor="middle" fontFamily={HEAD} fontSize={r * 1.22} fill={u > 0.5 ? INK : CREAM}>?</text>
      : <g><clipPath id={`lk${i}-${Math.round(x)}`}><rect x={-r} y={r * (1 - 2 * u)} width={2 * r} height={2 * r} /></clipPath><path d={dOf(LAKES[i].map((p) => ({x: p.x * r * 0.68, y: p.y * r * 0.68})), true)} fill="none" stroke={CREAM} strokeOpacity={0.5} strokeWidth={2.4} strokeLinejoin="round" /><path clipPath={`url(#lk${i}-${Math.round(x)})`} d={dOf(LAKES[i].map((p) => ({x: p.x * r * 0.68, y: p.y * r * 0.68})), true)} fill={WATER} stroke={CREAM} strokeWidth={2.4} strokeLinejoin="round" /></g>}</g>; })}</Svg>;
const mixCol = (u: number) => `rgba(${Math.round(mix(10, 242, u))},${Math.round(mix(40, 177, u))},${Math.round(mix(42, 52, u))},${mix(0.62, 1, u)})`;

// ---- words
export const Words: React.FC<{x: number; y: number; size: number; children: React.ReactNode; anchor?: 'l' | 'c' | 'r'; col?: string; o?: number; font?: string; weight?: number; track?: number; s?: number; shadow?: string}> = ({x, y, size, children, anchor = 'c', col = CREAM, o = 1, font = HEAD, weight = 400, track = 0, s = 1, shadow = GLOW}) => o <= 0 ? null :
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(${anchor === 'c' ? '-50%' : anchor === 'r' ? '-100%' : '0'},-50%) scale(${s})`, transformOrigin: anchor === 'l' ? '0 50%' : anchor === 'r' ? '100% 50%' : '50% 50%', fontFamily: font, fontWeight: weight, fontSize: size, lineHeight: 1, letterSpacing: track, color: col, opacity: o, whiteSpace: 'nowrap', textShadow: shadow}}>{children}</div>;
export const Tag: React.FC<{x: number; y: number; o?: number; size?: number; children: React.ReactNode; anchor?: 'l' | 'c'; amber?: boolean}> = ({x, y, o = 1, size = 27, children, anchor = 'l', amber}) => o <= 0 ? null :
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(${anchor === 'c' ? '-50%' : '0'},-50%)`, opacity: o, whiteSpace: 'nowrap', fontFamily: FONT, fontWeight: 600, fontSize: size, lineHeight: 1.2, color: amber ? INK : CREAM, background: amber ? AMBER : 'rgba(9,38,40,.86)', padding: `${size * 0.28}px ${size * 0.72}px`, borderRadius: size}}>{children}</div>;

// the lake's name as ten empty places (6 + 4). dash = 0..1 the places appear; fill = how many letters are in
const ADV: Record<string, number> = {S: 0.722, H: 0.833, E: 0.722, R: 0.778, L: 0.667, A: 0.778, T: 0.722}, NAME = ['SHERLA', 'TAAL'];
export const NameRow: React.FC<{y: number; size: number; dash: number; fill: (i: number) => number; f: number; o?: number}> = ({y, size, dash, fill, f, o = 1}) => {
  const gap = size * 0.075, space = size * 0.40, cells: {ch: string; x: number; w: number; i: number}[] = []; let x = 0, i = 0;
  NAME.forEach((w, k) => { [...w].forEach((ch) => { const a = ADV[ch] * size; cells.push({ch, x, w: a, i: i++}); x += a + gap; }); if (!k) x += space - gap; });
  const L = 540 - (x - gap) / 2;
  return o <= 0 ? null : <div style={{position: 'absolute', left: 0, top: y, opacity: o}}>{cells.map((c) => { const d = settle(clamp(dash * 2.2 - c.i * 0.11)), u = fill(c.i), s = settle(u), wob = u <= 0 ? 5 * Math.sin(f / 9 + c.i * 0.7) : 0; return <React.Fragment key={c.i}>
    <div style={{position: 'absolute', left: L + c.x + c.w * 0.06, top: size * 0.44 + wob * 0.5, width: c.w * 0.88 * d, height: size * 0.075, borderRadius: 6, background: u > 0 ? AMBER : CREAM, opacity: 0.95 * (1 - ramp(u, 0.6, 1.0)), boxShadow: '0 2px 8px rgba(4,18,20,.6)'}} />
    {u > 0 ? <div style={{position: 'absolute', left: L + c.x, top: -size * 0.62, width: c.w, textAlign: 'center', fontFamily: HEAD, fontSize: size, lineHeight: 1.1, color: CREAM, textShadow: GLOW, opacity: clamp(u * 4), transform: `translateY(${(1 - s) * -size * 0.55}px) scale(${mix(1.25, 1, s)})`}}>{c.ch}</div> : null}</React.Fragment>; })}</div>;
};

// a small plate for the year of the reconstruction
export const YearPlate: React.FC<{x: number; y: number; k: number; year: string; line: string; o?: number}> = ({x, y, k, year, line, o = 1}) => k <= 0 || o <= 0 ? null :
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${mix(0.86, 1, k)})`, opacity: clamp(k * 2.4) * o, background: 'rgba(9,38,40,.88)', borderRadius: 22, padding: '16px 38px 18px', display: 'flex', alignItems: 'center', gap: 24, whiteSpace: 'nowrap', boxShadow: '0 12px 30px rgba(4,18,20,.35)'}}>
    <span style={{fontFamily: HEAD, fontSize: 76, lineHeight: 1, color: CREAM}}>{year}</span><span style={{width: 13, height: 13, borderRadius: 7, background: AMBER}} /><span style={{fontFamily: FONT, fontWeight: 600, fontSize: 42, lineHeight: 1, color: CREAM}}>{line}</span></div>;

// a flowing line through a few points: the kinks are averaged out, the ends stay, then a curve through the rest
export const flowing = (P: XY[], k = 7): XY[] => { let Q = P; for (let j = 0; j < 2; j++) Q = Q.map((p, i) => (i === 0 || i === Q.length - 1 ? p : {x: (Q[i - 1].x + 2 * p.x + Q[i + 1].x) / 4, y: (Q[i - 1].y + 2 * p.y + Q[i + 1].y) / 4})); const at = (i: number) => Q[Math.max(0, Math.min(Q.length - 1, i))], cr = (a: number, b: number, c: number, d: number, t: number) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t), out: XY[] = [];
  for (let i = 0; i < Q.length - 1; i++) for (let j = 0; j < k; j++) { const t = j / k; out.push({x: cr(at(i - 1).x, at(i).x, at(i + 1).x, at(i + 2).x, t), y: cr(at(i - 1).y, at(i).y, at(i + 1).y, at(i + 2).y, t)}); } return [...out, Q[Q.length - 1]]; };
export const Arrow: React.FC<{P: XY[]; u: number; col?: string; w?: number; head?: number; o?: number; dash?: string; off?: number}> = ({P, u, col = CREAM, w = 7, head = 24, o = 1, dash, off = 0}) => {
  if (u <= 0 || o <= 0) return null; const n = P.length - 1, q = clamp(u) * n, i = Math.min(n - 1, Math.floor(q)), e = {x: mix(P[i].x, P[i + 1].x, q - i), y: mix(P[i].y, P[i + 1].y, q - i)}, Q = [...P.slice(0, i + 1), e], b = Q[Math.max(0, Q.length - (n > 12 ? 8 : 3))], a = Math.atan2(e.y - b.y, e.x - b.x), h = head * clamp(u * 3), tip = (s: number) => `${(e.x - h * Math.cos(a - s * 0.62)).toFixed(1)} ${(e.y - h * Math.sin(a - s * 0.62)).toFixed(1)}`;
  return <g opacity={o} fill="none" strokeLinecap="round" strokeLinejoin="round">{([['rgba(6,24,26,.55)', w + 6], [col, w]] as [string, number][]).map(([c, k], j) => <g key={j} stroke={c} strokeWidth={k}><path d={dOf(Q)} strokeDasharray={dash} strokeDashoffset={off} /><path d={`M${tip(1)}L${e.x.toFixed(1)} ${e.y.toFixed(1)}L${tip(-1)}`} /></g>)}</g>;
};

// ---- captions: two lines at most, the spoken word in amber
type Cap = {s: number; e: number; rows: {w: string; s: number; e: number}[][]};
export const Captions: React.FC<{f: number; data: Cap[]; end: number}> = ({f, data, end}) => {
  const t = f / 30, c = data.find((q) => t >= q.s && t < q.e); if (!c || f >= end) return null; const a = clamp((t - c.s) / 0.1);
  return <div style={{position: 'absolute', left: 0, right: 0, bottom: 1920 - 1642, display: 'flex', justifyContent: 'center', opacity: 0.35 + 0.65 * a, transform: `translateY(${(1 - a) * 10}px)`}}><div style={{background: 'rgba(9,36,38,.90)', borderRadius: 22, padding: '12px 32px 14px', fontFamily: FONT, fontWeight: 700, fontSize: 48, lineHeight: 1.26, color: CREAM, textAlign: 'center', whiteSpace: 'nowrap'}}>
    {c.rows.map((r, i) => <div key={i}>{r.map((w, k) => <span key={k} style={{color: t >= w.s - 0.03 && t < w.e + 0.06 ? AMBER : CREAM, opacity: t >= w.s - 0.03 ? 1 : 0.5}}>{w.w}{k < r.length - 1 ? ' ' : ''}</span>)}</div>)}</div></div>;
};

// ---- the follow card: the same sign as in the last reel (chains, handle, button, tap), in this reel's colours; water drops burst out instead of petals
const SHADOW = '0 14px 30px rgba(0,0,0,.36), 0 3px 7px rgba(0,0,0,.30)';
const Screw: React.FC<{l?: number; r?: number; c: string}> = ({l, r, c}) => <div style={{position: 'absolute', left: l, right: r, top: '50%', marginTop: -6, width: 12, height: 12, borderRadius: 6, background: c, opacity: 0.85, boxShadow: 'inset 0 -2px 2px rgba(0,0,0,.35)'}} />;
const Chain: React.FC<{x: string; y: number; h: number}> = ({x, y, h}) => <div style={{position: 'absolute', left: x, top: y, width: 7, height: h, marginLeft: -3, background: 'repeating-linear-gradient(#E9D9B4 0 11px, #8C7A52 11px 15px)', borderRadius: 4, boxShadow: '0 0 5px rgba(0,0,0,.4)'}} />;
const DROP = 'M0 -24C7 -10 15 -1 15 9A15 15 0 0 1 -15 9C-15 -1 -7 -10 0 -24Z';
const Drops: React.FC<{t: number; x: number; y: number}> = ({t, x, y}) => t < 0 ? null : <Svg>{Array.from({length: 46}, (_, i) => { const a = -Math.PI * (0.06 + 0.88 * rnd(i, 1)), v = 17 + 21 * rnd(i, 2), d = 0.955, s = (v * (1 - Math.pow(d, t))) / (1 - d), px = x + (rnd(i, 3) - 0.5) * 420 + Math.cos(a) * s, py = y + Math.sin(a) * s * 1.25 + 0.17 * t * t, vx = Math.cos(a) * v * Math.pow(d, t), vy = Math.sin(a) * v * 1.25 * Math.pow(d, t) + 0.34 * t, k = (0.7 + 0.75 * rnd(i, 6)) * clamp(t / 4);
  return py > 1690 ? null : <g key={i} transform={`translate(${px.toFixed(1)} ${py.toFixed(1)}) rotate(${((Math.atan2(vy, vx) * 180) / Math.PI - 90).toFixed(1)}) scale(${k.toFixed(3)})`}><path d={DROP} fill={i % 4 === 0 ? AMBER : i % 2 ? '#7CC4B4' : '#CDE9DF'} /><path d="M-7 8A7 7 0 0 0 0 16" fill="none" stroke="#fff" strokeWidth={3} strokeLinecap="round" opacity={0.75} /></g>; })}</Svg>;
export const Follow: React.FC<{f: number; a: number; tap: number; handle: string; lines: [string, string]}> = ({f, a, tap, handle, lines}) => {
  const k1 = settle((f - a) / 20), k2 = settle((f - a - 9) / 18), k3 = settle((f - a - 20) / 16), t = f - tap, on = t >= 0, press = t > -3 && t < 5 ? 1 - 0.09 * Math.sin(((t + 3) / 8) * Math.PI) : 1, pop = on ? 1 + 0.10 * Math.exp(-Math.pow((t - 5) / 3.5, 2)) : 1;
  const fin = smooth((t + 24) / 20), out = smooth((t - 9) / 11), bx = 700, by = 1118, x = bx + (1 - fin) * 320 + out * 260, y = by + (1 - fin) * 420 + out * 380 + (t > -3 && t < 5 ? 12 : 0), ring = on && t < 18 ? t / 18 : -1;
  return <><div style={{position: 'absolute', left: 0, right: 0, top: (k1 - 1) * 1100, height: 1300, transform: `rotate(${swing(f - a - 6, 2.2)}deg)`, transformOrigin: '50% -300px', fontFamily: FONT}}>
    <Chain x="26%" y={-60} h={440} /><Chain x="74%" y={-60} h={440} />
    <div style={{position: 'absolute', left: 90, right: 90, top: 660, height: 300, transform: `translateY(${(k2 - 1) * 210}px) rotate(${swing(f - a - 12, 1.6)}deg)`, transformOrigin: '50% 0'}}><Chain x="20%" y={-40} h={90} /><Chain x="80%" y={-40} h={90} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 40, height: 210, borderRadius: 26, background: CREAM, boxShadow: SHADOW, color: DEEP, textAlign: 'center'}}><div style={{position: 'absolute', inset: 11, borderRadius: 17, border: `5px solid ${TEAL}`}} /><Screw l={28} c={TEAL} /><Screw r={28} c={TEAL} />
        <div style={{fontWeight: 800, fontSize: 58, lineHeight: '66px', paddingTop: 40, whiteSpace: 'nowrap'}}>{lines[0]}</div><div style={{fontWeight: 600, fontSize: 42, lineHeight: '56px', whiteSpace: 'nowrap'}}>{lines[1]}</div></div></div>
    <div style={{position: 'absolute', left: 60, right: 60, top: 370, height: 310, borderRadius: 34, background: TEAL, boxShadow: SHADOW, color: CREAM, textAlign: 'center'}}><div style={{position: 'absolute', inset: 14, borderRadius: 22, border: `6px solid ${CREAM}`}} /><Screw l={36} c={CREAM} /><Screw r={36} c={CREAM} />
      <svg width={150} height={150} viewBox="-75 -75 150 150" style={{position: 'absolute', left: '50%', top: -78, marginLeft: -75, overflow: 'visible', filter: 'drop-shadow(0 8px 12px rgba(0,0,0,.4))'}}><circle r={72} fill={AMBER} stroke={CREAM} strokeWidth={7} /><g transform="translate(0 -14) scale(1.35)"><path d={DROP} fill={TEAL} /></g>{[30, 46].map((r, i) => <ellipse key={i} cx={0} cy={30} rx={r} ry={r * 0.3} fill="none" stroke={TEAL} strokeWidth={5} opacity={1 - i * 0.35} />)}</svg>
      <div style={{fontWeight: 800, fontSize: 104, lineHeight: '120px', paddingTop: 96, whiteSpace: 'nowrap', letterSpacing: -1.5}}>{handle}</div></div></div>
    <div style={{position: 'absolute', left: 150, top: 1010, width: 780, height: 160, borderRadius: 80, transform: `scale(${k3 * press * pop})`, opacity: clamp(k3 * 2), background: on ? CREAM : AMBER, border: `7px solid ${on ? TEAL : CREAM}`, boxSizing: 'border-box', boxShadow: SHADOW, fontFamily: FONT, fontWeight: 800, fontSize: 70, lineHeight: '146px', textAlign: 'center', whiteSpace: 'nowrap', color: on ? TEAL : INK}}>{on ? 'FOLLOWING \u2713' : '+ FOLLOW KARO'}</div>
    <Drops t={t} x={540} y={1070} />
    {ring >= 0 ? <div style={{position: 'absolute', left: bx - 90, top: by - 90, width: 180, height: 180, borderRadius: 90, border: `8px solid ${CREAM}`, boxSizing: 'border-box', transform: `scale(${0.4 + 1.5 * smooth(ring)})`, opacity: 1 - ring}} /> : null}
    {fin > 0 && out < 1 ? <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-30%,-8%)', opacity: fin * (1 - out)}}><Icon name="pointer" size={180} color="#fff" style={{filter: 'drop-shadow(0 8px 12px rgba(0,0,0,.6))'}} /></div> : null}</>;
};
