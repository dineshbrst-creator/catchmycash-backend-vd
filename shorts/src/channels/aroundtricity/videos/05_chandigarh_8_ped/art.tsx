// The drawn parts of the reel: enamel street signs that hang and turn, planted signs for the maps, captions, small tags. No stock icons.
import React from 'react';
export const GREEN = '#1D4A38', DEEP = '#12352A', CREAM = '#F6EDD9', GOLD = '#EDB02C', INK = '#1C2622', ROSE = '#F08FB0', FONT = 'Poppins, sans-serif';
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x: number) => { const u = clamp(x); return u * u * u * (u * (u * 6 - 15) + 10); };
export const mix = (a: number, b: number, u: number) => a + (b - a) * u;
export const ramp = (f: number, a: number, b: number) => smooth((f - a) / (b - a));
export const settle = (x: number) => { const u = clamp(x); return u >= 1 ? 1 : 1 - Math.exp(-5.2 * u) * Math.cos(6.4 * u) * (1 - u); };   // 0 -> 1 with one soft overshoot
export const swing = (t: number, a = 5) => t < 0 ? 0 : a * Math.exp(-t / 16) * Math.sin(t / 4.2);                                          // degrees, dies out
const SHADOW = '0 14px 30px rgba(0,0,0,.36), 0 3px 7px rgba(0,0,0,.30)';
const Screw: React.FC<{l?: number; r?: number; c: string}> = ({l, r, c}) => <div style={{position: 'absolute', left: l, right: r, top: '50%', marginTop: -6, width: 12, height: 12, borderRadius: 6, background: c, opacity: 0.85, boxShadow: 'inset 0 -2px 2px rgba(0,0,0,.35)'}} />;

