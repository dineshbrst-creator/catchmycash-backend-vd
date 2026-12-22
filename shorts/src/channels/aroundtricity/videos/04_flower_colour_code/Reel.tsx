// "Chandigarh ka flower colour code": the 45 s edit. Every number below is a global frame (30 fps, 0-1349).
// 0 photo quiz · 172 Earth 01 · 272 model of the Sector 16 street · 390 Earth 02 · 510 Pink Cassia photo · 604 both streets,
// signs away, plan view · 900 Earth 03 (27/28 road, Arjun inset) · 1110 model today · 1170 Earth 04 · 1342 photo (loop).
// Earth frames are drawn 1:1 with nothing over their attribution; the map graphics use Earth Studio's own camera (ges/track_*.json).
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import {projector, trackPose, type LonLat, type Track} from '../../../../engine/map/geo';
import {Amaltas, Badge, Cassia, CREAM, FONT, GOLD, INK, LEAF, PINK, Plate, Tag, blend, clamp, mix, ramp, settle, smooth} from './art';
import {CHANDI_PATH, SECTORS} from './places';
import {GROUND} from './shots';
import captions from './captions.json';
import anchors from './model_anchors.json';
import T1 from './ges/track_01_Sector16.json';
import T2 from './ges/track_02_Sector27.json';
import T3 from './ges/track_03_DividingRoad.json';
import T4 from './ges/track_04_Chandigarh.json';
import photoAmaltas from './photos/01_Amaltas_Koshy.jpg';
import photoCassia from './photos/02_Pink_Cassia_cuatrok77.jpg';
import photoArjun from './photos/03_Arjun_Lalithamba.jpg';

type XY = {x: number; y: number};
const pad = (n: number, w: number) => String(n).padStart(w, '0');
const full: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1920};
const between = (f: number, a: number, b: number) => f >= a && f <= b;
const PAPER = 'rgb(243,236,224)';                                  // the model's own background

// ---------------------------------------------------------------- photographs: whole pixels, never stretched or recoloured
const Photo: React.FC<{src: string; nat: [number, number]; crop: [number, number, number, number]; zoom?: number; at?: [number, number]; dx?: number; dy?: number}> = ({src, nat, crop, zoom = 1, at = [540, 960], dx = 0, dy = 0}) => {
  const s = Math.max(1080 / crop[2], 1920 / crop[3]), L = 540 - (crop[0] + crop[2] / 2) * s, T = 960 - (crop[1] + crop[3] / 2) * s;
  return <div style={{...full, overflow: 'hidden'}}><Img src={src} style={{position: 'absolute', left: L, top: T, width: nat[0] * s, height: nat[1] * s, transformOrigin: `${at[0] - L}px ${at[1] - T}px`, transform: `translate(${dx}px,${dy}px) scale(${zoom})`}} /></div>;
};
const Yellow: React.FC<{f: number}> = ({f}) => <Photo src={photoAmaltas} nat={[1592, 2232]} crop={[250, 12, 1242, 2208]} zoom={1 + 0.085 * (f < 1000 ? Math.max(0, f) / 172 : 0)} at={[640, 640]} />;
const Pink: React.FC<{f: number}> = ({f}) => { const u = clamp((f - 510) / 95); return <Photo src={photoCassia} nat={[4654, 3506]} crop={[1340, 24, 1944, 3456]} zoom={mix(1.03, 1.12, u)} at={[600, 900]} dx={mix(18, -26, smooth(u))} dy={mix(26, -40, smooth(u))} />; };

