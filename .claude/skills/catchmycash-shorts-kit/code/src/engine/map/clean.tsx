// MAP ENGINE: the "clean" look (C2.10; a video opts in with MapSpec.look = 'clean'). Compared with the classic look in
// MapVideo.tsx (still the default, so older videos render unchanged):
//   - softer colours; regions get a light fill plus an inner glow, a glowing double-line border (colour + white core)
//     and a bright spark at the tip while the border draws itself;
//   - routes get a dark under-line, a glow and a white core, with the same spark;
//   - labels sit on dark glass pills with a coloured dot; icons sit on round gradient badges with a white rim and a ring
//     that ripples out when they appear; the map pin is a gradient pin with ripples on the ground;
//   - captions are larger, outlined, and light up the word being spoken (karaoke); soft scrims behind titles and captions.
import React from 'react';
import {Icon, type IconName} from './icons';
import type {Item, Tone} from './spec';
import type {Projector} from './geo';
import {FPS, W, H, clamp, smooth, life, pop, beat, pathOf, along, type XY} from './ui';

export const TONE_C: Record<Tone, string> = {red: '#ff4b5c', white: '#ffffff', gold: '#ffc83d', blue: '#3ea6ff', green: '#2ee39a', purple: '#a873ff', orange: '#ff9f43', cyan: '#4ee6ec'};
export const LIGHT: Record<Tone, string> = {red: '#ff8f9a', white: '#ffffff', gold: '#ffe38f', blue: '#93d2ff', green: '#93f5c9', purple: '#d0b3ff', orange: '#ffc690', cyan: '#b4f7f9'};
export const DARK: Record<Tone, string> = {red: '#c3162f', white: '#c5cfda', gold: '#d98c00', blue: '#1b6fd0', green: '#0fa565', purple: '#6936d4', orange: '#d4680f', cyan: '#0f9aa6'};
const TITLE_FONT = '"Archivo Black", sans-serif', UI_FONT = 'Poppins, sans-serif';
// an outline made of shadows (12 directions) plus a soft drop shadow: legible on any imagery
const ring = (r: number, c: string) => Array.from({length: 12}, (_, i) => `${(r * Math.cos(i * Math.PI / 6)).toFixed(1)}px ${(r * Math.sin(i * Math.PI / 6)).toFixed(1)}px 0 ${c}`).join(', ');
export const OUTLINE = `${ring(3.5, 'rgba(8,10,16,.92)')}, 0 7px 16px rgba(0,0,0,.6)`;
const OUTLINE_T = `${ring(5, 'rgba(8,10,16,.88)')}, 0 10px 26px rgba(0,0,0,.6)`;

// SVG defs the clean overlays use (put inside the overlay <svg><defs>)
export const CleanDefs: React.FC = () => <>
  <filter id="glowL" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20" /></filter>
  <filter id="spark" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="7" /></filter>
  <linearGradient id="pinG" x1="0" y1="-120" x2="0" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#ff8592" /><stop offset="1" stopColor="#d01d33" /></linearGradient>
</>;

const Spark: React.FC<{p: XY; col: string; r?: number}> = ({p, col, r = 1}) => <>
  <circle cx={p.x} cy={p.y} r={20 * r} fill={col} opacity={0.85} filter="url(#spark)" />
  <circle cx={p.x} cy={p.y} r={7 * r} fill="#fff" />
</>;

