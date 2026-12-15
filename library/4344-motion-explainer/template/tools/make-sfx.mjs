#!/usr/bin/env node
// make-sfx.mjs: synthesise the sound-effect kit with ffmpeg, on your own machine.
//
//   node tools/make-sfx.mjs              writes assets/sfx/*.wav (skips files that already exist)
//   node tools/make-sfx.mjs --force      rebuilds every file
//
// Nothing is downloaded: every sound is built from sine waves and filtered noise, so there is no licence to worry
// about (the kit is dedicated to the public domain, CC0). build.mjs places them on the cuts, slams, pops and clicks.
// Want different sounds? Drop your own WAV files with the same names into assets/sfx/ (keep them short and
// royalty-free: see references/audio.md for sources), or change the recipes below.

import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT = path.join(ROOT, "assets", "sfx");
const FORCE = process.argv.includes("--force");
const SR = 44100;

// each recipe: an ffmpeg -filter_complex graph that ends in [out]; d = seconds; peak = target peak dBFS
// (a pitch drop is a sine whose phase is the integral of f(t) = f1 + (f0 - f1) exp(-k t))
const R = {
  whoosh: { d: 0.5, peak: -4, g: `anoisesrc=d=0.5:c=pink:r=${SR}:a=0.9:s=7,asendcmd=c='0.0 bandpass f 420;0.08 bandpass f 700;0.16 bandpass f 1150;0.24 bandpass f 1900;0.32 bandpass f 2600;0.40 bandpass f 1700',bandpass=f=420:w=1.2:t=o,afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.2:curve=exp,highpass=f=180,lowpass=f=6000[out]` },
  swell: { d: 0.9, peak: -5, g: `anoisesrc=d=0.9:c=pink:r=${SR}:a=0.9:s=11,asendcmd=c='0.0 lowpass f 400;0.15 lowpass f 700;0.3 lowpass f 1200;0.45 lowpass f 2000;0.6 lowpass f 3200;0.72 lowpass f 4500;0.8 lowpass f 2400',lowpass=f=400,highpass=f=120,afade=t=in:d=0.62:curve=exp,afade=t=out:st=0.62:d=0.28:curve=exp[out]` },
  impact: { d: 0.8, peak: -2, g: `aevalsrc='0.95*sin(2*PI*(45*t+4.4*(1-exp(-25*t))))*exp(-6*t)':s=${SR}:d=0.8[a];anoisesrc=d=0.03:c=white:r=${SR}:a=0.6:s=3,highpass=f=1800,afade=t=out:d=0.03,apad=whole_dur=0.8[b];[a][b]amix=inputs=2:normalize=0,lowpass=f=7000[out]` },
  thud: { d: 0.45, peak: -4, g: `aevalsrc='0.9*sin(2*PI*(62*t+2.8*(1-exp(-30*t))))*exp(-9*t)':s=${SR}:d=0.45[a];anoisesrc=d=0.015:c=white:r=${SR}:a=0.35:s=5,highpass=f=2500,afade=t=out:d=0.015,apad=whole_dur=0.45[b];[a][b]amix=inputs=2:normalize=0,lowpass=f=5000[out]` },
  pop: { d: 0.16, peak: -6, g: `aevalsrc='0.8*sin(2*PI*(520*t+22*(1-exp(-40*t))))*exp(-26*t)*min(1,t*500)':s=${SR}:d=0.16,lowpass=f=6000[out]` },
  click: { d: 0.07, peak: -6, g: `aevalsrc='0.6*sin(2*PI*3100*t)*exp(-120*t)+0.3*sin(2*PI*1400*t)*exp(-80*t)':s=${SR}:d=0.07[a];anoisesrc=d=0.006:c=white:r=${SR}:a=0.5:s=9,highpass=f=3000,apad=whole_dur=0.07[b];[a][b]amix=inputs=2:normalize=0[out]` },
  tick: { d: 0.045, peak: -9, g: `aevalsrc='0.7*sin(2*PI*2300*t)*exp(-95*t)*min(1,t*800)':s=${SR}:d=0.045[out]` },
  riser: { d: 1.3, peak: -6, g: `aevalsrc='0.35*sin(2*PI*(180*t+330*t*t))*pow(t/1.3,2)':s=${SR}:d=1.3[a];anoisesrc=d=1.3:c=pink:r=${SR}:a=0.7:s=13,asendcmd=c='0.0 highpass f 300;0.3 highpass f 700;0.6 highpass f 1400;0.9 highpass f 2600;1.1 highpass f 4000',highpass=f=300,afade=t=in:d=1.28:curve=exp[b];[a][b]amix=inputs=2:normalize=0,afade=t=out:st=1.27:d=0.03[out]` },
  crash: { d: 1.2, peak: -2, g: `aevalsrc='0.95*sin(2*PI*(40*t+4.8*(1-exp(-22*t))))*exp(-4.5*t)':s=${SR}:d=1.2[a];anoisesrc=d=1.2:c=white:r=${SR}:a=0.6:s=17,highpass=f=1500,lowpass=f=9000,afade=t=out:d=1.1:curve=exp[b];[a][b]amix=inputs=2:normalize=0,aecho=0.8:0.5:40|70:0.3|0.2[out]` },
  glitch: { d: 0.36, peak: -8, g: `anoisesrc=d=0.36:c=white:r=${SR}:a=0.7:s=19,acrusher=bits=5:samples=18:mix=1,tremolo=f=24:d=0.9,bandpass=f=1300:w=1.4:t=o,afade=t=out:st=0.24:d=0.12[out]` },
  sparkle: { d: 1.0, peak: -8, g: `aevalsrc='0.3*sin(2*PI*2637*t)*exp(-9*t)*clip(t*400,0,1)+0.26*sin(2*PI*3136*(t-0.07))*exp(-9*(t-0.07))*clip((t-0.07)*400,0,1)+0.22*sin(2*PI*3951*(t-0.14))*exp(-9*(t-0.14))*clip((t-0.14)*400,0,1)+0.18*sin(2*PI*5274*(t-0.21))*exp(-9*(t-0.21))*clip((t-0.21)*400,0,1)':s=${SR}:d=1.0,aecho=0.8:0.6:60|110:0.35|0.2[out]` },
  boom: { d: 1.5, peak: -2, g: `aevalsrc='0.95*sin(2*PI*(32*t+0.92*(1-exp(-25*t))))*exp(-2.6*t)':s=${SR}:d=1.5[a];anoisesrc=d=1.5:c=brown:r=${SR}:a=0.5:s=23,lowpass=f=220,afade=t=out:d=1.4:curve=exp[b];[a][b]amix=inputs=2:normalize=0[out]` },
};

