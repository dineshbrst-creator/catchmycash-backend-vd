// "Chandigarh ke 8 ped" v3: the 90 s edit. Every number is a global frame (30 fps, 0-2699); the cuts are in edit.ts, the words in audio/words_v3.json.
// No credit text on the picture (the owner, C3.17): Earth Studio's own "Google Earth" logo stays uncovered, with a small "Airbus" beside it; the photo, imagery and map credits are in POST_CAPTION.md.
// Earth frames are drawn 1:1 and nothing covers their attribution (below y 1700); drawn map parts use Earth Studio's own camera (ges/track_*.json).
// Blender frames: PUBLIC_DIR/model_v2/fNNNN.jpg, named by the same global frame; edit.ts says which frame of the scene each one shows. Cuts are straight: the hanging sign carries over them.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import {projector, trackPose, type LonLat, type Track} from '../../../../engine/map/geo';
import {CREAM, DEEP, Disc, FONT, GOLD, GREEN, Fact, Follow, Header, INK, Planted, ROSE, Tag, TopTree, clamp, mix, ramp, settle, smooth, swing, type Name, type Place} from './art';
import {FACTS, NAMES, PLACES, STOPS8, sceneFrame, seg, segAt, type Seg} from './edit';
import {CHANDI_PATH, JAN_MARG, SECTORS, SECTORS_04, STREET_16_LIKELY, STREET_27, U_MID, U_NE, U_SW} from './places';
import {Amaltas as AmaltasInk, Badge, Cassia as CassiaInk} from '../04_flower_colour_code/art';
import {GROUND} from './shots';
import captions from './captions_v3.json';
import {PROFILE} from '../../profile';
import anchors from './model_anchors.json';
import T1 from './ges/track_01_Sector16_close.json';
import T2 from './ges/track_02_Sector27_close.json';
import T3 from './ges/track_03_DividingRoad.json';
import T4 from './ges/track_04_Chandigarh_8stops_v2.json';
import TC from './ges/track_04_Chandigarh.json';
import T5 from './ges/track_05_Bargad_29D.json';
import T6 from './ges/track_06_Aam_35A.json';
import T7 from './ges/track_07_JanMarg.json';
import T8 from './ges/track_08_UdyanPath.json';
import T9 from './ges/track_09_Peepal_9C_v2.json';

type XY = {x: number; y: number};
const pad = (n: number, w: number) => String(n).padStart(w, '0'), full: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1920};
const TR: Record<string, Track> = {'01_Sector16_close': T1, '02_Sector27_close': T2, '03_DividingRoad': T3, '04_Chandigarh_8stops_v2': T4, '04_Chandigarh': TC, '05_Bargad_29D': T5, '06_Aam_35A': T6, '07_JanMarg': T7, '08_UdyanPath': T8, '09_Peepal_9C_v2': T9} as any;

// ---------------------------------------------------------------- photographs: whole, upright, never recoloured; crop = x, y, width, height in the photo's own pixels
const PH = {1: ['01_Amaltas_Koshy', 1592, 2232], 2: ['02_Pink_Cassia_cuatrok77', 4588, 3456], 4: ['04_Amaltas_Chandigarh_Sisirbanga', 4155, 2683], 7: ['07_Arjun_Tree_Jeganathan', 2289, 3456], 8: ['08_Bargad_Gkm563', 4080, 3072], 9: ['09_Aam_Starr', 2592, 3456], 10: ['10_Peepal_DhruvarajS', 1280, 960], 11: ['11_Chukrasia_YercaudElango', 4608, 3456], 12: ['12_Pilkhan_DineshValke', 3264, 2448]} as Record<number, [string, number, number]>;
const Photo: React.FC<{id: number; crop: [number, number, number, number]; box?: [number, number]; zoom?: number; at?: [number, number]; dx?: number; dy?: number}> = ({id, crop, box = [1080, 1920], zoom = 1, at = [0.5, 0.5], dx = 0, dy = 0}) => {
  const [n, w, h] = PH[id], [W, H] = box, s = Math.max(W / crop[2], H / crop[3]), L = W / 2 - (crop[0] + crop[2] / 2) * s, T = H / 2 - (crop[1] + crop[3] / 2) * s;
  return <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'hidden'}}><Img src={staticFile(`photos/${n}.jpg`)} style={{position: 'absolute', left: L, top: T, width: w * s, height: h * s, transformOrigin: `${at[0] * W - L}px ${at[1] * H - T}px`, transform: `translate(${dx}px,${dy}px) scale(${zoom})`}} /></div>;
};
const Shade: React.FC<{top?: number; bottom?: number}> = ({top = 0.42, bottom = 0.45}) => <><div style={{...full, height: 640, background: `linear-gradient(rgba(10,28,20,${top}), rgba(10,28,20,0))`}} /><div style={{...full, top: 1240, height: 680, background: `linear-gradient(rgba(10,28,20,0), rgba(10,28,20,${bottom}))`}} /></>;
const Yellow: React.FC<{f: number}> = ({f}) => <Photo id={1} crop={[250, 12, 1242, 2208]} zoom={1 + 0.10 * smooth(clamp(f / 150))} at={[0.55, 0.36]} />;