export const RegionC: React.FC<{it: Extract<Item, {k: 'region'}>; t: number; P: Projector; id: string}> = ({it, t, P, id}) => {
  const a = life(it, t, 0.45, 0.3); if (a <= 0) return null;
  const pts = it.ring.map(([lo, la]) => P(lo, la)), d = pathOf(pts, true), col = TONE_C[it.color];
  const bt = it.pulse ? beat(t - it.from, it.pulse) : 0;
  const trace = smooth((t - it.from) / 0.7), fin = smooth((t - it.from - 0.25) / 0.5), out = clamp((it.to - t) / 0.3);
  const fillA = fin * Math.min(0.4, (it.opacity ?? 0.17) * (1 + 0.9 * bt));
  const dash = {pathLength: 1, strokeDasharray: `${trace} 1`, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const, fill: 'none'};
  return <g opacity={out}>
    {it.dim ? <><defs><mask id={`m${id}`}><rect x={-2000} y={-2000} width={W + 4000} height={H + 4000} fill="#fff" /><path d={d} fill="#000" /></mask></defs>
      <rect x={-50} y={-50} width={W + 100} height={H + 100} fill="#050a12" opacity={it.dim * smooth((t - it.from) / 0.5) * (it.dimTo === undefined ? 1 : 1 - smooth((t - it.dimTo) / 0.6))} mask={`url(#m${id})`} /></> : null}
    <defs><clipPath id={`c${id}`}><path d={d} /></clipPath></defs>
    <path d={d} fill={col} opacity={fillA} />
    <g clipPath={`url(#c${id})`}><path d={d} fill="none" stroke={col} strokeWidth={64 + 30 * bt} opacity={(0.5 + 0.35 * bt) * fin} filter="url(#glowL)" /></g>
    <path d={d} {...dash} stroke={col} strokeWidth={16 + 16 * bt} opacity={(0.42 + 0.4 * bt) * a} filter="url(#glow)" />
    <path d={d} {...dash} stroke="#03060b" strokeWidth={9} opacity={0.3 * a} transform="translate(0 3)" />
    <path d={d} {...dash} stroke={col} strokeWidth={6.5} opacity={a} />
    <path d={d} {...dash} stroke="#fff" strokeWidth={2.2} opacity={0.95 * a} />
    {trace < 0.995 ? <Spark p={along([...pts, pts[0]], trace)} col={col} /> : null}
  </g>;
};

export const RouteC: React.FC<{it: Extract<Item, {k: 'route'}>; t: number; P: Projector; pts?: XY[]}> = ({it, t, P, pts: given}) => {
  const a = life(it, t, 0.3, 0.3); if (a <= 0) return null;
  const pts = given ?? it.path.map(([lo, la]) => P(lo, la)), d = pathOf(pts, false), col = TONE_C[it.color ?? 'gold'], w = it.width ?? 10;
  const trace = smooth((t - it.from) / 0.9), done = trace >= 0.999;
  const dash = {pathLength: 1, strokeDasharray: `${trace} 1`, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const, fill: 'none'};
  return <g opacity={a}>
    <path d={d} {...dash} stroke="#03060b" strokeWidth={w + 6} opacity={0.32} transform="translate(0 3)" />
    <path d={d} {...dash} stroke={col} strokeWidth={w * 2.6} opacity={0.5} filter="url(#glow)" />
    {it.dash && done ? <path d={d} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" strokeDasharray={`${w * 1.6} ${w * 1.5}`} strokeDashoffset={-t * 60} />
      : <path d={d} {...dash} stroke={col} strokeWidth={w} />}
    {w >= 8 && !it.dash ? <path d={d} {...dash} stroke="#fff" strokeWidth={Math.max(2, w * 0.3)} opacity={0.92} /> : null}
    {!done && w >= 8 ? <Spark p={along(pts, trace)} col={col} r={0.9} /> : null}
    {it.caps ? <Caps pts={pts} w={w} a={trace} /> : null}
    {it.flow ? <Flow pts={pts} n={it.flow} t={t - it.from} speed={it.flowSpeed ?? 0.45} col={col} a={smooth((trace - 0.6) / 0.4)} /> : null}
  </g>;
};
// C3.1: end ticks across both ends of a route (a ruler)
const Caps: React.FC<{pts: XY[]; w: number; a: number}> = ({pts, w, a}) => {
  if (pts.length < 2 || a <= 0) return null;
  const end = (p: XY, q: XY, key: string) => { const dx = q.x - p.x, dy = q.y - p.y, L = Math.hypot(dx, dy) || 1, nx = -dy / L * 26, ny = dx / L * 26;
    return <path key={key} d={`M${p.x + nx} ${p.y + ny} L${p.x - nx} ${p.y - ny}`} stroke="#fff" strokeWidth={Math.max(4, w * 0.6)} strokeLinecap="round" opacity={a} />; };
  return <>{end(pts[0], pts[1], 'a')}{a > 0.98 ? end(pts[pts.length - 1], pts[pts.length - 2], 'b') : null}</>;
};
// C3.1: glowing dots running along a route (water in a channel)
const Flow: React.FC<{pts: XY[]; n: number; t: number; speed: number; col: string; a: number}> = ({pts, n, t, speed, col, a}) => {
  if (a <= 0) return null;
  return <>{Array.from({length: n}, (_, k) => { const u = (((t * speed + k / n) % 1) + 1) % 1, p = along(pts, u), e = Math.sin(Math.PI * u);
    return <g key={k} opacity={a * Math.min(1, e * 2.2)}><circle cx={p.x} cy={p.y} r={17} fill={col} opacity={0.75} filter="url(#spark)" /><circle cx={p.x} cy={p.y} r={6.5} fill="#fff" /></g>; })}</>;
};