function ff(args) {
  const r = spawnSync("ffmpeg", ["-hide_banner", "-nostats", ...args], { encoding: "utf8" });
  if (r.error) { console.error("ffmpeg not found: install it first (see SKILL.md, Setup)"); process.exit(1); }
  return r;
}
fs.mkdirSync(OUT, { recursive: true });
let made = 0;
for (const [name, r] of Object.entries(R)) {
  const out = path.join(OUT, name + ".wav");
  if (fs.existsSync(out) && !FORCE) continue;
  const tmp = path.join(OUT, `.${name}.raw.wav`);
  let res = ff(["-y", "-filter_complex", r.g, "-map", "[out]", "-ac", "1", "-ar", String(SR), "-t", String(r.d), "-c:a", "pcm_s16le", tmp]);
  if (res.status !== 0) { console.error(`${name}: ffmpeg failed\n${res.stderr.split("\n").slice(-6).join("\n")}`); process.exit(1); }
  // normalise the peak so every sound sits at a known level (build.mjs sets the mix per use)
  res = ff(["-i", tmp, "-af", "volumedetect", "-f", "null", "-"]);
  const m = /max_volume:\s*(-?[\d.]+) dB/.exec(res.stderr);
  const gain = m ? r.peak - parseFloat(m[1]) : 0;
  res = ff(["-y", "-i", tmp, "-af", `volume=${gain.toFixed(2)}dB,afade=t=out:st=${(r.d - 0.012).toFixed(3)}:d=0.012`, "-c:a", "pcm_s16le", out]);
  fs.rmSync(tmp, { force: true });
  if (res.status !== 0) { console.error(`${name}: ffmpeg failed`); process.exit(1); }
  made++;
}
console.log(`sound effects: ${made} made, ${Object.keys(R).length - made} already there, in ${path.relative(process.cwd(), OUT) || OUT}`);
