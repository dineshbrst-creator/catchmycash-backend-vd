// "Chandigarh ke gardens ka 8 km connection": the 58 s story, with or without the follow card. Every number is a frame of the story (30 fps); cuts, labels and beats are in edit.ts, words in captions.json.
// Google Earth frames are drawn 1:1; nothing covers their logo or the provider's name while the map is in the picture. Everything drawn on them comes from OpenStreetMap outlines (places.ts, ges/lines.json).
// Pictures: PUBLIC_DIR/pics (the kit's photos and paintings, cut into flat layers, never warped); 3D frames: PUBLIC_DIR/model_v1.
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import '@fontsource/poppins/500.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/poppins/800.css';
import '@fontsource/archivo-black/400.css';
import {projector, trackPose, type LonLat} from '../../../../engine/map/geo';
import {shotCam} from '../../../../engine/map/shots';
import {Captions, Chip, CommentBar, Dip, FONT, FOREST, Follow, Handle, Headline, IVORY, KmTitle, Layer, MARIGOLD, Mark, Measure, Outline, Pinch, Portrait, Rain, Sign, Svg, Tag, Title, Toy, clamp, dOf, full, mix, ramp, settle, smooth, wipe, type XY} from './art';
import {BEAT, CARD, CARD_LEN, CHIPS, DRIFT, GARDENS, HANDLE, HEADS, MARKS, NOTES, SIGNS, SWEEPS, TAGS, flyAt, segAt, type Garden, STORY} from './edit';
import {GROUND, SHOTS} from './shots';
import {TRACKS} from './ges/tracks';
import {BOUGAINVILLEA, EDGE53, FRAGRANCE, PARKS, RAJENDRA, ROSE, SHANTI} from './places';
import {PROFILE} from '../../profile';
import captions from './captions.json';
import lines from './ges/lines.json';
import points from './ges/valley_points.json';

const pad = (n: number, w: number) => String(n).padStart(w, '0');
const STANDIN = !!process.env.REMOTION_STANDIN;                    // draft only: the maps are stand-ins and say so

// ---------------------------------------------------------------- Google Earth (planned camera; after the owner's render the tracked one, ges/track_*.json)
const shotOf = (name: string) => SHOTS.find((s) => s.name === name)!, groundOf = (name: string) => shotOf(name).ground ?? GROUND;
const CAM = Object.fromEntries(SHOTS.map((s) => { const t = TRACKS[s.name]; return [s.name, t ? (i: number) => trackPose(t, i) : shotCam(s, GROUND)]; })), view = (name: string) => ({w: 1080, h: 1920, fovV: TRACKS[name]?.fovV ?? 20});
const at = (name: string, i: number) => { const p = projector(CAM[name](i), view(name)), g = groundOf(name); return (l: number[]): XY => p(l[0], l[1], g); };
const Provider: React.FC = () => <div style={{position: 'absolute', left: 572, top: 1750, fontFamily: FONT, fontWeight: 500, fontSize: 34, lineHeight: '44px', color: '#fff', textShadow: '0 0 5px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6)'}}>{STANDIN ? 'PREVIEW: stand-in map' : 'Airbus'}</div>;
const Earth: React.FC<{name: string; i: number; children?: React.ReactNode}> = ({name, i, children}) => <><Img src={staticFile(`${name}/footage/${name}_${pad(i, 3)}.jpeg`)} style={full} />{children}<Provider /></>;
const Model: React.FC<{f: number; s: string; style?: React.CSSProperties}> = ({f, s, style}) => <Img src={staticFile(`model_v1/${s}${pad(f, 4)}.jpg`)} style={{...full, ...style}} />;
const Fly: React.FC<{s: string; f: number}> = ({s, f}) => <Img src={staticFile(`model_v1/${s}${pad(f, 4)}.webp`)} style={full} />;
const Above: React.FC<{children: React.ReactNode}> = ({children}) => <Svg><clipPath id="logo"><rect width={1080} height={1712} /></clipPath><g clipPath="url(#logo)">{children}</g></Svg>;   // lines on a map stop above the Google Earth logo

