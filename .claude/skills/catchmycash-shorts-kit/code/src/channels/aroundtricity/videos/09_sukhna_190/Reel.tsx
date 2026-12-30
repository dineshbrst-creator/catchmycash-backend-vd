// "Sukhna Lake: 190 baandh?": the 62 s story, with or without the follow card. Every number is a frame of the story (30 fps); cuts, labels and beats are in edit.ts, words in captions.json.
// Google Earth frames are drawn 1:1; nothing covers their logo or the provider's name while the map is in the picture. The owner's render holds no KML: every icon, ring and outline on it is drawn here, at the real place
// (places.ts) with the camera that Earth Studio tracked (ges/track_*.json). Pictures: PUBLIC_DIR/pics (the kit's photos and illustrations); 3D frames: PUBLIC_DIR/<REMOTION_MODEL or model_v2>.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/500.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import '@fontsource/archivo-black/400.css';
import {projector, trackPose} from '../../../../engine/map/geo';
import {AQUA, Area, Captions, Chip, CommentBar, FONT, Follow, Framed, Handle, Headline, IVORY, LAKE, Layer, Lens, MODEL, MudRise, Outline, Rain, Ripple, Speed, Svg, Tag, TitlePlate, Toy, Wall, Years, clamp, full, mix, ramp, smooth, type XY} from './art';
import {AREA, BAR, BEAT, BOAT, CAP, CARD, CARD_LEN, CHIPS, DAM_TAGS, EYES, FADES, HANDLE, HEADS, LAKE_TAG, LENS, MUD, PINS, PINS_OUT, PIN_W, SEGS, SPEED, STORY, TAGS, TITLE, WALLS, modelFrame, segAt} from './edit';
import {TRACKS} from './ges/tracks';
import {CATCHMENT, DAMS, SUKHNA_LAKE} from './places';
import {PROFILE} from '../../profile';
import captions from './captions.json';
import lakePts from './blender/lake_points_v2.json';
import areaPts from './blender/area_points.json';
import trapPts from './blender/trap_points.json';

const pad = (n: number, w: number) => String(n).padStart(w, '0'), STEP = Number(process.env.REMOTION_STEP ?? 1);                    // STEP 2: a draft on every second 3D frame
// ---------------------------------------------------------------- 3D
const FIRST: Record<string, number> = {h: 82, l: 504, t: 834, a: 1196, n: 1206}, LAST: Record<string, number> = {h: 250, l: 756, t: 1206, a: 1346, n: 1380};
const fileOf = (s: string, f: number) => { const q = clamp(modelFrame(s, f), FIRST[s], LAST[s]); return `${s}${pad(q - ((q - FIRST[s]) % STEP), 4)}`; };
const Model: React.FC<{f: number; s: string; style?: React.CSSProperties}> = ({f, s, style}) => <Img src={staticFile(`${MODEL}/${fileOf(s, f)}.jpg`)} style={{...full, ...style}} />;

// ---------------------------------------------------------------- Google Earth, with the camera it was tracked with
type Shot = keyof typeof TRACKS; const START: Record<string, number> = Object.fromEntries(SEGS.filter((s) => s.kind === 'map').map((s) => [s.src, s.zero ?? s.a])), LEN: Record<string, number> = {E1_Lake_to_Forest: 180, E2_West_Pair: 150, E3_East_Pair: 180, E4_Return: 240};
const idx = (n: string, f: number) => clamp(f - START[n], 0, LEN[n] - 1), lens = (n: string, f: number) => { const t = TRACKS[n as Shot]; return projector(trackPose(t, idx(n, f)), {w: 1080, h: 1920, fovV: t.fovV}); };
const LAKE_H = 378, WOOD_H = 430, mid = (P: number[][]) => [P.reduce((s, p) => s + p[0], 0) / P.length, P.reduce((s, p) => s + p[1], 0) / P.length], C0 = mid(SUKHNA_LAKE);
const Z0 = CATCHMENT.map((p) => Math.hypot(p[0] - C0[0], p[1] - C0[1])), i0 = Z0.indexOf(Math.min(...Z0)), BASIN = [...CATCHMENT.slice(i0), ...CATCHMENT.slice(0, i0)];          // the line round the catchment begins next to the lake
const jpeg = (n: string, f: number) => staticFile(`${n}_v2/footage/${n}_v2_${pad(idx(n, f), 3)}.jpeg`);
const Provider: React.FC = () => <div style={{position: 'absolute', left: 572, top: 1750, fontFamily: FONT, fontWeight: 500, fontSize: 34, lineHeight: '44px', color: '#fff', textShadow: '0 0 5px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6)'}}>Airbus</div>;
const Above: React.FC<{children: React.ReactNode}> = ({children}) => <Svg><clipPath id="logo"><rect width={1080} height={1712} /></clipPath><g clipPath="url(#logo)">{children}</g></Svg>;   // lines on a map stop above the Google Earth logo
const Shade: React.FC<{o: number}> = ({o}) => o > 0 ? <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 980, background: 'linear-gradient(rgba(4,30,38,.78), rgba(4,30,38,.58) 62%, rgba(4,30,38,0))', opacity: o}} /> : null;

