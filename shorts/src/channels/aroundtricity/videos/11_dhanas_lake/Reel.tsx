// "Dhanas Lake: ye kya tair raha hai?": the story (54.7 s) with or without the follow scene (with it exactly 60 s). Every number is a frame of the reel (30 fps); cuts, labels and beats are in edit.ts, words in captions.json.
// Google Earth frames are drawn 1:1; nothing covers their logo or the provider's name. What stands on the maps is drawn here at the real place (places.ts) with the camera of the shot (ges/tracks.ts).
// No line of electricity between the lake and an office: there is none (the kit's rule). The dashed line is a distance; the cable is there only to be cut.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/500.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import '@fontsource/archivo-black/400.css';
import {projector, trackPose} from '../../../../engine/map/geo';
import {AQUA, Across, Bubble, Burst, Cable, Captions, Chip, Ding, FONT, FOREST, Float, HereArrow, HookWords, INK, IVORY, MARIGOLD, MODEL, Marks, PIC, Pill, Ripple, Slam, Snip, Sparks, Svg, Tag, Target, Titles, clamp, dOf, full, landing, mix, ramp, settle, smooth, type XY} from './art';
import {Air, Count, End, Jets, Meter, MeterNote, Site} from './middle';
import {BILL, BOLT, CABLE, CALL, CARD, CARD_LEN, CHIPS, FADES, FAR, HERE, HOW, RING, SAT, SEGS, SIZE, STORY, TITLES, TWIST, mapFrame, modelFrame, segAt} from './edit';
import {TRACKS} from './ges/tracks';
import {RAFT, SECTOR9, SECTOR9_MID, from} from './places';
import captions from './captions.json';
import callWords from './captions_call.json';
import callPoints from './blender/follow_points.json';
import points from './blender/hook_points.json';

const pad = (n: number, k: number) => String(n).padStart(k, '0'), DRAFT = MODEL.startsWith('draft'), seg = (id: string) => SEGS.find((s) => s.id === id)!;
const Model: React.FC<{f: number; id: string; style?: React.CSSProperties}> = ({f, id, style}) => <Img src={staticFile(`${MODEL}/${seg(id).src}${pad(modelFrame(id, f), 4)}.jpg`)} style={{...full, ...style}} />;

// ---------------------------------------------------------------- the maps
const GROUND = 368;                                                         // the lake's height in Earth Studio (shots.ts)
const lens = (id: string, f: number) => { const t = TRACKS[seg(id).src], p = projector(trackPose(t, mapFrame(id, f)), {w: 1080, h: 1920, fovV: t.fovV}); return (q: readonly number[]): XY => p(q[0], q[1], GROUND); };
const jpeg = (id: string, f: number) => { const n = seg(id).src; return staticFile(`${n}/footage/${n}_${pad(mapFrame(id, f), n === '03_Four_Km' ? 3 : 2)}.jpeg`); };
const Provider: React.FC = () => <div style={{position: 'absolute', left: DRAFT ? 60 : 572, top: 1750, fontFamily: FONT, fontWeight: 500, fontSize: DRAFT ? 30 : 34, lineHeight: '44px', color: '#fff', textShadow: '0 0 5px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6)'}}>{DRAFT ? 'TEST MAP: your Earth Studio render comes here' : 'Airbus'}</div>;
const Above: React.FC<{children: React.ReactNode}> = ({children}) => <Svg><clipPath id="logo"><rect width={1080} height={1712} /></clipPath><g clipPath="url(#logo)">{children}</g></Svg>;   // nothing drawn on a map reaches the Google Earth logo
const half = (at: (q: readonly number[]) => XY) => { const a = at(from(-38, 0)), b = at(from(38, 0)); return Math.hypot(a.x - b.x, a.y - b.y) / 2; };        // the plant's half width on the screen

