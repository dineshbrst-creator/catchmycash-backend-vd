// "Chandigarh ke 8 ped": the 86 s edit. Every number is a global frame (30 fps, 0-2579), taken from story/Edit.csv and the placed voice.
// Earth frames are drawn 1:1 and nothing covers their attribution (below y 1700); drawn map parts use Earth Studio's own camera (ges/track_*.json).
// Blender frames: PUBLIC_DIR/model/fNNNN.jpg, named by the same global frame. Cuts are straight: the hanging sign carries over them.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import {projector, trackPose, type LonLat, type Track} from '../../../../engine/map/geo';
import {CREAM, DEEP, Disc, FONT, GOLD, GREEN, Header, INK, Planted, ROSE, Tag, TopTree, clamp, mix, ramp, settle, smooth, swing, type Name, type Place} from './art';
import {MAPS, NAMES, PLACES, STOPS8} from './edit';
import {CHANDI_PATH, JAN_MARG, U_MID, U_NE, U_SW} from './places';
import {GROUND} from './shots';
import captions from './captions.json';
import anchors from './model_anchors.json';
import T1 from './ges/track_01_Sector16_close.json';
import T2 from './ges/track_02_Sector27_close.json';
import T3 from './ges/track_03_DividingRoad.json';
import T4 from './ges/track_04_Chandigarh_8stops_v2.json';
import T5 from './ges/track_05_Bargad_29D.json';
import T6 from './ges/track_06_Aam_35A.json';
import T7 from './ges/track_07_JanMarg.json';
import T8 from './ges/track_08_UdyanPath.json';
import T9 from './ges/track_09_Peepal_9C_v2.json';

type XY = {x: number; y: number};
const pad = (n: number, w: number) => String(n).padStart(w, '0'), full: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1920};
const TR: Record<string, Track> = {'01_Sector16_close': T1, '02_Sector27_close': T2, '03_DividingRoad': T3, '04_Chandigarh_8stops_v2': T4, '05_Bargad_29D': T5, '06_Aam_35A': T6, '07_JanMarg': T7, '08_UdyanPath': T8, '09_Peepal_9C_v2': T9} as any;

