// MAP ENGINE extras (C3.1, made for aroundtricity/02 "Morni twin lakes", usable by any map video): ripples on the ground,
// water-level gauges, an animated cross-section card, a rubber stamp, a note card, and routes that arc over a hill or dip
// under the ground. C3.4 (widecreators/03 "Pheasant Island"): a 12-month wheel shared by two owners (calendar).
// Only items of these kinds (or routes with `arc`) use this file, so older videos render unchanged.
import React from 'react';
import {Icon} from './icons';
import type {Item, Tone} from './spec';
import type {Projector, LonLat} from './geo';
import {offset} from './geo';
import {TONE_C, LIGHT, DARK, OUTLINE, Badge, Ripple} from './clean';
import {FPS, W, clamp, smooth, life, pop, pathOf, along, type XY} from './ui';
import {handAt, ownerA, ownerSwaps, flipAt} from './calendar';

const TITLE_FONT = '"Archivo Black", sans-serif', UI_FONT = 'Poppins, sans-serif';
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;

// ---------- routes with an arc (metres above / below the ground, sin-shaped) ----------
// densify the path, then lift each point by arc·sin(π·u) above its ground height
export const arcPoints = (it: Extract<Item, {k: 'route'}>, P: Projector, groundAt: (lon: number, lat: number) => number, n = 48): XY[] => {
  const src = it.path, seg: LonLat[] = [];
  const L = src.slice(1).map((p, i) => Math.hypot(p[0] - src[i][0], p[1] - src[i][1])), tot = L.reduce((s, x) => s + x, 0) || 1;
  for (let k = 0; k <= n; k++) {
    let d = (k / n) * tot, i = 0; while (i < L.length - 1 && d > L[i]) { d -= L[i]; i++; }
    const u = L[i] ? d / L[i] : 0; seg.push([lerp(src[i][0], src[i + 1][0], u), lerp(src[i][1], src[i + 1][1], u)]);
  }
  return seg.map(([lo, la], k) => { const p = P(lo, la, groundAt(lo, la) + (it.arc ?? 0) * Math.sin(Math.PI * k / n)); return {x: p.x, y: p.y}; });
};

// ---------- ripples: rings spreading on the ground ----------
export const RippleC: React.FC<{it: Extract<Item, {k: 'ripple'}>; t: number; P: Projector}> = ({it, t, P}) => {
  const a = life(it, t, 0.2, 0.4); if (a <= 0) return null;
  const n = it.n ?? 3, per = it.period ?? 1.6, col = TONE_C[it.color ?? 'white'], age = t - it.from;
  return <g opacity={a}>{Array.from({length: n}, (_, k) => {
    const ph = ((age / per + k / n) % 1 + 1) % 1; if (age < (k / n) * per) return null;
    const r = it.r * (0.12 + 0.88 * ph), pts = Array.from({length: 49}, (_, j) => { const q = offset(it.at, j * 7.5, r); return P(q[0], q[1]); });
    const d = pathOf(pts, true), o = (1 - ph) * 0.9;
    return <g key={k}><path d={d} fill="none" stroke={col} strokeWidth={10} opacity={o * 0.4} filter="url(#glow)" /><path d={d} fill="none" stroke="#fff" strokeWidth={3} opacity={o} /></g>;
  })}</g>;
};

