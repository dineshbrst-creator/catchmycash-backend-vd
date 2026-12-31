// "Rose Garden se Mohali ke PCA Stadium tak?": the 50 s story, with or without the follow card. Every number is a frame of the story (30 fps); cuts, labels and beats are in edit.ts, words in captions.json.
// Google Earth frames are drawn 1:1; nothing covers their logo or the provider's name. Everything on the maps is drawn here at the real place (places.ts) with the camera that Earth Studio tracked (ges/track_*.json).
// No line of the channel and no pin on its end stands on a real map (the owner's rule, D128). 3D frames: PUBLIC_DIR/<REMOTION_MODEL or model_v1>, drop icons: PUBLIC_DIR/icons.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/500.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import '@fontsource/archivo-black/400.css';
import {projector, trackPose} from '../../../../engine/map/geo';
import {AQUA, Captions, Chip, CommentBar, Drop, FONT, FOREST, Follow, HEAD, Handle, HookWords, INK, INKED, IVORY, Km, MARIGOLD, MODEL, Pinch, Rain, Ripple, Sparks, Spray, Stops, Svg, Tag, Titles, clamp, full, landing, mix, ramp, smooth, type XY} from './art';
import {BAR, BEAT, CARD, CARD_LEN, CHIPS, DUO, FADES, FAR, HANDLE, HOP, KM, LAND, NEAR, OVAL, PINCH, RAIN, RIVER, SEGS, STOPS, STORY, TITLES, TRAVEL, WAY, modelFrame, segAt} from './edit';
import {TRACKS} from './ges/tracks';
import {CHOE_CITY, CHOE_SOUTH, POINTS} from './places';
import {PROFILE} from '../../profile';
import captions from './captions.json';
import trackR from './blender/track_R.json';
import trackS from './blender/track_S.json';

const pad = (n: number, k: number) => String(n).padStart(k, '0');
const Model: React.FC<{f: number; id: string; style?: React.CSSProperties}> = ({f, id, style}) => <Img src={staticFile(`${MODEL}/${SEGS.find((s) => s.id === id)!.src}${pad(modelFrame(id, f), 4)}.jpg`)} style={{...full, ...style}} />;

// ---------------------------------------------------------------- Google Earth, with the camera it was tracked with
const ZERO: Record<string, number> = Object.fromEntries(SEGS.filter((s) => s.kind === 'map').map((s) => [s.src, s.zero!])), LEN: Record<string, number> = {E01_Rose_Garden_v2: 151, E02_Sectors: 151, E03_PCA_Mohali: 151, E04_Beyond_Mohali: 181, E05_Ghaggar: 121};
const idx = (n: string, f: number) => clamp(f - ZERO[n], 0, LEN[n] - 1), lens = (n: string, f: number) => { const t = TRACKS[n]; return projector(trackPose(t, idx(n, f)), {w: 1080, h: 1920, fovV: t.fovV}); };
const HIGH: Record<string, number> = {'Rose Garden': 372, 'NCC-01 Sector 36': 355, 'NCC-02 Sector 53': 352, 'PCA Stadium': 341};      // Earth Studio's ground there (shots.ts)
const jpeg = (n: string, f: number) => staticFile(`${n}/footage/${n}_${pad(idx(n, f), 3)}.jpeg`);
const Provider: React.FC = () => <div style={{position: 'absolute', left: 572, top: 1750, fontFamily: FONT, fontWeight: 500, fontSize: 34, lineHeight: '44px', color: '#fff', textShadow: '0 0 5px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6)'}}>Airbus</div>;
const Above: React.FC<{children: React.ReactNode}> = ({children}) => <Svg><clipPath id="logo"><rect width={1080} height={1712} /></clipPath><g clipPath="url(#logo)">{children}</g></Svg>;   // nothing drawn on a map reaches the Google Earth logo
/** a point of the mapped channel, km from its start in Chandigarh */
const WAYLINE = [...CHOE_CITY, ...CHOE_SOUTH] as number[][], KMS = WAYLINE.reduce<number[]>((s, p, i) => [...s, i ? s[i - 1] + Math.hypot((p[0] - WAYLINE[i - 1][0]) * 95.7, (p[1] - WAYLINE[i - 1][1]) * 110.9) : 0], []);
const along = (km: number) => { const i = Math.max(1, KMS.findIndex((x) => x >= km)), u = (km - KMS[i - 1]) / (KMS[i] - KMS[i - 1] || 1); return [mix(WAYLINE[i - 1][0], WAYLINE[i][0], u), mix(WAYLINE[i - 1][1], WAYLINE[i][1], u)]; };