// ---------------------------------------------------------------- photographs: whole, upright, never recoloured; crop = x, y, width, height in the photo's own pixels
const PH = {1: ['01_Amaltas_Koshy', 1592, 2232, 'Koshy Koshy, CC BY 2.0'], 2: ['02_Pink_Cassia_cuatrok77', 4588, 3456, 'cuatrok77, CC BY 2.0'], 4: ['04_Amaltas_Chandigarh_Sisirbanga', 4155, 2683, 'Sisirbanga, CC BY-SA 4.0'], 7: ['07_Arjun_Tree_Jeganathan', 2289, 3456, 'P Jeganathan, CC BY-SA 3.0'], 8: ['08_Bargad_Gkm563', 4080, 3072, ''], 9: ['09_Aam_Starr', 2592, 3456, ''], 10: ['10_Peepal_DhruvarajS', 1280, 960, ''], 11: ['11_Chukrasia_YercaudElango', 4608, 3456, 'Yercaud-elango, CC BY-SA 4.0'], 12: ['12_Pilkhan_DineshValke', 3264, 2448, '']} as Record<number, [string, number, number, string]>;
const Photo: React.FC<{id: number; crop: [number, number, number, number]; box?: [number, number]; zoom?: number; at?: [number, number]; dx?: number; dy?: number}> = ({id, crop, box = [1080, 1920], zoom = 1, at = [0.5, 0.5], dx = 0, dy = 0}) => {
  const [n, w, h] = PH[id], [W, H] = box, s = Math.max(W / crop[2], H / crop[3]), L = W / 2 - (crop[0] + crop[2] / 2) * s, T = H / 2 - (crop[1] + crop[3] / 2) * s;
  return <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'hidden'}}><Img src={staticFile(`photos/${n}.jpg`)} style={{position: 'absolute', left: L, top: T, width: w * s, height: h * s, transformOrigin: `${at[0] * W - L}px ${at[1] * H - T}px`, transform: `translate(${dx}px,${dy}px) scale(${zoom})`}} /></div>;
};
const Credit: React.FC<{children: React.ReactNode; y?: number}> = ({children, y = 1420}) => <div style={{position: 'absolute', left: 60, top: y, fontFamily: FONT, fontWeight: 600, fontSize: 25, color: '#fff', textShadow: '0 0 5px rgba(0,0,0,.95), 0 1px 3px rgba(0,0,0,.95), 0 0 14px rgba(0,0,0,.6)'}}>{children}</div>;
const PhotoCredit: React.FC<{id: number; note?: string}> = ({id, note = 'Species photo'}) => <Credit>{`${note}: ${PH[id][3]}`}</Credit>;
const Shade: React.FC<{top?: number; bottom?: number}> = ({top = 0.42, bottom = 0.45}) => <><div style={{...full, height: 640, background: `linear-gradient(rgba(10,28,20,${top}), rgba(10,28,20,0))`}} /><div style={{...full, top: 1240, height: 680, background: `linear-gradient(rgba(10,28,20,0), rgba(10,28,20,${bottom}))`}} /></>;
const Yellow: React.FC<{f: number}> = ({f}) => <Photo id={1} crop={[250, 12, 1242, 2208]} zoom={1 + 0.10 * smooth(clamp(f / 150)) * (f < 1000 ? 1 : 0)} at={[0.55, 0.36]} />;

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
const useMap = (name: string, f: number) => { const m = MAPS.find((q) => q.name === name)!, i = clamp(f - m.a + m.src, 0, m.last), t = TR[name], p = projector(trackPose(t, i), {w: 1080, h: 1920, fovV: t.fovV}); return {i, a: m.a, p: (l: LonLat): XY => p(l[0], l[1], GROUND)}; };
const Earth: React.FC<{name: string; i: number; children?: React.ReactNode; osm?: boolean}> = ({name, i, children, osm}) => <><Img src={staticFile(`${name}/footage/${name}_${pad(i, 3)}.jpeg`)} style={full} />{children}<Credit>{`Imagery: Google Earth, Airbus${osm ? ' • Road line © OpenStreetMap' : ''}`}</Credit></>;
const sub = (P: LonLat[], k: number) => P.flatMap((p, i) => i ? Array.from({length: k}, (_, j) => [mix(P[i - 1][0], p[0], (j + 1) / k), mix(P[i - 1][1], p[1], (j + 1) / k)] as LonLat) : [p]);

const M16: React.FC<{f: number}> = ({f}) => { const m = useMap('01_Sector16_close', f), c = m.p([76.77540, 30.74772]), u = ramp(f, 150, 170); return <Earth name="01_Sector16_close" i={m.i}><Spot id="s1" c={c} r={mix(420, 330, ramp(f, 150, 219))} o={ramp(f, 156, 176)} ring={ramp(f, 164, 190)} />
  <Planted x={mix(352, c.x, u)} y={mix(1372, c.y, u)} t="16" top="SECTOR" k={1} pole={mix(118, 40, u)} s={mix(1.72, 1.15, u)} gold={ramp(f, 150, 158)} /></Earth>; };