// the marked garden: the city round it a little darker, the garden itself a little lighter (Earth Studio's picture stays as sharp as it is)
const DIM = .24;
const Lift: React.FC<{P: {x: number; y: number}[]; o: number}> = ({P, o}) => o > 0 ? <Svg style={{mixBlendMode: 'overlay', opacity: .42 * o}}><path d={dOf(P, true)} fill="#FFFBE6" /></Svg> : null;
const Dim: React.FC<{id: string; color: string}> = ({id, color}) => <linearGradient id={id} x1="0" y1="0" x2="0" y2="1920" gradientUnits="userSpaceOnUse">{[[1500, 1], [1560, .9], [1652, .22], [1712, 0]].map(([y, o]) => <stop key={y} offset={y / 1920} stopColor={color} stopOpacity={o} />)}</linearGradient>;      // a dark layer fades out above the logo row instead of ending in a line

// 01-03: the symbol lands on the garden, flies up to the title row while the mapped outline runs round the real garden
const GardenMap: React.FC<{f: number; g: Garden; out?: number}> = ({f, g, out = 0}) => { const i = clamp(f - g.start, 0, 89), t = f - g.start, p = at(g.shot, i), a = smooth((t - g.fly[0]) / (g.fly[1] - g.fly[0])), k = settle((t - g.pop) / 13), w = mix(430, 152, a) * (g.pop < 0 ? Math.max(.62, k) : 1);
  return <Earth name={g.shot} i={i}><Lift P={PARKS[g.park].map(p)} o={ramp(t, g.fly[0], g.fly[1] + 6)} /><Above><Dim id="dimA" color="#04231C" /><path d={`M0 0H1080V1712H0Z${dOf(PARKS[g.park].map(p), true)}`} fillRule="evenodd" fill="url(#dimA)" opacity={DIM * ramp(t, g.fly[0], g.fly[1] + 6)} /><Outline P={PARKS[g.park].map(p)} col={g.col} u={ramp(t, g.fly[0] - 8, g.fly[1] + 8)} /></Above>
    <Toy n={g.toy} k={t - g.pop} x={mix(540, 136, a)} y={mix(1000, 352, a) - Math.sin(Math.PI * a) * 60} w={w} o={1 - out} shade={1 - a} /><Title f={t} a={g.title} b={90 + 8} t={g.name} size={g.size} /></Earth>; };