// ---------------------------------------------------------------- Google Earth
const Svg: React.FC<{children: React.ReactNode}> = ({children}) => <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{...full, overflow: 'visible'}}>{children}</svg>;
const dOf = (P: XY[]) => 'M' + P.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join('L');
const Line: React.FC<{P: XY[]; u: number; f: number; col?: string; w?: number}> = ({P, u, f, col = GOLD, w = 15}) => u <= 0 ? null : <g fill="none" strokeLinecap="round" strokeLinejoin="round">
  <path d={dOf(P)} pathLength={1} strokeDasharray={`${u} 1.2`} stroke="rgba(10,24,18,.55)" strokeWidth={w + 11} /><path d={dOf(P)} pathLength={1} strokeDasharray={`${u} 1.2`} stroke={col} strokeWidth={w} />
  <path d={dOf(P)} pathLength={1} strokeDasharray={`${u} 1.2`} stroke={CREAM} strokeWidth={w * 0.22} opacity={0.9} /></g>;
// everything but the place is toned down in forest green; the rest of the frame, the attribution too, stays readable
const Spot: React.FC<{c: XY; r: number; o: number; id: string; ring?: number}> = ({c, r, o, id, ring = 0}) => <Svg><defs><radialGradient id={id} gradientUnits="userSpaceOnUse" cx={c.x} cy={c.y} r={r * 1.5}><stop offset="0.52" stopColor="#0B2A1F" stopOpacity={0} /><stop offset="0.74" stopColor="#0B2A1F" stopOpacity={0.44} /><stop offset="1" stopColor="#0B2A1F" stopOpacity={0.50} /></radialGradient><linearGradient id="fg" x1="0" y1="0" x2="0" y2="1"><stop offset="0.82" stopColor="#fff" /><stop offset="0.995" stopColor="#000" /></linearGradient><mask id="fade" maskUnits="userSpaceOnUse" x={0} y={0} width={1080} height={1690}><rect width={1080} height={1690} fill="url(#fg)" /></mask></defs>
  <g mask="url(#fade)"><rect width={1080} height={1690} fill={`url(#${id})`} opacity={o} /></g>{ring > 0 ? <circle cx={c.x} cy={c.y} r={r} fill="none" stroke={GOLD} strokeWidth={7} pathLength={1} strokeDasharray={`${ring} 1.2`} transform={`rotate(-90 ${c.x} ${c.y})`} /> : null}</Svg>;
const Tint: React.FC<{o: number}> = ({o}) => <div style={{...full, height: 1690, background: 'linear-gradient(rgba(11,42,31,.27) 1380px, rgba(11,42,31,0) 1680px)', opacity: o}} />;
const useMap = (id: string, f: number) => { const s = seg(id), i = Math.round(clamp(f - s.a + s.src!, 0, s.last!)), t = TR[s.map!], p = projector(trackPose(t, i), {w: 1080, h: 1920, fovV: t.fovV}); return {i, name: s.map!, a: s.a, b: s.b, p: (l: LonLat): XY => p(l[0], l[1], GROUND)}; };
// the imagery provider, small, on the same line as Earth Studio's own logo (logo: x 200-550, baseline y 1785); on every frame of every map shot (D83)
const Provider: React.FC = () => <div style={{position: 'absolute', left: 572, top: 1750, fontFamily: FONT, fontWeight: 500, fontSize: 34, lineHeight: '44px', color: '#fff', textShadow: '0 0 5px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6)'}}>Airbus</div>;
const Earth: React.FC<{name: string; i: number; children?: React.ReactNode}> = ({name, i, children}) => <><Img src={staticFile(`${name}/footage/${name}_${pad(i, 3)}.jpeg`)} style={full} />{children}<Provider /></>;
const mid = (P: LonLat[]): LonLat => [P.reduce((s, q) => s + q[0], 0) / P.length, P.reduce((s, q) => s + q[1], 0) / P.length];
const ALL = {...SECTORS_04, ...SECTORS} as Record<string, LonLat[]>;

