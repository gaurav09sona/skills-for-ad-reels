#!/usr/bin/env node
/**
 * Spin creative roulette — deterministic picks from seed.
 * Usage: node scripts/spin-roulette.mjs acme-voice-ai-22s-teal
 */
import {createHash} from "crypto";
import {readFileSync, writeFileSync, existsSync} from "fs";
import {join, resolve} from "path";

const AXES = {
  openFrame: ["inside-glyph", "grid-gap", "cursor-macro", "split-tear", "flash-white", "negative-corner", "extreme-crop-logo", "ui-glitch-frame", "record-dot", "loading-spinner-macro"],
  topology: ["canyon", "spiral", "split-lane", "orbital", "macro-wide", "horizontal-sweep", "stacked-cards", "brutalist", "type-tunnel", "data-landscape", "island-chain", "cross-cut-rails", "elevator-shaft", "s-curve-descent"],
  hookShape: ["vertical-scatter", "horizontal-ribbon", "orbital-ring", "diagonal-cascade", "column-offset", "wave-path", "stair-step", "interleaved-lines", "single-giant-word", "counter-rotating-pair"],
  uiFrame: ["browser-tilt-left", "browser-tilt-right", "phone-portrait", "phone-angled", "tablet-landscape", "full-bleed-ui", "doc-panel-split", "terminal-only", "native-mac-chrome", "floating-window-stack", "no-chrome-raw-ui"],
  colorAtmosphere: ["flat-brand", "mesh-gradient", "film-grain-cool", "noise-grain-warm", "single-accent-discipline", "duotone-ink", "light-mode-bloom", "high-contrast-noir", "paper-offwhite", "site-extracted-only"],
  typePair: ["serif-display+sans", "grotesk-display+mono", "mono-only-sparse", "slab+geometric", "site-font-only", "condensed+sans-wide", "kinetic-mono+script-accent"],
  motionPersonality: ["staccato-whips", "slow-cinema-drifts", "editorial-cuts", "elastic-playful", "brutalist-snaps", "continuous-flow", "stop-go-contrast"],
  proofDevice: ["stat-orbs", "timeline-rail", "terminal-log", "map-pins", "live-chart-draw", "comparison-split", "customer-quote-card", "api-json-block", "video-in-video", "none-atmosphere-only"],
  lockup: ["corner-mark", "bottom-ticker", "asymmetric-cta", "full-bleed-type", "split-logo-url", "minimal-dot", "url-only-mono"],
  soundCharacter: ["minor-pad-brass", "major-arp-uplift", "sparse-piano", "hybrid-electronic", "site-brand-tonal", "phrase-heavy-no-perc-beeps"],
  transitionLogic: ["match-color-block", "shared-element-type", "whip-through-object", "continuous-scroll", "hard-cut-on-downbeat", "camera-orbit-handoff"],
  negativeSpace: ["left-two-thirds-empty", "right-weighted", "bottom-heavy", "top-sky", "center-void-ring", "diagonal-empty-wedge"],
};

const hashPick = (seed, axis) => {
  const h = createHash("sha256").update(`${seed}:${axis}`).digest();
  const options = AXES[axis];
  return options[h[0] % options.length];
};

const seed = process.argv[2];
const outDir = resolve(process.argv[3] || "");
if (!seed) {
  console.error("Usage: node scripts/spin-roulette.mjs <variationSeed> [project-dir]");
  process.exit(1);
}

const roulette = {};
for (const axis of Object.keys(AXES)) {
  roulette[axis] = hashPick(seed, axis);
}

console.log("\n🎲 Creative roulette —", seed, "\n");
for (const [k, v] of Object.entries(roulette)) {
  console.log(`  ${k}: ${v}`);
}

const logPath = join(resolve("projects"), "DESIGN-LOG.md");
if (existsSync(logPath)) {
  const log = readFileSync(logPath, "utf8");
  const topo = roulette.topology;
  if (log.includes(`| ${topo} `)) {
    console.warn("\n⚠ Topology may repeat DESIGN-LOG — re-spin with seed-v2\n");
  }
}

if (outDir) {
  const variationPath = join(outDir, "design-variation.json");
  if (existsSync(variationPath)) {
    const brief = JSON.parse(readFileSync(variationPath, "utf8"));
    brief.variationSeed = seed;
    brief.roulette = roulette;
    brief.topology = roulette.topology;
    brief.dimensions.openFrame = roulette.openFrame;
    brief.dimensions.hookShape = roulette.hookShape;
    brief.dimensions.uiFrame = roulette.uiFrame;
    writeFileSync(variationPath, JSON.stringify(brief, null, 2) + "\n");
    console.log("\n✓ Updated", variationPath);
  }
}

console.log("\nDocument picks in design-variation.json. See references/creative-roulette.md\n");
