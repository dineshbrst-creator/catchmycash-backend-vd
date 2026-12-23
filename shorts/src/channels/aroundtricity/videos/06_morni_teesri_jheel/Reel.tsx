// "Morni Hills ki teesri jheel": the 56 s story + the follow card. Every number is a frame of the reel (30 fps); the cuts and beats are in edit.ts, the words in audio/words.json.
// Google Earth frames are drawn 1:1. Nothing covers their logo or the provider's name (below y 1700), also not at a cut. Drawn map parts use Earth Studio's own camera (ges/track_*.json).
// Blender frames: PUBLIC_DIR/model_v1/<scene><frame>.jpg; the scene frame is the reel frame. Illustrations and reconstructions carry a tag. Photo credits are in POST_CAPTION.md (D82).
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/500.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import '@fontsource/archivo-black/400.css';
import {projector, trackPose, type LonLat, type Track} from '../../../../engine/map/geo';
import {AMBER, Arrow, CREAM, Captions, DEEP, DropRing, FONT, Follow, HEAD, INK, NIGHT, NameRow, Slots, Svg, Tag, TopShade, Vignette, Words, YearPlate, clamp, dOf, flowing, full, mix, ramp, settle, smooth, type XY} from './art';
import {BEAT, backFrame, seg, segAt} from './edit';
import {BADA, CHHOTA, SHERLA} from './places';
import {SHERLA_G, TIKKAR} from './shots';
import {PROFILE} from '../../profile';
import captions from './captions.json';
import anchors from './model_anchors.json';
import contours from './contours.json';
import shore from './shore.json';
import T1 from './ges/track_01_Tikkar_push.json';
import T2 from './ges/track_02_Find_the_third.json';
import T3 from './ges/track_03_Sherla_reveal.json';
import T4 from './ges/track_04_Three_lakes.json';