// ---------------------------------------------------------------- Google Earth
const Earth: React.FC<{shot: string; i: number}> = ({shot, i}) => <Img src={staticFile(`${shot}/footage/${shot}_${pad(i, 3)}.jpeg`)} style={full} />;
const cam = (tr: Track, i: number) => { const p = projector(trackPose(tr, i), {w: 1080, h: 1920, fovV: tr.fovV}); return (l: LonLat[]): XY[] => l.map(([lo, la]) => p(lo, la, GROUND)); };
const dOf = (P: XY[], close = true) => 'M' + P.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join('L') + (close ? 'Z' : '');
const mid = (P: XY[]): XY => ({x: (Math.min(...P.map((p) => p.x)) + Math.max(...P.map((p) => p.x))) / 2, y: (Math.min(...P.map((p) => p.y)) + Math.max(...P.map((p) => p.y))) / 2});
const Outline: React.FC<{P: XY[]; u: number; col: string; w?: number; o?: number; open?: boolean}> = ({P, u, col, w = 7, o = 1, open}) => u <= 0 || o <= 0 ? null : <g opacity={o} fill="none" strokeLinejoin="round" strokeLinecap="round">
  <path d={dOf(P, !open)} pathLength={1} strokeDasharray={`${u} 1.2`} stroke="rgba(15,17,20,.62)" strokeWidth={w + 7} /><path d={dOf(P, !open)} pathLength={1} strokeDasharray={`${u} 1.2`} stroke={col} strokeWidth={w} /></g>;
const Svg: React.FC<{children: React.ReactNode}> = ({children}) => <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{...full, overflow: 'visible'}}>{children}</svg>;
const Credit: React.FC<{children: React.ReactNode; o?: number}> = ({children, o = 1}) => <div style={{position: 'absolute', left: 60, top: 1416, opacity: o, fontFamily: FONT, fontWeight: 600, fontSize: 26, color: '#fff', textShadow: '0 0 5px rgba(0,0,0,.95), 0 1px 3px rgba(0,0,0,.95), 0 0 14px rgba(0,0,0,.6)'}}>{children}</div>;
const EarthCredit: React.FC<{map?: boolean}> = ({map = true}) => <Credit>Imagery: Google Earth, Airbus{map ? ' • Map lines © OpenStreetMap' : ''}</Credit>;

// ---------------------------------------------------------------- the Blender model
const Model: React.FC<{k: string; f: number; a: number; b: number; style: React.CSSProperties}> = ({k, f, a, b, style}) => <Img src={staticFile(`model/${k}/f${pad(clamp(f, a, b), 4)}.jpg`)} style={style} />;
const PT = [60, 768], PH = 700;                                    // the two panels: Sector 16 above, Sector 27 below
const Panels: React.FC<{f: number; cams: 'B' | 'C'; a: number; b: number; push?: number; o27?: number}> = ({f, cams, a, b, push = 1}) => <>
  <div style={{...full, background: PAPER}} />
  {(['16', '27'] as const).map((k, i) => <div key={k} style={{position: 'absolute', left: 0, top: PT[i], width: 1080, height: PH, overflow: 'hidden', maskImage: i ? undefined : 'linear-gradient(transparent 0, #000 46px)', WebkitMaskImage: i ? undefined : 'linear-gradient(transparent 0, #000 46px)'}}>
    <Model k={cams + k} f={f} a={a} b={b} style={{position: 'absolute', left: 0, top: -10, width: 1080, height: 720, transform: `scale(${push})`}} /></div>)}
</>;
const anchor = (set: string, f: number, n: string, panel: number): XY => { const s = (anchors as any)[set], F = Object.keys(s).map(Number), k = clamp(f, F[0], F[F.length - 1]), q = s[k][n]; return {x: 540 + q[0] * 1080, y: PT[panel] - 10 + 360 + q[1] * 1080}; };
// a loose pencil ring around something
const Ring: React.FC<{c: XY; rx: number; ry: number; u: number; col: string; o?: number}> = ({c, rx, ry, u, col, o = 1}) => {
  if (u <= 0 || o <= 0) return null; const n = 64, P = Array.from({length: n + 1}, (_, i) => { const a = -2.2 + (i / n) * 6.9, g = 1 + 0.045 * Math.sin(a * 2 + 1) + 0.035 * (i / n); return {x: c.x + rx * g * Math.cos(a), y: c.y + ry * g * Math.sin(a)}; });
  return <g opacity={o} fill="none" strokeLinecap="round"><path d={dOf(P, false)} pathLength={1} strokeDasharray={`${u} 1.2`} stroke={CREAM} strokeWidth={14} opacity={0.9} /><path d={dOf(P, false)} pathLength={1} strokeDasharray={`${u} 1.2`} stroke={col} strokeWidth={7} /></g>;
};