// ---------- water-level gauges ----------
const Tube: React.FC<{x: number; y: number; h: number; tone: Tone; fill: number; t: number; label: string; s: number}> = ({x, y, h, tone, fill, t, label, s}) => {
  const w = 132, col = TONE_C[tone], top = y + h * (1 - fill), id = `tube${tone}${x}`;
  const wave = Array.from({length: 23}, (_, i) => { const xx = x - w / 2 + (i / 22) * w; return `${i ? 'L' : 'M'}${xx.toFixed(1)} ${(top + 7 * Math.sin(i * 0.62 + t * 5.2 + x)).toFixed(1)}`; }).join(' ')
    + ` L${x + w / 2} ${y + h} L${x - w / 2} ${y + h} Z`;
  return <g transform={`translate(${x} ${y + h}) scale(${s}) translate(${-x} ${-(y + h)})`}>
    <defs><clipPath id={id}><rect x={x - w / 2} y={y} width={w} height={h} rx={w / 2} /></clipPath>
      <linearGradient id={`${id}g`} x1="0" y1={y} x2="0" y2={y + h} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor={LIGHT[tone]} /><stop offset="0.5" stopColor={col} /><stop offset="1" stopColor={DARK[tone]} /></linearGradient></defs>
    <rect x={x - w / 2 - 6} y={y - 6} width={w + 12} height={h + 12} rx={w / 2 + 6} fill="rgba(8,12,20,.62)" stroke="rgba(255,255,255,.85)" strokeWidth={5} />
    <g clipPath={`url(#${id})`}>
      <path d={wave} fill={`url(#${id}g)`} opacity={0.95} />
      {Array.from({length: 6}, (_, k) => { const ph = ((t * 0.55 + k / 6) % 1), by = y + h - ph * (h * fill); if (by < top + 10) return null;
        return <circle key={k} cx={x - 34 + ((k * 37) % 68)} cy={by} r={4 + (k % 3) * 2} fill="#fff" opacity={0.5 * (1 - ph)} />; })}
      <rect x={x - w / 2 + 16} y={y + 10} width={16} height={h - 20} rx={8} fill="#fff" opacity={0.22} />
    </g>
    {Array.from({length: 9}, (_, k) => <path key={k} d={`M${x + w / 2 - (k % 2 ? 20 : 32)} ${y + (h * (k + 1)) / 10} H${x + w / 2 - 6}`} stroke="#fff" strokeWidth={3} opacity={0.75} />)}
    <foreignObject x={x - 200} y={y - 86} width={400} height={70}>
      <div style={{display: 'flex', justifyContent: 'center'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 12, padding: '8px 22px 10px 16px', borderRadius: 999, background: 'rgba(8,12,20,.78)', border: '2px solid rgba(255,255,255,.3)'}}>
          <div style={{width: 20, height: 20, borderRadius: '50%', background: col, boxShadow: `0 0 14px ${col}`}} />
          <span style={{fontFamily: UI_FONT, fontWeight: 700, fontSize: 38, color: '#fff', lineHeight: 1}}>{label}</span>
        </div></div>
    </foreignObject>
  </g>;
};
export const GaugeC: React.FC<{it: Extract<Item, {k: 'gauge'}>; t: number; f: number; P: Projector}> = ({it, t, f, P}) => {
  const a = clamp((it.to - t) / 0.3); if (t < it.from || a <= 0) return null;
  const n = it.bars.length, xs = it.x ?? it.bars.map((_, i) => (W * (i + 0.5)) / n), y = it.y ?? 560, h = it.h ?? 440;
  const levelY = y + h * (1 - it.level), eq = it.eqAt != null ? smooth((t - it.eqAt) / 0.5) : 0;
  return <svg width={W} height={1920} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: a}}>
    {it.bars.map((b, i) => {   // leader lines to the places on the map
      if (!b.at) return null; const q = P(b.at[0], b.at[1]), s = pop(f, it.from + i * 0.18, FPS), from = {x: xs[i], y: q.y > y + h ? y + h + 8 : y - 10};
      const u = smooth((t - it.from - 0.25 - i * 0.18) / 0.5); if (u <= 0 || s <= 0.01) return null;
      const end = {x: lerp(from.x, q.x, u), y: lerp(from.y, q.y, u)};
      return <g key={`l${i}`}><path d={`M${from.x} ${from.y} L${end.x} ${end.y}`} stroke={TONE_C[b.tone]} strokeWidth={10} opacity={0.4} filter="url(#glow)" />
        <path d={`M${from.x} ${from.y} L${end.x} ${end.y}`} stroke="#fff" strokeWidth={3.5} strokeDasharray="10 9" />
        {u > 0.98 ? <circle cx={q.x} cy={q.y} r={12} fill={TONE_C[b.tone]} stroke="#fff" strokeWidth={4} /> : null}</g>;
    })}
    {it.bars.map((b, i) => { const s = pop(f, it.from + i * 0.18, FPS), fill = it.level * smooth((t - it.from - 0.3 - i * 0.18) / 1.1);
      return <Tube key={i} x={xs[i]} y={y} h={h} tone={b.tone} fill={fill} t={t} label={b.label} s={0.4 + 0.6 * s} />; })}
    {eq > 0 ? <g opacity={eq}>
      <path d={`M${xs[0] - 90} ${levelY} H${lerp(xs[0] - 90, xs[n - 1] + 90, eq)}`} stroke="#fff" strokeWidth={5} strokeDasharray="22 14" strokeDashoffset={-t * 40} filter="url(#soft2)" />
      <g transform={`translate(${(xs[0] + xs[n - 1]) / 2} ${levelY}) scale(${pop(f, it.eqAt! + 0.25, FPS)})`}>
        <circle r={58} fill="url(#eqG)" stroke="#fff" strokeWidth={6} filter="url(#soft2)" />
        <path d="M-26 -12 H26 M-26 12 H26" stroke="#1d1400" strokeWidth={11} strokeLinecap="round" />
      </g>
      {it.eqText ? <foreignObject x={(xs[0] + xs[n - 1]) / 2 - 260} y={levelY + 66} width={520} height={80}>
        <div style={{textAlign: 'center', fontFamily: TITLE_FONT, fontSize: 50, color: '#ffe27a', textShadow: OUTLINE, transform: `scale(${pop(f, it.eqAt! + 0.4, FPS)})`}}>{it.eqText}</div>
      </foreignObject> : null}
    </g> : null}
    <defs><linearGradient id="eqG" x1="0" y1="-58" x2="0" y2="58" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#fff0a8" /><stop offset="1" stopColor="#ffb21a" /></linearGradient></defs>
  </svg>;
};