const Earth: React.FC<{n: string; f: number}> = ({n, f}) => { const p = lens(n, f), at = (name: string): XY => p(POINTS[name][0], POINTS[name][1], HIGH[name]);
  let on: React.ReactNode = null;
  if (n === 'E01_Rose_Garden_v2') { const q = at('Rose Garden'), t = f - LAND.hit, l = landing(t, LAND.hit - LAND.from, 1250), w = mix(290, 300, smooth(t / 120)), d = f - DUO.a, k = settleIn(d), hop = (a: number) => { const h = f - a; return h > 0 && h < 14 ? Math.sin((h / 14) * Math.PI) * 60 : 0; }, rain = ramp(f, RAIN[0], RAIN[0] + 14) * (1 - ramp(f, RAIN[1] - 14, RAIN[1])), dx = 812, dy = q.y + 60;
    on = <><Above>{t >= 0 ? <Ripple f={f} a={LAND.hit} x={q.x} y={q.y} r={w * .78} flat={.55} /> : null}{rain > 0 ? <><linearGradient id="wet" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0E3A44" /><stop offset=".72" stopColor="#0E3A44" /><stop offset="1" stopColor="#0E3A44" stopOpacity={0} /></linearGradient><rect width={1080} height={1712} fill="url(#wet)" opacity={.30 * rain} /></> : null}{rain > 0 ? RINGS.map(([x, y, s], i) => { const u = ((f * .9 + s) % 40) / 26; return u < 1 ? <ellipse key={i} cx={x} cy={y} rx={78 * u + 8} ry={(78 * u + 8) * .55} fill="none" stroke="#E6FBF7" strokeWidth={6 * (1 - .5 * u)} opacity={rain * .95 * (1 - u)} /> : null; }) : null}{TITLES[0].a <= f ? [0, 9, 18].map((e) => { const u = (f - TITLES[0].a - e) / 30; return u > 0 && u < 1 ? <ellipse key={e} cx={q.x} cy={q.y} rx={160 + 620 * u} ry={(160 + 620 * u) * .55} fill="none" stroke={AQUA} strokeWidth={10 * (1 - u)} opacity={.9 * (1 - u)} /> : null; }) : null}</Above>
      <Drop n={1} turn={[5, (f - LAND.turn) / 12]} x={q.x} y={q.y} w={w} up={l.up + hop(DUO.a)} squash={l.squash} o={l.o} />{d >= 0 && f < DUO.b ? <Drop n={4} x={dx} y={dy} w={250 * (.6 + .4 * k)} up={40 + hop(DUO.a + 9)} o={clamp((d + 1) / 4) * (1 - ramp(f, DUO.b - 8, DUO.b))} shade={0} /> : null}<Above><Spray t={t} x={q.x} y={q.y} w={300} /></Above><div style={{...full, WebkitMaskImage: 'linear-gradient(#000 0 82%, transparent 88%)'}}><Rain f={f} k={rain} /><Rain f={f + 37} k={rain * .8} /></div></>; }
  if (n === 'E02_Sectors') { const S = STOPS.map((s) => ({...s, q: at(s.p)})), h = (f - HOP.a) / (HOP.b - HOP.a), A = S[0].q, B = S[1].q;
    on = <><Above>{S.map((s) => f >= s.at ? <Ripple key={s.n} f={f} a={s.at} x={s.q.x} y={s.q.y} r={s.w * .72} flat={.55} /> : null)}</Above>
      {S.map((s, i) => { const t = f - s.at, l = landing(t); return (i ? t < 0 : t < -9) ? null : <Drop key={s.n} n={s.n} x={s.q.x} y={s.q.y} w={s.w} up={l.up} squash={l.squash} o={l.o} />; })}
      {h > 0 && h < 1 ? <Drop n={5} x={mix(A.x, B.x, smooth(h) * .4 + h * .6)} y={mix(A.y, B.y, h)} w={120} up={Math.sin(h * Math.PI) * 420} rot={mix(26, -26, h)} shade={.6} /> : null}
      {S.map((s) => <Tag key={s.n} f={f} a={s.tag[0]} b={s.tag[1]} x={Math.min(s.q.x, 900)} y={s.q.y + s.dy} t={s.t} sub={s.sub} col={MARIGOLD} />)}<Above>{S.map((s) => <Spray key={s.n} t={f - s.at} x={s.q.x} y={s.q.y} w={s.w} />)}</Above></>; }
  if (n === 'E03_PCA_Mohali') { const O = OVAL, q = at('PCA Stadium'), e = p(POINTS['PCA Stadium'][0] + .107 / 95.7, POINTS['PCA Stadium'][1], 341), r = Math.hypot(e.x - q.x, e.y - q.y), t = f - O.name, u = ramp(f, O.a, O.a + 16), left = 1 - clamp((f - O.guess) / (O.name - O.guess)), C = 2 * Math.PI * r, l = landing(f - O.a - 6), w = 250, y = q.y - r - 16;
    on = <><Above>{f >= O.a ? <g fill="none" strokeLinecap="round"><circle cx={q.x} cy={q.y} r={r} stroke="rgba(6,42,32,.62)" strokeWidth={18} opacity={u} /><circle cx={q.x} cy={q.y} r={r} stroke={t < 0 ? IVORY : MARIGOLD} strokeWidth={10} strokeDasharray={`${C * u * (t < 0 && f >= O.guess ? left : 1)} ${C * 2}`} transform={`rotate(-90 ${q.x} ${q.y})`} />{t >= 0 && t < 34 ? [0, 9].map((g) => { const v = clamp((t - g) / 25); return v > 0 && v < 1 ? <circle key={g} cx={q.x} cy={q.y} r={r * (1 + .9 * v)} stroke={MARIGOLD} strokeWidth={12 * (1 - v)} opacity={1 - v} /> : null; }) : null}</g> : null}</Above>
      {f >= O.a - 3 ? <Drop n={4} turn={[5, t / 12]} x={q.x} y={y} w={w} up={l.up} squash={l.squash + (t < 0 && f > O.guess ? .035 * Math.sin((f - O.guess) * .62) : 0)} o={l.o * (1 - ramp(f, O.b - 8, O.b))} shade={0} glow={t >= 0 ? .9 * Math.exp(-t / 24) : 0} /> : null}<Above><Sparks t={t} x={q.x} y={y - w * .5} r={w * .62} /></Above></>; }
  if (n === 'E04_Beyond_Mohali') { const T = TRAVEL, u = smooth((f - T.a) / (T.b - T.a)) * .55 + .45 * clamp((f - T.a) / (T.b - T.a)), g = along(mix(T.from, T.to, u)), q = p(g[0], g[1], 310), w = mix(T.w[0], T.w[1], u), t = f - T.a;
    on = <>{t >= 0 ? <><Above><Ripple f={f} a={T.a} x={q.x} y={q.y} r={w * .6} flat={.55} o={.8} /></Above><Drop n={5} x={q.x} y={q.y} w={w} up={10 + 14 * Math.abs(Math.sin(t * .16))} o={clamp((t + 1) / 6)} rot={5 * Math.sin(t * .11)} glow={.5} /></> : null}
      {FAR.map((m) => { const c = at(m.p); return <Tag key={m.p} f={f} a={m.a} b={m.b} x={c.x + m.dx} y={c.y + m.dy} side={m.side} t={m.t} sub={m.sub} col={MARIGOLD} />; })}<Pinch f={f} a={PINCH[0]} b={PINCH[1]} /></>; }
  if (n === 'E05_Ghaggar') { const R = RIVER, t = f - R.turn, k = settleIn(f - R.a), y = 1010 + 12 * Math.sin(f * .11), pop = t >= 0 ? .16 * Math.exp(-t / 7) * Math.cos(t * .5) : .02 * Math.sin(f * .21);
    on = f >= R.a ? <><Drop n={6} turn={[5, t / 14]} x={540} y={y} w={R.w * (.7 + .3 * k) * (1 + pop)} o={clamp((f - R.a + 1) / 6)} shade={0} glow={t < 0 ? .55 + .3 * Math.sin(f * .21) : 1 - .5 * clamp(t / 30)} /><Above><Sparks t={t - 5} x={540} y={y - R.w * .5} r={R.w * .62} /></Above></> : null; }
  return <><Img src={jpeg(n, f)} style={full} />{on}<Provider /></>; };
const settleIn = (t: number) => { const u = clamp(t / 14); return t < 0 ? 0 : u >= 1 ? 1 : 1 - Math.exp(-5.2 * u) * Math.cos(6.4 * u) * (1 - u); };
const RINGS = Array.from({length: 34}, (_, i) => { const r = (k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); }; return [60 + 960 * r(1), 420 + 1240 * r(2), 40 * r(3)]; });