// ---------------------------------------------------------------- scenes
const Quiz: React.FC<{f: number}> = ({f}) => {
  const inn = settle((f + 4) / 22), out27 = ramp(f, 163, 172), sway = Math.sin(f / 11) * 1.1 * ramp(f, 100, 118);
  return <><Yellow f={f} />
    <div style={{...full, top: 1180, height: 740, background: 'linear-gradient(rgba(18,16,12,0), rgba(18,16,12,.55))'}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 212, textAlign: 'center', fontFamily: FONT, fontWeight: 800, fontSize: 82, letterSpacing: 9, color: CREAM, textShadow: '0 4px 22px rgba(0,0,0,.75), 0 2px 5px rgba(0,0,0,.6)', opacity: 1 - out27}}>CHANDIGARH</div>
    <Plate n="27" x={685} y={mix(1306, 1290, inn) + 460 * out27 * out27} rot={-sway + 16 * out27} o={1 - out27} />
    <GoldPlate f={f} sway={sway} y0={mix(1306, 1290, inn)} />
    <Credit>Photo: Koshy Koshy, CC BY 2.0</Credit></>;
};
const GoldPlate: React.FC<{f: number; sway?: number; y0?: number}> = ({f, sway = 0, y0 = 1290}) => { const g = ramp(f, 162, 168), kick = Math.exp(-Math.pow((f - 167) / 4, 2)), m = ramp(f, 182, 204); return <Plate n="16" x={mix(395, 436, m)} y={mix(y0, 330, m)} s={mix(1, 0.94, m) + 0.13 * kick} rot={sway * (1 - g)} u={g} col={GOLD} />; };
const opening = (P: XY[], u: number): XY[] => { const c = mid(P), s = 1 + 0.62 * u * u * u; return P.map((p) => ({x: c.x + (p.x - c.x) * s, y: c.y + (p.y - c.y) * s})); };
const S16: React.FC<{f: number}> = ({f}) => {
  const i = clamp(f - 150, 0, 119), P = cam(T1 as Track, i)(SECTORS[16]), win = ramp(f, 254, 263), W = opening(P, clamp((f - 262) / 9));
  return <><Earth shot="01_Sector16" i={i} />
    {win > 0 ? <div style={{...full, clipPath: `polygon(${W.map((p) => `${p.x}px ${p.y}px`).join(',')})`, opacity: win}}><Model k="A" f={270} a={270} b={389} style={full} /></div> : null}
    <Svg><Outline P={W} u={ramp(f, 180, 212)} col={GOLD} /></Svg>
    <Badge x={664} y={330} s={settle((f - 206) / 20)} o={clamp((f - 206) / 3)}><Amaltas d={clamp((f - 209) / 34)} /></Badge>
    <GoldPlate f={f} /><EarthCredit /></>;
};
const Street16: React.FC<{f: number}> = ({f}) => { const n = ramp(f, 283, 293), P = mix(330, 318, n); return <>
  <Model k="A" f={f} a={270} b={389} style={full} />
  <div style={{position: 'absolute', left: 0, right: 0, top: 262, textAlign: 'center', fontFamily: FONT, fontWeight: 800, fontSize: 92, letterSpacing: -1, color: INK, opacity: n, transform: `translate(66px,${(1 - n) * 24}px)`}}>Amaltas</div>
  <Badge x={mix(664, 252, ramp(f, 270, 284))} y={P} s={mix(1, 0.86, ramp(f, 270, 284))}><Amaltas d={1} /></Badge>
  <Tag x={60} y={1436} anchor="l" size={27} o={n}>Illustration</Tag></>; };