/** a pin or a wall that the moving map carries under the headline or out of the picture fades before it gets there */
const inside = (q: XY, w: number) => clamp((q.y - w * .88 - 404) / 44) * clamp((q.x - w * .26) / 40) * clamp((1080 - w * .26 - q.x) / 40);
const Earth: React.FC<{n: string; f: number}> = ({n, f}) => { const p = lens(n, f), at = (l: number[], h: number): XY => p(l[0], l[1], h), S = SUKHNA_LAKE.map((l) => at(l, LAKE_H)), c = at(C0, LAKE_H), low = Math.max(...S.map((q) => q.y));
  const boat = BOAT.find((b) => b.shot === n && f >= b.a - 6 && f < b.b), tag = LAKE_TAG.find(([a, b]) => f >= a && f < b), first = n === 'E1_Lake_to_Forest', back = n === 'E4_Return', ar = AREA.find((a) => a.shot === n), shore = first ? ramp(f, 146, 172) : back ? ramp(f, 1640, 1672) : 0, leave = n === 'E2_West_Pair' ? 1 - ramp(f, 284, 296) : 1;
  const pins = PINS.filter((d) => d.shot === n), w = boat ? mix(boat.w[0], boat.w[1], smooth(idx(n, f) / (LEN[n] - 30))) : 0, lx = LENS, u = (f - lx.a) / (lx.b - lx.a), dout = PINS_OUT[n], gone = dout ? 1 - ramp(f, dout[0], dout[1]) : 1, foot = (d: number) => { const P = DAMS[d].wall.map((l) => at(l, WOOD_H)); return {P, x: (P[0].x + P[P.length - 1].x) / 2, y: (P[0].y + P[P.length - 1].y) / 2, m: P[Math.floor(P.length / 2)]}; }, top = (d: number): XY => { const q = foot(d); return q.P.length > 2 ? q.m : q; }, lit = WALLS[n] ?? 1e9;
  return <><Img src={jpeg(n, f)} style={full} />
    <Above>{ar && f >= ar.a ? <Area id={`area${n.slice(0, 2)}`} P={BASIN.map((l) => at(l, WOOD_H))} c={c} u={ramp(f, ar.a, ar.b)} o={1 - ramp(f, ar.out - 10, ar.out)} /> : null}{shore > 0 && (first || back) ? <Outline P={S} col={AQUA} u={shore} w={first ? 7 : 6} o={first ? 1 - ramp(f, 200, 226) : 1} /> : null}
      {boat && f >= boat.a && (n !== 'E2_West_Pair' || f < 296) ? <Ripple f={f} a={boat.a + 8} x={c.x} y={c.y + w * .06} r={w * .62} flat={.6} o={leave} /> : null}
      {f >= lit ? Object.keys(DAMS).map(Number).map((d) => { const p = pins.find((q) => q.dam === d), a = p ? p.at - 5 : lit + 14; return <Wall key={d} P={foot(d).P} u={ramp(f, a, a + 9)} w={back ? 7 : 10} o={gone * inside(top(d), 60)} />; }) : null}
      {pins.map((d) => { const q = top(d.dam); return <Ripple key={d.dam} f={f} a={d.at + 6} x={q.x} y={q.y} r={back ? 34 : 62} col="#FFE39A" o={gone * inside(q, PIN_W[n])} />; })}</Above>
    {tag ? <Tag f={f} a={tag[0]} b={tag[1]} x={c.x} y={low + 74} t="Sukhna Lake" sub="Chandigarh" col="#8BF3EA" /> : null}
    {boat ? <Toy n={0} k={n === 'E2_West_Pair' ? f - 62 : f - boat.a} x={c.x} y={c.y + 10} w={w} o={leave} /> : null}
    {first && f >= lx.a ? <Lens src={jpeg(n, f)} x={mix(700, 640, u) + 190 * Math.sin(u * 7.2)} y={mix(1010, 800, u) + 90 * Math.cos(u * 9.4)} r={150} o={ramp(f, lx.a, lx.a + 8) * (1 - ramp(f, lx.b - 9, lx.b - 1))} rot={-34 + 7 * Math.sin(u * 11)} /> : null}
    {[...pins].sort((a, b) => top(a.dam).y - top(b.dam).y).map((d) => { const q = top(d.dam); return <Toy key={d.dam} n={4} k={f - d.at} x={q.x} y={q.y} w={PIN_W[n]} o={gone * inside(q, PIN_W[n])} />; })}
    {DAM_TAGS.filter((t) => t.shot === n).map((t) => { const Q = t.dams.map(top), x = Q.reduce((s, q) => s + q.x, 0) / Q.length, y = Math.max(...Q.map((q) => q.y)); return <Tag key={t.a} f={f} a={t.a} b={t.b} x={Math.min(x + t.dx, 815)} y={y + t.dy} t={t.t} sub={t.sub} col="#FFD98A" />; })}
    {EYES.filter((e) => f >= e.a && f < e.b && SEGS.find((s) => s.src === n)!.a <= e.a && f < SEGS.find((s) => s.src === n)!.b + 10).map((e) => <Toy key={e.a} n={3} k={f - e.a} i={clamp(f - e.look + 30, 0, 89)} x={e.x} y={e.y + e.w * .36} w={e.w} o={1 - ramp(f, e.b - 8, e.b)} shade={.7} />)}
    <Provider /></>; };