const M27: React.FC<{f: number}> = ({f}) => { const m = useMap('02_Sector27_close', f), c = m.p([76.79841, 30.72297]); return <Earth name="02_Sector27_close" i={m.i}><Spot id="s2" c={c} r={mix(420, 330, ramp(f, 309, 374))} o={ramp(f, 311, 326)} ring={ramp(f, 326, 350)} /><Planted x={c.x} y={c.y} t="27" top="SECTOR" k={settle((f - 324) / 20)} s={1.34} /></Earth>; };
const Road: React.FC<{f: number}> = ({f}) => {
  const m = useMap('03_DividingRoad', f), R = sub(CHANDI_PATH.slice(1, 13), 1), P = R.map(m.p), a = P[0], b = P[P.length - 1], L = Math.hypot(b.x - a.x, b.y - a.y), nx = -(b.y - a.y) / L, ny = (b.x - a.x) / L, al = P.map((_, i) => P.slice(1, i + 1).reduce((s, q, j) => s + Math.hypot(q.x - P[j].x, q.y - P[j].y), 0)), on = (u: number): XY => { const d = u * al[al.length - 1], i = Math.max(1, al.findIndex((q) => q >= d)), v = (d - al[i - 1]) / (al[i] - al[i - 1] || 1); return {x: mix(P[i - 1].x, P[i].x, v), y: mix(P[i - 1].y, P[i].y, v)}; };
  const N = 9, trees = Array.from({length: N * 2}, (_, i) => { const u = (Math.floor(i / 2) + 0.5) / N, p = on(u), s = i % 2 ? 1 : -1; return {x: p.x + nx * 40 * s, y: p.y + ny * 40 * s, k: settle((f - 690 - u * 16 - (i % 2) * 2) / 14)}; });
  const mid = {x: (a.x + b.x) / 2, y: (a.y + b.y) / 2}, A = m.p([76.7985, 30.7245]), B = m.p([76.8066, 30.7158]); void B;
  const s27 = Math.sign((A.x - mid.x) * nx + (A.y - mid.y) * ny) || 1;
  return <Earth name="03_DividingRoad" i={m.i} osm><Tint o={ramp(f, 634, 648)} /><Svg><Line P={P} u={ramp(f, 640, 668)} f={f} />{trees.map((t, i) => <TopTree key={i} x={t.x} y={t.y} r={21} k={t.k} />)}</Svg>
    <Planted x={mid.x + nx * 205 * s27} y={mid.y + ny * 205 * s27 + 60} t="27" top="SECTOR" k={settle((f - 635) / 16)} /><Planted x={mid.x - nx * 262 * s27} y={mid.y - ny * 262 * s27 + 60} t="28" top="SECTOR" k={settle((f - 650) / 16)} /></Earth>;
};
const M29: React.FC<{f: number}> = ({f}) => { const m = useMap('05_Bargad_29D', f), c = m.p([76.79051, 30.71211]); return <Earth name="05_Bargad_29D" i={m.i}><Spot id="s5" c={c} r={mix(420, 320, ramp(f, 774, 860))} o={ramp(f, 780, 800)} ring={ramp(f, 800, 828)} /><Planted x={c.x} y={c.y} t="29-D" top="SECTOR" k={settle((f - 804) / 20)} s={1.24} /><Tag x={c.x} y={c.y + 62} anchor="c" size={30} o={ramp(f, 828, 838)}>Market parking</Tag></Earth>; };
const M35: React.FC<{f: number}> = ({f}) => {
  const m = useMap('06_Aam_35A', f), d = m.p([76.75826, 30.72665]), a = m.p([76.76010, 30.72690]), u = ramp(f, 1106, 1128), C = {x: (d.x + a.x) / 2 - 20, y: Math.min(d.y, a.y) - 250}, q = (t: number) => ({x: (1 - t) ** 2 * d.x + 2 * t * (1 - t) * C.x + t * t * a.x, y: (1 - t) ** 2 * (d.y - 40) + 2 * t * (1 - t) * C.y + t * t * (a.y - 40)});
  return <Earth name="06_Aam_35A" i={m.i}><Tint o={ramp(f, 1076, 1092)} />
    <Svg>{Array.from({length: 13}, (_, i) => { const t = (i + 0.5) / 13, p = q(t); return t > u ? null : <circle key={i} cx={p.x} cy={p.y} r={9} fill={GOLD} stroke={INK} strokeOpacity={0.5} strokeWidth={3} />; })}</Svg>
    <Planted x={d.x} y={d.y} t="35-D" top="MARKET" k={settle((f - 1078) / 18)} /><Planted x={a.x} y={a.y} t="35-A" top="SECTOR" k={settle((f - 1124) / 18)} gold={1} s={1.16} /></Earth>;
};
const Avenue: React.FC<{f: number; name: string; road: LonLat[]; a: [LonLat, string]; b: [LonLat, string]; t0: number; label: string}> = ({f, name, road, a, b, t0, label}) => {
  const m = useMap(name, f), P = road.map(m.p), A = m.p(a[0]), B = m.p(b[0]), i = Math.floor(P.length / 2), p = P[i - 1], q = P[i], ang = (Math.atan2(q.y - p.y, q.x - p.x) * 180) / Math.PI, r = ang > 90 ? ang - 180 : ang < -90 ? ang + 180 : ang, c = {x: (p.x + q.x) / 2, y: (p.y + q.y) / 2}, k = ramp(f, t0 + 44, t0 + 52);
  return <Earth name={name} i={m.i} osm><Tint o={ramp(f, t0 + 2, t0 + 16)} /><Svg><Line P={P} u={ramp(f, t0 + 24, t0 + 54)} f={f} w={18} /></Svg>
    <div style={{position: 'absolute', left: c.x, top: c.y, transform: `translate(-50%,-50%) rotate(${r}deg)`, opacity: k, fontFamily: FONT, fontWeight: 700, fontSize: 36, lineHeight: '50px', padding: '0 26px', borderRadius: 26, color: INK, background: GOLD, whiteSpace: 'nowrap', boxShadow: '0 6px 16px rgba(0,0,0,.45)'}}>{label}</div>
    <Planted x={A.x} y={A.y} t={a[1]} top="SECTOR" k={settle((f - t0 - 6) / 18)} s={1.1} pole={64} /><Planted x={B.x} y={B.y} t={b[1]} top="SECTOR" k={settle((f - t0 - 18) / 18)} s={1.1} pole={64} /></Earth>;
};
const M9: React.FC<{f: number}> = ({f}) => { const m = useMap('09_Peepal_9C_v2', f), c = m.p([76.79430, 30.74655]); return <Earth name="09_Peepal_9C_v2" i={m.i}><Spot id="s9" c={c} r={mix(430, 400, ramp(f, 2004, 2126))} o={ramp(f, 2008, 2034)} ring={ramp(f, 2040, 2080)} /><Planted x={c.x} y={c.y + mix(430, 400, ramp(f, 2004, 2126))} t="9-C" top="SECTOR" k={settle((f - 2049) / 20)} s={1.3} pole={0} /></Earth>; };
const M8: React.FC<{f: number}> = ({f}) => { const m = useMap('04_Chandigarh_8stops_v2', f); return <Earth name="04_Chandigarh_8stops_v2" i={m.i}><Tint o={ramp(f, 2386, 2404)} />
  {STOPS8.map((s, i) => { const p = m.p(s.at), k = settle((f - 2398 - i * 4) / 14); return k <= 0 ? null : <React.Fragment key={i}><div style={{position: 'absolute', left: p.x + (s.side > 0 ? 24 : -24), top: p.y, transform: `translate(${s.side > 0 ? 0 : -100}%,-50%) scale(${k})`, transformOrigin: s.side > 0 ? '0 50%' : '100% 50%', background: 'rgba(18,53,42,.94)', color: CREAM, fontFamily: FONT, fontWeight: 700, fontSize: 32, lineHeight: '52px', borderRadius: 14, padding: s.side > 0 ? '0 18px 0 24px' : '0 24px 0 18px', whiteSpace: 'nowrap'}}>{s.tree}</div><Disc x={p.x} y={p.y} r={33} k={k}>{i + 1}</Disc></React.Fragment>; })}</Earth>; };