// 04: the same camera goes on from 03; the three gardens shrink into one green strip
const PLACE: Record<string, LonLat> = {rajendra: RAJENDRA, bougainvillea: BOUGAINVILLEA, rose: ROSE, shanti: SHANTI, fragrance: FRAGRANCE, edge53: EDGE53};
const ValleyMap: React.FC<{f: number}> = ({f}) => { const i = clamp(f - 510, 0, 209), p = at('04_Valley', i), g3 = GARDENS[2], back = smooth((f - 512) / 17), q = p(FRAGRANCE), leave = 1 - ramp(f, BEAT.slab[0] - 4, BEAT.slab[0] + 5), front = mix(380, 1500, clamp((f - BEAT.belt[0]) / (BEAT.belt[1] - BEAT.belt[0]))), lit = f >= BEAT.belt[0], km = smooth((f - BEAT.km[0]) / (BEAT.km[1] - BEAT.km[0])) * 8, slab = ramp(f, BEAT.slab[0], BEAT.slab[1]), S = lines.slab.map(p), belt = dOf(lines.belt.map(p), true), y0 = p(RAJENDRA).y, y1 = p(EDGE53).y, pulse = (f - 650) / 34;
  return <Earth name="04_Valley" i={i}>{f < 545 ? <Lift P={PARKS.fragrance.map(p)} o={1 - ramp(f, 512, 540)} /> : null}<Above><Dim id="dimA" color="#04231C" /><Dim id="dimB" color={FOREST} />
      {f < 545 ? <path d={`M0 0H1080V1712H0Z${dOf(PARKS.fragrance.map(p), true)}`} fillRule="evenodd" fill="url(#dimA)" opacity={DIM * (1 - ramp(f, 512, 540))} /> : null}
      {GARDENS.map((g) => { const c = p(PLACE[g.park]), u = g.park === 'fragrance' ? 1 : ramp(f, 538, 556); return c.y < -200 ? null : <Outline key={g.park} P={PARKS[g.park].map(p)} col={g.col} u={u} w={mix(9, 5, ramp(f, 520, 590))} o={lit ? 1 - .55 * ramp(f, 600, 622) : 1} />; })}
      {lit ? <><linearGradient id="front" x1="0" y1="0" x2="0" y2="1920" gradientUnits="userSpaceOnUse"><stop offset={clamp((front - 90) / 1920)} stopColor="#fff" /><stop offset={clamp((front + 20) / 1920)} stopColor="#000" /></linearGradient><mask id="belt" maskUnits="userSpaceOnUse" x={0} y={0} width={1080} height={1920}><rect width={1080} height={1920} fill="url(#front)" /></mask>
        <g mask="url(#belt)" strokeLinejoin="round"><path d={belt} fill="none" stroke="#5BFFA9" strokeWidth={34} opacity={.20} /><path d={belt} fill="none" stroke="#5BFFA9" strokeWidth={18} opacity={.26} /><path d={belt} fill="#39E58E" fillOpacity={.40} stroke="#CBFFE1" strokeWidth={4} /></g>
        {pulse > 0 && pulse < 1 ? <><linearGradient id="pulse" x1="0" y1="0" x2="0" y2="1920" gradientUnits="userSpaceOnUse">{[-150, 0, 40].map((d, k) => <stop key={d} offset={clamp((mix(380, 1520, pulse) + d) / 1920)} stopColor="#F4FFE9" stopOpacity={[0, .75, 0][k]} />)}</linearGradient><path d={belt} fill="url(#pulse)" /></> : null}</> : null}
      {slab > 0 ? <><path d={`M0 0H1080V1712H0Z${dOf(S, true)}`} fillRule="evenodd" fill="url(#dimB)" opacity={.62 * slab} /><path d={dOf(S, true)} fill="none" stroke="rgba(6,34,27,.55)" strokeWidth={13} pathLength={1} strokeDasharray={`${slab} 1.2`} /><path d={dOf(S, true)} fill="none" stroke={IVORY} strokeWidth={6} pathLength={1} strokeDasharray={`${slab} 1.2`} /></> : null}</Above>
    <Pinch f={f} a={BEAT.pinch[0]} b={BEAT.pinch[1]} /><Measure x={56} y0={y0} y1={y1} km={km} o={leave} />
    {MARKS.map((m) => <Mark key={m.id} f={f} p={p(PLACE[m.id])} m={m} o={leave} />)}
    {f < 606 ? <Toy n={2} k={89} x={mix(136, q.x, back)} y={mix(352, q.y - 30, back) + Math.sin(Math.PI * back) * 40} w={mix(152, 128, back)} o={1 - ramp(f, 592, 604)} shade={back} /> : null}
    {([[0, ROSE, 545], [1, SHANTI, 549]] as [0 | 1, LonLat, number][]).map(([n, l, a]) => { const c = p(l); return f < a || f >= 606 ? null : <Toy key={n} n={n} k={f - a} x={c.x + (n ? -46 : 46) * ramp(f, 555, 590)} y={c.y - 30} w={128} o={1 - ramp(f, 592, 604)} />; })}
    <KmTitle f={f} a={BEAT.km[0]} b={BEAT.km[1]} name={BEAT.name} end={720} />{f < 522 ? <div style={{opacity: 1 - ramp(f, 511, 520)}}><Title f={90} a={0} b={99} t={g3.name} size={g3.size} /></div> : null}</Earth>; };

