// MAP ENGINE: the map-video composition. Layers, bottom to top:
//   1. background: the Google Earth Studio frames (public/<ges.dir>/) once exported; until then a stand-in map drawn from
//      Natural Earth land (public domain) with the SAME camera, so timing and overlays can be judged before the footage;
//   2. map overlays projected with that camera (regions, routes, pins, labels, icons, chips);
//   3. screen graphics (titles, years, counters, people, tags, night tint);
//   4. word captions from the real voice (timeline.ts).
// Everything is laid out on the 1080×1920 master and scaled for the Preview composition.
import '@fontsource/archivo-black/400.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig, delayRender, continueRender} from 'remotion';
import {camAt, viewAt, viewProjector, groundAt, type Projector, type LonLat, type Cam} from './geo';
import {Icon} from './icons';
import type {Item, MapSpec, Tone} from './spec';
import {StandIn} from './standin';
import {CleanDefs, RegionC, RouteC, PinC, LabelC, IconC, ChipsC, TitleC, CounterC, CaptionsC, Scrims} from './clean';
import {arcPoints, RippleC, GaugeC, SectionC, StampC, NoteC, CalendarC, JourneyC, FollowC} from './extras';   // C3.1, C3.4 (calendar), C3.7 (journey, follow)
import {MAP} from '@story/map';
import {WORDS, CAPS} from '@story/timeline';

import {W, H, FPS, clamp, smooth, life, pop, beat, pathOf, along} from './ui';
export {W, H, FPS, beat};
const TONE: Record<Tone, string> = {red: '#ff3b3b', white: '#ffffff', gold: '#ffc21a', blue: '#2f8cff', green: '#2fe36a', purple: '#9b4dff', orange: '#ff8a1f', cyan: '#4ee6ec'};
const TITLE_FONT = '"Archivo Black", sans-serif', UI_FONT = 'Poppins, sans-serif';
// region fill: lighter over real imagery, so the building still shows through
const FILL = MAP.ges ? 0.3 : 0.58;
const SHADOW = '0 4px 0 rgba(0,0,0,0.30), 0 8px 22px rgba(0,0,0,0.65)';
const CLEAN = MAP.look === 'clean';   // C2.10: the clean look (clean.tsx)
const centroid = (ring: LonLat[]): LonLat => [ring.reduce((s, p) => s + p[0], 0) / ring.length, ring.reduce((s, p) => s + p[1], 0) / ring.length];

// ---------------- map overlays (SVG, projected) ----------------
const Region: React.FC<{it: Extract<Item, {k: 'region'}>; t: number; P: Projector}> = ({it, t, P}) => {
  const a = life(it, t, 0.45, 0.3); if (a <= 0) return null;
  const pts = it.ring.map(([lo, la]) => P(lo, la)), d = pathOf(pts, true), col = TONE[it.color];
  const bt = it.pulse ? beat(t - it.from, it.pulse) : 0;
  const trace = smooth((t - it.from) / 0.6), fill = smooth((t - it.from - 0.2) / 0.45) * Math.min(0.95, (it.opacity ?? FILL) * (1 + 1.2 * bt));
  const id = `g${Math.abs(Math.round(it.from * 1000))}${it.color}`;
  return <g opacity={clamp((it.to - t) / 0.3)}>
    {it.dim ? <><defs><mask id={`m${id}`}><rect x={-2000} y={-2000} width={W + 4000} height={H + 4000} fill="#fff" /><path d={d} fill="#000" /></mask></defs>
      <rect x={-50} y={-50} width={W + 100} height={H + 100} fill="#000" opacity={it.dim * smooth((t - it.from) / 0.5) * (it.dimTo === undefined ? 1 : 1 - smooth((t - it.dimTo) / 0.6))} mask={`url(#m${id})`} /></> : null}
    <path d={d} fill="#000" opacity={0.35 * fill} transform="translate(0 10)" filter="url(#soft)" />
    <path d={d} fill={col} opacity={fill} />
    <path d={d} fill="none" stroke={col} strokeWidth={14 + 26 * bt} opacity={(0.55 + 0.4 * bt) * a} filter="url(#glow)" pathLength={1} strokeDasharray={`${trace} 1`} />
    <path d={d} fill="none" stroke="#fff" strokeWidth={3.5} strokeLinejoin="round" opacity={0.95 * a} pathLength={1} strokeDasharray={`${trace} 1`} />
  </g>;
};