const pad = (n: number, w: number) => String(n).padStart(w, '0'), rnd = (i: number, k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------------------------------------------------------------- Google Earth
const TR = {'01_Tikkar_push': T1, '02_Find_the_third': T2, '03_Sherla_reveal': T3, '04_Three_lakes': T4} as unknown as Record<string, Track>;
const useMap = (id: string, f: number) => { const s = seg(id), i = Math.round(clamp(f - s.a, 0, s.b - s.a - 1)), t = TR[s.src!], p = projector(trackPose(t, i), {w: 1080, h: 1920, fovV: t.fovV}); return {i, name: s.src!, p: (l: LonLat, g: number): XY => p(l[0], l[1], g)}; };
const Provider: React.FC = () => <div style={{position: 'absolute', left: 572, top: 1750, fontFamily: FONT, fontWeight: 500, fontSize: 34, lineHeight: '44px', color: '#fff', textShadow: '0 0 5px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6)'}}>Airbus</div>;
const Earth: React.FC<{name: string; i: number; children?: React.ReactNode}> = ({name, i, children}) => <><Img src={staticFile(`${name}/footage/${name}_${pad(i, 3)}.jpeg`)} style={full} />{children}<Provider /></>;
const around = (P: XY[], more = 18) => { const X = P.map((p) => p.x), Y = P.map((p) => p.y), c = {x: (Math.min(...X) + Math.max(...X)) / 2, y: (Math.min(...Y) + Math.max(...Y)) / 2}; return {c, r: Math.max(...P.map((p) => Math.hypot(p.x - c.x, p.y - c.y))) + more}; };
const lake = (P: LonLat[], m: {p: (l: LonLat, g: number) => XY}, g: number, more?: number) => around(P.map((q) => m.p(q, g)), more);

// the real contour lines of the valley (contours.json): first over the map, then alone on teal behind the photos. Never over the attribution.
const Contours: React.FC<{u: number; col: string; o: number}> = ({u, col, o}) => <g fill="none" stroke={col} strokeLinejoin="round" opacity={o}>{contours.lines.map((l, i) => { const v = clamp(u * 1.7 - rnd(i, 3) * 0.7); return v <= 0 ? null : <path key={i} d={'M' + l.p.map((q) => q.join(' ')).join('L')} strokeWidth={l.h % 50 ? 1.7 : 3.2} pathLength={1} strokeDasharray={v >= 1 ? undefined : `${v} 1.2`} />; })}</g>;

// ---------------------------------------------------------------- the title and the three slots: big at the start, then a line at the top until the map moves in on the third lake
const Header: React.FC<{f: number}> = ({f}) => {
  if (f > 470) return null; const u = ramp(f, BEAT.small, BEAT.small + 20), ux = ramp(f, BEAT.small - 4, BEAT.small + 12), uy = ramp(f, BEAT.small + 9, BEAT.small + 25), gone = ramp(f, 455, 469), a = settle((f - BEAT.title) / 13), b = settle((f - BEAT.title - 3) / 13), beat = (at: number) => 0.22 * Math.exp(-Math.pow((f - at) / 5, 2));
  const on: [number, number, number] = [ramp(f, BEAT.ring1 + 2, BEAT.ring1 + 16), ramp(f, BEAT.ring2 + 2, BEAT.ring2 + 16), ramp(f, BEAT.q, BEAT.q + 9)], q = 1 + beat(BEAT.q + 5) + beat(262) + beat(BEAT.gold + 4);
  return <div style={{position: 'absolute', left: 0, top: -190 * gone, opacity: 1 - gone}}>
    <Words x={mix(295, 60, u)} y={mix(292, 252, u) + (1 - a) * 46} size={92} s={mix(1, 0.44, u)} anchor="l" o={clamp((f - BEAT.title) / 5)}>MORNI KI</Words>
    <Words x={mix(75, 60, u)} y={mix(394, 306, u) + (1 - b) * 46} size={108} s={mix(1, 0.56, u)} anchor="l" o={clamp((f - BEAT.title - 3) / 5)}>TEESRI JHEEL<span style={{color: AMBER}}>?</span></Words>
    <Slots x={mix(540, 860, ux)} y={mix(540, 284, uy)} r={mix(60, 46, ux)} gap={mix(154, 112, ux)} on={on} k={clamp((f - 10) / 16)} f={f} />
    {q > 1.01 ? <Svg><circle cx={860 + 112} cy={284} r={46 + 60 * (q - 1) / 0.22} fill="none" stroke={AMBER} strokeWidth={4} opacity={Math.max(0, 1 - (q - 1) / 0.22) * 0.9} /></Svg> : null}</div>;
};

const M01: React.FC<{f: number}> = ({f}) => { const m = useMap('m01', f), B = lake(BADA as LonLat[], m, TIKKAR), C = lake(CHHOTA as LonLat[], m, TIKKAR), u = ramp(f, BEAT.small, BEAT.small + 22), k = clamp((f - BEAT.contour) / 16);
  return <Earth name={m.name} i={m.i}><TopShade o={ramp(f, 1, 10)} h={mix(800, 480, u)} />
    {k > 0 ? <Svg><clipPath id="cl1"><rect width={1080} height={1700} /></clipPath><g clipPath="url(#cl1)"><Contours u={k} col={CREAM} o={0.62} /><path d={dOf(contours.ridge.map((y, i) => ({x: i * 20, y})))} fill="none" stroke={AMBER} strokeWidth={8} strokeLinejoin="round" pathLength={1} strokeDasharray={`${ramp(f, 166, 180)} 1.2`} /></g></Svg> : null}
    <Svg><DropRing c={B.c} r={B.r} t={f - BEAT.ring1} /><DropRing c={C.c} r={C.r} t={f - BEAT.ring2} /></Svg></Earth>; };

// ---------------------------------------------------------------- the three photos, as landscape prints at their own size, on the contour drawing
const SKY: [number, number][] = [[-40, 171], [0, 171], [20, 170], [50, 169], [70, 158], [85, 150], [95, 151], [110, 158], [130, 160], [160, 161], [185, 156], [200, 157], [220, 150], [240, 141], [262, 137], [290, 144], [305, 152], [315, 163], [340, 159], [380, 157], [410, 160], [440, 166], [460, 166], [480, 168], [505, 173], [530, 175], [570, 175], [600, 179], [640, 181], [680, 181], [692, 187], [700, 193], [720, 196], [727, 196], [738, 206], [770, 204], [800, 203], [850, 204], [900, 203], [950, 205], [1000, 207], [1040, 207]];
const skyline = (x: number) => { const i = Math.max(1, SKY.findIndex((q) => q[0] >= x)), a = SKY[i - 1], b = SKY[i]; return mix(a[1], b[1], (x - a[0]) / (b[0] - a[0])); };
const CX = 40, CY = 500;                                                          // where the prints lie: 1000 px wide, native size
const puffs = (u: number) => Array.from({length: 16}, (_, i) => { const x = 104 - 13.5 * (i % 8) + 10 * (rnd(i, 1) - 0.5), y = (i < 8 ? 24 : 76) + 26 * (rnd(i, 2) - 0.5), r = 34 * smooth(u * 1.9 - 0.9 * (1 - x / 100) - 0.12 * rnd(i, 4)); return `radial-gradient(circle ${(r * 9).toFixed(1)}px at ${x.toFixed(1)}% ${y.toFixed(1)}%, #000 ${r > 0.2 ? 52 : 0}%, transparent 100%)`; }).join(',');
const Photos: React.FC<{f: number}> = ({f}) => {
  const u = smooth((f - 181) / 17), P = contours.ridge.map((y, i) => { const x = i * 20; return {x, y: mix(y, CY + skyline(clamp(x - CX, -40, 1040)), u)}; }), below = P.map((p) => `${clamp(p.x - CX, 0, 1000).toFixed(1)}px ${clamp(p.y - CY, 0, 750).toFixed(1)}px`).join(','), sky = ramp(f, 195, 206), line = 1 - ramp(f, 204, 216);
  const second = f >= BEAT.photo2 && f < BEAT.photo3 + 11, third = f >= BEAT.photo3, w = clamp((f - BEAT.photo3) / 10), fly = smooth((f - 287) / 13), z = Math.pow(4.6, fly);
  const ph = (n: string, h: number, extra?: React.CSSProperties) => <Img src={staticFile(`visuals/${n}.jpg`)} style={{position: 'absolute', left: 0, top: 0, width: 1000, height: h, ...extra}} />;
  const box = {l: mix(CX, 0, fly), t: mix(CY, 0, fly), w: mix(1000, 1080, fly), h: mix(750, 1920, fly)};
  return <><div style={{...full, background: `radial-gradient(ellipse 90% 60% at 50% 45%, #1B5554, ${DEEP} 62%, ${NIGHT})`}} />
    <div style={{...full, transform: `scale(${mix(1, 1.05, clamp((f - 180) / 120))})`, transformOrigin: '50% 46%'}}><Svg><Contours u={1} col="#6FB3A6" o={0.42} /></Svg></div>
    <div style={{position: 'absolute', left: CX, top: CY, width: 1000, height: 750, boxShadow: `0 26px 60px rgba(3,14,16,${0.5 * sky})`, outline: `5px solid rgba(246,236,216,${sky})`}}>
      {f < BEAT.photo2 ? <><div style={{position: 'absolute', inset: 0, clipPath: `polygon(${below}, 1000px 750px, 0px 750px)`}}>{ph('01_Tikkar_landscape', 750, {filter: 'contrast(1.16) saturate(1.22) brightness(.96)'})}</div><div style={{position: 'absolute', inset: 0, opacity: sky}}>{ph('01_Tikkar_landscape', 750, {filter: 'contrast(1.16) saturate(1.22) brightness(.96)'})}</div></> : null}
      {second ? <div style={{position: 'absolute', inset: 0, background: '#38502f'}}>{ph('02_Tikkar_second_view', 741, {top: 4})}</div> : null}</div>
    {line > 0 ? <Svg><path d={dOf(P)} fill="none" stroke="rgba(6,24,26,.5)" strokeWidth={13} strokeLinejoin="round" opacity={line} /><path d={dOf(P)} fill="none" stroke={AMBER} strokeWidth={8} strokeLinejoin="round" strokeLinecap="round" opacity={line} /></Svg> : null}
    {third ? <div style={{position: 'absolute', left: box.l, top: box.t, width: box.w, height: box.h, overflow: 'hidden', outline: `5px solid rgba(246,236,216,${1 - fly})`, ...(w < 1 ? {WebkitMaskImage: puffs(w), maskImage: puffs(w)} : {})}}>
      <Img src={staticFile('visuals/03_Morni_monsoon_at_Tikkar.jpg')} style={{position: 'absolute', left: -136.4 - box.l + CX, top: -102.3 - box.t + CY, width: 1136.4, height: 852.3, transformOrigin: '470px 380px', transform: `scale(${z})`, filter: fly > 0 ? `blur(${(fly * 3.2).toFixed(2)}px) brightness(${1 + 0.06 * fly})` : undefined}} /></div> : null}
    {fly <= 0 ? <Tag x={CX + 22} y={CY + 750 - 40} size={26} o={ramp(f, 200, 208)}>Photo: Tikkar Taal, Morni Hills</Tag> : null}
    <TopShade o={mix(0.5, 1, fly)} h={mix(430, 480, fly)} />
    <NameRow y={1372} size={86} dash={clamp((f - BEAT.blanks) / 14)} fill={() => 0} f={f} o={1 - ramp(f, 288, 297)} /></>;
};

// ---------------------------------------------------------------- 02: the two known lakes by name, then to the right
const LakeName: React.FC<{at: LonLat; a: string; f: number; t0: number; m: {p: (l: LonLat, g: number) => XY}; k: number; size: number; o: number}> = ({at, a, f, t0, m, k, size, o}) => { const p = m.p(at, TIKKAR), u = settle((f - t0) / 14); return f < t0 || o <= 0 ? null : <div style={{position: 'absolute', left: p.x, top: p.y, transform: `translate(-50%,-50%) scale(${k * mix(0.8, 1, u)})`, opacity: o * clamp((f - t0) / 5), textAlign: 'center', color: CREAM, whiteSpace: 'nowrap', textShadow: '0 2px 4px rgba(4,18,20,.8), 0 0 18px rgba(4,18,20,.55)'}}><div style={{fontFamily: HEAD, fontSize: size, lineHeight: 1.02}}>{a}</div><div style={{fontFamily: FONT, fontWeight: 700, fontSize: size * 0.52, lineHeight: 1.15, letterSpacing: size * 0.03}}>Tikkar Taal</div></div>; };
const M02: React.FC<{f: number}> = ({f}) => {
  const m = useMap('m02', f), B = lake(BADA as LonLat[], m, TIKKAR), C = lake(CHHOTA as LonLat[], m, TIKKAR), S = lake(SHERLA, m, SHERLA_G, 30), k = B.r / 262, o = 1 - ramp(f, 384, 402), cloud = 1 - ramp(f, 299, 314), w = clamp((f - BEAT.right) / 24);
  return <Earth name={m.name} i={m.i}>{cloud > 0 ? null : <TopShade o={1} h={480} />}
    <Svg><DropRing c={B.c} r={B.r} t={f - BEAT.bada} o={mix(0.75, 1, o)} w={mix(4, 6, o)} /><DropRing c={C.c} r={C.r} t={f - BEAT.chhota} o={mix(0.75, 1, o)} w={mix(4, 6, o)} />
      {w > 0 && w < 1 ? [0, 1, 2].map((i) => { const v = clamp(w * 2.1 - i * 0.28), q = Math.sin(Math.PI * clamp(v)); return <path key={i} d={`M${806 + i * 72 + 22 * v} 590l46 56l-46 56`} fill="none" stroke={AMBER} strokeWidth={19} strokeLinecap="round" strokeLinejoin="round" opacity={q} style={{filter: 'drop-shadow(0 3px 7px rgba(4,18,20,.7))'}} />; }) : null}
      <DropRing c={S.c} r={S.r} t={f - BEAT.gold} w={6} far={1.5} /></Svg>
    <LakeName at={[77.08045, 30.65695]} a="BADA" f={f} t0={BEAT.bada} m={m} k={k} size={76} o={o} /><LakeName at={[77.07678, 30.66121]} a="CHHOTA" f={f} t0={BEAT.chhota} m={m} k={k} size={46} o={o} />
    {cloud > 0 ? <div style={{...full, height: 1700, overflow: 'hidden', opacity: cloud, WebkitMaskImage: 'linear-gradient(#000 1500px, transparent 1700px)', maskImage: 'linear-gradient(#000 1500px, transparent 1700px)'}}><Img src={staticFile('visuals/03_Morni_monsoon_at_Tikkar.jpg')} style={{position: 'absolute', left: -96.4, top: 397.7, width: 1136.4, height: 852.3, transformOrigin: '470px 380px', transform: `scale(${mix(4.6, 6.4, 1 - cloud)})`, filter: 'blur(4px) brightness(1.06)'}} /></div> : null}{cloud > 0 ? <TopShade o={1} h={480} /> : null}</Earth>;
};

// ---------------------------------------------------------------- 03: the eye finds the water; at 18.5 s the name fills in over the real pond
const M03: React.FC<{f: number}> = ({f}) => {
  const m = useMap('m03', f), S = lake(SHERLA, m, SHERLA_G, 30), P = (shore.p as [number, number][]).map(([x, y]) => ({x, y})), c = {x: P.reduce((s, q) => s + q.x, 0) / P.length, y: P.reduce((s, q) => s + q.y, 0) / P.length}, d = dOf(P, true), u = ramp(f, BEAT.name + 2, BEAT.name + 32);
  return <Earth name={m.name} i={m.i}><TopShade o={ramp(f, 540, 556)} h={620} k={0.82} />
    <Svg><DropRing c={S.c} r={Math.min(S.r, 120)} t={f - BEAT.gold} w={6} far={1.5} o={1 - ramp(f, 451, 468)} />
      {f >= BEAT.name ? <g fill="none" strokeLinejoin="round">{[0, 11, 22].map((t0) => { const v = clamp((f - BEAT.name - 24 - t0) / 26), s = 1 + 0.17 * v; return v <= 0 || v >= 1 ? null : <path key={t0} d={d} transform={`translate(${c.x} ${c.y}) scale(${s}) translate(${-c.x} ${-c.y})`} stroke={CREAM} strokeWidth={4 * (1 - v)} opacity={0.8 * (1 - v)} />; })}
        <path d={d} pathLength={1} strokeDasharray={`${u} 1.2`} stroke="rgba(6,24,26,.5)" strokeWidth={13} /><path d={d} pathLength={1} strokeDasharray={`${u} 1.2`} stroke={AMBER} strokeWidth={7} /></g> : null}</Svg>
    <NameRow y={352} size={112} dash={clamp((f - BEAT.name + 12) / 13)} fill={(i) => clamp((f - BEAT.name - i * 2.5) / 9)} f={f} />
    <Words x={540} y={458 + 14 * (1 - ramp(f, BEAT.place, BEAT.place + 9))} size={44} font={FONT} weight={600} o={f >= 582 ? ramp(f, 582, 591) : 0}>Morni Hills <span style={{color: AMBER}}>•</span> Haryana</Words></Earth>;
};

// ---------------------------------------------------------------- the kit's illustrations, short and still
const Still: React.FC<{n: string; z?: number; at?: [number, number]; dy?: number}> = ({n, z = 1, at = [540, 960], dy = 0}) => <Img src={staticFile(`visuals/${n}.png`)} style={{...full, transformOrigin: `${at[0]}px ${at[1]}px`, transform: `translateY(${dy}px) scale(${z})`}} />;
const Illus: React.FC<{o?: number; children?: React.ReactNode}> = ({o = 1, children = 'Illustration'}) => <Tag x={60} y={1436} size={26} o={o}>{children}</Tag>;
const RING: XY = {x: 686, y: 1339};                                              // the painted ripple; Blender's first ring opens at the same pixel (model_anchors.json)
const I06: React.FC<{f: number}> = ({f}) => { const z = mix(1.085, 1, clamp((f - 600) / 45)); return <><Still n="06_Sherla_artists_impression" z={z} at={[RING.x, RING.y]} /><Vignette o={0.6} />
  <Svg>{[604, 620, 636].map((t0) => { const u = clamp((f - t0) / 34); return u <= 0 || u >= 1 ? null : <ellipse key={t0} cx={RING.x} cy={RING.y} rx={mix(30, 330, u)} ry={mix(30, 330, u) * 0.186} fill="none" stroke={CREAM} strokeWidth={4.5 * (1 - u) + 1} opacity={0.8 * (1 - u)} />; })}</Svg></>; };

// ---------------------------------------------------------------- the Blender scenes
const Model: React.FC<{s: string; n: number; o?: number}> = ({s, n, o = 1}) => <Img src={staticFile(`model_v1/${s}${pad(n, 4)}.jpg`)} style={{...full, opacity: o}} />;
const AN = anchors as any, xy = (q: number[]): XY => ({x: q[0], y: q[1]});
const Rain: React.FC<{f: number}> = ({f}) => {
  const i06 = 1 - ramp(f, 645, 653), a = AN.A[String(clamp(f, 727, 824))], o = 1 - ramp(f, 812, 822), run = (k: string, t0: number, dx: number, dy: number, from: number) => <Arrow P={flowing((a[k] as number[][]).slice(from).map((q) => ({x: q[0] + dx, y: q[1] + dy})))} u={ramp(f, t0, t0 + 24)} o={0.95 * o * clamp((f - t0) / 4)} w={7} head={27} />;
  return <><Model s="a" n={f} />{i06 > 0 ? <div style={{...full, opacity: i06}}><I06 f={f} /></div> : null}
    {f >= 744 ? <Svg>{run('s0', 746, -14, -58, 2)}{run('s2', 752, 26, -58, 2)}</Svg> : null}<Illus /></>;
};
const Dig: React.FC<{f: number; n: number}> = ({f, n}) => {
  const a = AN.B[String(clamp(n, 865, 1063))], old = ramp(f, BEAT.oldbed, BEAT.oldbed + 34) , o = 1 - ramp(f, 1042, 1051), P = (a.old as number[][]).map(xy), was = xy(a.was), now = xy(a.new), L = xy(a.left), R = xy(a.right), dn = ramp(f, BEAT.deeper, BEAT.deeper + 16), up = ramp(f, BEAT.higher, BEAT.higher + 16);
  return <><Model s="b" n={n} />{o > 0 && f < 1060 ? <Svg>
    <path d={dOf(P)} fill="none" stroke="rgba(6,24,26,.45)" strokeWidth={8} pathLength={undefined} strokeDasharray="17 14" opacity={0.9 * o * old} /><path d={dOf(P)} fill="none" stroke={CREAM} strokeWidth={4.5} strokeDasharray="17 14" opacity={0.92 * o * old} />
    <Arrow P={[{x: was.x, y: was.y - 4}, {x: (was.x + now.x) / 2, y: (was.y + now.y) / 2}, {x: now.x, y: now.y - 6}]} u={dn} o={o} col={AMBER} w={9} head={26} />
    {[[0.075, -0.045], [0.35, -0.118], [0.60, -0.122]].map(([k, d], i) => { const w = R.x - L.x, x = L.x + k * w, y = mix(L.y, R.y, k) + d * w; return <Arrow key={i} P={[{x, y: y - 8}, {x, y: y - 48}, {x, y: y - 92}]} u={up} o={o} col={AMBER} w={9} head={26} />; })}</Svg> : null}
    {old > 0 && o > 0 && f < 1060 ? <Words x={P[9].x + 6} y={P[9].y - 40} size={27} font={FONT} weight={600} o={old * o} anchor="l">pehle ki talhati</Words> : null}</>;
};
const Before: React.FC<{f: number}> = ({f}) => { const k = settle((f - 1160) / 12), o = 1 - ramp(f, 1236, 1246); return o <= 0 ? null : <div style={{position: 'absolute', left: 540, top: 290, transform: `translate(-50%,-50%) scale(${mix(0.86, 1, k)})`, opacity: clamp(k * 2.4) * o, background: 'rgba(9,38,40,.88)', borderRadius: 22, padding: '18px 40px 20px', display: 'flex', alignItems: 'center', gap: 26, whiteSpace: 'nowrap', boxShadow: '0 12px 30px rgba(4,18,20,.35)'}}>
  <svg width={70} height={50} viewBox="0 0 70 50" style={{transform: `translateX(${f < 1180 ? -4 * Math.abs(Math.sin((f - 1160) / 3)) : 0}px)`}}><path d="M34 4L6 25L34 46Z M66 4L38 25L66 46Z" fill={AMBER} stroke={AMBER} strokeWidth={5} strokeLinejoin="round" /></svg><span style={{fontFamily: HEAD, fontSize: 60, lineHeight: 1, color: CREAM}}>KHUDAAI SE PEHLE</span></div>; };

// the specimen: a thin bracket along the sediment. It measures the sample, not the lake
const I05: React.FC<{f: number}> = ({f}) => { const u = ramp(f, BEAT.metre + 1, BEAT.metre + 24), k = settle((f - BEAT.metre - 9) / 14), y0 = 207, y1 = 1517, x = 386, o = 1 - ramp(f, 1346, 1353); return <><div style={{...full, background: '#0B1F20'}} /><div style={{...full, top: 1874, height: 46, overflow: 'hidden'}}><Img src={staticFile('visuals/05_Sediment_core_illustration.png')} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transform: 'scaleY(-1)'}} /></div><Still n="05_Sediment_core_illustration" dy={-45} />
  <Svg><g fill="none" strokeLinecap="round" opacity={o}>{([['rgba(6,24,26,.6)', 11], [CREAM, 5]] as [string, number][]).map(([c, w]) => <g key={w} stroke={c} strokeWidth={w}><path d={`M${x + 26} ${y0}H${x}`} opacity={clamp(u * 6)} /><path d={`M${x} ${y0}V${mix(y0, y1, u)}`} /><path d={`M${x} ${y1}H${x + 26}`} opacity={clamp(u * 12 - 11)} /></g>)}</g></Svg>
  <Words x={x - 30} y={846} size={74} anchor="r" col={AMBER} o={o * clamp(k * 3)} s={mix(0.8, 1, k)}>1 metre</Words><Words x={x - 30} y={910} size={32} anchor="r" font={FONT} weight={600} o={o * ramp(f, 1318, 1328)}>sample ki lambai</Words></>; };