// the city: "Chandigarh ke kai sectors"
const City: React.FC<{f: number}> = ({f}) => { const m = useMap('city', f); return <Earth name={m.name} i={m.i}><Tint o={ramp(f, 41, 56)} />
  <Svg>{Object.values(ALL).map((P, i) => <polygon key={i} points={P.map(m.p).map((q) => `${q.x},${q.y}`).join(' ')} fill="none" stroke={CREAM} strokeWidth={4} strokeLinejoin="round" opacity={0.85} pathLength={1} strokeDasharray={`${ramp(f, 44 + i * 2, 70 + i * 2)} 1.2`} />)}</Svg>
  {(['9', '16', '27', '29', '35'] as const).map((n, i) => { const q = m.p(mid(ALL[n])); return <Planted key={n} x={q.x} y={q.y + 30} t={n} k={settle((f - 56 - i * 8) / 14)} pole={36} s={0.92} />; })}</Earth>; };
// the plan: every sector's shopping street its own blossom colour. Only the two colours our sources name are filled in
const Plan: React.FC<{f: number}> = ({f}) => { const m = useMap('plan', f), y = ramp(f, 290, 314), k = ramp(f, 306, 330), line = (n: string) => ramp(f, 200 + (Number(n) % 7) * 5, 232 + (Number(n) % 7) * 5), a = m.p(mid(ALL['16'])), b = m.p(mid(ALL['27'])), pts = (n: string) => ALL[n].map(m.p).map((q) => `${q.x},${q.y}`).join(' ');
  return <Earth name={m.name} i={m.i}><Tint o={ramp(f, 192, 214)} /><Svg>{Object.keys(ALL).filter((n) => n !== '29').map((n) => <polygon key={n} points={pts(n)} fill="none" stroke={CREAM} strokeWidth={5} strokeLinejoin="round" pathLength={1} strokeDasharray={`${line(n)} 1.2`} />)}
    <Line P={(STREET_16_LIKELY as LonLat[]).map(m.p)} u={ramp(f, 246, 276)} f={f} w={9} /><Line P={(STREET_27 as LonLat[]).map(m.p)} u={ramp(f, 252, 282)} f={f} w={9} />
    <polygon points={pts('16')} fill={GOLD} fillOpacity={0.62 * y} stroke={GOLD} strokeWidth={9 * y} strokeLinejoin="round" /><polygon points={pts('27')} fill="#EC5E95" fillOpacity={0.62 * k} stroke="#F48DB4" strokeWidth={9 * k} strokeLinejoin="round" /></Svg>
    <Badge x={a.x} y={a.y - 8} r={84} s={settle((f - 292) / 18)}><AmaltasInk d={clamp((f - 294) / 32)} /></Badge><Badge x={b.x} y={b.y - 8} r={84} s={settle((f - 308) / 18)}><CassiaInk d={clamp((f - 310) / 32)} /></Badge>
    <Planted x={a.x} y={a.y + 178} t="16" top="SECTOR" k={settle((f - 300) / 14)} pole={0} s={0.86} /><Planted x={b.x} y={b.y - 176} t="27" top="SECTOR" k={settle((f - 316) / 14)} pole={0} s={0.86} /></Earth>; };