/** 01, from the lake to space and back */
const Space: React.FC<{f: number; id: string}> = ({f, id}) => { const at = lens(id, f), q = at(RAFT), h = half(at), r = Math.max(h * 1.32, 54), R = RING, o = id === 'E01' ? ramp(f, R.a, R.a + 8) : ramp(f, R.a2 + 2, R.a2 + 8) * (1 - ramp(f, R.b2 - 14, R.b2 - 4)), S = SAT, t = f - S.a, v = clamp(t / (S.b - S.a)), sx = mix(1290, -70, v), sy = 640 - 150 * Math.sin(v * Math.PI), beam = ramp(f, S.a + 7, S.a + 15) * (1 - ramp(f, S.b - 13, S.b - 5));
  return <>{id === 'E01' ? <><Above><linearGradient id="beam" gradientUnits="userSpaceOnUse" x1={sx} y1={sy} x2={q.x} y2={q.y}><stop offset="0" stopColor="#DFFFFA" stopOpacity={.62} /><stop offset="1" stopColor={AQUA} stopOpacity={.16} /></linearGradient><path d={`M${sx} ${sy + 40}L${q.x - r} ${q.y}L${q.x + r} ${q.y}Z`} fill="url(#beam)" opacity={beam * (.8 + .2 * Math.sin(f * 1.1))} /></Above></> : null}
    <Above><Target f={f} x={q.x} y={q.y} r={r} o={o} /></Above>
    {id === 'E01' ? <><Img src={PIC(8)} style={{position: 'absolute', left: sx - 170, top: sy - 170, width: 340, height: 340, transform: `rotate(${mix(9, -9, v)}deg)`, filter: 'drop-shadow(0 16px 18px rgba(2,20,14,.45))'}} /><Pill f={f} a={S.say[0]} b={S.say[1]} x={540} y={346} t={S.label} size={52} /><Bubble f={f} a={HERE.a} b={HERE.b} x={772} y={1150} to={{x: q.x + r * .8, y: q.y + r * .8}} t={HERE.t} tilt={4} gold /></> : null}</>; };