const S27: React.FC<{f: number}> = ({f}) => {
  const i = clamp(f - 390, 0, 119), P = cam(T2 as Track, i)(SECTORS[27]), g = ramp(f, 409, 415), kick = Math.exp(-Math.pow((f - 414) / 4, 2)), m = ramp(f, 424, 446), inn = settle((f - 386) / 20);
  return <><Earth shot="02_Sector27" i={i} /><Svg><Outline P={P} u={ramp(f, 420, 452)} col={PINK} /></Svg>
    <Badge x={664} y={330} s={settle((f - 448) / 20)} o={clamp((f - 448) / 3)}><Cassia d={clamp((f - 451) / 36)} /></Badge>
    <Plate n="27" x={mix(395, 436, m)} y={mix(mix(1306, 1290, inn), 330, m)} s={mix(1, 0.94, m) + 0.13 * kick} u={g} col={PINK} /><EarthCredit /></>;
};
const Cassias: React.FC<{f: number}> = ({f}) => {                  // the photograph closes into the lower street
  const u = ramp(f, 588, 604), top = mix(0, PT[1], u), h = mix(1920, PH, u), x = ramp(f, 596, 604), n = ramp(f, 512, 522);
  return <>{f >= 588 ? <Panels f={600} cams="B" a={600} b={840} /> : null}
    <div style={{position: 'absolute', left: 0, top, width: 1080, height: h, overflow: 'hidden', opacity: 1 - x}}><div style={{position: 'absolute', left: 0, top: -mix(0, 610, u), width: 1080, height: 1920}}><Pink f={f} /></div></div>
    <div style={{opacity: 1 - ramp(f, 584, 592)}}><div style={{...full, height: 640, background: 'linear-gradient(rgba(16,20,14,.62), rgba(16,20,14,0))'}} />
      <Badge x={196} y={318} s={0.86}><Cassia d={1} /></Badge>
      <div style={{position: 'absolute', left: 296, top: 262, fontFamily: FONT, fontWeight: 800, fontSize: 92, letterSpacing: -1, color: CREAM, opacity: n, transform: `translateY(${(1 - n) * 24}px)`, textShadow: '0 4px 20px rgba(0,0,0,.6)'}}>Pink Cassia</div>
      <div style={{...full, top: 1300, height: 620, background: 'linear-gradient(rgba(14,18,12,0), rgba(14,18,12,.6))'}} />
      <Credit>Photo: cuatrok77, CC BY 2.0 (species example)</Credit></div></>;
};
const RoadMark: React.FC<{y: number; u: number; col: string}> = ({y, u, col}) => { const P = Array.from({length: 40}, (_, i) => ({x: 210 + (i / 39) * 640, y: y + 5 * Math.sin(i * 0.55) + 3 * Math.sin(i * 1.7)})); return u <= 0 ? null : <path d={dOf(P, false)} pathLength={1} strokeDasharray={`${u} 1.2`} fill="none" stroke={col} strokeWidth={20} strokeLinecap="round" opacity={0.95} />; };
const Both: React.FC<{f: number}> = ({f}) => {
  const A = anchor('B16', f, 't2', 0), B = anchor('B27', f, 't2', 1), ro = 1 - ramp(f, 728, 740), plan = ramp(f, 838, 846);
  const ya = anchor('B16', 840, 'r0', 0).y, yb = anchor('B27', 840, 'r0', 1).y;
  return <><Panels f={f} cams="B" a={600} b={840} push={1 + 0.02 * clamp((f - 838) / 62)} />
    <Svg><Ring c={{x: A.x, y: A.y - 8}} rx={170} ry={164} u={ramp(f, 700, 716)} col={GOLD} o={ro} /><Ring c={{x: B.x, y: B.y}} rx={226} ry={142} u={ramp(f, 708, 724)} col={PINK} o={ro} />
      <RoadMark y={ya} u={ramp(f, 840, 862)} col={GOLD} /><RoadMark y={yb} u={ramp(f, 848, 870)} col={PINK} /></Svg>
    {plan > 0 ? <><Plate n="16" x={130} y={ya} s={0.62 * settle((f - 838) / 18)} /><Plate n="27" x={130} y={yb} s={0.62 * settle((f - 845) / 18)} />
      <Badge x={934} y={ya} r={82} s={settle((f - 850) / 18)} o={clamp((f - 850) / 3)}><Amaltas d={clamp((f - 852) / 28)} /></Badge><Badge x={934} y={yb} r={82} s={settle((f - 858) / 18)} o={clamp((f - 858) / 3)}><Cassia d={clamp((f - 860) / 28)} /></Badge></> : null}
    <Tag x={540} y={764} size={27} o={ramp(f, 604, 612) * (1 - ramp(f, 744, 752))}>Illustration</Tag>
    <Tag x={540} y={764} size={31} dark o={ramp(f, 752, 764)}>Original planting idea • Illustration</Tag></>;
};
const Dividing: React.FC<{f: number}> = ({f}) => {
  const i = clamp(f - 900, 0, 149), c = cam(T3 as Track, i), p27 = c(SECTORS[27]), p28 = c(SECTORS[28]), road = c(CHANDI_PATH.slice(1, 13)), a = road[0], b = road[road.length - 1];
  const ang = (Math.atan2(b.y - a.y, b.x - a.x) * 180) / Math.PI, m = {x: (a.x + b.x) / 2, y: (a.y + b.y) / 2}, nx = -Math.sin((ang * Math.PI) / 180), ny = Math.cos((ang * Math.PI) / 180), L = ramp(f, 1026, 1036);
  const c27 = mid(p27), c28 = mid(p28), ins = settle((f - 1044) / 24), io = ramp(f, 1044, 1052);
  return <><Earth shot="03_DividingRoad" i={i} />
    <Svg><Outline P={p27} u={1} col={blend(PINK, CREAM, ramp(f, 904, 934))} w={5} /><Outline P={p28} u={ramp(f, 984, 1008)} col={CREAM} w={5} /><Outline P={road} u={ramp(f, 1006, 1030)} col="#B7E36B" w={15} open /></Svg>
    <Plate n="27" x={c27.x - 40} y={c27.y + 44} s={0.62 * settle((f - 966) / 20)} o={clamp((f - 966) / 3)} /><Plate n="28" x={c28.x + 40} y={c28.y + 52} s={0.62 * settle((f - 986) / 20)} o={clamp((f - 986) / 3)} />
    <div style={{position: 'absolute', left: m.x + nx * 46, top: m.y + ny * 46, transform: `translate(-50%,-50%) rotate(${ang}deg)`, opacity: L, whiteSpace: 'nowrap', fontFamily: FONT, fontWeight: 700, fontSize: 38, color: INK, background: '#CDEB98', padding: '5px 24px', borderRadius: 30, boxShadow: '0 6px 16px rgba(0,0,0,.45)'}}>27/28 dividing road</div>
    <EarthCredit />
    <div style={{position: 'absolute', left: 226, top: 192, width: 628, opacity: io, transform: `translateY(${(1 - ins) * -70}px)`, background: CREAM, borderRadius: 14, padding: 14, boxSizing: 'border-box', boxShadow: '0 22px 50px rgba(0,0,0,.55)', fontFamily: FONT, color: INK}}>
      <Img src={photoArjun} style={{display: 'block', width: 600, height: 449}} />
      <div style={{padding: '8px 4px 0', whiteSpace: 'nowrap', lineHeight: 1.2}}><div style={{fontWeight: 800, fontSize: 36}}>Arjun <span style={{fontWeight: 600, fontSize: 30}}>• Species example</span></div><div style={{fontWeight: 600, fontSize: 23, opacity: 0.85}}>Photo: Lalithamba, CC BY 2.0</div></div></div></>;
};
const Today: React.FC<{f: number}> = ({f}) => <><Panels f={f} cams="C" a={1110} b={1169} /><Tag x={540} y={764} size={31} dark>Original planting idea • Illustration</Tag></>;
const NUM = ['8', '22', '35', '44', '10', '51', '19', '38', '7', '46', '21', '33'];
const Ask: React.FC<{f: number}> = ({f}) => {
  const i = clamp(f - 1170, 0, 179), s1 = settle((f - 1194) / 22), s2 = settle((f - 1222) / 22), k = Math.floor((f - 1200) / 4), roll = k < NUM.length, q = Math.floor((f - 1226) / 8), tree = q < 3, t = ramp(f, 1204, 1216), h = ramp(f, 1286, 1298);
  return <><Earth shot="04_Chandigarh" i={i} />
    <div style={{...full, height: 860, background: 'linear-gradient(rgba(12,16,14,.55), rgba(12,16,14,.35) 60%, rgba(12,16,14,0))', opacity: ramp(f, 1184, 1204)}} />
    <Plate n={roll ? NUM[Math.max(0, k)] : '?'} x={366} y={322} s={s1} o={clamp((f - 1194) / 3)} />
    <div style={{position: 'absolute', left: 500, top: 262, width: 80, textAlign: 'center', fontFamily: FONT, fontWeight: 800, fontSize: 86, lineHeight: '120px', color: CREAM, opacity: s2 > 0 ? clamp((f - 1220) / 6) : 0, textShadow: '0 4px 14px rgba(0,0,0,.7)'}}>+</div>
    <Badge x={704} y={322} r={98} s={s2} o={clamp((f - 1222) / 3)} dashed={!tree}>{tree ? (q % 2 ? <Cassia d={1} /> : <Amaltas d={1} />) : <text x={100} y={146} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={138} fill={INK}>?</text>}</Badge>
    <div style={{position: 'absolute', left: 0, right: 0, top: 446, textAlign: 'center', fontFamily: FONT, fontWeight: 800, fontSize: 66, letterSpacing: -1, lineHeight: 1.15, color: CREAM, opacity: t, transform: `translateY(${(1 - t) * 24}px)`, textShadow: '0 4px 18px rgba(0,0,0,.85), 0 2px 5px rgba(0,0,0,.8)'}}>Aapka sector + kaunsa ped?</div>
    <Tag x={540} y={584} size={32} o={h}>@aroundtricity</Tag><EarthCredit map={false} /></>;
};

