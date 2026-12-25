// "Chandigarh aisa hota?": the 58 s story, with or without the follow card. Every number is a frame of the story (30 fps); cuts, labels and beats are in edit.ts, words in captions.json.
// Google Earth frames are drawn 1:1; nothing covers their logo or the provider's name while the map is in the picture. 3D frames: PUBLIC_DIR/model_v1/<scene letter><frame>.jpg.
// The curves are never drawn on the real map: gold there marks the two real avenues, mint the real sector outlines (OpenStreetMap, ges/lines.json).
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/500.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import '@fontsource/archivo-black/400.css';
import {projector, trackPose, type LonLat} from '../../../../engine/map/geo';
import {shotCam} from '../../../../engine/map/shots';
import {Captions, Chip, CommentBar, FONT, Follow, GOLD, Handle, Headline, IVORY, MINT, MapLine, PETROL, Portrait, Svg, clamp, dOf, full, ramp, type XY} from './art';
import {BEAT, CARD, CARD_LEN, CHIPS, HANDLE, HEADS, PORTRAIT, RING, segAt} from './edit';
import {GROUND, SHOTS} from './shots';
import {TRACKS} from './ges/tracks';
import {MATKA} from './places';
import {PROFILE} from '../../profile';
import captions from './captions.json';
import lines from './ges/lines.json';

const pad = (n: number, w: number) => String(n).padStart(w, '0');
const STANDIN = !!process.env.REMOTION_STANDIN;                    // draft only: the maps are stand-ins and say so

// ---------------------------------------------------------------- Google Earth (planned camera; after the owner's render the tracked one, ges/track_*.json)
const CAM = Object.fromEntries(SHOTS.map((s) => { const t = TRACKS[s.name]; return [s.name, t ? (i: number) => trackPose(t, i) : shotCam(s, GROUND)]; })), view = (name: string) => ({w: 1080, h: 1920, fovV: TRACKS[name]?.fovV ?? 20});
const at = (name: string, i: number) => { const p = projector(CAM[name](i), view(name)); return (l: number[]): XY => p(l[0], l[1], GROUND); };
const Provider: React.FC = () => <div style={{position: 'absolute', left: 572, top: 1750, fontFamily: FONT, fontWeight: 500, fontSize: 34, lineHeight: '44px', color: '#fff', textShadow: '0 0 5px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6)'}}>{STANDIN ? 'PREVIEW: stand-in map' : 'Airbus'}</div>;
const Earth: React.FC<{name: string; i: number; children?: React.ReactNode}> = ({name, i, children}) => <><Img src={staticFile(`${name}/footage/${name}_${pad(i, 3)}.jpeg`)} style={full} />{children}<Provider /></>;
const Model: React.FC<{f: number; s: string; style?: React.CSSProperties}> = ({f, s, style}) => <Img src={staticFile(`model_v1/${s}${pad(f, 4)}.jpg`)} style={{...full, ...style}} />;

const near = (P: number[][]) => { let b = 0; P.forEach((q, i) => { if (Math.hypot(q[0] - MATKA[0], q[1] - MATKA[1]) < Math.hypot(P[b][0] - MATKA[0], P[b][1] - MATKA[1])) b = i; }); return b; };
const M01: React.FC<{f: number}> = ({f}) => { const p = at('01_Straight', f), u = ramp(f, 2, 26), r = 1110 * Math.pow(clamp((f - RING[0]) / (RING[1] - RING[0])), 3.2);
  return <><Earth name="01_Straight" i={f}><Svg>{[lines.jm, lines.mm].map((L, k) => <MapLine key={k} P={L.map(p)} mid={near(L)} u={u} />)}</Svg></Earth>
    {f >= 44 ? <><Model f={f} s="h" style={{clipPath: `circle(${r.toFixed(1)}px at 540px 960px)`}} /><Svg><circle cx={540} cy={960} r={r} fill="none" stroke={GOLD} strokeWidth={14} opacity={0.95} /></Svg></> : null}</>; };

