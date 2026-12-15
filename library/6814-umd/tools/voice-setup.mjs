// Sets up the optional local voice (Kokoro) and, with --align, the listener that times your own recordings.
// Prints what it would do and stops. Installs only with --yes, after the user agreed.
import { existsSync, mkdirSync, realpathSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { run } from './lib/run.mjs';

const SPACY = 'https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl';
const WORKS = ['3.12', '3.11', '3.10'];

// Same rule as voice_home() in lib/voice_env.py.
export function voiceHome(env = process.env, platform = process.platform) {
  if (env.UMD_VOICE_HOME) return env.UMD_VOICE_HOME;
  if (platform === 'win32' && env.LOCALAPPDATA) return join(env.LOCALAPPDATA, 'umd', 'voice');
  return join(env.XDG_CACHE_HOME || join(env.HOME || homedir(), '.cache'), 'umd', 'voice');
}

export const voicePython = (home, platform = process.platform) => (platform === 'win32' ? join(home, 'venv', 'Scripts', 'python.exe') : join(home, 'venv', 'bin', 'python'));

export async function findPython(candidates = [...WORKS.map((v) => `python${v}`), 'python3', 'python']) {
  for (const c of candidates) {
    const r = await run(c, ['-c', 'import sys; print("%d.%d" % sys.version_info[:2])'], { timeoutMs: 20000 }).catch(() => null);
    if (r?.code === 0 && WORKS.includes(r.stdout.trim())) return c;
  }
  return null;
}

// Steps run with the voice folder's own Python. pip, not uv: uv's downloads stalled in testing.
export function setupPlan({ home, align = false, platform = process.platform }) {
  const pip = ['-m', 'pip', 'install', '--disable-pip-version-check', '--progress-bar', 'off', '--no-cache-dir', '--timeout', '30', '--retries', '8'];
  const steps = [
    { label: 'the engine (PyTorch, the largest download)', args: [...pip, 'torch', ...(platform === 'darwin' ? [] : ['--index-url', 'https://download.pytorch.org/whl/cpu'])] },
    { label: 'Kokoro and its English word list', args: [...pip, 'kokoro==0.9.4', SPACY] },
    { label: 'the voice model and George', args: ['-c', "from kokoro import KPipeline; [None for _ in KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M')('Ready.', voice='bm_george')]"] },
  ];
  if (align) {
    steps.push({ label: 'the listener for your own recordings (faster-whisper)', args: [...pip, 'faster-whisper==1.2.1'] });
    steps.push({ label: 'its English model', args: ['-c', "from faster_whisper import WhisperModel; WhisperModel('small.en', device='cpu', compute_type='int8')"] });
  }
  return { home, sizeMB: align ? 2500 : 1800, steps };
}

const show = (cmd, args, env) => new Promise((done, fail) => spawn(cmd, args, { stdio: 'inherit', env: { ...process.env, ...env } }).on('error', fail).on('close', done));

const entry = process.argv[1] && existsSync(process.argv[1]) && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url);
if (entry) {
  const a = process.argv.slice(2);
  const unknown = a.find((x) => !['--yes', '--align'].includes(x));
  if (unknown) { console.error(`unknown option "${unknown}"\nusage: voice-setup.mjs [--align] [--yes]`); process.exit(2); }
  const align = a.includes('--align'); const home = voiceHome(); const plan = setupPlan({ home, align });
  console.log(`Local voice: Kokoro (Apache-2.0)${align ? ', and faster-whisper (MIT) to time your own recordings' : ''}.\nFolder: ${home}\nSize on disk: about ${(plan.sizeMB / 1000).toFixed(1)} GB. Shared by all your projects; delete the folder to remove it.`);
  if (!a.includes('--yes')) { console.log('\nNothing was installed. Ask the user first, then run it again with --yes.'); process.exit(0); }
  const py = await findPython();
  if (!py) { console.error(`\nKokoro needs Python ${WORKS.at(-1)} to ${WORKS[0]}, and none was found. Install one of those, then run this again.`); process.exit(2); }
  mkdirSync(home, { recursive: true });
  const vpy = voicePython(home); const env = { HF_HOME: join(home, 'hf') };
  if (!existsSync(vpy) && (await show(py, ['-m', 'venv', join(home, 'venv')])) !== 0) { console.error('\nCould not create the Python environment.'); process.exit(1); }
  for (const [i, s] of plan.steps.entries()) {
    console.log(`\n[${i + 1}/${plan.steps.length}] ${s.label}`);
    if ((await show(vpy, s.args, env)) !== 0) { console.error(`\nStopped at: ${s.label}. Run the same command again to carry on.`); process.exit(1); }
  }
  console.log('\nReady. Try: python3 tools/speak.py script.txt --out voice');
}