export const PinC: React.FC<{it: Extract<Item, {k: 'pin'}>; t: number; f: number; P: Projector}> = ({it, t, f, P}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const p = P(it.at[0], it.at[1]), s = pop(f, it.from, FPS), drop = (1 - s) * -140, age = t - it.from;
  return <g opacity={a} transform={`translate(${p.x} ${p.y})`}>
    {[0, 0.5].map((k) => { const ph = ((age * 0.7 + k) % 1 + 1) % 1; return <ellipse key={k} cx={0} cy={2} rx={18 + 80 * ph} ry={(18 + 80 * ph) * 0.42}
      fill="none" stroke="#ff5a6a" strokeWidth={4} opacity={(1 - ph) * 0.75 * clamp(age / 0.4)} />; })}
    <ellipse cx={0} cy={4} rx={22 * s} ry={8 * s} fill="#000" opacity={0.4} />
    <g transform={`translate(0 ${drop}) scale(${0.6 + 0.4 * s})`}>
      <path d="M0 0 C-10 -24 -42 -44 -42 -78 A42 42 0 1 1 42 -78 C42 -44 10 -24 0 0 Z" fill="url(#pinG)" stroke="#fff" strokeWidth={5} filter="url(#soft2)" />
      <circle cx={0} cy={-80} r={17} fill="#fff" /><circle cx={0} cy={-80} r={7.5} fill="#d01d33" />
    </g>
  </g>;
};

// ---------------- HTML graphics ----------------
export const LabelC: React.FC<{x: number; y: number; text: string; size?: number; a: number; s?: number; tone?: Tone}> = ({x, y, text, size = 46, a, s = 1, tone = 'gold'}) => {
  const fs = size * 0.8, col = TONE_C[tone];
  return <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${s})`, opacity: a, whiteSpace: 'nowrap',
    display: 'flex', alignItems: 'center', gap: fs * 0.36, padding: `${fs * 0.26}px ${fs * 0.62}px ${fs * 0.3}px ${fs * 0.46}px`, borderRadius: 999,
    background: 'linear-gradient(180deg, rgba(22,28,40,.78), rgba(8,12,20,.78))', border: '2px solid rgba(255,255,255,.26)', boxShadow: '0 8px 22px rgba(0,0,0,.42)'}}>
    <div style={{width: fs * 0.42, height: fs * 0.42, borderRadius: '50%', background: col, boxShadow: `0 0 ${fs * 0.35}px ${col}, inset 0 -2px 0 rgba(0,0,0,.2)`}} />
    <span style={{fontFamily: UI_FONT, fontWeight: 700, fontSize: fs, lineHeight: 1, color: '#fff', letterSpacing: 0.2}}>{text}</span>
  </div>;
};

export const Badge: React.FC<{name: IconName; tone: Tone; d: number; square?: boolean}> = ({name, tone, d, square}) => {
  const darkIcon = tone === 'white' || tone === 'gold' || tone === 'cyan';
  return <div style={{width: d, height: d, borderRadius: square ? d * 0.28 : '50%', border: `${Math.max(4, d * 0.035)}px solid #fff`,
    background: `radial-gradient(circle at 32% 26%, ${LIGHT[tone]} 0%, ${TONE_C[tone]} 50%, ${DARK[tone]} 100%)`,
    boxShadow: `0 12px 28px rgba(0,0,0,.5), 0 0 34px ${TONE_C[tone]}55, inset 0 -${d * 0.05}px 0 rgba(0,0,0,.16)`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
    <Icon name={name} size={d * 0.58} color={darkIcon ? '#1f2733' : '#fff'} style={{filter: darkIcon ? undefined : 'drop-shadow(0 3px 2px rgba(0,0,0,.25))'}} />
  </div>;
};
export const Ripple: React.FC<{d: number; age: number; tone: Tone; square?: boolean}> = ({d, age, tone, square}) => {
  const u = clamp(age / 0.7); if (u >= 1) return null;
  return <div style={{position: 'absolute', left: '50%', top: '50%', width: d, height: d, borderRadius: square ? d * 0.28 : '50%', border: `5px solid ${TONE_C[tone]}`,
    transform: `translate(-50%,-50%) scale(${1 + 0.7 * smooth(u)})`, opacity: (1 - u) * 0.9}} />;
};