const Shot: React.FC<{f: number; id: string}> = ({f, id}) => { const s = SEGS.find((q) => q.id === id)!; return s.kind === 'map' ? <Earth n={s.src} f={f} /> : <Model f={f} id={id} />; };
const Scene: React.FC<{f: number; end?: boolean}> = ({f, end}) => { const q = end ? undefined : FADES.find(([a, b]) => f >= a && f < b); if (!q) return <Shot f={f} id={segAt(f).id} />; const A = segAt(q[0]), B = segAt(q[1]); return <><Shot f={f} id={A.id} /><div style={{...full, opacity: smooth((f - q[0] + 1) / (q[1] - q[0] + 1))}}><Shot f={f} id={B.id} /></div></>; };

type Pt = Record<string, number[][]>;
const Over: React.FC<{f: number}> = ({f}) => { const s = (trackS as unknown as Pt).choe[clamp(f - 774, 0, 120)], K = KM;
  return <><Tag f={f} a={NEAR.a} b={NEAR.b} x={s[0] + NEAR.dx} y={s[1] + NEAR.dy} side={NEAR.side} t={NEAR.t} sub={NEAR.sub} col={AQUA} />{WAY.map((m) => { const q = (trackR as unknown as Pt)[m.p][clamp(f - 1185, 0, 315)]; return <Tag key={m.a} f={f} a={m.a} b={m.b} x={q[0] + m.dx} y={q[1] + m.dy} side={m.side} t={m.t} sub={m.sub} col={MARIGOLD} />; })}
    <Km f={f} a={K.a} b={K.b} km={70 * smooth((f - K.run[0]) / (K.run[1] - K.run[0]))} sub={K.sub} /></>; };