const M16: React.FC<{f: number}> = ({f}) => { const m = useMap('m16', f), c = m.p([76.77540, 30.74772]); return <Earth name={m.name} i={m.i}><Spot id="s1" c={c} r={mix(400, 330, ramp(f, 518, 576))} o={ramp(f, 520, 534)} ring={ramp(f, 528, 552)} /><Planted x={c.x} y={c.y + 40} t="16" top="SECTOR" k={settle((f - 524) / 18)} s={1.3} pole={56} /></Earth>; };
const M27: React.FC<{f: number}> = ({f}) => { const m = useMap('m27', f), c = m.p([76.79841, 30.72297]); return <Earth name={m.name} i={m.i}><Spot id="s2" c={c} r={mix(400, 330, ramp(f, 700, 766))} o={ramp(f, 702, 716)} ring={ramp(f, 712, 738)} /><Planted x={c.x} y={c.y} t="27" top="SECTOR" k={settle((f - 709) / 18)} s={1.34} /></Earth>; };
const Road: React.FC<{f: number}> = ({f}) => {
  const m = useMap('m28', f), P = (CHANDI_PATH.slice(1, 13) as LonLat[]).map(m.p), a = P[0], b = P[P.length - 1], L = Math.hypot(b.x - a.x, b.y - a.y), nx = -(b.y - a.y) / L, ny = (b.x - a.x) / L;
  const al = P.map((_, i) => P.slice(1, i + 1).reduce((s, q, j) => s + Math.hypot(q.x - P[j].x, q.y - P[j].y), 0)), on = (u: number): XY => { const d = u * al[al.length - 1], i = Math.max(1, al.findIndex((q) => q >= d)), v = (d - al[i - 1]) / (al[i] - al[i - 1] || 1); return {x: mix(P[i - 1].x, P[i].x, v), y: mix(P[i - 1].y, P[i].y, v)}; };
  const N = 9, trees = Array.from({length: N * 2}, (_, i) => { const u = (Math.floor(i / 2) + 0.5) / N, p = on(u), s = i % 2 ? 1 : -1; return {x: p.x + nx * 40 * s, y: p.y + ny * 40 * s, k: settle((f - 922 - u * 12 - (i % 2) * 2) / 10)}; });
  const c = {x: (a.x + b.x) / 2, y: (a.y + b.y) / 2}, A = m.p([76.7985, 30.7245]), s27 = Math.sign((A.x - c.x) * nx + (A.y - c.y) * ny) || 1;
  return <Earth name={m.name} i={m.i}><Tint o={ramp(f, 884, 896)} /><Svg><Line P={P} u={ramp(f, 896, 924)} f={f} />{trees.map((t, i) => <TopTree key={i} x={t.x} y={t.y} r={21} k={t.k} />)}</Svg>
    <Planted x={c.x + nx * 205 * s27} y={c.y + ny * 205 * s27 + 60} t="27" top="SECTOR" k={settle((f - 885) / 14)} /><Planted x={c.x - nx * 262 * s27} y={c.y - ny * 262 * s27 + 60} t="28" top="SECTOR" k={settle((f - 902) / 14)} /></Earth>;
};
const M29: React.FC<{f: number}> = ({f}) => { const m = useMap('m29', f), c = m.p([76.79051, 30.71211]); return <Earth name={m.name} i={m.i}><Spot id="s5" c={c} r={mix(400, 320, ramp(f, 1151, 1220))} o={ramp(f, 1153, 1168)} ring={ramp(f, 1166, 1192)} /><Planted x={c.x} y={c.y} t="29-D" top="SECTOR" k={settle((f - 1161) / 18)} s={1.24} /><Tag x={c.x} y={c.y + 62} anchor="c" size={30} o={ramp(f, 1186, 1194)}>Market parking</Tag></Earth>; };
const M35: React.FC<{f: number}> = ({f}) => { const m = useMap('m35', f), d = m.p([76.75826, 30.72665]), a = m.p([76.76010, 30.72690]); return <Earth name={m.name} i={m.i}><Tint o={ramp(f, 1418, 1428)} /><Planted x={d.x} y={d.y + 70} t="35-D" top="MARKET" k={settle((f - 1432) / 14)} s={0.94} pole={70} /><Planted x={a.x} y={a.y} t="35-A" top="SECTOR" k={settle((f - 1420) / 16)} gold={1} s={1.3} pole={86} /></Earth>; };
const Avenue: React.FC<{f: number; id: string; road: LonLat[]; a: [LonLat, string]; b: [LonLat, string]; q: number; t: number; label: string}> = ({f, id, road, a, b, q, t, label}) => {
  const m = useMap(id, f), P = road.map(m.p), A = m.p(a[0]), B = m.p(b[0]), i = Math.floor(P.length / 2), p = P[i - 1], r0 = P[i], ang = (Math.atan2(r0.y - p.y, r0.x - p.x) * 180) / Math.PI, r = ang > 90 ? ang - 180 : ang < -90 ? ang + 180 : ang, c = {x: (p.x + r0.x) / 2, y: (p.y + r0.y) / 2};
  return <Earth name={m.name} i={m.i}><Tint o={ramp(f, m.a + 1, m.a + 12)} /><Svg><Line P={P} u={ramp(f, t - 22, t + 4)} f={f} w={18} /></Svg>
    <div style={{position: 'absolute', left: c.x, top: c.y, transform: `translate(-50%,-50%) rotate(${r}deg)`, opacity: ramp(f, t, t + 7), fontFamily: FONT, fontWeight: 700, fontSize: 36, lineHeight: '50px', padding: '0 26px', borderRadius: 26, color: INK, background: GOLD, whiteSpace: 'nowrap', boxShadow: '0 6px 16px rgba(0,0,0,.45)'}}>{label}</div>
    <Planted x={A.x} y={A.y} t={a[1]} top="SECTOR" k={settle((f - m.a - 3) / 14)} s={1.1} pole={64} /><Planted x={B.x} y={B.y} t={b[1]} top="SECTOR" k={settle((f - q) / 14)} s={1.1} pole={64} /></Earth>;
};
const M9: React.FC<{f: number}> = ({f}) => { const m = useMap('m9', f), c = m.p([76.79430, 30.74655]), r = mix(430, 400, ramp(f, 2086, 2200)); return <Earth name={m.name} i={m.i}><Spot id="s9" c={c} r={r} o={mix(1.5, 1, ramp(f, 2120, 2146))} ring={ramp(f, 2138, 2176)} /><Planted x={c.x} y={c.y + r} t="9-C" top="SECTOR" k={settle((f - 2148) / 18)} s={1.3} pole={0} /></Earth>; };
const M8: React.FC<{f: number}> = ({f}) => { const m = useMap('eight', f); return <Earth name={m.name} i={m.i}><Tint o={1.3 * ramp(f, 2442, 2450)} />
  {STOPS8.map((s, i) => { const p = m.p(s.at), k = settle((f - 2446 - i * 2) / 11); return k <= 0 ? null : <React.Fragment key={i}><div style={{position: 'absolute', left: p.x + (s.side > 0 ? 24 : -24), top: p.y, transform: `translate(${s.side > 0 ? 0 : -100}%,-50%) scale(${k})`, transformOrigin: s.side > 0 ? '0 50%' : '100% 50%', background: 'rgba(18,53,42,.94)', color: CREAM, fontFamily: FONT, fontWeight: 700, fontSize: 32, lineHeight: '52px', borderRadius: 14, padding: s.side > 0 ? '0 18px 0 24px' : '0 24px 0 18px', whiteSpace: 'nowrap'}}>{s.tree}</div><Disc x={p.x} y={p.y} r={33} k={k}>{i + 1}</Disc></React.Fragment>; })}</Earth>; };

