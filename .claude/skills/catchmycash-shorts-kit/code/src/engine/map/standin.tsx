// MAP ENGINE: the stand-in background, used until the Google Earth Studio frames are in public/. It draws Natural Earth
// 1:10m land (public domain, npm world-atlas) with the same camera as the overlays. It is only for judging timing and
// layout: at town scale the coast is ~1 km accurate, so it is marked "STAND-IN".
import React, {useMemo} from 'react';
import {feature} from 'topojson-client';
import land10 from 'world-atlas/land-10m.json';
import {cameraSpace, type Cam, type Projector} from './geo';
import {MAP} from '@story/map';

type Ring = [number, number][];
// Sutherland–Hodgman clip of a lon/lat ring to a box (keeps only the area the video looks at)
const clip = (ring: Ring, [x0, y0, x1, y1]: number[]): Ring => {
  const edges: [(p: number[]) => boolean, (a: number[], b: number[]) => [number, number]][] = [
    [(p) => p[0] >= x0, (a, b) => [x0, a[1] + ((b[1] - a[1]) * (x0 - a[0])) / (b[0] - a[0])]],
    [(p) => p[0] <= x1, (a, b) => [x1, a[1] + ((b[1] - a[1]) * (x1 - a[0])) / (b[0] - a[0])]],
    [(p) => p[1] >= y0, (a, b) => [a[0] + ((b[0] - a[0]) * (y0 - a[1])) / (b[1] - a[1]), y0]],
    [(p) => p[1] <= y1, (a, b) => [a[0] + ((b[0] - a[0]) * (y1 - a[1])) / (b[1] - a[1]), y1]],
  ];
  let out = ring;
  for (const [inside, cut] of edges) {
    const inp = out; out = []; if (!inp.length) break;
    for (let i = 0; i < inp.length; i++) {
      const cur = inp[i], prev = inp[(i + inp.length - 1) % inp.length];
      if (inside(cur)) { if (!inside(prev)) out.push(cut(prev, cur)); out.push(cur); } else if (inside(prev)) out.push(cut(prev, cur));
    }
  }
  return out;
};

let CACHE: {box: string; rings: Ring[]} | null = null;
const landRings = (box: number[]): Ring[] => {
  const key = box.join(',');
  if (CACHE?.box === key) return CACHE.rings;
  const g: any = feature(land10 as any, (land10 as any).objects.land);
  const polys: Ring[][] = g.geometry ? (g.geometry.type === 'Polygon' ? [g.geometry.coordinates] : g.geometry.coordinates)
    : g.features.flatMap((x: any) => (x.geometry.type === 'Polygon' ? [x.geometry.coordinates] : x.geometry.coordinates));
  const rings = polys.map((p) => clip(p[0], box)).filter((r) => r.length > 2);
  CACHE = {box: key, rings}; return rings;
};

export const StandIn: React.FC<{cam: Cam; P: Projector; w: number; h: number; t: number}> = ({cam, P, w, h}) => {
  const box = MAP.standin?.box ?? (MAP as any).standinBox ?? [-170, 50, -125, 72];
  const rings = useMemo(() => landRings(box), [box.join(',')]);
  // clip every ring at the near plane in camera space before the perspective divide (points behind the camera would
  // otherwise mirror and flip the land fill on single frames)
  const cs = cameraSpace(cam), near = Math.max(1, cam.alt * 0.02), f = h / 2 / Math.tan((MAP.fovV * Math.PI / 180) / 2);
  const d = rings.map((r) => {
    const q = r.map(([lo, la]) => cs(lo, la)), out: number[][] = [];
    for (let i = 0; i < q.length; i++) {
      const a = q[(i + q.length - 1) % q.length], b = q[i], ina = a[2] > near, inb = b[2] > near;
      if (ina !== inb) { const k = (near - a[2]) / (b[2] - a[2]); out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, near]); }
      if (inb) out.push(b);
    }
    if (out.length < 3) return '';
    return out.map((p, i) => `${i ? 'L' : 'M'}${(w / 2 + (p[0] / p[2]) * f).toFixed(1)} ${(h / 2 - (p[1] / p[2]) * f).toFixed(1)}`).join(' ') + ' Z';
  }).join(' ');
  // optional street plan (MapSpec.standin): open lines and coloured areas, clipped at the near plane the same way
  const toPath = (r: number[][], closed: boolean) => {
    const q = r.map(([lo, la]) => cs(lo, la)); let out = '', pen = false;
    const put = (p: number[]) => { out += `${pen ? 'L' : 'M'}${(w / 2 + (p[0] / p[2]) * f).toFixed(1)} ${(h / 2 - (p[1] / p[2]) * f).toFixed(1)}`; pen = true; };
    const pts = closed ? [...q, q[0]] : q;
    for (let i = 0; i < pts.length; i++) {
      const b = pts[i], inb = b[2] > near;
      if (i) { const a = pts[i - 1], ina = a[2] > near;
        if (ina !== inb) { const k = (near - a[2]) / (b[2] - a[2]), c = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, near]; if (!ina) pen = false; put(c); if (!inb) pen = false; } }
      if (inb) put(b);
    }
    return out;
  };
  const sl = MAP.standin?.lines?.map((r) => toPath(r, false)).join(' ') ?? '';
  const sa = MAP.standin?.areas ?? [];
  const close = cam.alt < 12000;
  return <div style={{position: 'absolute', inset: 0}}>
    <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 40% 35%, #1d6f8f 0%, #134e6b 45%, #0a2d45 100%)'}} />
    <svg width={w} height={h} style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id="landG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#8a8f63" /><stop offset="0.5" stopColor="#6c774a" /><stop offset="1" stopColor="#525d3a" /></linearGradient>
        <filter id="coast" x="-10%" y="-10%" width="120%" height="120%"><feMorphology operator="dilate" radius="6" /><feGaussianBlur stdDeviation="10" /></filter>
        <pattern id="grid" width="90" height="90" patternUnits="userSpaceOnUse"><path d="M90 0 H0 V90" fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="2" /></pattern>
      </defs>
      <path d={d} fill="#3ea7b8" opacity={0.55} filter="url(#coast)" fillRule="evenodd" />
      <path d={d} fill="url(#landG)" fillRule="evenodd" />
      <path d={d} fill="none" stroke="rgba(255,255,255,0.35)" strokeWidth={2} />
      {sa.map((x, i) => <path key={i} d={toPath(x.ring, true)} fill={x.color} opacity={0.85} />)}
      {sl ? <><path d={sl} fill="none" stroke="rgba(30,30,30,0.55)" strokeWidth={Math.max(2, Math.min(14, 9000 / cam.alt * 3))} strokeLinejoin="round" />
        <path d={sl} fill="none" stroke="#e9e3cf" strokeWidth={Math.max(1, Math.min(9, 9000 / cam.alt * 2))} strokeLinejoin="round" /></> : null}
      {close && !sl ? <rect width={w} height={h} fill="url(#grid)" /> : null}
    </svg>
    <div style={{position: 'absolute', top: 36, left: 0, right: 0, textAlign: 'center', fontFamily: 'Poppins, sans-serif', fontWeight: 700, fontSize: 26, color: 'rgba(255,255,255,0.75)',
      letterSpacing: 3}}>STAND-IN MAP · GOOGLE EARTH FOOTAGE GOES HERE</div>
  </div>;
};