// ---------------------------------------------------------------- the Blender scenes
const Model: React.FC<{f: number; a: number; b: number; children?: React.ReactNode; tag?: string}> = ({f, a, b, children, tag = 'Illustration'}) => <><Img src={staticFile(`model/f${pad(clamp(f, a, b), 4)}.jpg`)} style={full} />{children}<Tag x={60} y={1436} size={25}>{tag}</Tag></>;
const an = (s: string, f: number, k: string): XY => { const q = (anchors as any)[s][f][k]; return {x: q[0], y: q[1]}; };
const Fruit: React.FC<{f: number}> = ({f}) => { const o = 1 - ramp(f, 540, 547); return <Model f={f} a={460} b={632}>{o > 0 ? <div style={{opacity: o}}>{[0, 1, 2, 3, 4].map((i) => { const p = an('arjun', f, `w${i + 1}`), c = {x: 540, y: 852}, d = Math.hypot(p.x - c.x, p.y - c.y) || 1, q = {x: p.x + ((p.x - c.x) / d) * 58, y: p.y + ((p.y - c.y) / d) * 58}; return <Disc key={i} x={q.x} y={q.y} r={37} k={settle((f - 499 - i * 7) / 12)}>{i + 1}</Disc>; })}</div> : null}</Model>; };
const Mango: React.FC<{f: number}> = ({f}) => {
  const L = an('aam', f, 'left'), R = an('aam', f, 'right'), x = (L.x + R.x) / 2, y = L.y - 118, k = settle((f - 1262) / 20), g = f >= 1362, t = f - 1362, kick = g ? 0.16 * Math.exp(-Math.pow((t - 5) / 4, 2)) : 0;
  return <Model f={f} a={1179} b={1419}>{k > 0 ? <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${k * (1 + kick)}) rotate(${g ? 0 : 1.4 * Math.sin(f / 7)}deg)`, background: g ? GOLD : CREAM, color: INK, borderRadius: 20, padding: '6px 40px 10px', fontFamily: FONT, textAlign: 'center', whiteSpace: 'nowrap', boxShadow: '0 14px 30px rgba(0,0,0,.36)'}}><div style={{fontWeight: 800, fontSize: 88, lineHeight: '96px'}}>{g ? '62' : '?'} <span style={{fontSize: 54}}>feet</span></div><div style={{fontWeight: 600, fontSize: 26, lineHeight: '30px', opacity: 0.85}}>chhatri ki chaudai</div></div> : null}</Model>;
};

// ---------------------------------------------------------------- opening and end
const Hook: React.FC<{f: number}> = ({f}) => { const a = settle((f - 4) / 20), b = settle((f - 10) / 20), n = (t: number) => 0.10 * Math.exp(-Math.pow((f - t) / 5, 2)); return <><Yellow f={f} /><Shade top={0.25 * ramp(f, 0, 10)} bottom={0.5 * ramp(f, 0, 10)} />
  <div style={{position: 'absolute', left: 0, top: 0, transform: `translateY(${(1 - a) * 1000}px) rotate(${swing(f - 8, 3)}deg)`, transformOrigin: '352px 1372px'}}><Planted x={352} y={1372} t="16" top="SECTOR" k={1} s={1.72 * (1 + n(99))} /></div>
  <div style={{position: 'absolute', left: 0, top: 0, transform: `translateY(${(1 - b) * 1000}px) rotate(${-swing(f - 14, 3)}deg)`, transformOrigin: '728px 1372px'}}><Planted x={728} y={1372} t="27" top="SECTOR" k={1} s={1.72 * (1 + n(112))} /></div>
  <PhotoCredit id={1} /></>; };
const TILES: [number, string, string, [number, number, number, number]][] = [[4, 'Sector 16', 'Amaltas', [1150, 330, 1900, 1100]], [2, 'Sector 27', 'Pink Cassia', [900, 700, 2900, 1680]], [7, '27/28 road', 'Arjun', [250, 760, 1800, 1042]], [8, 'Sector 29-D', 'Bargad', [1960, 0, 1160, 648]], [9, 'Sector 35-A', 'Aam', [60, 1000, 2480, 1436]], [11, 'Jan Marg', 'Chukrasia', [1100, 500, 2700, 1563]], [12, 'Udyan Path', 'Pilkhan', [500, 300, 2700, 1563]], [10, 'Sector 9-C', 'Peepal', [250, 330, 900, 521]]];
const Recall: React.FC<{f: number}> = ({f}) => { const c = settle((f - 2486) / 20), blink = Math.floor(f / 9) % 2 === 0; return <><div style={{...full, background: `radial-gradient(circle at 50% 36%, #28604A, ${DEEP} 78%)`}} />
  {TILES.map(([id, pl, tr, crop], i) => { const k = settle((f - 2464 - i * 2) / 16), x = 60 + (i % 2) * 490, y = 178 + Math.floor(i / 2) * 282; return <div key={i} style={{position: 'absolute', left: x, top: y, width: 470, height: 266, borderRadius: 20, overflow: 'hidden', transform: `scale(${mix(0.8, 1, k)})`, opacity: clamp((f - 2464 - i * 2) / 5), boxShadow: '0 12px 26px rgba(0,0,0,.38)', border: `4px solid ${CREAM}`, boxSizing: 'border-box'}}><Photo id={id} crop={crop} box={[462, 258]} zoom={1.02 + 0.05 * clamp((f - 2464) / 110)} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 78, background: 'rgba(18,53,42,.93)', fontFamily: FONT, color: CREAM, padding: '7px 18px', boxSizing: 'border-box'}}><div style={{fontWeight: 600, fontSize: 21, lineHeight: '25px', color: GOLD}}>{pl}</div><div style={{fontWeight: 800, fontSize: 35, lineHeight: '38px'}}>{tr}</div></div></div>; })}
  <div style={{position: 'absolute', left: 60, top: 1322, width: 960, height: 112, borderRadius: 56, background: CREAM, transform: `scale(${mix(0.9, 1, c)})`, opacity: clamp((f - 2486) / 6), fontFamily: FONT, color: INK, boxShadow: '0 14px 30px rgba(0,0,0,.4)'}}><div style={{position: 'absolute', left: 14, top: 14, width: 84, height: 84, borderRadius: 42, background: GOLD, fontWeight: 800, fontSize: 48, lineHeight: '84px', textAlign: 'center'}}>?</div><div style={{position: 'absolute', left: 124, top: 0, fontWeight: 700, fontSize: 43, lineHeight: '112px', whiteSpace: 'nowrap'}}>Sector ___ ka ped: ______{blink ? '|' : ''}</div></div>
  <div style={{position: 'absolute', left: 0, right: 0, top: 1664, textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontSize: 30, color: CREAM, opacity: ramp(f, 2500, 2512)}}>@aroundtricity</div><div style={{position: 'absolute', left: 0, right: 0, top: 1712, textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontSize: 22, color: CREAM, opacity: 0.75}}>Species photos: names and licences in the caption</div></>; };