const Route: React.FC<{it: Extract<Item, {k: 'route'}>; t: number; P: Projector}> = ({it, t, P}) => {
  const a = life(it, t, 0.3, 0.3); if (a <= 0) return null;
  const pts = it.path.map(([lo, la]) => P(lo, la)), d = pathOf(pts, false), col = TONE[it.color ?? 'gold'], w = it.width ?? 10;
  const trace = smooth((t - it.from) / 0.9);
  return <g opacity={a}>
    <path d={d} fill="none" stroke="#000" strokeWidth={w + 8} opacity={0.35} strokeLinecap="round" pathLength={1} strokeDasharray={`${trace} 1`} />
    <path d={d} fill="none" stroke={col} strokeWidth={w * 2.2} opacity={0.45} filter="url(#glow)" pathLength={1} strokeDasharray={`${trace} 1`} />
    {it.dash ? <path d={d} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" strokeDasharray={`${w * 1.6} ${w * 1.5}`} strokeDashoffset={-t * 60}
      style={{clipPath: 'none'}} opacity={trace >= 0.999 ? 1 : 0} />
      : <path d={d} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" pathLength={1} strokeDasharray={`${trace} 1`} />}
    {it.dash && trace < 0.999 ? <path d={d} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" pathLength={1} strokeDasharray={`${trace} 1`} /> : null}
  </g>;
};

const Pin: React.FC<{it: Extract<Item, {k: 'pin'}>; t: number; f: number; P: Projector}> = ({it, t, f, P}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const p = P(it.at[0], it.at[1]), s = pop(f, it.from, FPS), drop = (1 - s) * -140;
  return <g opacity={a} transform={`translate(${p.x} ${p.y})`}>
    <ellipse cx={0} cy={4} rx={26 * s} ry={9 * s} fill="#000" opacity={0.35} />
    <g transform={`translate(0 ${drop}) scale(${0.6 + 0.4 * s})`}>
      <path d="M0 0 C-10 -24 -42 -44 -42 -78 A42 42 0 1 1 42 -78 C42 -44 10 -24 0 0 Z" fill="#e81f2c" stroke="#fff" strokeWidth={5} filter="url(#soft2)" />
      <circle cx={0} cy={-80} r={16} fill="#fff" />
    </g>
  </g>;
};

// ---------------- HTML graphics ----------------
const Label: React.FC<{x: number; y: number; text: string; size?: number; a: number; s?: number; tone?: Tone}> = ({x, y, text, size = 46, a, s = 1}) => (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${s})`, opacity: a, whiteSpace: 'nowrap',
    fontFamily: UI_FONT, fontWeight: 800, fontSize: size, color: '#fff', textShadow: SHADOW, letterSpacing: -0.5}}>{text}</div>
);

const Title: React.FC<{it: Extract<Item, {k: 'title'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const longest = Math.max(...it.lines.map((l) => l.t.length)), size = Math.min(it.size ?? 100, 990 / (longest * 0.78));
  return <div style={{position: 'absolute', left: 0, right: 0, top: it.y ?? 520, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: a}}>
    {it.lines.map((l, i) => {
      const s = pop(f, it.from + i * 0.1, FPS), col = TONE[l.c];
      const style: React.CSSProperties = l.c === 'gold'
        ? {backgroundImage: 'linear-gradient(180deg,#ffe76a 0%,#ffb21a 55%,#ff8a00 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', filter: 'drop-shadow(0 5px 0 rgba(0,0,0,.35)) drop-shadow(0 10px 18px rgba(0,0,0,.6))'}
        : {color: col, textShadow: `0 5px 0 ${l.c === 'white' ? 'rgba(0,0,0,.30)' : 'rgba(60,0,0,.45)'}, 0 10px 24px rgba(0,0,0,.65)`};
      const strike = l.strikeAt != null ? smooth((t - l.strikeAt) / 0.25) : 0;
      return <div key={i} style={{position: 'relative', whiteSpace: 'nowrap', fontFamily: TITLE_FONT, fontSize: size, lineHeight: 1.02, letterSpacing: -2, transform: `scale(${0.3 + 0.7 * s})`, opacity: clamp(s * 2), ...style}}>
        {l.t}
        {strike > 0 ? <div style={{position: 'absolute', left: '-4%', top: '52%', height: size * 0.12, width: `${108 * strike}%`, background: '#ff2020', borderRadius: 8, boxShadow: '0 3px 10px rgba(0,0,0,.5)', transform: 'rotate(-4deg)'}} /> : null}
      </div>;
    })}
  </div>;
};

const Year: React.FC<{it: Extract<Item, {k: 'year'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const s = pop(f, it.from, FPS), ext = Array.from({length: 10}, (_, i) => `${i * 0.8}px ${i * 1.6}px 0 #b9c3cc`).join(',');
  return <div style={{position: 'absolute', left: 0, right: 0, top: it.y ?? 700, textAlign: 'center', opacity: a, transform: `scale(${0.4 + 0.6 * s}) rotate(${(1 - s) * -8}deg)`,
    fontFamily: TITLE_FONT, fontSize: 250, color: '#fff', letterSpacing: -6, textShadow: `${ext}, 0 24px 40px rgba(0,0,0,.65)`}}>{it.text}</div>;
};

const Counter: React.FC<{it: Extract<Item, {k: 'counter'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const u = smooth((t - it.from) / (it.run ?? 0.9)), n = Math.round(it.a + (it.b - it.a) * u), s = pop(f, it.from, FPS);
  return <div style={{position: 'absolute', left: 0, right: 0, top: it.y ?? 560, textAlign: 'center', opacity: a, transform: `scale(${0.5 + 0.5 * s})`,
    fontFamily: TITLE_FONT, fontSize: it.size ?? 150, color: '#fff', letterSpacing: -3, textShadow: SHADOW}}>
    {it.prefix ?? ''}{n.toLocaleString('en-US')}<span style={{fontSize: (it.size ?? 150) * 0.42, marginLeft: 14, color: '#ffc21a'}}>{it.suffix ?? ''}</span></div>;
};

const Chips: React.FC<{it: Extract<Item, {k: 'chips'}>; t: number; f: number; P: Projector}> = ({it, t, f, P}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const c = P(it.at[0], it.at[1]), n = it.icons.length, gap = 240, cols = Math.min(n, 3), rows = Math.ceil(n / cols);
  return <>{it.icons.map((name, i) => {
    const s = pop(f, it.times?.[i] ?? it.from + i * (it.step ?? 0.45), FPS); if (s <= 0.001) return null;
    const r = Math.floor(i / cols), k = i % cols, inRow = r === rows - 1 ? n - r * cols : cols;
    const x = c.x + (k - (inRow - 1) / 2) * gap, y = c.y + (it.dy ?? -330) + r * 280;
    return <div key={i} style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${s})`, opacity: a, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      <div style={{width: 190, height: 190, borderRadius: 50, background: 'radial-gradient(circle at 35% 30%, #ff6a6a 0%, #e0262b 55%, #a8121a 100%)',
        border: '6px solid #fff', boxShadow: '0 10px 26px rgba(0,0,0,.55), inset 0 -8px 0 rgba(0,0,0,.18)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <Icon name={name} size={110} /></div>
      {it.labels?.[i] ? <div style={{marginTop: 12, fontFamily: UI_FONT, fontWeight: 800, fontSize: 42, color: '#fff', textShadow: SHADOW, whiteSpace: 'nowrap'}}>{it.labels[i]}</div> : null}
    </div>;
  })}</>;
};

const People: React.FC<{it: Extract<Item, {k: 'people'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.25); if (t < it.from || a <= 0) return null;
  const per = 5;
  return <div style={{position: 'absolute', left: 0, right: 0, top: it.y ?? 420, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: a}}>
    <div style={{display: 'grid', gridTemplateColumns: `repeat(${per}, 165px)`, rowGap: 18}}>
      {Array.from({length: it.n}, (_, i) => {
        const s = pop(f, it.from + i * 0.06, FPS), on = i < it.hi, lit = on && t > it.from + 0.7 + i * 0.05;
        return <div key={i} style={{display: 'flex', justifyContent: 'center', transform: `scale(${s})`}}>
          <Icon name="person" size={150} color={lit ? '#ffc21a' : 'rgba(255,255,255,0.92)'} style={{filter: 'drop-shadow(0 6px 10px rgba(0,0,0,.6))'}} /></div>;
      })}
    </div>
    {it.caption ? <div style={{marginTop: 16, fontFamily: TITLE_FONT, fontSize: 82, color: '#ffc21a', textShadow: SHADOW, transform: `scale(${pop(f, it.from + 0.8, FPS)})`}}>{it.caption}</div> : null}
  </div>;
};

const Tag: React.FC<{x: number; y: number; text: string; s: number; a: number}> = ({x, y, text, s, a}) => (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${s}) rotate(-3deg)`, opacity: a, whiteSpace: 'nowrap',
    background: 'linear-gradient(180deg,#ffe14a,#ffb300)', color: '#1d1300', fontFamily: TITLE_FONT, fontSize: 64, padding: '8px 26px 12px', borderRadius: 12,
    border: '4px solid #fff', boxShadow: '0 10px 24px rgba(0,0,0,.55)'}}>{text}</div>
);

const Sign: React.FC<{x: number; y: number; text: string; s: number; a: number}> = ({x, y, text, s, a}) => (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-100%) scale(${s})`, opacity: a, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
    <div style={{background: '#d91c1c', color: '#fff', fontFamily: TITLE_FONT, fontSize: 96, padding: '12px 38px 18px', borderRadius: 16, border: '7px solid #fff',
      boxShadow: '0 12px 28px rgba(0,0,0,.6)', letterSpacing: 2}}>{text}</div>
    <div style={{width: 16, height: 120, background: 'linear-gradient(90deg,#9aa3ab,#e6ebef,#9aa3ab)'}} />
  </div>
);

// ---------------- captions ----------------
const Captions: React.FC<{t: number; f: number}> = ({t, f}) => {
  let ci = -1;
  for (let i = 0; i < CAPS.length; i++) if (WORDS[CAPS[i][0]][1] <= t + 0.02) ci = i; else break;
  if (ci < 0) return null;
  const [a, b] = CAPS[ci], last = WORDS[b][2]; if (t > last + 0.9 && ci === CAPS.length - 1) return null;
  const s = pop(f, WORDS[a][1], FPS), text = WORDS.slice(a, b + 1).map((w) => w[0]).join(' ').replace(/[,;:]$/, '');
  return <div style={{position: 'absolute', left: 60, right: 60, top: 1300, textAlign: 'center', transform: `scale(${0.9 + 0.1 * s})`,
    fontFamily: UI_FONT, fontWeight: 800, fontSize: 60, color: '#fff', lineHeight: 1.1, letterSpacing: -0.5,
    textShadow: '0 0 3px rgba(0,0,0,.9), 0 4px 10px rgba(0,0,0,.85)'}}>{text}</div>;
};

// ---------------- the composition ----------------
const pad = (n: number, d: number) => String(n).padStart(d, '0');
export const MapVideo: React.FC = () => {
  const f = useCurrentFrame(), {width} = useVideoConfig(), t = f / FPS, spec: MapSpec = MAP;
  const [fontH] = useState(() => delayRender('fonts'));
  useEffect(() => { Promise.all(['400 40px "Archivo Black"', '800 40px Poppins', '700 40px Poppins'].map((x) => document.fonts.load(x))).then(() => continueRender(fontH)); }, [fontH]);
  const cam: Cam = useMemo(() => camAt(spec.keys, t), [t]);
  const V = useMemo(() => viewAt(spec, t, FPS, W, H), [t]), P = useMemo(() => viewProjector(V, W, H), [V]);
  const on = spec.items.filter((it) => t >= it.from - 0.01 && t <= it.to + 0.01);
  const g = spec.ges;
  // C3.1: a route with `arc` is lifted above / sunk below the ground (extras.tsx); other routes are projected as before
  const gnd = (lo: number, la: number) => groundAt(spec.ground, lo, la);
  const routePts = (it: Extract<Item, {k: 'route'}>) => (it.arc ? arcPoints(it, P, gnd) : it.path.map(([lo, la]) => P(lo, la)));
  return <AbsoluteFill style={{background: '#06121c', overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transform: `scale(${width / W})`, transformOrigin: '0 0'}}>
      {g ? <>
        <Img src={staticFile(`${g.dir}/${g.prefix}${pad(V.frame, g.digits)}.${g.ext}`)} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, objectFit: 'cover',
          filter: 'saturate(1.12) contrast(1.06)', transformOrigin: '0 0', transform: V.push ? `translate(${V.push.tx}px, ${V.push.ty}px) scale(${V.push.z})` : undefined}} />
        {V.fade ? <Img src={staticFile(`${g.dir}/${g.prefix}${pad(V.fade.frame, g.digits)}.${g.ext}`)} style={{position: 'absolute', left: 0, top: 0, width: W, height: H,
          objectFit: 'cover', filter: 'saturate(1.12) contrast(1.06)', opacity: V.fade.a, transformOrigin: '0 0',
          transform: V.fade.blend && V.push ? `translate(${V.push.tx}px, ${V.push.ty}px) scale(${V.push.z})` : undefined}} /> : null}
      </> : <StandIn cam={cam} P={P} w={W} h={H} t={t} />}
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <defs>
          <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" /></filter>
          <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8" /></filter>
          <filter id="soft2" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="0" dy="8" stdDeviation="6" floodOpacity="0.5" /></filter>
          {CLEAN ? <CleanDefs /> : null}
        </defs>
        {on.map((it, i) => it.k === 'region' ? (CLEAN ? <RegionC key={i} it={it} t={t} P={P} id={`r${spec.items.indexOf(it)}`} /> : <Region key={i} it={it} t={t} P={P} />)
          : it.k === 'route' ? (CLEAN ? <RouteC key={i} it={it} t={t} P={P} pts={it.arc ? routePts(it) : undefined} /> : <Route key={i} it={it} t={t} P={P} />)
          : it.k === 'ripple' ? <RippleC key={i} it={it} t={t} P={P} /> : null)}
        {on.map((it, i) => it.k === 'pin' ? (CLEAN ? <PinC key={i} it={it} t={t} f={f} P={P} /> : <Pin key={i} it={it} t={t} f={f} P={P} />) : null)}
      </svg>
      {on.map((it, i) => {
        const movers = it.k === 'route' && it.movers ? it.movers.map((m, j) => {
          if (t < m.from || t > m.to) return null;
          const pts = routePts(it), u = smooth((t - m.from) / (m.to - m.from)), p = along(pts, m.reverse ? 1 - u : u);
          const a = clamp((t - m.from) / 0.2) * clamp((m.to - t) / 0.2);
          return <div key={`${i}m${j}`} style={{position: 'absolute', left: p.x, top: p.y, transform: 'translate(-50%,-50%)', opacity: a, width: 112, height: 112, borderRadius: 56,
            background: '#fff', boxShadow: '0 8px 20px rgba(0,0,0,.55)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Icon name={m.icon} size={78} color="#1b1f24" /></div>;
        }) : null;
        if ((it.k === 'region' || it.k === 'route') && it.label) {
          const at = it.labelAt ?? (it.k === 'region' ? centroid(it.ring) : it.path[Math.floor(it.path.length / 2)]), p = P(at[0], at[1]);
          const la = smooth((t - it.from - 0.35) / 0.3) * clamp((it.to - t) / 0.25), ls = 0.6 + 0.4 * pop(f, it.from + 0.35, FPS);
          return <React.Fragment key={i}>{CLEAN ? <LabelC x={p.x} y={p.y} text={it.label} a={la} s={ls} tone={it.k === 'region' ? it.color : it.color ?? 'gold'} />
            : <Label x={p.x} y={p.y} text={it.label} a={la} s={ls} />}{movers}</React.Fragment>;
        }
        if (movers) return <React.Fragment key={i}>{movers}</React.Fragment>;
        if (it.k === 'label') { const p = P(it.at[0], it.at[1]), L = CLEAN ? LabelC : Label; return <L key={i} x={p.x} y={p.y + (it.dy ?? 0)} text={it.text} size={it.size} a={life(it, t, 0.25, 0.25)} s={0.6 + 0.4 * pop(f, it.from, FPS)} />; }
        if (it.k === 'pin' && it.label) { const p = P(it.at[0], it.at[1]), L = CLEAN ? LabelC : Label; return <L key={i} x={p.x} y={p.y - 205} text={it.label} a={smooth((t - it.from - 0.25) / 0.25) * clamp((it.to - t) / 0.25)} s={0.6 + 0.4 * pop(f, it.from + 0.25, FPS)} tone="red" />; }
        if (it.k === 'icon' && CLEAN) return <IconC key={i} it={it} t={t} f={f} P={P} />;
        if (it.k === 'icon') { const p = P(it.at[0], it.at[1]), s = pop(f, it.from, FPS) * (1 + (it.pulse ? 0.18 * beat(t - it.from, it.pulse) : 0));
          return <div key={i} style={{position: 'absolute', left: p.x + (it.dx ?? 0), top: p.y + (it.dy ?? 0), transform: `translate(-50%,-50%) scale(${s})`, opacity: clamp((it.to - t) / 0.25)}}>
            <Icon name={it.name} size={it.size ?? 120} color={it.color ? TONE[it.color] : undefined} style={{filter: 'drop-shadow(0 8px 12px rgba(0,0,0,.65))'}} /></div>; }
        if (it.k === 'chips') return CLEAN ? <ChipsC key={i} it={it} t={t} f={f} P={P} /> : <Chips key={i} it={it} t={t} f={f} P={P} />;
        if (it.k === 'tag') { const p = it.at ? P(it.at[0], it.at[1]) : {x: W / 2, y: it.y ?? 900}; return <Tag key={i} x={p.x} y={p.y + (it.dy ?? 0)} text={it.text} s={pop(f, it.from, FPS)} a={clamp((it.to - t) / 0.25)} />; }
        if (it.k === 'sign') { const p = P(it.at[0], it.at[1]); return <Sign key={i} x={p.x} y={p.y + (it.dy ?? 0)} text={it.text} s={pop(f, it.from, FPS)} a={clamp((it.to - t) / 0.25)} />; }
        return null;
      })}
      {on.map((it, i) => it.k === 'night' ? <div key={i} style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 40%, rgba(10,20,60,.45), rgba(2,6,22,.82))', opacity: life(it, t, 0.6, 0.6), mixBlendMode: 'multiply'}} /> : null)}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.38) 100%)'}} />
      {CLEAN ? <Scrims /> : null}
      {on.map((it, i) => it.k === 'gauge' ? <GaugeC key={i} it={it} t={t} f={f} P={P} /> : it.k === 'section' ? <SectionC key={i} it={it} t={t} f={f} />
        : it.k === 'note' ? <NoteC key={i} it={it} t={t} f={f} /> : it.k === 'calendar' ? <CalendarC key={i} it={it} t={t} f={f} />
        : it.k === 'journey' ? <JourneyC key={i} it={it} t={t} f={f} /> : it.k === 'follow' ? <FollowC key={i} it={it} t={t} f={f} /> : null)}
      {on.map((it, i) => it.k === 'title' ? (CLEAN ? <TitleC key={i} it={it} t={t} f={f} /> : <Title key={i} it={it} t={t} f={f} />) : it.k === 'year' ? <Year key={i} it={it} t={t} f={f} />
        : it.k === 'counter' ? (CLEAN ? <CounterC key={i} it={it} t={t} f={f} /> : <Counter key={i} it={it} t={t} f={f} />) : it.k === 'people' ? <People key={i} it={it} t={t} f={f} /> : null)}
      {on.map((it, i) => it.k === 'stamp' ? <StampC key={i} it={it} t={t} f={f} /> : null)}
      {CLEAN ? <CaptionsC t={t} f={f} words={WORDS} caps={CAPS} /> : <Captions t={t} f={f} />}
    </div>
  </AbsoluteFill>;
};