// ---------------------------------------------------------------- photos and paintings: flat layers at different speeds. Every movement is a plain function of the frame, so it runs on under a transition.
const RoseP: React.FC<{f: number}> = ({f}) => { const u = f / 36; return <><Layer src="pics/photo_rose_0.jpg" s={1.02 + .035 * u} ox={548} oy={912} /><Layer src="pics/photo_rose_1.webp" s={1.03 + .085 * u} ox={548} oy={912} /></>; };
const Rose: React.FC<{f: number}> = ({f}) => { const u = (f - 30) / 60; return <><Layer src="pics/rose_0.jpg" s={1.02 + .075 * u} ox={640} oy={700} /><Layer src="pics/rose_1.webp" s={1.05 + .20 * u} ox={150} oy={1240} x={-26 * u} y={16 * u} /></>; };
const Cross: React.FC<{f: number}> = ({f}) => { const u = (f - 78) / 54; return <Layer src="pics/cross_0.jpg" s={1.02 + .15 * u} ox={560} oy={1120} />; };
const Walk: React.FC<{f: number}> = ({f}) => { const u = (f - 120) / 54; return <><Layer src="pics/walk_0.jpg" s={1.02 + .07 * u} ox={520} oy={620} /><Layer src="pics/walk_1.webp" s={1.03 + .045 * u} ox={430} oy={1230} /><Layer src="pics/walk_2.webp" s={1.04 + .19 * u} ox={1080} oy={1560} x={24 * u} y={22 * u} /></>; };
const WalkEnd: React.FC<{f: number}> = ({f}) => { const u = (f - 1660) / 74; return <><Layer src="pics/walk_0.jpg" s={1.20 + .05 * u} ox={430} oy={1030} /><Layer src="pics/walk_1.webp" s={1.215 + .10 * u} ox={430} oy={1130} /><Layer src="pics/walk_2.webp" s={1.20 + .15 * u} ox={1000} oy={1560} x={10 + 30 * u} y={20 * u} /></>; };
const Monsoon: React.FC<{f: number}> = ({f}) => { const u = (f - 954) / 108; return <><Img src={staticFile('pics/monsoon.jpg')} style={{position: 'absolute', left: -134, top: 0, width: 1348, height: 1920, transform: `translate(${mix(62, -36, u).toFixed(2)}px, 0) scale(${(1.03 + .13 * u).toFixed(5)})`, transformOrigin: '640px 900px'}} /><Rain f={f} k={ramp(f, 952, 972) * .85} /></>; };
const Boug: React.FC<{f: number}> = ({f}) => { const u = (f - 1424) / 86; return <Layer src="pics/photo_boug.jpg" s={1.02 + .11 * u} ox={420} oy={1010} />; };

// the portrait lies on the blurred first picture of the returning city, which becomes sharp when the card has gone
const Behind: React.FC<{k: number}> = ({k}) => <><Model f={1200} s="v" style={{filter: k > 0 ? `blur(${(16 * k).toFixed(2)}px)` : undefined, transform: `scale(${1 + .04 * k})`}} /><div style={{...full, background: 'radial-gradient(circle at 50% 42%, rgba(11,47,40,.52), rgba(8,30,26,.86) 85%)', opacity: k}} /></>;