// ---------------------------------------------------------------- captions: two lines at most, sector numbers as digits, the spoken word in gold
const Captions: React.FC<{f: number}> = ({f}) => {
  const t = f / 30, c = (captions as {s: number; e: number; rows: {w: string; s: number; e: number}[][]}[]).find((q) => t >= q.s && t < q.e); if (!c || f >= 2573) return null; const a = clamp((t - c.s) / 0.1);
  return <div style={{position: 'absolute', left: 0, right: 0, bottom: 1920 - 1642, display: 'flex', justifyContent: 'center', opacity: 0.35 + 0.65 * a, transform: `translateY(${(1 - a) * 10}px)`}}><div style={{background: 'rgba(16,46,36,.94)', borderRadius: 22, padding: '12px 32px 14px', fontFamily: FONT, fontWeight: 700, fontSize: 48, lineHeight: 1.26, color: CREAM, textAlign: 'center', whiteSpace: 'nowrap'}}>
    {c.rows.map((r, i) => <div key={i}>{r.map((w, k) => <span key={k} style={{color: t >= w.s - 0.03 && t < w.e + 0.06 ? GOLD : CREAM, opacity: t >= w.s - 0.03 ? 1 : 0.5}}>{w.w}{k < r.length - 1 ? ' ' : ''}</span>)}</div>)}</div></div>;
};
const still = (f: number, a: number, b: number) => clamp((f - a) / (b - a));
const Scene: React.FC<{f: number}> = ({f}) => f < 150 ? <Hook f={f} /> : f < 220 ? <M16 f={f} />
  : f < 254 ? <><Photo id={4} crop={[1300, 0, 1509, 2683]} zoom={mix(1.03, 1.10, still(f, 220, 254))} at={[0.45, 0.4]} /><Shade /><Credit>Photo: Sisirbanga, CC BY-SA 4.0</Credit></> : f < 309 ? <Model f={f} a={254} b={308} />
  : f < 375 ? <M27 f={f} /> : f < 418 ? <><Photo id={2} crop={[1322, 0, 1944, 3456]} zoom={mix(1.03, 1.11, still(f, 375, 418))} at={[0.55, 0.45]} /><Shade /><PhotoCredit id={2} /></> : f < 460 ? <Model f={f} a={418} b={459} />
  : f < 633 ? <Fruit f={f} /> : f < 723 ? <Road f={f} /> : f < 774 ? <><Photo id={7} crop={[180, 0, 1944, 3456]} zoom={mix(1.02, 1.09, still(f, 723, 774))} at={[0.5, 0.45]} /><Shade top={0.3} /><PhotoCredit id={7} /></>
  : f < 866 ? <M29 f={f} /> : f < 1074 ? <Model f={f} a={866} b={1073} /> : f < 1179 ? <M35 f={f} /> : f < 1420 ? <Mango f={f} />
  : f < 1508 ? <Avenue f={f} name="07_JanMarg" road={JAN_MARG} a={[[76.76145, 30.72985], '35']} b={[[76.75803, 30.73122], '36']} t0={1420} label="Jan Marg" />
  : f < 1580 ? <><Photo id={11} crop={[1380, 0, 1944, 3456]} zoom={mix(1.03, 1.12, still(f, 1508, 1580))} at={[0.5, 0.42]} /><Shade /><PhotoCredit id={11} /></> : f < 1719 ? <Model f={f} a={1580} b={1718} />
  : f < 1809 ? <Avenue f={f} name="08_UdyanPath" road={[U_SW, U_MID, [76.77747, 30.75096], U_NE]} a={[[76.77330, 30.75090], '15']} b={[[76.77750, 30.74700], '16']} t0={1719} label="Udyan Path" /> : f < 2004 ? <Model f={f} a={1809} b={2003} />
  : f < 2126 ? <M9 f={f} /> : f < 2382 ? <Model f={f} a={2126} b={2381} /> : f < 2466 ? <M8 f={f} /> : f < 2573 ? <Recall f={f} /> : <><Yellow f={0} /><PhotoCredit id={1} /></>;
export const Reel: React.FC<{captions: boolean}> = ({captions: show}) => {
  const f = useCurrentFrame(), {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts'));
  useEffect(() => { Promise.all(['600 40px Poppins', '700 40px Poppins', '800 40px Poppins'].map((x) => document.fonts.load(x))).then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: GREEN}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0'}}><Scene f={f} /><Header f={f} places={PLACES as Place[]} names={NAMES as Name[]} end={2454} />{show ? <Captions f={f} /> : null}</div></AbsoluteFill>;
};
void ROSE;
