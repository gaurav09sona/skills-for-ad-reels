// Optional, free voiceover helper using the open-source "edge-tts" Python package
// (pip install edge-tts). It needs internet access and uses Microsoft's online voices without an API key.
// It is an unofficial client: check its current terms and the voice licence before commercial use.
// Always optional: you can record your own voice or use any other tool and save files as audio/01..NN.
//
// Usage:
//   node tools/tts-edge.mjs --list                          list voices
//   node tools/tts-edge.mjs --voice hi-IN-SwaraNeural       one file per line -> audio/01.mp3 ...
//   options: --rate=-5%  --pitch=+0Hz  --spec reel.json
import '../src/fatal.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { parseArgs } from '../src/config.mjs';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = parseArgs(process.argv.slice(2));
const candidates = [['edge-tts'], ['python3', '-m', 'edge_tts'], ['python', '-m', 'edge_tts']];
const run = (extra) => {
  for (const c of candidates) {
    const r = spawnSync(c[0], [...c.slice(1), ...extra], { encoding: 'utf8' });
    if (!r.error && !/No module named/.test(r.stderr || '')) return r;
  }
  return null;
};
if (!run(['--help'])) { console.error('edge-tts not found. Install it (free): pip install edge-tts'); process.exit(1); }
if (args.flags.list) { process.stdout.write(run(['--list-voices']).stdout); process.exit(0); }

const spec = JSON.parse(fs.readFileSync(path.join(ROOT, args.flags.spec || 'reel.json'), 'utf8'));
const voice = args.flags.voice || (spec.tts && spec.tts.voice);
if (!voice) { console.error('Pass --voice <name> (see --list), e.g. hi-IN-SwaraNeural or en-IN-NeerjaNeural.'); process.exit(1); }
const rate = args.flags.rate || (spec.tts && spec.tts.rate) || '+0%';
const pitch = args.flags.pitch || (spec.tts && spec.tts.pitch) || '+0Hz';
const dir = path.join(ROOT, (spec.meta && spec.meta.audioDir) || 'audio');
fs.mkdirSync(dir, { recursive: true });
spec.lines.forEach((l, i) => {
  if (!l.say) { console.error(`lines[${i}] has no "say" text.`); process.exit(1); }
  const out = path.join(dir, String(i + 1).padStart(2, '0') + '.mp3');
  const r = run(['--voice', voice, `--rate=${rate}`, `--pitch=${pitch}`, '--text', l.say, '--write-media', out]);
  if (!r || r.status !== 0) { console.error(`Line ${i + 1} failed:\n${r ? r.stderr : 'edge-tts missing'}`); process.exit(1); }
  console.log('wrote', path.relative(ROOT, out));
});
console.log('Next: npm run sync');
