// MAP ENGINE: write the Google Earth Studio project (.esp) for a map video from its camera path (map.ts keys).
// usage:  VIDEO=<channel>/<video> npx tsx scripts/map_esp.ts   ->  <video>/ges/<MAP.title>.esp
//
// Earth Studio's project format is not documented. This follows the structure of GES-utils' gen_esp.py (2026, a tested
// import → render → 3D-tracking workflow) and the value encodings that two independent tools agree on:
//   longitude (lon + 180) / 360 · latitude (lat + 90) / 180 · altitude (alt + 500) / 65,117,981 (linear) ·
//   pan (rotationX) heading / 360 · tilt (rotationY) tilt / 180 (0 = straight down) · keyframe time = frame / last frame.
// The camera is sampled every STEP frames, so Earth Studio follows our eased path exactly (its own easing between dense
// keys is negligible). The overlays use the same path, so they line up with the footage.
import fs from 'fs';
import path from 'path';
import {camAt} from './geo';
import {MAP} from '@story/map';
import {END_REAL} from '@story/timeline';

const FPS = 30, STEP = 2, total = Math.round(END_REAL * FPS), last = total - 1;
const ALT_MIN = -500, ALT_MAX = 65117481;
const frames: number[] = []; for (let f = 0; f < last; f += STEP) frames.push(f); frames.push(last);
const cams = frames.map((f) => ({f, c: camAt(MAP.keys, f / FPS)}));
const kf = (fn: (c: typeof cams[0]['c']) => number) => cams.map(({f, c}) => ({time: f / last, value: fn(c)}));
const block = (type: string, keyframes: {time: number; value: number}[], value: Record<string, unknown>) => ({type, value: {...value, relative: keyframes[0].value}, keyframes, inTimeline: true});

const esp = {
  modelVersion: 18,
  settings: {name: MAP.title, frameRate: FPS, dimensions: {width: 1080, height: 1920}, duration: total, timeFormat: 'frames'},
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

const out = path.join(process.env.STORY_DIR ?? '.', 'ges', `${MAP.title}.esp`);
fs.mkdirSync(path.dirname(out), {recursive: true});
fs.writeFileSync(out, JSON.stringify(esp, null, 1));
const alts = cams.map((x) => x.c.alt);
console.log(`wrote ${out}: ${total} frames (${(total / FPS).toFixed(2)} s), ${cams.length} camera keys every ${STEP} frames, altitude ${Math.min(...alts).toFixed(0)}–${Math.max(...alts).toFixed(0)} m`);