// ---------- the cross-section card ----------
// card space: 980 × 430 px; ground profile: left basin, hill, right basin; water at the same level in both basins
const CW = 980, CH = 430, LV = 214;   // LV: the water level (y in the card)
const GROUND = 'M0 150 L40 150 C80 150 92 262 168 268 C244 274 268 210 300 160 C350 92 410 58 470 52 C540 46 600 82 660 150 C690 196 720 268 800 266 C870 264 892 154 940 150 L980 150';
const BASIN_L = 'M50 214 C80 214 100 266 168 268 C236 270 262 228 278 214 Z', BASIN_R = 'M682 214 C700 236 728 266 800 266 C866 266 888 230 912 214 Z';
const SOIL_LOW = 'M0 300 C150 304 300 296 470 300 C640 304 800 296 980 300';
const CRACKS = [   // through the rock, from under the left basin to under the right basin
  'M150 276 L196 312 L250 300 L318 344 L398 328 L470 360 L548 334 L622 352 L700 320 L760 300 L800 272',
  'M190 280 L236 330 L300 362 L380 352 L452 386 L540 372 L612 388 L690 350 L742 316 L770 276',
];
export const SectionC: React.FC<{it: Extract<Item, {k: 'section'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.35); if (t < it.from || a <= 0) return null;
  const s = pop(f, it.from, FPS), y = it.y ?? 190, x = (W - CW) / 2, cl = TONE_C[it.left.tone], cr = TONE_C[it.right.tone];
  const crack = smooth((t - it.crackAt) / 0.8), flow = t >= it.flowAt ? smooth((t - it.flowAt) / 0.4) : 0, age = t - it.flowAt;
  const lab = it.labels ?? {soil: 'Mitti', rock: 'Chattan', crack: 'Daraar'};
  const tag = (txt: string, tx: number, ty: number, at: number | undefined, tone: string) => { if (at == null || t < at) return null; const k = pop(f, at, FPS);
    return <g transform={`translate(${tx} ${ty}) scale(${k})`}><rect x={-78} y={-24} width={156} height={46} rx={23} fill="rgba(8,12,20,.85)" stroke={tone} strokeWidth={3} />
      <text x={0} y={9} textAnchor="middle" fontFamily={UI_FONT} fontWeight={700} fontSize={27} fill="#fff">{txt}</text></g>; };
  return <div style={{position: 'absolute', left: x, top: y, width: CW, height: CH, opacity: a * clamp(s * 1.6), transform: `translateY(${(1 - s) * 40}px) scale(${0.9 + 0.1 * s})`,
    borderRadius: 34, overflow: 'hidden', border: '4px solid rgba(255,255,255,.85)', boxShadow: '0 18px 44px rgba(0,0,0,.6)'}}>
    <svg width={CW} height={CH} viewBox={`0 0 ${CW} ${CH}`}>
      <defs>
        <linearGradient id="secSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1d3550" /><stop offset="1" stopColor="#5d86a8" /></linearGradient>
        <linearGradient id="secSoil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#8a6238" /><stop offset="1" stopColor="#5a3c20" /></linearGradient>
        <linearGradient id="secRock" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#5d6470" /><stop offset="1" stopColor="#2f343d" /></linearGradient>
        <pattern id="secDots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="5" cy="6" r="2.4" fill="#3c2814" opacity="0.55" /><circle cx="16" cy="15" r="1.8" fill="#c9a06a" opacity="0.5" /></pattern>
        <pattern id="secStone" width="70" height="44" patternUnits="userSpaceOnUse"><path d="M0 22 H70 M18 0 V22 M52 22 V44" stroke="#22262d" strokeWidth="2.5" opacity="0.6" /></pattern>
        <clipPath id="secGround"><path d={`${GROUND} L980 430 L0 430 Z`} /></clipPath>
        <filter id="secGlow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" /></filter>
      </defs>
      <rect width={CW} height={CH} fill="url(#secSky)" />
      <g clipPath="url(#secGround)">
        <rect width={CW} height={CH} fill="url(#secSoil)" /><rect width={CW} height={CH} fill="url(#secDots)" />
        <path d={`${SOIL_LOW} L980 430 L0 430 Z`} fill="url(#secRock)" /><path d={`${SOIL_LOW} L980 430 L0 430 Z`} fill="url(#secStone)" />
        <path d={SOIL_LOW} fill="none" stroke="#2a2016" strokeWidth={4} opacity={0.6} />
        {CRACKS.map((c, i) => <g key={i}>
          <path d={c} fill="none" stroke="#14171c" strokeWidth={9} strokeLinejoin="round" pathLength={1} strokeDasharray={`${crack} 1`} />
          {flow > 0 ? <path d={c} fill="none" stroke={cl} strokeWidth={14} opacity={0.55 * flow} filter="url(#secGlow)" /> : null}
          {flow > 0 ? <path d={c} fill="none" stroke="#bff6ff" strokeWidth={4} strokeLinejoin="round" opacity={flow} strokeDasharray="14 16" strokeDashoffset={-age * 70} /> : null}
        </g>)}
      </g>
      {/* grass on top of the ground, then the water in both basins at the same level */}
      <path d={GROUND} fill="none" stroke="#3f9b4a" strokeWidth={12} strokeLinejoin="round" /><path d={GROUND} fill="none" stroke="#8fe08a" strokeWidth={3} opacity={0.7} />
      {[[BASIN_L, cl, 'L'], [BASIN_R, cr, 'R']].map(([d, c, k]) => <g key={k}><path d={d} fill={c} opacity={0.9} />
        <path d={d} fill="none" stroke="#fff" strokeWidth={2.5} opacity={0.6} />
        <path d={`M${k === 'L' ? 56 : 688} ${LV + 2} Q${k === 'L' ? 110 : 742} ${LV - 6 + 3 * Math.sin(t * 4)} ${k === 'L' ? 170 : 800} ${LV + 2} T${k === 'L' ? 274 : 906} ${LV + 2}`} fill="none" stroke="#fff" strokeWidth={3} opacity={0.8} /></g>)}
      {/* trees on the hill */}
      {[[372, 78], [420, 60], [470, 50], [520, 54], [574, 70]].map(([tx, ty], i) => <g key={i} transform={`translate(${tx} ${ty})`}><path d="M0 -40 L18 -6 H-18 Z M0 -26 L22 6 H-22 Z" fill="#2d7a3a" /><rect x={-3} y={6} width={6} height={10} fill="#5a3c20" /></g>)}
      {/* the same-level line across both basins */}
      <path d={`M30 ${LV} H950`} stroke="#fff" strokeWidth={3} strokeDasharray="14 10" opacity={0.85} />
      <g transform={`translate(490 ${LV - 2})`}><rect x={-62} y={-24} width={124} height={44} rx={22} fill="#ffd64a" stroke="#fff" strokeWidth={3} />
        <text x={0} y={10} textAnchor="middle" fontFamily={TITLE_FONT} fontSize={28} fill="#1d1400">= LEVEL</text></g>
      {/* drops running through the cracks, left basin -> right basin */}
      {flow > 0 ? CRACKS.map((c, i) => <CrackDrops key={i} d={c} t={age + i * 0.37} a={flow} col={cl} />) : null}
      {/* labels */}
      {tag(it.left.label, 166, 128, it.from + 0.2, cl)}{tag(it.right.label, 800, 128, it.from + 0.3, cr)}
      {tag(lab.soil, 130, 312 - 50, it.soilAt, '#d9a96a')}{tag(lab.rock, 860, 398, it.rockAt, '#aab3c2')}{tag(lab.crack, 470, 408, it.crackAt + 0.3, '#bff6ff')}
      {it.askAt != null && t >= it.askAt ? <g transform={`translate(470 ${300 + 6 * Math.sin(t * 3)}) scale(${pop(f, it.askAt, FPS)})`}>
        <circle r={46} fill="#a873ff" stroke="#fff" strokeWidth={5} /><text x={0} y={27} textAnchor="middle" fontFamily={TITLE_FONT} fontSize={74} fill="#fff">?</text></g> : null}
      {it.title ? <g><rect x={20} y={18} width={300} height={46} rx={23} fill="rgba(8,12,20,.8)" stroke="rgba(255,255,255,.35)" strokeWidth={2} />
        <circle cx={46} cy={41} r={10} fill="#bff6ff" opacity={0.5 + 0.5 * Math.sin(t * 6)} />
        <text x={66} y={51} fontFamily={UI_FONT} fontWeight={700} fontSize={27} fill="#fff">{it.title}</text></g> : null}
    </svg>
  </div>;
};
// points along an SVG polyline "M x y L x y ..." (the cracks are straight segments)
const polyPts = (d: string): XY[] => (d.match(/-?\d+(\.\d+)?/g) ?? []).map(Number).reduce<XY[]>((acc, v, i, arr) => (i % 2 ? acc : [...acc, {x: v, y: arr[i + 1]}]), []);
const CrackDrops: React.FC<{d: string; t: number; a: number; col: string}> = ({d, t, a, col}) => {
  const pts = polyPts(d);
  return <>{Array.from({length: 4}, (_, k) => { const u = ((t * 0.32 + k / 4) % 1 + 1) % 1, p = along(pts, u), e = Math.sin(Math.PI * u);
    return <g key={k} opacity={a * Math.min(1, e * 2)}><circle cx={p.x} cy={p.y} r={13} fill={col} opacity={0.7} filter="url(#secGlow)" />
      <path d={`M${p.x} ${p.y - 11} C${p.x + 7} ${p.y - 2} ${p.x + 7} ${p.y + 7} ${p.x} ${p.y + 7} C${p.x - 7} ${p.y + 7} ${p.x - 7} ${p.y - 2} ${p.x} ${p.y - 11} Z`} fill="#eaffff" /></g>; })}</>;
};