// ---- the header: a green place sign with the counter, and a cream name sign that hangs from it. Each text change is a turn of the plate.
export type Place = {f: number; n: string; t: string; s: string};
export type Name = {f: number; t: string | null; c?: string};                 // null: pulled up behind the place sign; '?' while the question is open
const at = <T extends {f: number}>(L: T[], f: number) => { let i = -1; while (i + 1 < L.length && L[i + 1].f <= f) i++; return i; };
const turn = <T extends {f: number}>(L: T[], f: number, d = 8) => { const i = at(L, f); if (i < 0) return null; const u = (f - L[i].f) / d; return u < 0.5 && i > 0 ? {e: L[i - 1], sy: Math.cos(u * Math.PI)} : {e: L[i], sy: i === 0 ? 1 : u < 1 ? Math.sin((u - 0.5) * Math.PI) : 1}; };
export const Header: React.FC<{f: number; places: Place[]; names: Name[]; end: number}> = ({f, places, names, end}) => {
  if (f < places[0].f - 2 || f > end + 12) return null;
  const P = turn(places, f)!, y = 214 + (settle((f - places[0].f + 2) / 20) - 1) * 420 - 460 * ramp(f, end, end + 11); if (!P) return null;
  const i = at(names, f), cur = i >= 0 ? names[i] : null, prev = i > 0 ? names[i - 1] : null, t = cur ? f - cur.f : 0;
  const open = !cur ? 0 : cur.t === null ? 1 - ramp(f, cur.f, cur.f + 7) : !prev || prev.t === null ? settle(t / 16) : 1, shown = cur && cur.t === null ? prev : cur, flip = cur && cur.t !== null && prev && prev.t !== null && t < 9;
  const N = flip && t < 4.5 ? prev! : shown, sy = flip ? Math.abs(Math.cos((t / 9) * Math.PI)) : 1, q = N?.t === '?', since = !cur || cur.t === null ? 99 : t, kick = cur && cur.t && cur.t !== '?' ? 0.09 * Math.exp(-Math.pow((t - 8) / 4, 2)) : 0;
  return <div style={{position: 'absolute', left: 0, right: 0, top: y, height: 0, fontFamily: FONT}}>
    {N && open > 0.01 ? <div style={{position: 'absolute', left: 0, right: 0, top: 60, display: 'flex', justifyContent: 'center', transformOrigin: '50% 0', transform: `translateY(${(open - 1) * 176}px) rotate(${swing(since, q ? 4 : 3)}deg)`, opacity: clamp(open * 3)}}>
      <div style={{position: 'relative', paddingTop: 100}}>
        {[0.2, 0.8].map((k) => <div key={k} style={{position: 'absolute', left: `${k * 100}%`, top: 40, width: 5, height: 70, marginLeft: -2, background: 'repeating-linear-gradient(#E9D9B4 0 9px, #8C7A52 9px 12px)', borderRadius: 3, boxShadow: '0 0 4px rgba(0,0,0,.4)'}} />)}
        <div style={{position: 'relative', background: CREAM, borderRadius: 18, padding: '0 58px', height: 122, minWidth: q ? 60 : 200, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: SHADOW, transform: `scaleY(${Math.max(0.02, sy)}) scale(${1 + kick})`}}>
          <div style={{position: 'absolute', inset: 8, borderRadius: 12, border: `4px ${q ? 'dashed' : 'solid'} ${GREEN}`}} /><Screw l={20} c={GREEN} /><Screw r={20} c={GREEN} />
          <span style={{fontWeight: 800, fontSize: q ? 92 : 78, letterSpacing: q ? 0 : 1, color: N.c ?? GREEN, whiteSpace: 'nowrap', lineHeight: 1}}>{N.t}</span></div></div></div> : null}
    <div style={{position: 'absolute', left: 0, right: 0, top: 0, display: 'flex', justifyContent: 'center', transform: `rotate(${swing(f - places[0].f - 4, 2.4)}deg)`, transformOrigin: '50% -200px'}}>
      <div style={{position: 'relative', background: GREEN, borderRadius: 20, height: 142, minWidth: 420, padding: '0 64px', boxShadow: SHADOW, transform: `scaleY(${Math.max(0.02, P.sy)})`, color: CREAM, textAlign: 'center'}}>
        <div style={{position: 'absolute', inset: 9, borderRadius: 13, border: `4px solid ${CREAM}`}} /><Screw l={24} c={CREAM} /><Screw r={24} c={CREAM} />
        <div style={{fontWeight: 800, fontSize: 64, lineHeight: '66px', paddingTop: 22, whiteSpace: 'nowrap', letterSpacing: 0.5}}>{P.e.t}</div>
        <div style={{fontWeight: 600, fontSize: 28, lineHeight: '32px', whiteSpace: 'nowrap', opacity: 0.95}}>{P.e.s}</div>
        {P.e.n ? <div style={{position: 'absolute', left: '50%', top: -27, transform: 'translateX(-50%)', background: GOLD, color: INK, fontWeight: 800, fontSize: 27, lineHeight: '42px', padding: '0 20px', borderRadius: 22, letterSpacing: 1, whiteSpace: 'nowrap', boxShadow: '0 4px 10px rgba(0,0,0,.35)'}}>{P.e.n}/08</div> : null}</div></div></div>;
};