/** 03, the second question: made here, paid there, no cable between. How? */
const FourKm: React.FC<{f: number}> = ({f}) => { const at = lens('E03', f), p = at(RAFT), z = at(SECTOR9_MID), h = half(at), L = Math.hypot(z.x - p.x, z.y - p.y) || 1, d = {x: (z.x - p.x) / L, y: (z.y - p.y) / L}, zoom = smooth((f - 974) / 62);
  const B = BOLT, bt = f - B.hit, bl = landing(bt, B.hit - B.a, 1050), bw = mix(330, 210, zoom), pulse = bt >= 0 ? .55 + .35 * Math.sin(f * .24) : 0;
  const C = BILL, ct = f - C.a, go = clamp((f - C.go) / (C.there - C.go)), s = Math.min(L, mix(0, 780, smooth(go) * .6 + go * .4)), aside = 235 * (1 - smooth(go / .5)), b = {x: p.x + d.x * s + d.y * aside, y: p.y + d.y * s - d.x * aside}, cw = mix(200, 270, go) * (.35 + .65 * settle(ct / 12)), home = f - C.there, hop = go > 0 && go < 1 ? 26 * Math.abs(Math.sin((f - C.go) * .22)) : 0, ask = f >= HOW.a ? .07 * Math.sin((f - HOW.a) * .55) : 0;
  const F = FAR, line = f >= F.a && f < F.b && s > 330, m0 = 62, m1 = s - cw * .98, area = ramp(f, F.area[0], F.area[0] + 12), A: XY = {x: p.x + d.x * m0, y: p.y + d.y * m0}, Z: XY = {x: p.x + d.x * Math.max(m0 + 10, m1), y: p.y + d.y * Math.max(m0 + 10, m1)}, lo = clamp((f - F.a + 1) / 6) * (1 - ramp(f, F.b - 6, F.b)), mid: XY = {x: (A.x + Z.x) / 2, y: (A.y + Z.y) / 2}, r = Math.atan2(d.y, d.x) * 180 / Math.PI;
  const K = CABLE, plug = {x: p.x + d.x * 40, y: p.y + d.y * 40}, sock = {x: z.x, y: z.y - 262}, cutAt = {x: (plug.x + sock.x) / 2 + 150, y: (plug.y + sock.y) / 2};
  return <><Above>{area > 0 ? <g opacity={area}><path d={dOf(SECTOR9.map((q) => at(q)), true)} fill={MARIGOLD} fillOpacity={.26 + .06 * Math.sin(f * .2)} stroke={MARIGOLD} strokeWidth={6} strokeLinejoin="round" /></g> : null}{bt >= 0 ? <Ripple f={f} a={B.hit} x={p.x} y={p.y} r={Math.max(h * 1.9, 92)} col={MARIGOLD} /> : null}
      {line ? <g opacity={lo} fill="none" strokeLinecap="round" strokeLinejoin="round">{([['rgba(6,42,32,.62)', 15], [IVORY, 7]] as const).map(([c, w]) => <g key={w} stroke={c} strokeWidth={w}><path d={dOf([A, Z])} strokeDasharray={w === 7 ? '4 22' : undefined} />{([[A, r], [Z, r + 180]] as const).map(([q, e], i) => <path key={i} d="M24 -18L0 0L24 18" transform={`translate(${q.x} ${q.y}) rotate(${e})`} />)}</g>)}</g> : null}</Above>
    <Cable f={f} p={plug} q={sock} />
    <Float n={5} x={p.x} y={p.y + 14} w={bw} up={bl.up} squash={bl.squash} o={bt < -9 ? 0 : bl.o} glow={pulse} /><Above><Sparks t={bt} x={p.x} y={p.y - bw * .45} r={bw * .62} /></Above>
    {ct >= 0 ? <Float n={3} x={b.x} y={b.y + 10} w={cw * (1 + ask)} up={hop} rot={go > 0 && go < 1 ? 5 * Math.sin((f - C.go) * .22) : 0} squash={home >= 0 ? -.22 * Math.exp(-home / 5.5) * Math.cos(home * .62) : 0} o={clamp((ct + 1) / 4)} glow={f >= HOW.a ? .8 : 0} /> : null}
    <Tag f={f} a={B.tag[0]} b={B.tag[1]} x={p.x} y={p.y + h + 92} t="Bijli yahaan bani" sub="Dhanas Lake" col={MARIGOLD} />
    <Pill f={f} a={F.km} b={F.b} x={mid.x} y={mid.y} t={F.t} sub={F.sub} size={76} gold />
    <Tag f={f} a={F.tag[0]} b={F.tag[1]} x={z.x + 128} y={z.y - 60} side={1} t="Sector 9" sub="Chandigarh" col={MARIGOLD} />
    <Snip f={f} x={cutAt.x} y={cutAt.y} /><Pill f={f} a={K.ask} b={K.cut} x={322} y={cutAt.y - 30} t={K.q} size={64} tilt={-3} /><Pill f={f} a={K.cut} b={K.b} x={322} y={cutAt.y - 30} t={K.t} size={104} bg="#D93A24" tilt={-5} />
    <Slam f={f} a={HOW.a} b={HOW.b + 30} hit={HOW.a + 5} t={HOW.t} y={cutAt.y - 110} size={200} tilt={-3} /></>; };

const Shot: React.FC<{f: number; id: string}> = ({f, id}) => { const s = seg(id); return s.kind === 'model' ? <Model f={f} id={id} /> : TRACKS[s.src] ? <><Img src={jpeg(id, f)} style={full} />{id === 'E03' ? <FourKm f={f} /> : id === 'E02' ? <Site f={f} at={lens(id, f)(RAFT)} r={half(lens(id, f)) * 1.24} /> : <Space f={f} id={id} />}<Provider /></> : null; };
const Scene: React.FC<{f: number}> = ({f}) => { const q = FADES.find(([a, b]) => f >= a && f < b); if (!q) return <Shot f={f} id={segAt(f).id} />; const A = segAt(q[0]), B = segAt(q[1]); return <><Shot f={f} id={A.id} /><div style={{...full, opacity: smooth((f - q[0] + 1) / (q[1] - q[0] + 1))}}><Shot f={f} id={B.id} /></div></>; };

