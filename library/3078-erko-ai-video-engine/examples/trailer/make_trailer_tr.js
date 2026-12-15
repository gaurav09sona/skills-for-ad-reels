// make_trailer_tr.js — builds the Turkish text variant of the trailer from
// trailer_animation.html. Every replacement is asserted with an expected
// occurrence count, so a silent miss is impossible.
const fs = require('fs');
const path = require('path');
const dir = __dirname;

const src = fs.readFileSync(path.join(dir, 'trailer_animation.html'), 'utf8');

const pairs = [
  ['lang="en"', 'lang="tr"', 1],
  ['erko-ai-video-engine — trailer timeline', 'erko-ai-video-engine — trailer timeline (TR)', 1],
  ["'NOT EDITED.'", "'EDİTLENMEDİ.'", 1],
  ["'COMPILED.'", "'DERLENDİ.'", 2],
  ["'by an AI agent, frame by frame'", "'yapay zeka ajanı, kare kare'", 1],
  ["'your narration'", "'senin ses kaydın'", 1],
  ["'audio mix'", "'ses miksi'", 1],
  ["'1920 x 1080 capture'", "'1920 x 1080 çekim'", 1],
  ["'done in ~ 70 s'", "'~ 70 saniyede hazır'", 1],
  ["'960 frames', 0, -24", "'960 kare', 0, -24", 1],
  ["'~ 70 seconds'", "'~ 70 saniye'", 1],
  ["'to render'", "'render süresi'", 1],
  ["'NO EDITING'", "'MONTAJ YOK'", 1],
  ["'100% PROCEDURAL RENDER'", "'100% PROSEDÜREL RENDER'", 1],
  ["'HOW IT WORKS'", "'NASIL ÇALIŞIR'", 1],
  ["'one pipeline — zero editing'", "'tek pipeline — sıfır montaj'", 1],
  ["'three commands. no timeline. no editor.'", "'üç komut. timeline yok. editör yok.'", 1],
  ['"WHAT\'S INSIDE"', '"İÇİNDE NELER VAR"', 1],
  ["'one skill folder ships all of it'", "'hepsi tek skill klasöründe'", 1],
  ["{ t1: 'GOLDEN RULES', t2: '20 rules keep every render on-style', icon: 'star' }",
   "{ t1: 'ALTIN KURALLAR', t2: '20 kural: her render aynı tarzda', icon: 'star' }", 1],
  ["{ t1: 'CHARACTER POSES', t2: '13 sprites, normalized 700x780', icon: 'figure' }",
   "{ t1: 'KARAKTER POZLARI', t2: '13 sprite, normalize 700x780', icon: 'figure' }", 1],
  ["{ t1: 'FONTS', t2: '19 files, Turkish glyphs verified', icon: 'aa' }",
   "{ t1: 'FONTLAR', t2: '19 dosya, Türkçe desteği tam', icon: 'aa' }", 1],
  ["{ t1: 'AUDIO LANES', t2: 'procedural SFX + RMS envelope', icon: 'wave' }",
   "{ t1: 'SES HATLARI', t2: 'prosedürel SFX + RMS envelope', icon: 'wave' }", 1],
  ["{ t1: 'RENDER PATH', t2: 'Canvas -> Chrome -> FFmpeg -> MP4', icon: 'film' }",
   "{ t1: 'RENDER HATTI', t2: 'Canvas -> Chrome -> FFmpeg -> MP4', icon: 'film' }", 1],
  ["{ t1: 'MIT LICENSE', t2: 'use it, ship it, remix it', icon: 'mit' }",
   "{ t1: 'MIT LİSANS', t2: 'kullan, yayınla, remiksle', icon: 'mit' }", 1],
  ["'Star the repo — build your own explainer videos.'", "'Repoya yıldız ver — kendi videolarını üret.'", 1],
  ["'  · 960 frames · 32 s'", "'  · 960 kare · 32 sn'", 1],
];

let out = src;
for (const [from, to, expect] of pairs) {
  const count = out.split(from).length - 1;
  if (count !== expect) {
    console.error(`MISS: expected ${expect}, found ${count} -> ${from}`);
    process.exit(1);
  }
  out = out.split(from).join(to);
}

fs.writeFileSync(path.join(dir, 'trailer_tr_animation.html'), out, 'utf8');

// Syntax sanity: compile the inline script (parse only, never execute).
const i0 = out.lastIndexOf('<script>') + 8;
const i1 = out.lastIndexOf('</script>');
try {
  new Function(out.slice(i0, i1));
  console.log('OK: trailer_tr_animation.html written + inline JS parses.');
} catch (e) {
  console.error('SYNTAX ERROR: ' + e.message);
  process.exit(2);
}
