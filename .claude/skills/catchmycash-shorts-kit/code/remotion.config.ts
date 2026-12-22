import {Config} from '@remotion/cli/config';
import path from 'path';
import fs from 'fs';
import webpack from 'webpack';
// Mac: use the GPU (Metal). Other systems keep Remotion's default.
if (process.platform === 'darwin') Config.setChromiumOpenGlRenderer('angle');
// PUBLIC_DIR=public/ges/<name>: bundle only that folder of footage (the whole public/ges can be many GB).
if (process.env.PUBLIC_DIR) Config.setPublicDir(process.env.PUBLIC_DIR);
// MASTER=1: a high-quality master in the video standard (yuv420p, limited range, BT.709) to encode deliveries from.
if (process.env.MASTER) { Config.setCrf(11); Config.setJpegQuality(96); Config.setPixelFormat('yuv420p'); Config.setColorSpace('bt709'); }
// @story = the VIDEO folder: src/videos/<id> or src/channels/<channel>/videos/<id> for VIDEO=<channel>/<id> (scripts/video_dir.ts).
// LIGHT: REMOTION_LOOK=lite (default) | full. "full" swaps engine/chars for engine/chars_full (face light + brush line weight).
Config.overrideWebpackConfig((c) => {
  const v = process.env.VIDEO || '02_ritty_register', [a, b] = v.split('/');
  const dir = b ? path.resolve(process.cwd(), 'src/channels', a, 'videos', b) : path.resolve(process.cwd(), 'src/videos', a);
  const full = process.env.REMOTION_LOOK === 'full';
  const plugins: any[] = full ? [...(c.plugins ?? []), new webpack.NormalModuleReplacementPlugin(/(^|\/)chars\/(rig|charparts|faceLight)$/, (r: any) => { r.request = r.request.replace(/chars\/(rig|charparts|faceLight)$/, 'chars_full/$1'); })] : [...(c.plugins ?? [])];
  // MAP videos (KIND file = "map"): src/index.ts registers the map engine's Root instead of the 3D one.
  const isMap = fs.existsSync(path.join(dir, 'KIND')) && fs.readFileSync(path.join(dir, 'KIND'), 'utf8').trim() === 'map';
  if (isMap) plugins.push(new webpack.NormalModuleReplacementPlugin(/^\.\/Root$/, path.resolve(process.cwd(), 'src/engine/map/Root.tsx')));
  // EDIT videos (KIND file = "edit"): the video folder has its own Root.tsx (photos, footage and model renders cut together).
  const isEdit = fs.existsSync(path.join(dir, 'KIND')) && fs.readFileSync(path.join(dir, 'KIND'), 'utf8').trim() === 'edit';
  if (isEdit) plugins.push(new webpack.NormalModuleReplacementPlugin(/^\.\/Root$/, (r: any) => { if (path.resolve(r.context) === path.resolve(process.cwd(), 'src')) r.request = path.join(dir, 'Root.tsx'); }));
  return {...c, plugins, resolve: {...c.resolve, alias: {...(c.resolve?.alias ?? {}), '@story': dir}}};
});