/** the size across: first on the 3D picture (hook_points.json), then on the real one; the line stands just below the plant */
const Size: React.FC<{f: number}> = ({f}) => { const S = SIZE; if (f < S.a || f >= S.b) return null; const P = points as unknown as Record<string, Record<string, number[]>>, xy = (n: string): XY => { if (f >= 116) { const a = lens('E01', f), k = {w: [-38, -3.4], e: [38, 3.4], s: [3.4, -36.2], mid: [0, 0]}[n]!; return a(from(k[0], k[1])); } const q = P[n][f]; return {x: q[0], y: q[1]}; }, m = xy('mid'), s = xy('s'), k = 1.3, off = {x: (s.x - m.x) * k, y: (s.y - m.y) * k}, w = xy('w'), e = xy('e');
  return <Across f={f} a={S.a} b={S.b} p={{x: w.x + off.x, y: w.y + off.y}} q={{x: e.x + off.x, y: e.y + off.y}} t={S.t} />; };

// follow and subscribe: a sign comes out of the lake and the fish do it first (blender/build_follow.py). The scene starts and ends on the reel's own picture of the misty lake, so it can also be left out
const Call: React.FC<{f: number; words: boolean}> = ({f, words}) => { const C = CALL, t = f - CARD, n = t < C.cut ? t + C.lead : t - C.cut, P = callPoints as unknown as Record<string, Record<string, number[]>>, at = (k: string): XY => ({x: P[k][n][0], y: P[k][n][1]}), a = at('follow'), b = at('subscribe'), d = at('bell');
  return <><Img src={staticFile(`${MODEL}/c${pad(n, 4)}.jpg`)} style={full} /><Svg><Sparks t={t - C.hit[0]} x={a.x} y={a.y} r={330} /><Sparks t={t - C.hit[1]} x={b.x} y={b.y} r={330} /><Sparks t={t - C.ding} x={d.x} y={d.y} r={150} /><Ding t={t - C.ding} x={d.x} y={d.y} /></Svg><HereArrow f={t} a={C.arrow[0]} b={C.arrow[1]} /><Burst f={t} at={[C.cut]} />
    <Chip f={0} list={[[0, 1, 'AI + 3D VISUAL']]} />{words ? <Captions f={f} data={callWords as never} end={CARD + C.cut - 4} wait /> : null}</>; };

const fontsReady = () => Promise.all(['500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '800 40px Poppins', '400 40px "Archivo Black"'].map((x) => document.fonts.load(x)));
export const Reel: React.FC<{captions: boolean; card: boolean; from?: number}> = ({captions: show, card, from: f0 = 0}) => {
  const g = useCurrentFrame() + f0, {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts')), inCard = card && g >= CARD && g < CARD + CARD_LEN, f = card && g >= CARD + CARD_LEN ? g - CARD_LEN : g;
  useEffect(() => { fontsReady().then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: FOREST}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0', color: IVORY}}>
    {inCard ? <Call f={g} words={show} /> : <><Scene f={f} /><Size f={f} /><Burst f={f} /><Marks f={f} /><Chip f={f} list={CHIPS} /><Titles f={f} list={TITLES} /><Meter f={f} /><MeterNote f={f} /><Jets f={f} /><Air f={f} /><Count f={f} /><End f={f} /><Slam f={f} a={TWIST.a} b={TWIST.b} hit={TWIST.slam} t={TWIST.t} y={420} size={128} /><HookWords f={f >= CARD ? f - STORY : f} />{show ? <Captions f={f} data={captions.filter((c) => c.rows.flat().slice(-1)[0].e * 30 > f0) as never} end={CARD} /> : null}</>}
  </div></AbsoluteFill>;
};