// ---------------------------------------------------------------- the Blender scenes. m = the frame of the scene
const Model: React.FC<{f: number; children?: React.ReactNode; fade?: number}> = ({f, children, fade = 0}) => <><Img src={staticFile(`model_v2/f${pad(f, 4)}.jpg`)} style={{...full, filter: fade ? `saturate(${1 - 0.86 * fade}) brightness(${1 - 0.10 * fade})` : undefined}} />{children}<Tag x={60} y={1436} size={25}>Illustration</Tag></>;
const an = (s: string, m: number, k: string): XY => { const A = (anchors as any)[s], i = Math.floor(m), p = A[i][k], q = (A[i + 1] ?? A[i])[k], u = m - i; return {x: mix(p[0], q[0], u), y: mix(p[1], q[1], u)}; };
const Fruit: React.FC<{f: number; m: number}> = ({f, m}) => { const o = 1 - ramp(m, 540, 548); return <Model f={f}>{o > 0 ? <div style={{opacity: o}}>{[0, 1, 2, 3, 4].map((i) => { const p = an('arjun', m, `w${i + 1}`), c = {x: 540, y: 852}, d = Math.hypot(p.x - c.x, p.y - c.y) || 1, q = {x: p.x + ((p.x - c.x) / d) * 58, y: p.y + ((p.y - c.y) / d) * 58}; return <Disc key={i} x={q.x} y={q.y} r={37} k={settle((f - 1016 - i * 5) / 10)}>{i + 1}</Disc>; })}</div> : null}</Model>; };
const Mango: React.FC<{f: number; m: number}> = ({f, m}) => {
  const L = an('aam', m, 'left'), R = an('aam', m, 'right'), x = (L.x + R.x) / 2, y = L.y - 118, k = settle((f - 1586) / 14), g = f >= 1619, t = f - 1619, kick = g ? 0.16 * Math.exp(-Math.pow((t - 5) / 4, 2)) : 0;
  return <Model f={f}>{k > 0 ? <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${k * (1 + kick)}) rotate(${g ? 0 : 1.4 * Math.sin(f / 7)}deg)`, background: g ? GOLD : CREAM, color: INK, borderRadius: 20, padding: '6px 40px 10px', fontFamily: FONT, textAlign: 'center', whiteSpace: 'nowrap', boxShadow: '0 14px 30px rgba(0,0,0,.36)'}}><div style={{fontWeight: 800, fontSize: 88, lineHeight: '96px'}}>{g ? '62' : '?'} <span style={{fontSize: 54}}>feet</span></div><div style={{fontWeight: 600, fontSize: 26, lineHeight: '30px', opacity: 0.85}}>chhatri ki chaudai</div></div> : null}</Model>;
};
// the promise of the opening: something is missing beside three trees
const Tease: React.FC<{f: number; m: number}> = ({f, m}) => { const c = an('peepal', m, 'pond'), u = ramp(f, 444, 474), k = settle((f - 468) / 16); return <Model f={f}><div style={{...full, background: 'radial-gradient(ellipse at 50% 55%, rgba(8,30,24,0) 30%, rgba(8,30,24,.55) 100%)', opacity: ramp(f, 395, 440)}} />
  <Svg><ellipse cx={c.x} cy={c.y} rx={270} ry={92} fill="#17657A" fillOpacity={0.34 * u} stroke={CREAM} strokeWidth={7} strokeDasharray="22 17" strokeDashoffset={-f * 1.1} opacity={u} />{[0, 1].map((i) => { const w = ((f - 470) / 34 + i / 2) % 1; return f < 474 ? null : <ellipse key={i} cx={c.x} cy={c.y} rx={270 * w} ry={92 * w} fill="none" stroke="#9FD8E3" strokeWidth={5} opacity={(1 - w) * 0.8} />; })}</Svg>
  <div style={{position: 'absolute', left: c.x, top: c.y - 6, transform: `translate(-50%,-50%) scale(${k})`, fontFamily: FONT, fontWeight: 800, fontSize: 132, lineHeight: 1, color: GOLD, textShadow: '0 6px 0 rgba(12,40,32,.55), 0 14px 26px rgba(0,0,0,.4)'}}>?</div></Model>; };

// ---------------------------------------------------------------- opening and end
const Zoom: React.FC<{id: number; crop: [number, number, number, number]; s: Seg; f: number; z: [number, number]; at?: [number, number]; top?: number}> = ({id, crop, s, f, z, at, top}) => <><Photo id={id} crop={crop} zoom={mix(z[0], z[1], clamp((f - s.a) / (s.b - s.a)))} at={at} /><Shade top={top} /></>;
const Stand: React.FC<{f: number; at: number; t: string; x?: number; y?: number; s?: number}> = ({f, at, t, x = 540, y = 1372, s = 1.5}) => <Planted x={x} y={y} t={t} top="SECTOR" k={settle((f - at + 3) / 12)} s={s} gold={1} />;
const TILES: [number, string, string, [number, number, number, number]][] = [[4, 'Sector 16', 'Amaltas', [1150, 330, 1900, 1100]], [2, 'Sector 27', 'Pink Cassia', [900, 700, 2900, 1680]], [7, '27/28 road', 'Arjun', [250, 760, 1800, 1042]], [8, 'Sector 29-D', 'Bargad', [1960, 0, 1160, 648]], [9, 'Sector 35-A', 'Aam', [60, 1000, 2480, 1436]], [11, 'Jan Marg', 'Chukrasia', [1100, 500, 2700, 1563]], [12, 'Udyan Path', 'Pilkhan', [500, 300, 2700, 1563]], [10, 'Sector 9-C', 'Peepal', [250, 330, 900, 521]]];
const Recall: React.FC<{f: number}> = ({f}) => { const c = settle((f - 2498) / 16), blink = Math.floor(f / 9) % 2 === 0; return <><div style={{...full, background: `radial-gradient(circle at 50% 36%, #28604A, ${DEEP} 78%)`}} />
  {TILES.map(([id, pl, tr, crop], i) => { const k = settle((f - 2487 - i) / 14), x = 60 + (i % 2) * 490, y = 178 + Math.floor(i / 2) * 282; return <div key={i} style={{position: 'absolute', left: x, top: y, width: 470, height: 266, borderRadius: 20, overflow: 'hidden', transform: `scale(${mix(0.8, 1, k)})`, opacity: clamp((f - 2486 - i) / 5), boxShadow: '0 12px 26px rgba(0,0,0,.38)', border: `4px solid ${CREAM}`, boxSizing: 'border-box'}}><Photo id={id} crop={crop} box={[462, 258]} zoom={1.02 + 0.05 * clamp((f - 2488) / 90)} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 78, background: 'rgba(18,53,42,.93)', fontFamily: FONT, color: CREAM, padding: '7px 18px', boxSizing: 'border-box'}}><div style={{fontWeight: 600, fontSize: 21, lineHeight: '25px', color: GOLD}}>{pl}</div><div style={{fontWeight: 800, fontSize: 35, lineHeight: '38px'}}>{tr}</div></div></div>; })}
  <div style={{position: 'absolute', left: 60, top: 1322, width: 960, height: 112, borderRadius: 56, background: CREAM, transform: `scale(${mix(0.9, 1, c)})`, opacity: clamp((f - 2498) / 6), fontFamily: FONT, color: INK, boxShadow: '0 14px 30px rgba(0,0,0,.4)'}}><div style={{position: 'absolute', left: 14, top: 14, width: 84, height: 84, borderRadius: 42, background: GOLD, fontWeight: 800, fontSize: 48, lineHeight: '84px', textAlign: 'center'}}>?</div><div style={{position: 'absolute', left: 124, top: 0, fontWeight: 700, fontSize: 43, lineHeight: '112px', whiteSpace: 'nowrap'}}>Sector ___ ka ped: ______{blink ? '|' : ''}</div></div>
  <div style={{position: 'absolute', left: 0, right: 0, top: 1664, textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontSize: 30, color: CREAM, opacity: ramp(f, 2500, 2512)}}>@aroundtricity</div></>; };

