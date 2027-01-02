// "Raaz": the short version, 35.2 s. Scenes, labels and beats are in edit.ts, words in captions.json, drawings in parts.tsx. v1 (../Reel.tsx) is not touched by it.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/500.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import '@fontsource/archivo-black/400.css';
import {Captions, Chip, Ding, FOREST, HereArrow, IVORY, Sparks, Svg, Titles, full, smooth} from '../art';
import {Meter, MeterNote} from '../middle';
import callPoints from '../blender/follow_points.json';
import captions from './captions.json';
import {BLENDS, CALL, CHIPS, LEN, METER, SEGS, TITLES, picture, segAt, type Seg} from './edit';
import {Clues, Count, Dive, Flash, Name, Nope, PowerCut, Reveal, Way} from './parts';
const MODEL = process.env.REMOTION_MODEL ?? 'model_v2', DRAFT = process.env.REMOTION_DRAFT === '1', SKETCH = process.env.REMOTION_SKETCH === '1', pad = (n: number, k: number) => String(n).padStart(k, '0');
const Note: React.FC<{t: string}> = ({t}) => <div style={{position: 'absolute', left: 0, right: 0, top: 1610, textAlign: 'center', fontFamily: 'Poppins, sans-serif', fontWeight: 600, fontSize: 30, color: '#fff', textShadow: '0 2px 8px #000'}}>{t}</div>;
const Shot: React.FC<{f: number; s: Seg}> = ({f, s}) => { const i = picture(s, f); return s.kind === 'model' ? <><Img src={staticFile(`${MODEL}/${s.src}${pad(i, 4)}.jpg`)} style={full} />{SKETCH && s.src === 'r' ? <Note t="Draft: ye sirf sketch hai, asli 3D render baaki hai" /> : null}</> : <><Img src={staticFile(`${s.src}/footage/${s.src}_${pad(i, 3)}.jpeg`)} style={full} />{s.id === 'E1' ? <Dive f={f} i={i} /> : <Way f={f} i={i} />}{DRAFT ? <Note t="Draft: yahaan aapki Google Earth video aayegi" /> : null}</>; };
const Scene: React.FC<{f: number}> = ({f}) => { const q = BLENDS.find(([a, b]) => f >= a && f < b); if (!q) return <Shot f={f} s={segAt(f)} />; const A = segAt(q[0]), B = segAt(q[1]); return <><Shot f={f} s={A} /><div style={{...full, opacity: smooth((f - q[0] + 1) / (q[1] - q[0] + 1))}}><Shot f={f} s={B} /></div></>; };
const Call: React.FC<{f: number}> = ({f}) => { const s = SEGS[SEGS.length - 1]; if (f < s.a) return null; const P = callPoints as unknown as Record<string, Record<string, number[]>>, at = (k: string) => { const q = P[k][picture(s, f)]; return {x: q[0], y: q[1]}; }, a = at('follow'), b = at('subscribe'), d = at('bell'); return <><Svg><Sparks t={f - CALL.hit[0]} x={a.x} y={a.y} r={330} /><Sparks t={f - CALL.hit[1]} x={b.x} y={b.y} r={330} /><Sparks t={f - CALL.ding} x={d.x} y={d.y} r={150} /><Ding t={f - CALL.ding} x={d.x} y={d.y} /></Svg><HereArrow f={f} a={CALL.arrow[0]} b={CALL.arrow[1]} /></>; };
const fontsReady = () => Promise.all(['500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '800 40px Poppins', '400 40px "Archivo Black"'].map((x) => document.fonts.load(x)));
export const Short: React.FC<{captions: boolean}> = ({captions: show}) => {
  const f = useCurrentFrame(), {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts')); useEffect(() => { fontsReady().then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: FOREST}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0', color: IVORY}}>
    <Scene f={f} /><Reveal f={f} /><Call f={f} /><Count f={f} /><Meter f={f} M={METER} /><MeterNote f={f} M={METER} /><Name f={f} /><Titles f={f} list={TITLES} /><Nope f={f} /><Clues f={f} /><Chip f={f} list={CHIPS} /><Flash f={f} />{show ? <Captions f={f} data={captions as never} end={LEN} /> : null}<PowerCut f={f} />
  </div></AbsoluteFill>;
};