const Scene: React.FC<{f: number; end?: boolean}> = ({f, end}) => { const s = segAt(f), sw = end ? undefined : SWEEPS.find((q) => Math.abs(f - q.cut) <= 6);
  if (sw) { const A = segAt(sw.cut - 1), B = segAt(sw.cut), t = flyAt(sw, f) - sw.at; return <><Shot f={f} id={A.id} />{t > -6 ? <div style={{...full, ...(t < 6 ? wipe(t, sw.dir) : {})}}><Shot f={f} id={B.id} /></div> : null}</>; }
  if (f >= BEAT.iris[0] && f < BEAT.iris[1]) { const u = (f - BEAT.iris[0] + 1) / 10, r = 62 + 1720 * Math.pow(u, 2.6), cx = mix(886, 540, u * u), cy = mix(901, 960, u); return <><Model f={f} s="h" /><div style={{...full, clipPath: `circle(${r.toFixed(1)}px at ${cx.toFixed(1)}px ${cy.toFixed(1)}px)`}}><Earth name="01_Rose" i={0} /></div><Svg><circle cx={cx} cy={cy} r={r} fill="none" stroke={MARIGOLD} strokeWidth={16} /></Svg></>; }
  if (f >= 720 && f < 727) return <><ValleyMap f={719} /><Model f={f} s="v" style={{opacity: smooth((f - 719) / 8)}} /></>;
  if (f >= 953 && f < 965) return <><Model f={Math.min(f, 960)} s="v" /><div style={{...full, opacity: smooth((f - 952) / 13)}}><Monsoon f={f} /></div></>;
  if (f >= 1050 && f < 1061) return <><Monsoon f={f} /><Model f={Math.max(f, 1054)} s="e" style={{opacity: smooth((f - 1049) / 12)}} /></>;
  if (f >= 1136 && f < 1142) return <><Model f={Math.min(f, 1140)} s="e" /><div style={{...full, opacity: smooth((f - 1135) / 7)}}><Behind k={1} /></div></>;
  if (f >= BEAT.fade[0] && f < BEAT.fade[1]) return <><Shot f={f} id="D02" /><div style={{...full, opacity: smooth((f - BEAT.fade[0] + 1) / (BEAT.fade[1] - BEAT.fade[0] + 1))}}><Shot f={f} id="I06" /></div></>;
  return <Shot f={f} id={s.id} />; };
const Shot: React.FC<{f: number; id: string}> = ({f, id}) => {
  // the loose petals (Fly d) belong to the rose photo, so a wipe covers them too
  switch (id) {
    case 'P01': return <><RoseP f={f} /><Fly s="d" f={Math.min(DRIFT + f, 140)} /></>; case 'P05': return <><RoseP f={f - 1740} /><Fly s="d" f={DRIFT + f - 1740} /></>; case 'I01': return <Rose f={f} />; case 'I02': return <Cross f={f} />; case 'I03': return <Walk f={f} />; case 'I06': return <WalkEnd f={f} />;
    case 'E01': return <GardenMap f={f} g={GARDENS[0]} />; case 'E02': return <GardenMap f={f} g={GARDENS[1]} />; case 'E03': return <GardenMap f={f} g={GARDENS[2]} />; case 'E04': return <ValleyMap f={f} />;
    case 'I04': return <Monsoon f={f} />; case 'I05': return <Model f={f} s="e" />; case 'P03': return <Behind k={1} />; case 'P04': return <Boug f={f} />; case 'P02': return <Model f={f} s="h" />;
    default: return <Model f={clamp(f, id === 'D02' ? 1503 : id === 'M01' ? 720 : 1200, id === 'D02' ? 1668 : id === 'M01' ? 960 : 1431)} s="v" style={id === 'M02' && f < 1210 ? {filter: `blur(${(16 * (1 - smooth((f - 1199) / 11))).toFixed(2)}px)`} : undefined} />;
  }
};
type Pt = Record<string, number[]>; const PTS = points as unknown as {coin1: Pt; coin3: Pt; coin53: Pt; dip: Record<string, number[][]>}, xy = (q: number[]): XY => ({x: q[0], y: q[1]});
const Over: React.FC<{f: number; end?: boolean}> = ({f, end}) => { const dip = PTS.dip[String(f)], sw = end ? undefined : SWEEPS.find((q) => f >= q.cut + q.from && f <= q.cut + q.to);
  return <>{dip && f >= BEAT.ghaati[0] ? <Dip P={dip.map(xy)} u={clamp((f - BEAT.ghaati[0]) / (BEAT.ghaati[1] - BEAT.ghaati[0]))} o={1 - ramp(f, 946, 954)} /> : null}
    {TAGS.map((m) => { const q = PTS[m.p][String(f)]; return q ? <Tag key={m.p} f={f} p={xy(q)} m={m} /> : null; })}<Portrait f={f} a={BEAT.portrait[0]} b={BEAT.portrait[1]} src={staticFile('pics/corbusier.jpg')} />
    {sw ? <Fly s={sw.s} f={flyAt(sw, f)} /> : null}</>; };