// ---------------------------------------------------------------- captions: two lines at most, 16 / 27 / 28 as digits
const TINT: Record<string, string> = {Amaltas: '#FFCB2E', peele: '#FFCB2E', jhumkon: '#FFCB2E', '16!': '#FFCB2E', Pink: '#FF8DB6', Cassia: '#FF8DB6', gulaabi: '#FF8DB6', Arjun: '#B7E36B', ped: '#B7E36B', 'ped.': '#B7E36B'};
const Captions: React.FC<{f: number}> = ({f}) => {
  const t = f / 30, c = (captions as {s: number; e: number; rows: {w: string; s: number}[][]}[]).find((q) => t >= q.s && t < q.e); if (!c) return null;
  const a = clamp((t - c.s) / 0.1), last = c.rows.flat().some((w) => w.w === 'Arjun');
  return <div style={{position: 'absolute', left: 0, right: 0, bottom: 1920 - 1622, display: 'flex', justifyContent: 'center', opacity: 0.35 + 0.65 * a, transform: `translateY(${(1 - a) * 10}px)`}}>
    <div style={{background: 'rgba(28,30,34,.9)', borderRadius: 24, padding: '13px 32px 15px', fontFamily: FONT, fontWeight: 700, fontSize: 50, lineHeight: 1.24, color: CREAM, textAlign: 'center', whiteSpace: 'nowrap'}}>
      {c.rows.map((r, i) => <div key={i}>{r.map((w, k) => <span key={k} style={{opacity: t >= w.s - 0.05 ? 1 : 0.42, color: (last || w.w !== 'ped') && TINT[w.w] ? TINT[w.w] : undefined}}>{w.w}{k < r.length - 1 ? ' ' : ''}</span>)}</div>)}</div></div>;
};

const Scene: React.FC<{f: number}> = ({f}) => f < 172 ? <Quiz f={f} /> : f < 272 ? <S16 f={f} /> : f < 390 ? <Street16 f={f} /> : f < 510 ? <S27 f={f} /> : f < 604 ? <Cassias f={f} />
  : f < 900 ? <Both f={f} /> : f < 1110 ? <Dividing f={f} /> : f < 1170 ? <Today f={f} /> : f < 1342 ? <Ask f={f} /> : <><Yellow f={f} /><Credit>Photo: Koshy Koshy, CC BY 2.0</Credit></>;
export const Reel: React.FC<{captions: boolean}> = ({captions: show}) => {
  const f = useCurrentFrame(), {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts'));
  useEffect(() => { Promise.all(['600 40px Poppins', '700 40px Poppins', '800 40px Poppins'].map((x) => document.fonts.load(x))).then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: PAPER}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0'}}><Scene f={f} />{show ? <Captions f={f} /> : null}</div></AbsoluteFill>;
};
