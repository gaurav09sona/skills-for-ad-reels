/** Parse NEXORA 3D renderer CLI arguments. Kept dependency-free for unit testing. */
export function parseArgs(argv) {
  const out = { project: null, output: null, fps: null, width: null, height: null, quality: 92, resume: false, framesDir: null };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--resume') { out.resume = true; continue; }
    if (arg.startsWith('--')) {
      const key = arg.slice(2);
      if (!(key in out)) throw new Error(`Unknown option ${arg}`);
      const value = argv[++i];
      if (value === undefined) throw new Error(`Missing value for ${arg}`);
      out[key] = ['project', 'output', 'framesDir'].includes(key) ? value : Number(value);
      if (!['project', 'output', 'framesDir'].includes(key) && !Number.isFinite(out[key])) throw new Error(`Invalid numeric value for ${arg}: ${value}`);
      continue;
    }
    if (!out.project) out.project = arg;
    else if (!out.output) out.output = arg;
    else throw new Error(`Unexpected argument ${arg}`);
  }
  if (!out.project) throw new Error('Usage: node scripts/render_3d.mjs --project projects/<id>/project.json [--output path.mp4]');
  return out;
}
