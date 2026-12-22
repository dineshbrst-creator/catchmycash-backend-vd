// The drawn parts of the reel: enamel street signs that hang and turn, planted signs for the maps, captions, small tags. No stock icons.
import React from 'react';
import {Icon} from '../../../../engine/map/icons';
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
// ---- the follow card: the channel's sign drops in on its chains, a finger taps the button on the spoken word, and Amaltas and Pink Cassia petals burst out
const Chain: React.FC<{x: string; y: number; h: number}> = ({x, y, h}) => <div style={{position: 'absolute', left: x, top: y, width: 7, height: h, marginLeft: -3, background: 'repeating-linear-gradient(#E9D9B4 0 11px, #8C7A52 11px 15px)', borderRadius: 4, boxShadow: '0 0 5px rgba(0,0,0,.4)'}} />;
const rnd = (i: number, k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const PETAL = 'M0 -22C13 -20 17 -4 10 10C6 18 2 21 0 22C-2 21 -6 18 -10 10C-17 -4 -13 -20 0 -22Z';
const Petals: React.FC<{t: number; x: number; y: number}> = ({t, x, y}) => t < 0 ? null : <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>{Array.from({length: 46}, (_, i) => { const a = -Math.PI * (0.06 + 0.88 * rnd(i, 1)), v = 17 + 21 * rnd(i, 2), d = 0.955, s = v * (1 - Math.pow(d, t)) / (1 - d), px = x + (rnd(i, 3) - 0.5) * 420 + Math.cos(a) * s + 16 * Math.sin(t / 7 + i), py = y + Math.sin(a) * s * 1.25 + 0.17 * t * t; return py > 1960 ? null : <g key={i} transform={`translate(${px} ${py}) rotate(${rnd(i, 4) * 360 + t * (rnd(i, 5) - 0.5) * 16}) scale(${(0.8 + 0.75 * rnd(i, 6)) * clamp(t / 4)} ${(0.8 + 0.75 * rnd(i, 6)) * clamp(t / 4) * (0.45 + 0.55 * Math.abs(Math.cos(t / 9 + i)))})`}><path d={PETAL} fill={i % 3 === 0 ? '#EE7FA8' : i % 3 === 1 ? '#F7C62F' : '#EDB02C'} /><path d="M0 -14V14" stroke={i % 3 === 0 ? '#C9517F' : '#C98A12'} strokeWidth={2} opacity={0.6} /></g>; })}</svg>;
export const Follow: React.FC<{f: number; a: number; tap: number; handle: string; lines: [string, string]}> = ({f, a, tap, handle, lines}) => {
  const k1 = settle((f - a) / 20), k2 = settle((f - a - 9) / 18), k3 = settle((f - a - 20) / 16), t = f - tap, on = t >= 0, press = t > -3 && t < 5 ? 1 - 0.09 * Math.sin(((t + 3) / 8) * Math.PI) : 1, pop = on ? 1 + 0.10 * Math.exp(-Math.pow((t - 5) / 3.5, 2)) : 1;
  const fin = smooth((t + 24) / 20), out = smooth((t - 9) / 11), bx = 700, by = 1118, x = bx + (1 - fin) * 320 + out * 260, y = by + (1 - fin) * 420 + out * 380 + (t > -3 && t < 5 ? 12 : 0), ring = on && t < 18 ? t / 18 : -1;
  return <><div style={{position: 'absolute', left: 0, right: 0, top: (k1 - 1) * 1100, height: 1300, transform: `rotate(${swing(f - a - 6, 2.2)}deg)`, transformOrigin: '50% -300px', fontFamily: FONT}}>
    <Chain x="26%" y={-60} h={440} /><Chain x="74%" y={-60} h={440} />
    <div style={{position: 'absolute', left: 90, right: 90, top: 660, height: 300, transform: `translateY(${(k2 - 1) * 210}px) rotate(${swing(f - a - 12, 1.6)}deg)`, transformOrigin: '50% 0'}}><Chain x="20%" y={-40} h={90} /><Chain x="80%" y={-40} h={90} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 40, height: 210, borderRadius: 26, background: CREAM, boxShadow: SHADOW, color: GREEN, textAlign: 'center'}}><div style={{position: 'absolute', inset: 11, borderRadius: 17, border: `5px solid ${GREEN}`}} /><Screw l={28} c={GREEN} /><Screw r={28} c={GREEN} />
        <div style={{fontWeight: 800, fontSize: 58, lineHeight: '66px', paddingTop: 40, whiteSpace: 'nowrap'}}>{lines[0]}</div><div style={{fontWeight: 600, fontSize: 42, lineHeight: '56px', whiteSpace: 'nowrap'}}>{lines[1]}</div></div></div>
    <div style={{position: 'absolute', left: 60, right: 60, top: 370, height: 310, borderRadius: 34, background: GREEN, boxShadow: SHADOW, color: CREAM, textAlign: 'center'}}><div style={{position: 'absolute', inset: 14, borderRadius: 22, border: `6px solid ${CREAM}`}} /><Screw l={36} c={CREAM} /><Screw r={36} c={CREAM} />
      <svg width={150} height={150} viewBox="-75 -75 150 150" style={{position: 'absolute', left: '50%', top: -78, marginLeft: -75, overflow: 'visible', filter: 'drop-shadow(0 8px 12px rgba(0,0,0,.4))'}}><circle r={72} fill={GOLD} stroke={CREAM} strokeWidth={7} /><TopTree x={0} y={0} r={44} k={1} /></svg>
      <div style={{fontWeight: 800, fontSize: 104, lineHeight: '120px', paddingTop: 96, whiteSpace: 'nowrap', letterSpacing: -1.5}}>{handle}</div></div></div>
    <div style={{position: 'absolute', left: 150, top: 1010, width: 780, height: 160, borderRadius: 80, transform: `scale(${k3 * press * pop})`, opacity: clamp(k3 * 2), background: on ? CREAM : GOLD, border: `7px solid ${on ? GREEN : CREAM}`, boxSizing: 'border-box', boxShadow: SHADOW, fontFamily: FONT, fontWeight: 800, fontSize: 70, lineHeight: '146px', textAlign: 'center', whiteSpace: 'nowrap', color: on ? GREEN : INK}}>{on ? 'FOLLOWING \u2713' : '+ FOLLOW KARO'}</div>
    <Petals t={t} x={540} y={1070} />
    {ring >= 0 ? <div style={{position: 'absolute', left: bx - 90, top: by - 90, width: 180, height: 180, borderRadius: 90, border: `8px solid ${CREAM}`, boxSizing: 'border-box', transform: `scale(${0.4 + 1.5 * smooth(ring)})`, opacity: 1 - ring}} /> : null}
    {fin > 0 && out < 1 ? <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-30%,-8%)', opacity: fin * (1 - out)}}><Icon name="pointer" size={180} color="#fff" style={{filter: 'drop-shadow(0 8px 12px rgba(0,0,0,.6))'}} /></div> : null}</>;
};
// a little tree seen from above, for the planted road
export const TopTree: React.FC<{x: number; y: number; r: number; k: number}> = ({x, y, r, k}) => k <= 0 ? null : <g transform={`translate(${x} ${y}) scale(${k})`}><circle cx={r * 0.35} cy={r * 0.4} r={r} fill="rgba(0,0,0,.35)" /><circle r={r} fill="#8CC152" stroke={CREAM} strokeWidth={3.5} />{[0, 1, 2, 3, 4].map((i) => <circle key={i} cx={r * 0.5 * Math.cos(i * 1.257)} cy={r * 0.5 * Math.sin(i * 1.257)} r={r * 0.42} fill={i % 2 ? '#6FA83C' : '#A5D66B'} />)}</g>;
