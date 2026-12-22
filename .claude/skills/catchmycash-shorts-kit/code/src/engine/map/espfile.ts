// MAP ENGINE: build a Google Earth Studio project (.esp) from a camera path. Used by esp.ts (one project per map video)
// and scripts/map_shots.ts (several short projects per video).
//
// Earth Studio's project format is not documented. This follows the structure of GES-utils' gen_esp.py (2026, a tested
// import → render → 3D-tracking workflow) and the value encodings that two independent tools agree on:
//   longitude (lon + 180) / 360 · latitude (lat + 90) / 180 · altitude (alt + 500) / 65,117,981 (linear) ·
//   pan (rotationX) heading / 360 · tilt (rotationY) tilt / 180 (0 = straight down).
// The camera is sampled every `step` frames, so Earth Studio follows our eased path exactly (its own easing between dense
// keys is negligible).
//
// KEY TIMES (measured, C3.10): Earth Studio places a key at time × DURATION, so frame f belongs at f / total. The first
// projects used f / (total − 1); on the water journey that shifted fast moves by up to one frame (14 % of the altitude in
// the fastest dive), while f / total matches the rendered camera within 0.02 %. `timeBase: 'last'` rebuilds the old files.
import type {Cam} from './geo';

export const ALT_MIN = -500, ALT_MAX = 65117481;
export type EspOpts = {name: string; total: number; cam: (frame: number) => Cam; fps?: number; step?: number; timeBase?: 'duration' | 'last'};

export const espFrames = ({total, step = 2, timeBase = 'duration'}: EspOpts): number[] => {
  const last = timeBase === 'last' ? total - 1 : total, fr: number[] = [];
  for (let f = 0; f < last; f += step) fr.push(f);
  return [...fr, last];
};
export const buildEsp = (o: EspOpts) => {
  const {name, total, cam, fps = 30, timeBase = 'duration'} = o, last = timeBase === 'last' ? total - 1 : total;
  const cams = espFrames(o).map((f) => ({f, c: cam(f)}));
  const kf = (fn: (c: Cam) => number) => cams.map(({f, c}) => ({time: f / last, value: fn(c)}));
  const block = (type: string, keyframes: {time: number; value: number}[], value: Record<string, unknown>) => ({type, value: {...value, relative: keyframes[0].value}, keyframes, inTimeline: true});
  return {
    modelVersion: 18,
    settings: {name, frameRate: fps, dimensions: {width: 1080, height: 1920}, duration: total, timeFormat: 'frames'},
    scenes: [{
      animationModel: {roving: false, logarithmic: false, groupedPosition: true},
      duration: total,
      attributes: [
        {type: 'cameraGroup', inTimeline: true, attributes: [
          {type: 'cameraPositionGroup', inTimeline: true, attributes: [
            {type: 'position', inTimeline: true, attributes: [
              block('longitude', kf((c) => (c.lon + 180) / 360), {}),
              block('latitude', kf((c) => (c.lat + 90) / 180), {}),
              block('altitude', kf((c) => (c.alt - ALT_MIN) / (ALT_MAX - ALT_MIN)), {maxValueRange: ALT_MAX, minValueRange: ALT_MIN, logarithmic: false}),
            ]},
          ]},
        ]},
        {type: 'cameraRotationGroup', inTimeline: true, attributes: [
          block('rotationX', kf((c) => (((c.head % 360) + 360) % 360) / 360), {maxValueRange: 360, minValueRange: 0}),   // keep headings inside 0–360 in map.ts
          block('rotationY', kf((c) => c.tilt / 180), {}),
          {type: 'rotationZ', value: {relative: 0}},
        ]},
      ],
      cameraExport: {logarithmic: false, modelVersion: 2},
    }],
    playbackManager: {range: {start: 0, end: total}},
  };
};