// ---------------------------------------------------------------- captions: two lines at most, sector numbers as digits, the spoken word in gold
const Captions: React.FC<{f: number}> = ({f}) => {
  const t = f / 30, c = (captions as {s: number; e: number; rows: {w: string; s: number; e: number}[][]}[]).find((q) => t >= q.s && t < q.e); if (!c || f >= seg('close').a) return null; const a = clamp((t - c.s) / 0.1);
  return <div style={{position: 'absolute', left: 0, right: 0, bottom: 1920 - 1642, display: 'flex', justifyContent: 'center', opacity: 0.35 + 0.65 * a, transform: `translateY(${(1 - a) * 10}px)`}}><div style={{background: 'rgba(16,46,36,.94)', borderRadius: 22, padding: '12px 32px 14px', fontFamily: FONT, fontWeight: 700, fontSize: 48, lineHeight: 1.26, color: CREAM, textAlign: 'center', whiteSpace: 'nowrap'}}>
    {c.rows.map((r, i) => <div key={i}>{r.map((w, k) => <span key={k} style={{color: t >= w.s - 0.03 && t < w.e + 0.06 ? GOLD : CREAM, opacity: t >= w.s - 0.03 ? 1 : 0.5}}>{w.w}{k < r.length - 1 ? ' ' : ''}</span>)}</div>)}</div></div>;
};
const Scene: React.FC<{f: number}> = ({f}) => {
  const s = segAt(f), m = s.kind === 'model' ? sceneFrame(s, f) : 0;
  switch (s.id) {
    case 'open': return <><Yellow f={f * 2.4} /><Shade top={0.25 * ramp(f, 0, 10)} bottom={0.5 * ramp(f, 0, 10)} /></>;
    case 'city': return <City f={f} />;
    case 'hAam': return <Model f={f}><Stand f={f} at={108} t="35-A" /></Model>;
    case 'hCassia': return <><Zoom id={2} crop={[1322, 0, 1944, 3456]} s={s} f={f} z={[1.14, 1.2]} at={[0.55, 0.45]} /><Stand f={f} at={132} t="27" y={1392} /></>;
    case 'hAmaltas': return <Model f={f}><Stand f={f} at={150} t="16" /></Model>;
    case 'plan': return <Plan f={f} />;
    case 'tease': return <Tease f={f} m={m} />;
    case 'm16': return <M16 f={f} />;
    case 'p16': return <Zoom id={4} crop={[1300, 0, 1509, 2683]} s={s} f={f} z={[1.03, 1.12]} at={[0.45, 0.4]} />;
    case 'x27': return <Model f={f} fade={ramp(f, 830, 868)} />;
    case 'm27': return <M27 f={f} />;
    case 'p27': return <Zoom id={2} crop={[1322, 0, 1944, 3456]} s={s} f={f} z={[1.03, 1.12]} at={[0.55, 0.45]} />;
    case 'm28': return <Road f={f} />;
    case 'p28': return <Zoom id={7} crop={[180, 0, 1944, 3456]} s={s} f={f} z={[1.02, 1.09]} at={[0.5, 0.45]} top={0.3} />;
    case 'fruit': return <Fruit f={f} m={m} />;
    case 'bark': return <Zoom id={7} crop={[560, 1560, 1035, 1840]} s={s} f={f} z={[1.0, 1.12]} at={[0.5, 0.5]} top={0.3} />;
    case 'm29': return <M29 f={f} />;
    case 'm35': return <M35 f={f} />;
    case 'aam': return <Mango f={f} m={m} />;
    case 'mJan': return <Avenue f={f} id="mJan" road={JAN_MARG} a={[[76.76145, 30.72985], '35']} b={[[76.75803, 30.73122], '36']} q={1679} t={1719} label="Jan Marg" />;
    case 'pChu': return <Zoom id={11} crop={[1380, 0, 1944, 3456]} s={s} f={f} z={[1.03, 1.12]} at={[0.5, 0.42]} />;
    case 'mUdy': return <Avenue f={f} id="mUdy" road={[U_SW, U_MID, [76.77747, 30.75096], U_NE]} a={[[76.77330, 30.75090], '15']} b={[[76.77750, 30.74700], '16']} q={1921} t={1944} label="Udyan Path" />;
    case 'm9': return <M9 f={f} />;
    case 'eight': return <M8 f={f} />;
    case 'recall': return <Recall f={f} />;
    case 'follow': { const c = ramp(f, 2680, 2693); return <><div style={{...full, filter: `blur(${mix(13, 0, c)}px)`, transform: `scale(${mix(1.05, 1, c)})`}}><Yellow f={0} /></div><div style={{...full, background: 'radial-gradient(circle at 50% 42%, rgba(24,78,58,.62), rgba(10,36,28,.86) 82%)', opacity: ramp(f, 2543, 2549) * (1 - c)}} /><div style={{opacity: 1 - ramp(f, 2683, 2692)}}><Follow f={f} a={2547} tap={2659} handle={PROFILE.handle} lines={['Tricity ke interesting facts', 'aur updates, sabse pehle']} /></div></>; }
    case 'close': return <><Yellow f={0} /></>;
    default: return <Model f={f} />;                      // x16, bargad, pod, pilkhan, pond
  }
};
export const Reel: React.FC<{captions: boolean}> = ({captions: show}) => {
  const f = useCurrentFrame(), {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts'));
  useEffect(() => { Promise.all(['600 40px Poppins', '700 40px Poppins', '800 40px Poppins'].map((x) => document.fonts.load(x))).then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: GREEN}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0'}}><Scene f={f} /><Header f={f} places={PLACES as Place[]} names={NAMES as Name[]} end={2478} />{FACTS.map((q) => <Fact key={q.a} f={f} {...q} />)}{show ? <Captions f={f} /> : null}</div></AbsoluteFill>;
};
void ROSE;