// ---------- the rubber stamp ----------
export const StampC: React.FC<{it: Extract<Item, {k: 'stamp'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.3); if (t < it.from || a <= 0) return null;
  const u = clamp((t - it.from) / 0.16), sc = u < 1 ? 2.3 - 1.3 * u * u : 1 + 0.04 * Math.exp(-(t - it.from - 0.16) * 12) * Math.sin((t - it.from) * 60);
  const col = TONE_C[it.tone ?? 'red'], shake = u >= 1 && t - it.from < 0.4 ? Math.sin((t - it.from) * 90) * 6 * (1 - (t - it.from) / 0.4) : 0;
  return <div style={{position: 'absolute', left: 0, right: 0, top: it.y ?? 560, display: 'flex', justifyContent: 'center', opacity: a * clamp(u * 3),
    transform: `translateX(${shake}px)`}}>
    <div style={{transform: `rotate(${it.rot ?? -9}deg) scale(${sc})`, padding: '18px 42px 22px', border: `10px solid ${col}`, borderRadius: 26,
      outline: `4px solid ${col}`, outlineOffset: -24, background: it.plate ? 'rgba(252,248,240,0.93)' : 'rgba(255,255,255,0.06)', boxShadow: u >= 1 ? '0 0 0 4px rgba(0,0,0,.25), 0 14px 30px rgba(0,0,0,.45)' : 'none',
      WebkitMaskImage: 'repeating-linear-gradient(115deg, #000 0 9px, rgba(0,0,0,.78) 9px 12px, #000 12px 23px, rgba(0,0,0,.86) 23px 25px)'}}>
      <div style={{fontFamily: TITLE_FONT, fontSize: Math.min(104, Math.round(760 / (0.72 * it.text.length))), lineHeight: 1, letterSpacing: 3, color: col, whiteSpace: 'nowrap',
        textShadow: '0 2px 0 rgba(0,0,0,.25)'}}>{it.text}</div>
    </div>
  </div>;
};

