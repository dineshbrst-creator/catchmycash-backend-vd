// npx tsx <this file>: writes model_times.json (frame of the reel -> frame of the Blender scene) from edit.ts, for render.py
import fs from 'fs';
import path from 'path';
import {modelTimes} from '../edit';
const t = modelTimes(); fs.writeFileSync(path.join(__dirname, '../model_times.json'), JSON.stringify(t)); console.log(Object.keys(t).length, 'model frames');