// ---------------------------------------------------------------- the kit's illustrations and photos. Every movement is a plain function of the frame, so it runs on under a transition.
const Runoff: React.FC<{f: number}> = ({f}) => { const u = (f - 385) / 128; return <><Layer src="pics/runoff.jpg" s={1.02 + .16 * u} ox={760} oy={900} x={-14 * u} /><Rain f={f} k={.75 * ramp(f, 384, 396)} /></>; };
const Wildlife: React.FC<{f: number}> = ({f}) => { const u = (f - 1375) / 190, s = 1.02 + .14 * u, x = 915 + (915 - 700) * (s - 1), y = 1222 + (1222 - 1150) * (s - 1); return <><Layer src="pics/wildlife.jpg" s={s} ox={700} oy={1150} /><Svg><Ripple f={f} a={1376} x={x} y={y} r={150} flat={.2} col="#F3FFE9" o={.8} /></Svg></>; };
const PicOf: Record<string, React.FC<{f: number}>> = {A1: Runoff, A2: Wildlife, P1: ({f}) => <Framed src="pics/boats.jpg" f={f} a={746} len={96} />, P2: ({f}) => <Framed src="pics/birds.jpg" f={f} a={1555} len={70} dir={-1} />};
const Shot: React.FC<{f: number; id: string}> = ({f, id}) => { const s = SEGS.find((q) => q.id === id)!; if (s.kind === 'map') return <Earth n={s.src} f={f} />; if (s.kind === 'model') return <Model f={f} s={s.src} />; const P = PicOf[id]; return <P f={f} />; };
const Scene: React.FC<{f: number; end?: boolean}> = ({f, end}) => {
  const q = end ? undefined : FADES.find(([a, b]) => f >= a && f < b), mud = f >= MUD.in && f < MUD.gone;
  if (mud) { const top = f < MUD.up ? mix(1960, 1330, smooth((f - MUD.in) / (MUD.half - MUD.in))) : mix(1330, -130, smooth((f - MUD.up) / (MUD.full - MUD.up))), bottom = mix(2080, -140, smooth((f - MUD.full + 1) / (MUD.gone - MUD.full))); return <><Shot f={f} id={f < MUD.full ? 'P1' : 'T01'} /><MudRise f={f} top={top} bottom={bottom} /></>; }
  if (q) { const A = segAt(q[0]), B = segAt(q[1]); return <><Shot f={f} id={A.id} /><div style={{...full, opacity: smooth((f - q[0] + 1) / (q[1] - q[0] + 1))}}><Shot f={f} id={B.id} /></div></>; }
  return <Shot f={f} id={segAt(f).id} />; };