// the follow card hangs over the blurred last picture; behind it the first picture of the reel comes back
const Card: React.FC<{f: number}> = ({f}) => { const c = ramp(f, BEAT.out, BEAT.out + 12), k = 1 - c, t = f - CARD, blur = 18 * k * clamp((t + 2) / 6);
  return <><div style={{...full, filter: blur > 0 ? `blur(${blur.toFixed(2)}px)` : undefined, transform: `scale(${1 + .05 * k * clamp((t + 2) / 6)})`}}>{c < 1 ? <Model f={CARD - 1} id="R01" /> : null}<Model f={CARD} id="O02" style={{opacity: c}} /></div><div style={{...full, background: `radial-gradient(circle at 50% 42%, rgba(30,120,86,.46), rgba(4,30,22,.88) 82%)`, opacity: k * clamp((t + 2) / 6)}} />
    {f < BEAT.out + 13 ? <div style={{opacity: 1 - ramp(f, BEAT.out + 1, BEAT.out + 11)}}><Follow f={f} a={CARD + 1} tap={BEAT.tap} handle={PROFILE.handle} lines={['Tricity ke interesting facts', 'aur updates, sabse pehle']} /></div> : null}</>; };

const fontsReady = () => Promise.all(['500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '800 40px Poppins', '400 40px "Archivo Black"'].map((x) => document.fonts.load(x)));
// the Reel's cover (a still, not in the video): the hook's rose and its drop, with the "?" that is open to the end. The words stand inside Instagram's 3:4 crop (y 240-1680)
export const Cover: React.FC = () => { const [h] = useState(() => delayRender('fonts')); useEffect(() => { fontsReady().then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: INK}}><div style={{width: 1080, height: 1920, position: 'relative', overflow: 'hidden'}}><Model f={15} id="O01" /><div style={{...full, background: 'linear-gradient(rgba(6,42,32,.62) 0, rgba(6,42,32,.36) 26%, transparent 42%, transparent 74%, rgba(6,42,32,.72) 88%)'}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 262, textAlign: 'center', whiteSpace: 'nowrap'}}><div style={{fontFamily: FONT, fontWeight: 800, fontSize: 56, lineHeight: '70px', color: IVORY, ...INKED(14)}}>Chandigarh ke Rose Garden se</div><div style={{fontFamily: HEAD, fontSize: 158, lineHeight: '166px', letterSpacing: -3, ...INKED(28)}}><div style={{color: MARIGOLD}}>EK BOOND</div><div style={{color: IVORY, fontSize: 142, lineHeight: '152px'}}>KAHAN TAK?</div></div></div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1560, textAlign: 'center', fontFamily: FONT, fontWeight: 700, fontSize: 36, color: IVORY, letterSpacing: 1}}>3D illustration / {PROFILE.handle}</div></div></AbsoluteFill>; };

export const Reel: React.FC<{captions: boolean; card: boolean}> = ({captions: show, card}) => {
  const g = useCurrentFrame(), {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts')), inCard = card && g >= CARD && g < CARD + CARD_LEN, end = g >= CARD + (card ? CARD_LEN : 0), f = end && card ? g - CARD_LEN : g;
  useEffect(() => { fontsReady().then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: FOREST}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0', color: IVORY}}>
    {inCard ? <Card f={g} /> : <><Scene f={f} end={end} />{!card && f >= CARD && f < CARD + 5 ? <Model f={CARD - 1} id="R01" style={{opacity: 1 - (f - CARD + 1) / 6}} /> : null}<Over f={f} /><Stops f={f} /><Chip f={f} list={CHIPS} /><Handle f={f} a={HANDLE[0]} b={HANDLE[1]} text={PROFILE.handle} /><Titles f={f} list={TITLES} /><HookWords f={f >= CARD ? f - STORY : f} /><CommentBar f={f} a={BAR.a} b={BAR.b} text={BAR.t} />{show ? <Captions f={f} data={captions as any} end={CARD} /> : null}</>}</div></AbsoluteFill>;
};
