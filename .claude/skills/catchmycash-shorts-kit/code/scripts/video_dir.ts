// VIDEO id -> folder.  '02_ritty_register' -> src/videos/02_ritty_register   ·   'aroundtricity/01_x' -> src/channels/aroundtricity/videos/01_x
// Used by remotion.config.ts and scripts/gates.ts.  CLI: npx tsx scripts/video_dir.ts [id]  prints the folder.
import path from 'path';
export const videoDir = (id = process.env.VIDEO || '02_ritty_register', root = process.cwd()) => {
  const [a, b] = id.split('/');
  return b ? path.resolve(root, 'src/channels', a, 'videos', b) : path.resolve(root, 'src/videos', a);
};
if (require.main === module) console.log(videoDir(process.argv[2]));