// ---------- the note card (a badge + text, optionally a bouncing arrow) ----------
export const NoteC: React.FC<{it: Extract<Item, {k: 'note'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.3); if (t < it.from || a <= 0) return null;
  const s = pop(f, it.from, FPS), tone = it.tone ?? 'white';
  return <div style={{position: 'absolute', left: 0, right: 0, top: it.y ?? 1040, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: a * clamp(s * 1.6),
    transform: `translateY(${(1 - s) * 30}px) scale(${0.8 + 0.2 * s})`}}>
    <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '16px 38px 18px 18px', borderRadius: 999,
      background: 'linear-gradient(180deg, rgba(22,28,40,.86), rgba(8,12,20,.86))', border: '3px solid rgba(255,255,255,.32)', boxShadow: '0 12px 30px rgba(0,0,0,.5)'}}>
      <Badge name={it.icon} tone={tone} d={92} />
      <div style={{display: 'flex', flexDirection: 'column'}}>
        <span style={{fontFamily: UI_FONT, fontWeight: 800, fontSize: 50, color: '#fff', lineHeight: 1.05, whiteSpace: 'nowrap'}}>{it.text}</span>
        {it.sub ? <span style={{fontFamily: UI_FONT, fontWeight: 700, fontSize: 32, color: TONE_C[tone], lineHeight: 1.2, whiteSpace: 'nowrap'}}>{it.sub}</span> : null}
      </div>
    </div>
    {it.arrow ? <div style={{marginTop: 10, transform: `translateY(${10 * Math.abs(Math.sin(t * 5))}px)`}}><Icon name="arrowdown" size={70} color={TONE_C[tone]} style={{filter: 'drop-shadow(0 4px 6px rgba(0,0,0,.6))'}} /></div> : null}
  </div>;
};