// ---------------------------------------------------------------- about 600 years: a plain line from today down to then. No dates, no chart: it is read from mud
const Core: React.FC<{f: number}> = ({f}) => {
  const k = settle((f - BEAT.y600) / 14), l = ramp(f, 1384, 1404), x = 118, y0 = 560, y1 = 1262, z = f < 1384 ? 0.138 : f < 1474 ? mix(0.138, 0.63, smooth((f - 1384) / 90)) : mix(0.63, 0.71, (f - 1474) / 62), y = mix(y0, y1, z), dim = f < 1374 ? 0 : 1;
  return <><Model s="e" n={f} /><TopShade o={ramp(f, 1398, 1410)} h={560} k={0.72} />
    <Svg><g opacity={l * dim}><path d={`M${x} ${y0}V${mix(y0, y1, l)}`} stroke={CREAM} strokeWidth={5} strokeLinecap="round" /><path d={`M${x - 17} ${y0}H${x + 17}M${x - 17} ${y1}H${x + 17}`} stroke={CREAM} strokeWidth={5} strokeLinecap="round" /><circle cx={x} cy={y} r={15} fill={AMBER} stroke={CREAM} strokeWidth={5} /></g></Svg>
    <Words x={x - 58} y={y0 - 42} size={36} anchor="l" font={FONT} weight={700} o={l}>Aaj</Words><Words x={x - 58} y={y1 + 40} size={33} anchor="l" font={FONT} weight={700} o={ramp(f, 1404, 1416)}>~600 saal</Words><Words x={x - 58} y={y1 + 78} size={33} anchor="l" font={FONT} weight={700} o={ramp(f, 1404, 1416)}>pehle</Words>
    <Words x={540} y={306} size={132} o={clamp(k * 3)} s={mix(0.82, 1, k)}><span style={{color: AMBER}}>~600</span> SAAL</Words>
    <Illus o={ramp(f, 1354, 1360)} /><Tag x={268} y={1436} size={24} o={ramp(f, BEAT.source, BEAT.source + 10)}>Kaushik et al. • Quaternary International, 2025</Tag></>;
};