// the follow card hangs over the blurred opening rose; the last 12 frames are the opening rose again
const Card: React.FC<{f: number}> = ({f}) => { const c = ramp(f, BEAT.out, BEAT.out + 13), k = 1 - c, t = f - CARD;
  return <><div style={{...full, filter: k > 0 ? `blur(${(18 * k).toFixed(2)}px)` : undefined, transform: `scale(${1 + .05 * k})`}}><RoseP f={-12} /></div><div style={{...full, background: 'radial-gradient(circle at 50% 42%, rgba(23,128,90,.42), rgba(8,34,28,.86) 82%)', opacity: k}} />
    {t < 6 ? <div style={{...full, ...inverse(wipe(t, 1))}}><WalkEnd f={f} /></div> : null}
    {f < BEAT.out + 13 ? <div style={{opacity: 1 - ramp(f, BEAT.out + 2, BEAT.out + 12)}}><Follow f={f} a={CARD + 1} tap={BEAT.tap} handle={PROFILE.handle} lines={['Tricity ke interesting facts', 'aur updates, sabse pehle']} /></div> : null}
    {t <= 17 ? <Fly s="p" f={136 + t} /> : null}{f >= BEAT.out + 2 ? <div style={{opacity: ramp(f, BEAT.out + 1, BEAT.out + 9)}}><Fly s="d" f={Math.max(DFIRST, DRIFT - 12 - (CARD + CARD_LEN - f))} /></div> : null}</>; };
const DFIRST = 76;                                                // the first rendered frame of the loose petals
const inverse = (s: React.CSSProperties): React.CSSProperties => { const m = String(s.maskImage).replace('#000', '@').replace('transparent', '#000').replace('@', 'transparent'); return {WebkitMaskImage: m, maskImage: m}; };

export const Reel: React.FC<{captions: boolean; card: boolean}> = ({captions: show, card}) => {
  const g = useCurrentFrame(), {width} = useVideoConfig(), [h] = useState(() => delayRender('fonts')), inCard = card && g >= CARD && g < CARD + CARD_LEN, end = card && g >= CARD + CARD_LEN, f = end ? g - CARD_LEN : g;
  useEffect(() => { Promise.all(['500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '800 40px Poppins', '400 40px "Archivo Black"'].map((x) => document.fonts.load(x))).then(() => continueRender(h)); }, [h]);
  return <AbsoluteFill style={{background: FOREST}}><div style={{width: 1080, height: 1920, position: 'absolute', left: 0, top: 0, overflow: 'hidden', transform: `scale(${width / 1080})`, transformOrigin: '0 0', color: IVORY}}>
    {inCard ? <Card f={g} /> : <><Scene f={f} end={end} /><Over f={f} end={end} /><Chip f={f} list={CHIPS} note={NOTES} /><Handle f={f} a={HANDLE[0]} b={HANDLE[1]} text={PROFILE.handle} /><Headline f={f} list={HEADS} /><Sign f={f} list={SIGNS} /><CommentBar f={f} a={1672} b={CARD} text="Aapka favourite garden?" />{show ? <Captions f={f} data={captions as any} end={card ? CARD : STORY} /> : null}</>}</div></AbsoluteFill>;
};