// ---------- C3.4: the 12-month wheel (two owners share the year) ----------
const MONTHS = 'JFMAMJJASOND'.split('');
const sector = (cx: number, cy: number, r0: number, r1: number, p0: number, p1: number) => {   // positions in months
  const A = (p: number) => (p * 30 - 90) * Math.PI / 180, big = (p1 - p0) * 30 > 180 ? 1 : 0;
  const pt = (r: number, p: number) => `${(cx + r * Math.cos(A(p))).toFixed(1)} ${(cy + r * Math.sin(A(p))).toFixed(1)}`;
  return `M${pt(r1, p0)} A${r1} ${r1} 0 ${big} 1 ${pt(r1, p1)} L${pt(r0, p1)} A${r0} ${r0} 0 ${big} 0 ${pt(r0, p0)} Z`;
};
export const CalendarC: React.FC<{it: Extract<Item, {k: 'calendar'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.3); if (t < it.from || a <= 0) return null;
  const r = it.r ?? 190, r0 = r * 0.6, cy = it.y ?? 500, cx = W / 2, [s0, s1] = it.split ?? [1, 7], dur = it.dur ?? 1.0, s = pop(f, it.from, FPS);
  const pa = smooth((t - it.paint[0]) / dur), pb = smooth((t - it.paint[1]) / dur), half = s1 - s0;
  // the owner under the hand (calendar.ts: the half being painted; at rest, the half it came from) and the flip: the hub badge
  // shrinks into each change of owner and grows back with the new flag
  const pos = handAt(it.hand, t), inA = ownerA(it.hand, t, s0, half), flip = flipAt(ownerSwaps(it.hand, s0, half, FPS), t, FPS);
  const own = inA ? it.a : it.b, colA = TONE_C[it.a.tone], colB = TONE_C[it.b.tone];
  const ang = (pos * 30 - 90) * Math.PI / 180, hx = cx + (r + 16) * Math.cos(ang), hy = cy + (r + 16) * Math.sin(ang);
  const id = `cal${Math.round(it.from * 100)}`;
  return <div style={{position: 'absolute', inset: 0, opacity: a * clamp(s * 1.5), transform: `scale(${0.85 + 0.15 * s})`, transformOrigin: `${cx}px ${cy}px`}}>
    <svg width={W} height={1920} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
      <defs><filter id={`${id}g`} x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12" /></filter>
        <radialGradient id={`${id}d`}><stop offset="0" stopColor="rgba(22,28,40,.9)" /><stop offset="1" stopColor="rgba(8,12,20,.82)" /></radialGradient></defs>
      <circle cx={cx} cy={cy} r={r + 46} fill={`url(#${id}d)`} stroke="rgba(255,255,255,.85)" strokeWidth={5} />
      {MONTHS.map((_, m) => <path key={m} d={sector(cx, cy, r0, r, m + 0.03, m + 0.97)} fill="rgba(255,255,255,.12)" />)}
      {pa > 0 ? <><path d={sector(cx, cy, r0, r, s0, s0 + half * pa)} fill={colA} opacity={0.55} filter={`url(#${id}g)`} />
        <path d={sector(cx, cy, r0, r, s0, s0 + half * pa)} fill={colA} opacity={0.92} /></> : null}
      {pb > 0 ? <><path d={sector(cx, cy, r0, r, s1, s1 + (12 - half) * pb)} fill={colB} opacity={0.55} filter={`url(#${id}g)`} />
        <path d={sector(cx, cy, r0, r, s1, s1 + (12 - half) * pb)} fill={colB} opacity={0.92} /></> : null}
      {MONTHS.map((_, m) => { const A = (m * 30 - 90) * Math.PI / 180; return <path key={m} d={`M${cx + r0 * Math.cos(A)} ${cy + r0 * Math.sin(A)} L${cx + r * Math.cos(A)} ${cy + r * Math.sin(A)}`}
        stroke="rgba(8,12,20,.85)" strokeWidth={4} />; })}
      {MONTHS.map((L, m) => { const A = ((m + 0.5) * 30 - 90) * Math.PI / 180, rr = (r0 + r) / 2;
        return <text key={m} x={cx + rr * Math.cos(A)} y={cy + rr * Math.sin(A) + 13} textAnchor="middle" fontFamily={UI_FONT} fontWeight={800} fontSize={36} fill="#fff"
          stroke="rgba(8,12,20,.7)" strokeWidth={5} paintOrder="stroke">{L}</text>; })}
      {it.now && t >= it.now.at ? (() => { const A = (it.now.pos * 30 - 90) * Math.PI / 180, k = pop(f, it.now.at, FPS), tx = cx + (r + 46) * Math.cos(A), ty = cy + (r + 46) * Math.sin(A);
        return <g transform={`translate(${tx} ${ty}) scale(${k})`}><circle r={14} fill="#fff" /><circle r={8} fill="#ff4b5c" /></g>; })() : null}
      <path d={`M${cx} ${cy} L${hx} ${hy}`} stroke="#03060b" strokeWidth={14} strokeLinecap="round" opacity={0.35} transform="translate(0 4)" />
      <path d={`M${cx} ${cy} L${hx} ${hy}`} stroke="#fff" strokeWidth={9} strokeLinecap="round" />
      <circle cx={hx} cy={hy} r={13} fill="#fff" stroke={inA ? colA : colB} strokeWidth={6} />
    </svg>
    <div style={{position: 'absolute', left: cx, top: cy, transform: `translate(-50%,-50%) scale(${0.25 + 0.75 * flip})`}}>
      <Badge name={own.icon} tone="white" d={r0 * 1.55} />
    </div>
    {it.now && t >= it.now.at ? (() => { const A = (it.now.pos * 30 - 90) * Math.PI / 180, k = pop(f, it.now.at, FPS);
      return <div style={{position: 'absolute', left: cx + (r + 112) * Math.cos(A), top: cy + (r + 76) * Math.sin(A), transform: `translate(-50%,-50%) scale(${k})`,
        padding: '6px 18px 8px', borderRadius: 999, background: '#ff4b5c', border: '3px solid #fff', fontFamily: UI_FONT, fontWeight: 800, fontSize: 30, color: '#fff',
        whiteSpace: 'nowrap', boxShadow: '0 6px 16px rgba(0,0,0,.5)'}}>{it.now.text}</div>; })() : null}
    {it.pills === false ? null : <div style={{position: 'absolute', left: 0, right: 0, top: cy + r + 66, display: 'flex', justifyContent: 'center', gap: 22}}>
      {[{o: it.a, at: it.paint[0]}, {o: it.b, at: it.paint[1]}].map(({o, at}, k) => { const q = t >= at + 0.3 ? pop(f, at + 0.3, FPS) : 0;
        return <div key={k} style={{display: 'flex', alignItems: 'center', gap: 12, padding: '8px 24px 10px 10px', borderRadius: 999, opacity: clamp(q * 1.5),
          transform: `scale(${0.7 + 0.3 * q})`, background: 'linear-gradient(180deg, rgba(22,28,40,.86), rgba(8,12,20,.86))', border: `3px solid ${TONE_C[o.tone]}`,
          boxShadow: `0 8px 20px rgba(0,0,0,.45), 0 0 22px ${TONE_C[o.tone]}55`}}>
          <Icon name={o.icon} size={58} />
          <div style={{display: 'flex', flexDirection: 'column'}}>
            <span style={{fontFamily: UI_FONT, fontWeight: 800, fontSize: 36, color: '#fff', lineHeight: 1}}>{o.label}</span>
            {o.sub ? <span style={{fontFamily: UI_FONT, fontWeight: 700, fontSize: 26, color: TONE_C[o.tone], lineHeight: 1.15}}>{o.sub}</span> : null}
          </div>
        </div>; })}
    </div>}
  </div>;
};