// ---------------------------------------------------------------- 04: how many have you seen?
const M04: React.FC<{f: number}> = ({f}) => {
  const m = useMap('m04', f), o = 1 - ramp(f, 1667, 1674), S = lake(SHERLA, m, SHERLA_G, 26), B = lake(BADA as LonLat[], m, TIKKAR), C = lake(CHHOTA as LonLat[], m, TIKKAR), a = settle((f - BEAT.ask) / 14), e = 1 - ramp(f, 1530, 1538), hot = Math.floor((f - 1583) / 10);
  return <Earth name={m.name} i={m.i}><TopShade o={ramp(f, 1540, 1552) * o} h={640} />
    <Words x={540} y={286 + (1 - a) * 40} size={82} o={clamp((f - BEAT.ask) / 5) * o}>KITNI DEKHI HAIN<span style={{color: AMBER}}>?</span></Words>
    {[0, 1, 2, 3].map((n) => { const k = settle((f - 1560 - n * 4) / 14), on = hot === n; return k <= 0 ? null : <div key={n} style={{position: 'absolute', left: 540 + (n - 1.5) * 168 - 62, top: 446 - 62, width: 124, height: 124, borderRadius: 62, boxSizing: 'border-box', border: `6px solid ${on ? AMBER : CREAM}`, background: on ? AMBER : 'rgba(9,38,40,.84)', color: on ? INK : CREAM, fontFamily: HEAD, fontSize: 64, lineHeight: '111px', textAlign: 'center', transform: `scale(${k * (on ? 1.07 : 1)})`, opacity: o}}>{n}</div>; })}
    <Svg><DropRing c={S.c} r={S.r} t={f - BEAT.pins} o={o} w={5} far={1.1} /><DropRing c={B.c} r={B.r} t={f - BEAT.pins - 6} o={o} w={5} far={0.9} /><DropRing c={C.c} r={C.r} t={f - BEAT.pins - 12} o={o} w={5} far={0.9} /></Svg>
    {([['Sherla', S, 1], ['Bada Tikkar', B, 1], ['Chhota Tikkar', C, -1]] as [string, {c: XY; r: number}, number][]).map(([t, q, s], i) => <Words key={t} x={t === 'Sherla' ? q.c.x : Math.max(q.c.x, 190)} y={q.c.y + s * (q.r + 36)} size={38} font={FONT} weight={700} o={ramp(f, BEAT.pins + 6 + i * 6, BEAT.pins + 14 + i * 6) * o}>{t}</Words>)}
    {e > 0 ? <div style={{...full, height: 1700, overflow: 'hidden', opacity: e, WebkitMaskImage: 'linear-gradient(#000 1560px, transparent 1700px)', maskImage: 'linear-gradient(#000 1560px, transparent 1700px)'}}><Model s="e" n={Math.min(1536, f)} /></div> : null}</Earth>;
};

