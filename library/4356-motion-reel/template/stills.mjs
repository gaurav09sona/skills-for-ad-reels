// Check stills while building: node stills.mjs 1.2 4.5 9.8   (seconds) -> out/stills/*.png at half size
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import fs from 'fs';

const times = process.argv.slice(2).map(Number);
fs.mkdirSync('out/stills', {recursive: true});
const serveUrl = await bundle({entryPoint: 'src/index.tsx'});
const composition = await selectComposition({serveUrl, id: 'Reel'});
for (const s of times) {
  const out = `out/stills/${s.toFixed(2).padStart(5, '0')}.png`;
  await renderStill({composition, serveUrl, frame: Math.min(composition.durationInFrames - 1, Math.round(s * 30)), scale: 0.5, output: out});
  console.log(out);
}