// ---------- C3.7: a journey progress bar (stops light up in turn; a water drop rides above the bar) ----------
export const JourneyC: React.FC<{it: Extract<Item, {k: 'journey'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.3); if (t < it.from || a <= 0) return null;
  const s = pop(f, it.from, FPS), n = it.stops.length, w = it.w ?? 840, y = it.y ?? 1428, d = 76, run = it.run ?? 0.9;
  const x0 = (W - w) / 2 + 74, x1 = (W + w) / 2 - 74, cy = y + 56, X = (q: number) => x0 + (x1 - x0) * q / (n - 1);
  // the drop rests at the last stop reached and runs to the next one in the `run` s before that stop lights
  let pos = 0;
  it.stops.forEach((st, i) => { if (i) pos = Math.max(pos, i - 1 + smooth((t - (st.at - run)) / run)); });
  const cur = it.stops.reduce((c, st, i) => (t >= st.at ? i : c), -1);
  const dn = it.done != null ? smooth((t - it.done) / 0.6) : 0, glow = dn > 0 ? 0.5 + 0.5 * Math.sin((t - (it.done ?? 0)) * 6) : 0;
  const bob = 5 * Math.sin(t * 5), fill = dn > 0 ? n - 1 : pos;
  return <div style={{position: 'absolute', inset: 0, opacity: a * clamp(s * 1.5), transform: `translateY(${(1 - s) * 50}px)`}}>
    <div style={{position: 'absolute', left: (W - w) / 2, top: y - 8, width: w, height: 152, borderRadius: 44,
      background: 'linear-gradient(180deg, rgba(14,20,30,.74), rgba(6,10,18,.78))', border: '2px solid rgba(255,255,255,.22)', boxShadow: '0 10px 26px rgba(0,0,0,.45)'}} />
    <svg width={W} height={1920} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
      <line x1={x0} y1={cy} x2={x1} y2={cy} stroke="rgba(255,255,255,.22)" strokeWidth={10} strokeLinecap="round" />
      <line x1={x0} y1={cy} x2={X(fill)} y2={cy} stroke={dn > 0 ? TONE_C.gold : TONE_C.cyan} strokeWidth={10} strokeLinecap="round" style={{filter: `drop-shadow(0 0 10px ${dn > 0 ? TONE_C.gold : TONE_C.cyan})`}} />
    </svg>
    {it.stops.map((st, i) => {
      const lit = t >= st.at, now = i === cur && dn === 0, k = lit ? (now ? 1.16 : 1) : 0.82, g = dn > 0 ? 1 + 0.06 * glow : 1;
      return <div key={i} style={{position: 'absolute', left: X(i), top: cy, transform: `translate(-50%,-50%) scale(${k * g})`, width: d, height: d}}>
        {lit ? <><Badge name={st.icon} tone={dn > 0 ? 'gold' : st.tone} d={d} /><Ripple d={d} age={t - st.at} tone={st.tone} /></>
          : <div style={{width: d, height: d, borderRadius: '50%', border: '4px solid rgba(255,255,255,.35)', background: 'rgba(40,48,60,.9)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <Icon name={st.icon} size={d * 0.56} color="rgba(255,255,255,.42)" /></div>}
      </div>;
    })}
    {it.stops.map((st, i) => <div key={`l${i}`} style={{position: 'absolute', left: X(i), top: cy + d / 2 + 8, transform: 'translateX(-50%)', whiteSpace: 'nowrap',
      fontFamily: UI_FONT, fontWeight: 800, fontSize: 25, letterSpacing: 0.3, color: t >= st.at ? (i === cur && dn === 0 ? TONE_C.gold : '#fff') : 'rgba(255,255,255,.45)'}}>{st.label}</div>)}
    {dn < 1 ? <div style={{position: 'absolute', left: X(pos), top: cy - d / 2 - 34 + bob, transform: 'translate(-50%,-50%)', opacity: 1 - dn}}>
      <Icon name="drop" size={50} color={TONE_C.cyan} style={{filter: 'drop-shadow(0 0 8px rgba(78,230,236,.9)) drop-shadow(0 3px 3px rgba(0,0,0,.6))'}} /></div> : null}
  </div>;
};

// ---------- C3.7: the follow card (a finger taps the Follow button) ----------
export const FollowC: React.FC<{it: Extract<Item, {k: 'follow'}>; t: number; f: number}> = ({it, t, f}) => {
  const a = clamp((it.to - t) / 0.3); if (t < it.from || a <= 0) return null;
  const s = pop(f, it.from, FPS), tone = it.tone ?? 'red', y = it.y ?? 420, cw = 900, cx = W / 2, tap = t - it.tapAt, on = tap >= 0;
  const press = tap > -0.08 && tap < 0.16 ? 1 - 0.08 * Math.sin(clamp((tap + 0.08) / 0.24) * Math.PI) : 1, ok = pop(f, it.tapAt, FPS);
  // the finger glides in from the lower right, taps, then leaves
  const fin = smooth((tap + 0.7) / 0.6), fout = smooth((tap - 0.35) / 0.4), bx = cx + 150, by = y + 262;
  const fx = bx + (1 - fin) * 260 + fout * 200, fy = by + 20 + (1 - fin) * 260 + fout * 160 + (tap > -0.08 && tap < 0.16 ? 12 : 0);
  const ring = on && tap < 0.6 ? tap / 0.6 : -1, bell = on ? Math.sin(tap * 30) * Math.exp(-tap * 4) * 18 : 0;
  return <div style={{position: 'absolute', inset: 0, opacity: a * clamp(s * 1.5)}}>
    <div style={{position: 'absolute', left: cx - cw / 2, top: y, width: cw, transform: `translateY(${(1 - s) * 40}px) scale(${0.88 + 0.12 * s})`, transformOrigin: '50% 0',
      borderRadius: 46, padding: '28px 34px 32px', boxSizing: 'border-box', background: 'linear-gradient(180deg, rgba(22,28,40,.9), rgba(8,12,20,.9))',
      border: '3px solid rgba(255,255,255,.3)', boxShadow: '0 16px 40px rgba(0,0,0,.55)'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 26}}>
        <Badge name={it.icon} tone="blue" d={118} />
        <div style={{display: 'flex', flexDirection: 'column', flex: 1, minWidth: 0}}>
          <span style={{fontFamily: UI_FONT, fontWeight: 800, fontSize: 52, color: '#fff', lineHeight: 1.05, whiteSpace: 'nowrap'}}>{it.handle}</span>
          <span style={{fontFamily: UI_FONT, fontWeight: 700, fontSize: 33, color: TONE_C.gold, lineHeight: 1.2, whiteSpace: 'nowrap'}}>{it.text}</span>
          {it.sub ? <span style={{fontFamily: UI_FONT, fontWeight: 600, fontSize: 30, color: 'rgba(255,255,255,.85)', lineHeight: 1.2, whiteSpace: 'nowrap'}}>{it.sub}</span> : null}
        </div>
        <div style={{transform: `rotate(${bell}deg)`, transformOrigin: '50% 10%'}}><Icon name="bell" size={64} color={on ? TONE_C.gold : 'rgba(255,255,255,.55)'} /></div>
      </div>
      <div style={{marginTop: 24, height: 108, borderRadius: 999, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, position: 'relative',
        transform: `scale(${press * (on ? 0.96 + 0.04 * ok : 1)})`, background: on ? 'linear-gradient(180deg, #ffffff, #dfe6ee)' : `linear-gradient(180deg, ${LIGHT[tone]}, ${TONE_C[tone]} 45%, ${DARK[tone]})`,
        border: '4px solid #fff', boxShadow: on ? '0 8px 20px rgba(0,0,0,.4)' : `0 10px 26px rgba(0,0,0,.45), 0 0 34px ${TONE_C[tone]}88`}}>
        <span style={{fontFamily: TITLE_FONT, fontSize: 52, letterSpacing: 1, color: on ? DARK[tone] : '#fff', textShadow: on ? 'none' : '0 3px 0 rgba(0,0,0,.25)'}}>
          {on ? it.done ?? 'FOLLOWING ✓' : `+ ${it.button ?? 'FOLLOW'}`}</span>
      </div>
    </div>
    {ring >= 0 ? <div style={{position: 'absolute', left: bx, top: by, width: 140, height: 140, borderRadius: '50%', border: `6px solid ${TONE_C.gold}`,
      transform: `translate(-50%,-50%) scale(${0.4 + 1.4 * smooth(ring)})`, opacity: 1 - ring}} /> : null}
    {fin > 0 && fout < 1 ? <div style={{position: 'absolute', left: fx, top: fy, transform: 'translate(-30%,-8%)', opacity: fin * (1 - fout)}}>
      <Icon name="pointer" size={150} color="#fff" style={{filter: 'drop-shadow(0 6px 10px rgba(0,0,0,.6))'}} /></div> : null}
  </div>;
};