type Pt = Record<string, Record<string, number[]>>;
const Over: React.FC<{f: number}> = ({f}) => { const T = TITLE, small = mix(1, T.k, ramp(f, T.small[0], T.small[1])), left = 1 - (1 - CAP.v1 / CAP.v0) * smooth((f - CAP.roll[0]) / (CAP.roll[1] - CAP.roll[0]));
  return <>{f >= T.a - 4 && f < T.b + 4 ? <Shade o={ramp(f, T.a - 2, T.a + 10) * (1 - ramp(f, T.b - 8, T.b + 4)) * (.42 + .58 * ramp(f, 1330, 1342))} /> : null}<Years f={f} a={CAP.show} b={CAP.end} year={Math.round(mix(CAP.y0, CAP.y1, clamp((f - CAP.roll[0]) / (CAP.roll[1] - CAP.roll[0]))))} left={left} v={CAP.v0 * left} big={CAP.big} />
    {TAGS.map((m) => { const q = m.p === 'note' ? [800, 1262] : (({lake: lakePts, trap: trapPts, area: areaPts} as unknown as Record<string, Pt>)[m.s])[m.p][String(f)]; return q ? <Tag key={m.p + m.s} f={f} a={m.a} b={m.b} x={q[0]} y={q[1] + (m.p === 'lake' && m.s === 'area' ? 104 : 0)} side={m.side} t={m.t} sub={m.sub} col={m.col} r={m.r} /> : null; })}
    <Speed f={f} a={SPEED.a} b={SPEED.b} u={1 - smooth((f - SPEED.drop[0]) / (SPEED.drop[1] - SPEED.drop[0]))} /><div style={{...full, transform: `scale(${small})`, transformOrigin: '507px 268px'}}>{f >= T.a && f < T.b ? <Img src={staticFile(`${MODEL}/${fileOf('n', f)}.webp`)} style={{position: 'absolute', left: 95, top: 268, width: 820, height: 492, opacity: clamp((f - T.a + 1) / 5) * (1 - ramp(f, T.b - 6, T.b)), filter: 'drop-shadow(0 18px 22px rgba(0,0,0,.45))'}} /> : null}<TitlePlate f={f} {...TITLE} /></div></>; };

// the follow card hangs over the blurred last map; behind it the model of the same place comes, and its camera begins to fall
const Card: React.FC<{f: number}> = ({f}) => { const c = ramp(f, BEAT.out, BEAT.out + 13), k = 1 - c, t = f - CARD, blur = 18 * k * clamp((t + 2) / 6);
  return <><div style={{...full, filter: blur > 0 ? `blur(${blur.toFixed(2)}px)` : undefined, transform: `scale(${1 + .05 * k * clamp((t + 2) / 6)})`}}>{c < 1 ? <Img src={jpeg('E4_Return', CARD - 1)} style={full} /> : null}<Model f={CARD} s="h" style={{opacity: c}} /></div><div style={{...full, background: 'radial-gradient(circle at 50% 42%, rgba(20,124,140,.46), rgba(4,30,38,.88) 82%)', opacity: k * clamp((t + 2) / 6)}} />
    {f < BEAT.out + 13 ? <div style={{opacity: 1 - ramp(f, BEAT.out + 2, BEAT.out + 12)}}><Follow f={f} a={CARD + 1} tap={BEAT.tap} handle={PROFILE.handle} lines={['Tricity ke interesting facts', 'aur updates, sabse pehle']} /></div> : null}</>; };

export const Reel: React.FC<{captions: boolean; card: boolean}> = ({captions: show, card}) => {
  const g = useCurrentFrame(), {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts')), inCard = card && g >= CARD && g < CARD + CARD_LEN, end = card && g >= CARD + CARD_LEN, f = end ? g - CARD_LEN : g, hold = card && !end && f >= FADES[FADES.length - 1][0];
  useEffect(() => { Promise.all(['500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '800 40px Poppins', '400 40px "Archivo Black"'].map((x) => document.fonts.load(x))).then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: LAKE}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0', color: IVORY}}>
    {inCard ? <Card f={g} /> : <>{hold ? <Shot f={f} id="E4" /> : <Scene f={f} end={end} />}<Over f={f} /><Chip f={f} list={CHIPS} /><Handle f={f} a={HANDLE[0]} b={HANDLE[1]} text={PROFILE.handle} /><Headline f={f} list={HEADS} /><CommentBar f={f} a={BAR.a} b={BAR.b} text={BAR.t} />{show ? <Captions f={f} data={captions as any} end={CARD} /> : null}</>}</div></AbsoluteFill>;
};
