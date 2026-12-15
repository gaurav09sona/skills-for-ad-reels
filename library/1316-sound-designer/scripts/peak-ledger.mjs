// Peak ledger arithmetic. Usage:
//   node peak-ledger.mjs gain <peakDBTP> <gainDB> [ceilingDBTP=-1]
//   node peak-ledger.mjs sum <peak1,peak2,...>
//   node peak-ledger.mjs fold <correlation -1..1>
// All figures are dB. Output is plain text to paste into the pass.
import { pathToFileURL } from 'node:url';

const r1 = (x) => Math.round(x * 10) / 10;
const RE_MIX_DB = 3; // [judgment] more excess than this is a re-mix

export function gainLedger(peak, gain, ceiling = -1) {
  const after = peak + gain;
  const excess = Math.max(0, after - ceiling);
  return {
    after: r1(after),
    excess: r1(excess),
    limiter: excess > 0,
    remix: excess > RE_MIX_DB,
  };
}

export function stemSum(peaks) {
  const lin = peaks.reduce((a, p) => a + 10 ** (p / 20), 0);
  return r1(20 * Math.log10(lin));
}

export function foldChange(rho) {
  if (rho < -1 || rho > 1) throw new Error('correlation is -1 to 1');
  if (rho === -1) return -Infinity;
  return r1(10 * Math.log10((1 + rho) / 2));
}

function main(argv) {
  const [cmd, ...a] = argv;
  if (cmd === 'gain') {
    const g = gainLedger(+a[0], +a[1], a[2] === undefined ? -1 : +a[2]);
    const v = !g.limiter ? 'no limiter needed'
      : g.remix ? `limiter must supply ${g.excess} dB: re-mix at stem`
        + ' level, not a repair'
        : `limiter must supply ${g.excess} dB`;
    return `peak after gain ${g.after} dBTP; ${v}`;
  }
  if (cmd === 'sum') {
    return `worst-case stem sum ${stemSum(a[0].split(',').map(Number))} dBTP`;
  }
  if (cmd === 'fold') {
    const c = foldChange(+a[0]);
    return c === -Infinity ? 'mono fold: cancels (silence at -1)'
      : `mono fold change ${c} dB`;
  }
  throw new Error('usage: peak-ledger.mjs gain|sum|fold ...');
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  try { console.log(main(process.argv.slice(2))); } catch (e) {
    console.error(e.message); process.exit(1);
  }
}