export const IconC: React.FC<{it: Extract<Item, {k: 'icon'}>; t: number; f: number; P: Projector}> = ({it, t, f, P}) => {
  const p = P(it.at[0], it.at[1]), tone = it.color ?? 'white', d = (it.size ?? 120) * 0.95;
  const s = pop(f, it.from, FPS) * (1 + (it.pulse ? 0.12 * beat(t - it.from, it.pulse) : 0));
  return <div style={{position: 'absolute', left: p.x + (it.dx ?? 0), top: p.y + (it.dy ?? 0), opacity: clamp((it.to - t) / 0.25)}}>
    <Ripple d={d} age={t - it.from - 0.1} tone={tone} />
    <div style={{transform: `translate(-50%,-50%) scale(${s})`}}><Badge name={it.name} tone={tone} d={d} /></div>
  </div>;
};

export const ChipsC: React.FC<{it: Extract<Item, {k: 'chips'}>; t: number; f: number; P: Projector}> = ({it, t, f, P}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const c = P(it.at[0], it.at[1]), n = it.icons.length, gap = 250, cols = Math.min(n, 3), rows = Math.ceil(n / cols);
  return <>{it.icons.map((name, i) => {
    const at = it.times?.[i] ?? it.from + i * (it.step ?? 0.45), s = pop(f, at, FPS); if (s <= 0.001) return null;
    const r = Math.floor(i / cols), k = i % cols, inRow = r === rows - 1 ? n - r * cols : cols;
    const x = c.x + (k - (inRow - 1) / 2) * gap, y = c.y + (it.dy ?? -330) + r * 290;
    return <div key={i} style={{position: 'absolute', left: x, top: y, opacity: a}}>
      <Ripple d={180} age={t - at} tone="red" square />
      <div style={{transform: `translate(-50%,-50%) scale(${s})`, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Badge name={name} tone="red" d={180} square />
        {it.labels?.[i] ? <div style={{marginTop: 14, padding: '6px 22px 8px', borderRadius: 999, background: 'rgba(8,12,20,.74)', border: '2px solid rgba(255,255,255,.24)',
          fontFamily: UI_FONT, fontWeight: 700, fontSize: 38, color: '#fff', whiteSpace: 'nowrap'}}>{it.labels[i]}</div> : null}
      </div>
    </div>;
  })}</>;
};

export const TitleC: React.FC<{it: Extract<Item, {k: 'title'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const longest = Math.max(...it.lines.map((l) => l.t.length)), size = Math.min(it.size ?? 100, 990 / (longest * 0.78));
  return <div style={{position: 'absolute', left: 0, right: 0, top: it.y ?? 520, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: a}}>
    {it.lines.map((l, i) => {
      const s = pop(f, it.from + i * 0.1, FPS), col = TONE_C[l.c], strike = l.strikeAt != null ? smooth((t - l.strikeAt) / 0.25) : 0;
      const style: React.CSSProperties = l.c === 'gold'
        ? {backgroundImage: 'linear-gradient(180deg,#fff0a8 0%,#ffcf3a 50%,#ff9d0a 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
          filter: 'drop-shadow(0 0 2px rgba(8,10,16,.95)) drop-shadow(0 4px 0 rgba(8,10,16,.85)) drop-shadow(0 10px 18px rgba(0,0,0,.55))'}
        : {color: col, textShadow: OUTLINE_T};
      return <div key={i} style={{position: 'relative', whiteSpace: 'nowrap', fontFamily: TITLE_FONT, fontSize: size, lineHeight: 1.04, letterSpacing: -1,
        transform: `translateY(${(1 - s) * 26}px) scale(${0.55 + 0.45 * s})`, opacity: clamp(s * 2), ...style}}>
        {l.t}
        {strike > 0 ? <div style={{position: 'absolute', left: '-4%', top: '50%', height: size * 0.12, width: `${108 * strike}%`, background: '#ff3045', borderRadius: 8,
          border: '3px solid #fff', boxShadow: '0 3px 10px rgba(0,0,0,.5)', transform: 'rotate(-4deg)'}} /> : null}
      </div>;
    })}
  </div>;
};

export const CounterC: React.FC<{it: Extract<Item, {k: 'counter'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const u = smooth((t - it.from) / (it.run ?? 0.9)), n = Math.round(it.a + (it.b - it.a) * u), s = pop(f, it.from, FPS), size = it.size ?? 150;
  return <div style={{position: 'absolute', left: 0, right: 0, top: it.y ?? 560, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 16, opacity: a,
    transform: `scale(${0.5 + 0.5 * s})`}}>
    <span style={{fontFamily: TITLE_FONT, fontSize: size, color: '#fff', letterSpacing: -3, textShadow: OUTLINE_T}}>{it.prefix ?? ''}{n.toLocaleString('en-US')}</span>
    {it.suffix ? <span style={{fontFamily: TITLE_FONT, fontSize: size * 0.36, color: '#1d1400', padding: `${size * 0.04}px ${size * 0.14}px ${size * 0.06}px`, borderRadius: size * 0.1,
      background: 'linear-gradient(180deg,#ffe27a,#ffb21a)', border: '4px solid #fff', boxShadow: '0 8px 18px rgba(0,0,0,.45)', transform: 'translateY(-14%)'}}>{it.suffix}</span> : null}
  </div>;
};

// karaoke captions: the caption chunk pops in; the word being spoken is gold and a little larger
export const CaptionsC: React.FC<{t: number; f: number; words: [string, number, number][]; caps: [number, number][]}> = ({t, f, words, caps}) => {
  let ci = -1;
  for (let i = 0; i < caps.length; i++) if (words[caps[i][0]][1] <= t + 0.02) ci = i; else break;
  if (ci < 0) return null;
  const [a, b] = caps[ci], last = words[b][2]; if (t > last + 0.9 && ci === caps.length - 1) return null;
  const s = pop(f, words[a][1], FPS);
  return <div style={{position: 'absolute', left: 50, right: 50, top: 1215, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: 0, rowGap: 0,
    transform: `translateY(${(1 - s) * 22}px) scale(${0.9 + 0.1 * s})`, opacity: clamp(s * 1.6)}}>
    {words.slice(a, b + 1).map(([w, ws, we], k) => {
      const next = a + k + 1 <= b ? words[a + k + 1][1] : we + 0.12, on = t >= ws - 0.04 && t < next - 0.02, ks = on ? pop(f, ws - 0.04, FPS) : 0;
      return <span key={k} style={{display: 'inline-block', margin: '0 15px', fontFamily: UI_FONT, fontWeight: 800, fontSize: 74, lineHeight: 1.12, letterSpacing: -0.5,
        color: on ? '#ffd84a' : '#ffffff', textShadow: OUTLINE, transform: `scale(${1 + 0.05 * ks})`}}>{w.replace(/[,;:]$/, '')}</span>;
    })}
  </div>;
};

// soft scrims: darker at the top (titles) and behind the captions; the Google Earth logo (bottom) stays readable
export const Scrims: React.FC = () => <>
  <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 640, background: 'linear-gradient(180deg, rgba(4,8,14,.42) 0%, rgba(4,8,14,.18) 55%, rgba(4,8,14,0) 100%)'}} />
  <div style={{position: 'absolute', left: 0, right: 0, top: 1020, height: 900, background: 'linear-gradient(180deg, rgba(4,8,14,0) 0%, rgba(4,8,14,.30) 32%, rgba(4,8,14,.22) 70%, rgba(4,8,14,.10) 100%)'}} />
</>;
