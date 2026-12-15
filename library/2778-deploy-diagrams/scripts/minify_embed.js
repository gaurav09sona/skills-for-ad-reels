#!/usr/bin/env node
/*
 * minify_embed.js — flatten a readable embed source to a single line and
 * assert it is quote-safe (no double-quotes, no backslashes) so it drops into
 * a JSON tool-call value with zero escaping.
 *
 * Usage:  node minify_embed.js <input.src.html> [output.min.txt]
 *
 * Joins lines with a single SPACE (never empty) so two JS tokens can't weld
 * together. Do not use // line comments in the source — they break single-line
 * JS. Use block comments or none.
 */
const fs = require('fs');

const inPath = process.argv[2];
if (!inPath) { console.error('usage: node minify_embed.js <input.src.html> [out.min.txt]'); process.exit(1); }
const outPath = process.argv[3] || inPath.replace(/\.src\.html?$/, '') + '.min.txt';

let src = fs.readFileSync(inPath, 'utf8');
let min = src
  .split('\n')
  .map(l => l.trim())
  .filter(l => l.length)
  .join(' ')
  .replace(/[ ]{2,}/g, ' ');

const dq = min.includes(String.fromCharCode(34)); // "
const bs = min.includes(String.fromCharCode(92)); // backslash

fs.writeFileSync(outPath, min);

console.log('wrote      : ' + outPath);
console.log('bytes      : ' + min.length);
console.log('double-quote: ' + (dq ? 'FOUND — fix the source' : 'none (ok)'));
console.log('backslash   : ' + (bs ? 'FOUND — fix the source' : 'none (ok)'));

if (dq || bs) {
  console.error('\nQUOTE-SAFETY FAIL: the source contains ' +
    (dq ? 'double-quotes ' : '') + (bs ? 'backslashes ' : '') +
    '— see references/webflow-embed.md, fix the SOURCE, and re-run.');
  process.exit(2);
}