// ---- a small street sign on a pole; (x, y) is where the pole stands. pole = 0: a sign without a pole (the exact spot is not known)
export const Planted: React.FC<{x: number; y: number; t: string; k: number; s?: number; pole?: number; gold?: number; top?: string}> = ({x, y, t, k, s = 1, pole = 118, gold = 0, top}) => {
  if (k <= 0) return null; const w = Math.max(132, 52 + t.length * 36), h = top ? 118 : 96;
  return <div style={{position: 'absolute', left: x, top: y, width: 0, height: 0, fontFamily: FONT, transform: `scale(${s})`}}>
    {pole ? <><div style={{position: 'absolute', left: -34 * k, top: -10 * k, width: 68 * k, height: 20 * k, borderRadius: '50%', background: 'rgba(0,0,0,.42)', filter: 'blur(4px)'}} />
      <div style={{position: 'absolute', left: -5, top: -pole * k, width: 10, height: pole * k, borderRadius: 5, background: 'linear-gradient(90deg,#fff7e2,#b8a77f)'}} /></> : null}
    <div style={{position: 'absolute', left: -w / 2, top: -pole * k - h * (pole ? 0.9 : 0.5), width: w, height: h, borderRadius: 16, background: gold > 0.5 ? GOLD : GREEN, color: gold > 0.5 ? INK : CREAM, boxShadow: SHADOW, transform: `scale(${clamp(k, 0.01, 1.2)}) rotate(${(1 - clamp(k)) * -8}deg)`, transformOrigin: pole ? '50% 100%' : '50% 50%', textAlign: 'center'}}>
      <div style={{position: 'absolute', inset: 6, borderRadius: 11, border: `3.5px solid ${gold > 0.5 ? INK : CREAM}`}} />
      {top ? <div style={{fontWeight: 700, fontSize: 18, letterSpacing: 4, paddingTop: 16, paddingLeft: 4, lineHeight: '20px'}}>{top}</div> : null}
      <div style={{fontWeight: 800, fontSize: 60, lineHeight: top ? '68px' : '96px', letterSpacing: -0.5, whiteSpace: 'nowrap'}}>{t}</div></div></div>;
};
export const Tag: React.FC<{x: number; y: number; o?: number; size?: number; children: React.ReactNode; anchor?: 'l' | 'c'; gold?: boolean}> = ({x, y, o = 1, size = 27, children, anchor = 'l', gold}) => o <= 0 ? null :
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(${anchor === 'c' ? '-50%' : '0'},-50%)`, opacity: o, whiteSpace: 'nowrap', fontFamily: FONT, fontWeight: 600, fontSize: size, lineHeight: 1.2, color: gold ? INK : CREAM, background: gold ? GOLD : 'rgba(18,53,42,.92)', padding: `${size * 0.28}px ${size * 0.7}px`, borderRadius: size}}>{children}</div>;
export const Disc: React.FC<{x: number; y: number; r: number; k: number; children: React.ReactNode; fs?: number}> = ({x, y, r, k, children, fs}) => k <= 0 ? null :
  <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: r, background: GOLD, border: `4px solid ${CREAM}`, boxSizing: 'border-box', transform: `scale(${k})`, boxShadow: '0 6px 14px rgba(0,0,0,.4)', fontFamily: FONT, fontWeight: 800, fontSize: fs ?? r * 1.05, lineHeight: `${2 * r - 8}px`, textAlign: 'center', color: INK}}>{children}</div>;
// the fact plate: cream enamel with a gold edge, lower right, clear of the captions and the attribution
export const Fact: React.FC<{f: number; a: number; b: number; t: string; s: string; heart?: boolean; y?: number}> = ({f, a, b, t, s, heart, y = 1372}) => {
  if (f < a || f >= b) return null; const k = settle((f - a) / 16) * (1 - ramp(f, b - 6, b)), beat = 1 + 0.16 * Math.max(0, Math.sin(f / 3.4)) ** 6;
  return <div style={{position: 'absolute', right: 60, top: y, height: 104, transform: `translateX(${(1 - k) * 640}px)`, background: CREAM, borderRadius: 18, boxShadow: SHADOW, display: 'flex', alignItems: 'center', overflow: 'hidden', fontFamily: FONT, color: GREEN}}>
    <div style={{width: 18, alignSelf: 'stretch', background: GOLD}} />{heart ? <svg width={62} height={56} viewBox="0 0 62 56" style={{marginLeft: 22, transform: `scale(${beat})`}}><path d="M31 52C12 38 4 28 4 17C4 8 11 3 18 3C24 3 29 7 31 12C33 7 38 3 44 3C51 3 58 8 58 17C58 28 50 38 31 52Z" fill="#C8412F" stroke={GREEN} strokeWidth={4} strokeLinejoin="round" /></svg> : null}
    <div style={{padding: '0 30px 0 22px', whiteSpace: 'nowrap'}}><div style={{fontWeight: 800, fontSize: 46, lineHeight: '52px'}}>{t}</div><div style={{fontWeight: 600, fontSize: 25, lineHeight: '30px', opacity: 0.9}}>{s}</div></div></div>;
};
// a little tree seen from above, for the planted road
export const TopTree: React.FC<{x: number; y: number; r: number; k: number}> = ({x, y, r, k}) => k <= 0 ? null : <g transform={`translate(${x} ${y}) scale(${k})`}><circle cx={r * 0.35} cy={r * 0.4} r={r} fill="rgba(0,0,0,.35)" /><circle r={r} fill="#8CC152" stroke={CREAM} strokeWidth={3.5} />{[0, 1, 2, 3, 4].map((i) => <circle key={i} cx={r * 0.5 * Math.cos(i * 1.257)} cy={r * 0.5 * Math.sin(i * 1.257)} r={r * 0.42} fill={i % 2 ? '#6FA83C' : '#A5D66B'} />)}</g>;