// ---------------------------------------------------------------- the follow card over the opening view (its attribution stays sharp), then the clean opening view for the loop
const End: React.FC<{f: number}> = ({f}) => {
  const c = ramp(f, BEAT.out, BEAT.out + 13), k = ramp(f, 1680, 1690) * (1 - c), n = '01_Tikkar_push', img = <Img src={staticFile(`${n}/footage/${n}_000.jpeg`)} style={full} />;
  return <>{img}{k > 0 ? <div style={{...full, height: 1700, overflow: 'hidden', WebkitMaskImage: 'linear-gradient(#000 1560px, transparent 1690px)', maskImage: 'linear-gradient(#000 1560px, transparent 1690px)'}}><div style={{...full, filter: `blur(${(12 * k).toFixed(2)}px)`}}>{img}</div><div style={{...full, background: 'radial-gradient(circle at 50% 42%, rgba(20,73,74,.60), rgba(8,31,33,.88) 82%)', opacity: k}} /></div> : null}<Provider />
    {f < BEAT.out + 13 ? <div style={{opacity: 1 - ramp(f, BEAT.out + 2, BEAT.out + 12)}}><Follow f={f} a={BEAT.card} tap={BEAT.tap} handle={PROFILE.handle} lines={['Tricity ke interesting facts', 'aur updates, sabse pehle']} /></div> : null}</>;
};