// the real sectors light up from the chowk outwards: "humein ye grid"
const SECT = Object.values(lines.sectors as Record<string, number[][]>).map((P) => { const c = [P.reduce((n, q) => n + q[0], 0) / P.length, P.reduce((n, q) => n + q[1], 0) / P.length]; return {P, d: Math.hypot((c[0] - MATKA[0]) * 0.863, c[1] - MATKA[1])}; });
const M02: React.FC<{f: number}> = ({f}) => { const i = f - 1182, p = at('02_Grid', i);
  return <Earth name="02_Grid" i={i}>{f >= BEAT.grid ? <Svg><clipPath id="logo"><rect width={1080} height={1712} /></clipPath><g clipPath="url(#logo)" fill="none" strokeLinejoin="round" strokeLinecap="round">{SECT.map(({P, d}, k) => { const u = ramp(f, BEAT.grid + d * 380, BEAT.grid + 15 + d * 380); if (u <= 0) return null; const q = dOf(P.map(p), true), da = u >= 1 ? undefined : `${u} 1.2`; return <g key={k}><path d={q} stroke="rgba(6,26,31,.45)" strokeWidth={12} pathLength={1} strokeDasharray={da} /><path d={q} stroke={MINT} strokeWidth={6.5} pathLength={1} strokeDasharray={da} /></g>; })}</g></Svg> : null}
    <Portrait f={f} a={PORTRAIT[0]} b={PORTRAIT[1]} src={staticFile('photos/01_Le_Corbusier_1964.jpg')} /></Earth>; };

// the follow card hangs over the blurred opening map (its logo stays clear); the last 12 frames are the opening frame, still
const Card: React.FC<{f: number}> = ({f}) => { const c = ramp(f, BEAT.out, BEAT.out + 13), k = ramp(f, CARD, CARD + 10) * (1 - c), img = <Img src={staticFile('01_Straight/footage/01_Straight_000.jpeg')} style={full} />;
  return <>{img}{k > 0 ? <div style={{...full, height: 1700, overflow: 'hidden', WebkitMaskImage: 'linear-gradient(#000 1560px, transparent 1690px)', maskImage: 'linear-gradient(#000 1560px, transparent 1690px)'}}><div style={{...full, filter: `blur(${(12 * k).toFixed(2)}px)`}}>{img}</div><div style={{...full, background: 'radial-gradient(circle at 50% 42%, rgba(20,82,93,.60), rgba(9,39,46,.88) 82%)', opacity: k}} /></div> : null}<Provider />
    {f < BEAT.out + 13 ? <div style={{opacity: 1 - ramp(f, BEAT.out + 2, BEAT.out + 12)}}><Follow f={f} a={CARD + 1} tap={BEAT.tap} handle={PROFILE.handle} lines={['Tricity ke interesting facts', 'aur updates, sabse pehle']} /></div> : null}</>; };

const Scene: React.FC<{f: number}> = ({f}) => { const s = segAt(f);
  if (f < RING[1]) return <M01 f={f} />; if (s.id === 'm02') return <M02 f={f} />; if (s.id === 'loop') return <Earth name="01_Straight" i={0} />; return <Model f={f} s={s.src} />; };
export const Reel: React.FC<{captions: boolean; card: boolean}> = ({captions: show, card}) => {
  const g = useCurrentFrame(), {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts')), inCard = card && g >= CARD && g < CARD + CARD_LEN, f = card && g >= CARD + CARD_LEN ? g - CARD_LEN : g;
  useEffect(() => { Promise.all(['500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '800 40px Poppins', '400 40px "Archivo Black"'].map((x) => document.fonts.load(x))).then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: PETROL}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0', color: IVORY}}>
    {inCard ? <Card f={g} /> : <><Scene f={f} /><Chip f={f} list={CHIPS} /><Handle f={f} a={HANDLE[0]} b={HANDLE[1]} text={PROFILE.handle} /><Headline f={f} list={HEADS} /><CommentBar f={f} a={BEAT.sector} b={CARD} text="A ya B + aapka sector" />{show ? <Captions f={f} data={captions as any} end={CARD} /> : null}</>}</div></AbsoluteFill>;
};
