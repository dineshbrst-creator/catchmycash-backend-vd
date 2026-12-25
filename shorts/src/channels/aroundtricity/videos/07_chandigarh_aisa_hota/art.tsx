// The drawn parts of "Chandigarh aisa hota?": the label chip, captions, headline, portrait card, the lines on the real map, the comment bar and the follow card.
// Colour code of the whole reel: GOLD = the curves (plan B, 1950), MINT = the grid (plan A, 1951), CORAL = the business centre, IVORY = words, PETROL behind everything.
import React from 'react';
import {Icon} from '../../../../engine/map/icons';
export const PETROL = '#09272E', DEEP = '#0C343D', SEA = '#14525D', IVORY = '#F9F3DC', MINT = '#5DE1B6', GOLD = '#FFCC51', CORAL = '#FF8766', INK = '#08242B';
export const FONT = 'Poppins, sans-serif', HEAD = '"Archivo Black", Poppins, sans-serif';
export type XY = {x: number; y: number};
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x: number) => { const u = clamp(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const mix = (a: number, b: number, u: number) => a + (b - a) * u;
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
export const settle = (x: number) => { const u = clamp(x); return u >= 1 ? 1 : 1 - Math.exp(-5.2 * u) * Math.cos(6.4 * u) * (1 - u); };   // 0 -> 1 with one soft overshoot
export const swing = (t: number, a = 5) => t < 0 ? 0 : a * Math.exp(-t / 16) * Math.sin(t / 4.2);
const rnd = (i: number, k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
export const full: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1920};
export const Svg: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{...full, overflow: 'visible', ...style}}>{children}</svg>;
export const dOf = (P: XY[], close = false) => 'M' + P.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join('L') + (close ? 'Z' : '');
const GLOW = '0 2px 3px rgba(4,20,24,.65), 0 6px 24px rgba(4,20,24,.60)', SHADOW = '0 14px 30px rgba(0,0,0,.36), 0 3px 7px rgba(0,0,0,.30)';

export const Chip: React.FC<{f: number; list: [number, number, string][]}> = ({f, list}) => { const c = list.find(([a, b]) => f >= a && f < b); if (!c) return null; const k = c[0] === 0 ? 1 : clamp((f - c[0] + 1) / 5);
  return <div style={{position: 'absolute', left: 60, top: 214, opacity: k, background: 'rgba(9,38,46,.88)', color: IVORY, fontFamily: FONT, fontWeight: 600, fontSize: 30, lineHeight: '44px', padding: '7px 24px 6px', borderRadius: 30, whiteSpace: 'nowrap'}}>{c[2]}</div>; };

export const Handle: React.FC<{f: number; a: number; b: number; text: string}> = ({f, a, b, text}) => f < a || f >= b ? null : <div style={{position: 'absolute', right: 60, top: 214, opacity: clamp((f - a + 1) / 5), background: IVORY, color: INK, fontFamily: FONT, fontWeight: 700, fontSize: 32, lineHeight: '44px', padding: '7px 26px 6px', borderRadius: 30, whiteSpace: 'nowrap'}}>{text}</div>;

export type Head = {a: number; b: number; t: string; n?: '1' | '2'; col?: string};
export const Headline: React.FC<{f: number; list: Head[]}> = ({f, list}) => { const h = list.find((q) => f >= q.a && f < q.b); if (!h) return null; const k = settle((f - h.a) / 13), out = ramp(f, h.b - 5, h.b), col = h.col === 'coral' ? CORAL : IVORY;
  return <div style={{position: 'absolute', left: 0, right: 0, top: 292, height: 100, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 24, opacity: clamp((f - h.a + 1) / 4) * (1 - out), transform: `translateY(${(1 - k) * 34}px)`, fontFamily: HEAD, fontSize: 70, lineHeight: '100px', color: col, textShadow: GLOW, whiteSpace: 'nowrap'}}>
    {h.n ? <span style={{width: 84, height: 84, borderRadius: 42, background: col, color: INK, fontSize: 52, lineHeight: '82px', textAlign: 'center', textShadow: 'none', boxShadow: SHADOW, transform: `scale(${k})`}}>{h.n}</span> : null}<span>{h.t}</span></div>; };

export type Word = {w: string; s: number; e: number}; export type Cap = {s: number; e: number; rows: Word[][]};
export const Captions: React.FC<{f: number; data: Cap[]; end: number}> = ({f, data, end}) => {
  const t = f / 30, c = data.find((q) => t >= q.s && t < q.e); if (!c || f >= end) return null; const a = clamp((t - c.s) / 0.1);
  return <div style={{position: 'absolute', left: 0, right: 0, bottom: 1920 - 1642, display: 'flex', justifyContent: 'center', opacity: 0.35 + 0.65 * a, transform: `translateY(${(1 - a) * 10}px)`}}><div style={{background: 'rgba(9,36,44,.90)', borderRadius: 22, padding: '12px 32px 14px', fontFamily: FONT, fontWeight: 700, fontSize: 48, lineHeight: 1.26, color: IVORY, textAlign: 'center', whiteSpace: 'nowrap'}}>
    {c.rows.map((r, i) => <div key={i}>{r.map((w, k) => <span key={k} style={{color: t >= w.s - 0.03 && t < w.e + 0.06 ? GOLD : IVORY, opacity: t >= w.s - 0.03 ? 1 : 0.5}}>{w.w}{k < r.length - 1 ? ' ' : ''}</span>)}</div>)}</div></div>;
};

/** a line on the real map that runs out from the chowk in both directions; u 0..1 */
export const MapLine: React.FC<{P: XY[]; mid: number; u: number; col?: string; w?: number; o?: number}> = ({P, mid, u, col = GOLD, w = 10, o = 1}) => { if (u <= 0 || o <= 0) return null; const n = P.length, a = Math.max(0, Math.round(mid - u * mid)), b = Math.min(n - 1, Math.round(mid + u * (n - 1 - mid))), d = dOf(P.slice(a, b + 1));
  return <g fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={o}><path d={d} stroke="rgba(6,26,31,.50)" strokeWidth={w + 6} /><path d={d} stroke={col} strokeWidth={w} /></g>; };

/** the kit's 1964 portrait: a still card (no pan, no zoom), name above, "PORTRAIT / 1964" below, thin ivory frame */
export const Portrait: React.FC<{f: number; a: number; b: number; src: string}> = ({f, a, b, src}) => f < a || f >= b ? null :
  <div style={{position: 'absolute', left: 290, top: 470, width: 500, background: IVORY, borderRadius: 18, padding: 16, boxSizing: 'border-box', boxShadow: '0 24px 50px rgba(0,0,0,.45)', opacity: clamp((f - a + 1) / 4), fontFamily: FONT, color: PETROL, textAlign: 'center'}}>
    <div style={{fontWeight: 800, fontSize: 42, lineHeight: 1.1, padding: '4px 0 12px', letterSpacing: 0.5}}>LE CORBUSIER</div><img src={src} style={{width: '100%', height: 560, objectFit: 'cover', objectPosition: '50% 22%', display: 'block', borderRadius: 8}} /><div style={{fontWeight: 600, fontSize: 30, color: '#34565C', paddingTop: 12, letterSpacing: 1.5}}>PORTRAIT / 1964</div></div>;

/** "Apna sector bhi batana!": a comment bar, typed; it favours neither plan */
export const CommentBar: React.FC<{f: number; a: number; b: number; text: string}> = ({f, a, b, text}) => { if (f < a || f >= b) return null; const k = settle((f - a) / 13), n = Math.min(text.length, Math.max(0, Math.floor((f - a - 7) / 0.9))), on = Math.floor(f / 8) % 2 === 0;
  return <div style={{position: 'absolute', left: 150, top: 290, width: 780, height: 104, borderRadius: 52, background: IVORY, boxShadow: SHADOW, opacity: clamp((f - a + 1) / 4), transform: `translateY(${(1 - k) * 34}px)`, display: 'flex', alignItems: 'center', padding: '0 18px 0 40px', boxSizing: 'border-box', fontFamily: FONT, fontWeight: 600, fontSize: 44, color: INK, whiteSpace: 'nowrap'}}><span style={{flex: 1}}>{text.slice(0, n)}<span style={{opacity: on ? 1 : 0, color: SEA}}>|</span></span>
    <span style={{width: 72, height: 72, borderRadius: 36, background: SEA, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><svg width={40} height={40} viewBox="0 0 40 40"><path d="M20 34V8M8 19L20 7L32 19" fill="none" stroke={IVORY} strokeWidth={5.5} strokeLinecap="round" strokeLinejoin="round" /></svg></span></div>; };

// ---- the follow card: the same hanging sign as in the last reels, in this reel's colours; golden petals burst out
const Screw: React.FC<{l?: number; r?: number; c: string}> = ({l, r, c}) => <div style={{position: 'absolute', left: l, right: r, top: '50%', marginTop: -6, width: 12, height: 12, borderRadius: 6, background: c, opacity: 0.85, boxShadow: 'inset 0 -2px 2px rgba(0,0,0,.35)'}} />;
const Chain: React.FC<{x: string; y: number; h: number}> = ({x, y, h}) => <div style={{position: 'absolute', left: x, top: y, width: 7, height: h, marginLeft: -3, background: 'repeating-linear-gradient(#F3DFA6 0 11px, #94793A 11px 15px)', borderRadius: 4, boxShadow: '0 0 5px rgba(0,0,0,.4)'}} />;
const Petals: React.FC<{t: number; x: number; y: number}> = ({t, x, y}) => t < 0 ? null : <Svg>{Array.from({length: 54}, (_, i) => { const a = -Math.PI * (0.06 + 0.88 * rnd(i, 1)), v = 17 + 21 * rnd(i, 2), d = 0.955, s = (v * (1 - Math.pow(d, t))) / (1 - d), px = x + (rnd(i, 3) - 0.5) * 420 + Math.cos(a) * s, py = y + Math.sin(a) * s * 1.25 + 0.17 * t * t, k = (0.8 + 0.8 * rnd(i, 6)) * clamp(t / 4), c = ['#FFD84A', '#FFC21F', '#F7A90C'][i % 3];
  return py > 1690 ? null : <g key={i} transform={`translate(${px.toFixed(1)} ${py.toFixed(1)}) rotate(${(rnd(i, 7) * 360 + t * (rnd(i, 8) - 0.5) * 22).toFixed(1)}) scale(${k.toFixed(3)} ${(k * (0.45 + 0.55 * Math.abs(Math.cos(t / 5 + i)))).toFixed(3)})`}><path d="M0 -20C13 -16 17 2 0 20C-17 2 -13 -16 0 -20Z" fill={c} /><path d="M0 -14V14" stroke="#D88A00" strokeWidth={1.8} opacity={0.6} /></g>; })}</Svg>;
export const Follow: React.FC<{f: number; a: number; tap: number; handle: string; lines: [string, string]}> = ({f, a, tap, handle, lines}) => {
  const k1 = settle((f - a) / 20), k2 = settle((f - a - 9) / 18), k3 = settle((f - a - 20) / 16), t = f - tap, on = t >= 0, press = t > -3 && t < 5 ? 1 - 0.09 * Math.sin(((t + 3) / 8) * Math.PI) : 1, pop = on ? 1 + 0.10 * Math.exp(-Math.pow((t - 5) / 3.5, 2)) : 1;
  const fin = smooth((t + 24) / 20), out = smooth((t - 9) / 11), bx = 700, by = 1118, x = bx + (1 - fin) * 320 + out * 260, y = by + (1 - fin) * 420 + out * 380 + (t > -3 && t < 5 ? 12 : 0), ring = on && t < 18 ? t / 18 : -1;
  return <><div style={{position: 'absolute', left: 0, right: 0, top: (k1 - 1) * 1100, height: 1300, transform: `rotate(${swing(f - a - 6, 2.2)}deg)`, transformOrigin: '50% -300px', fontFamily: FONT}}>
    <Chain x="26%" y={-60} h={440} /><Chain x="74%" y={-60} h={440} />
    <div style={{position: 'absolute', left: 90, right: 90, top: 660, height: 300, transform: `translateY(${(k2 - 1) * 210}px) rotate(${swing(f - a - 12, 1.6)}deg)`, transformOrigin: '50% 0'}}><Chain x="20%" y={-40} h={90} /><Chain x="80%" y={-40} h={90} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 40, height: 210, borderRadius: 26, background: IVORY, boxShadow: SHADOW, color: DEEP, textAlign: 'center'}}><div style={{position: 'absolute', inset: 11, borderRadius: 17, border: `5px solid ${SEA}`}} /><Screw l={28} c={SEA} /><Screw r={28} c={SEA} />
        <div style={{fontWeight: 800, fontSize: 58, lineHeight: '66px', paddingTop: 40, whiteSpace: 'nowrap'}}>{lines[0]}</div><div style={{fontWeight: 600, fontSize: 42, lineHeight: '56px', whiteSpace: 'nowrap'}}>{lines[1]}</div></div></div>
    <div style={{position: 'absolute', left: 60, right: 60, top: 370, height: 310, borderRadius: 34, background: SEA, boxShadow: SHADOW, color: IVORY, textAlign: 'center'}}><div style={{position: 'absolute', inset: 14, borderRadius: 22, border: `6px solid ${IVORY}`}} /><Screw l={36} c={IVORY} /><Screw r={36} c={IVORY} />
      <svg width={150} height={150} viewBox="-75 -75 150 150" style={{position: 'absolute', left: '50%', top: -78, marginLeft: -75, overflow: 'visible', filter: 'drop-shadow(0 8px 12px rgba(0,0,0,.4))'}}><circle r={72} fill={GOLD} stroke={IVORY} strokeWidth={7} /><path d="M-30 -34L20 -34C34 -26 46 -2 44 18C30 36 -8 46 -34 36C-38 12 -36 -12 -30 -34Z" fill="none" stroke={SEA} strokeWidth={7} strokeLinejoin="round" /><path d="M-13 -34C-14 -8 -14 16 -12 42M6 -34C14 -10 16 12 14 36M-36 -10C-14 -8 14 -10 36 -14M-36 14C-12 18 20 14 44 8" fill="none" stroke={SEA} strokeWidth={4.5} strokeLinecap="round" /></svg>
      <div style={{fontWeight: 800, fontSize: 104, lineHeight: '120px', paddingTop: 96, whiteSpace: 'nowrap', letterSpacing: -1.5}}>{handle}</div></div></div>
    <div style={{position: 'absolute', left: 150, top: 1010, width: 780, height: 160, borderRadius: 80, transform: `scale(${k3 * press * pop})`, opacity: clamp(k3 * 2), background: on ? IVORY : GOLD, border: `7px solid ${on ? SEA : IVORY}`, boxSizing: 'border-box', boxShadow: SHADOW, fontFamily: FONT, fontWeight: 800, fontSize: 70, lineHeight: '146px', textAlign: 'center', whiteSpace: 'nowrap', color: on ? SEA : INK}}>{on ? 'FOLLOWING ✓' : '+ FOLLOW KARO'}</div>
    <Petals t={t} x={540} y={1070} />
    {ring >= 0 ? <div style={{position: 'absolute', left: bx - 90, top: by - 90, width: 180, height: 180, borderRadius: 90, border: `8px solid ${IVORY}`, boxSizing: 'border-box', transform: `scale(${0.4 + 1.5 * smooth(ring)})`, opacity: 1 - ring}} /> : null}
    {fin > 0 && out < 1 ? <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-30%,-8%)', opacity: fin * (1 - out)}}><Icon name="pointer" size={180} color="#fff" style={{filter: 'drop-shadow(0 8px 12px rgba(0,0,0,.6))'}} /></div> : null}</>;
};