const Scene: React.FC<{f: number}> = ({f}) => {
  switch (segAt(f).id) {
    case 'm01': return <M01 f={f} />;
    case 'photos': return <Photos f={f} />;
    case 'm02': return <M02 f={f} />;
    case 'm03': return <M03 f={f} />;
    case 'i06': return <><I06 f={f} /><Illus o={ramp(f, 600, 605)} /></>;
    case 'rain': return <Rain f={f} />;
    case 'i07': return <><Still n="07_Earthworks_reconstruction" z={mix(1.0, 1.05, clamp((f - 825) / 40))} at={[700, 700]} /><Vignette o={0.7} /></>;
    case 'dig': return <Dig f={f} n={f} />;
    case 'mud': return <>{f <= 1080 ? <Model s="b" n={f} /> : null}<Model s="c" n={f} o={ramp(f, 1071, 1080)} /><Illus o={ramp(f, 1078, 1086)} /></>;
    case 'back': return <Dig f={2000} n={backFrame(f)} />;
    case 'corer': return <><Model s="d" n={f} /><Illus /></>;
    case 'i05': return <><I05 f={f} />{f >= 1347 ? <Model s="e" n={f} o={ramp(f, 1347, 1354)} /> : null}<Illus /></>;
    case 'core': return <Core f={f} />;
    case 'm04': return <M04 f={f} />;
    default: return <End f={f} />;                       // follow, close
  }
};
export const Reel: React.FC<{captions: boolean}> = ({captions: show}) => {
  const f = useCurrentFrame(), {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts'));
  useEffect(() => { Promise.all(['500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '800 40px Poppins', '400 40px "Archivo Black"'].map((x) => document.fonts.load(x))).then(() => continueRender(h)); }, [h]);
  const yr = settle((f - BEAT.y2023 - 1) / 13);
  return <AbsoluteFill style={{background: NIGHT}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0'}}><Scene f={f} /><Header f={f} />
    {f >= BEAT.y2023 && f < 1056 ? <YearPlate x={540} y={290} k={yr} year="2023" line="Reconstruction" o={1 - ramp(f, 1044, 1053)} /> : null}{f >= BEAT.before && f < 1246 ? <Before f={f} /> : null}
    {show ? <Captions f={f} data={captions as any} end={BEAT.out + 1} /> : null}</div></AbsoluteFill>;
};
