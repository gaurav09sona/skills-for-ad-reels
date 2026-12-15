#!/usr/bin/env node
/**
 * Pre-flight uniqueness gate — run before every render.
 * Usage: node scripts/preflight-uniqueness.mjs projects/acme-launch
 */
import {readFileSync, existsSync, readdirSync} from "fs";
import {join, resolve} from "path";

const BANNED = [
  /WORLD_H\s*=\s*5200/,
  /WORLD_H\s*=\s*5000/,
  /worldHeightPx:\s*5200/,
  /worldHeightPx:\s*5000/,
  /top:\s*650\b/,
  /top:\s*1450\b/,
  /top:\s*2200\b/,
  /top:\s*3200\b/,
  /top:\s*4000\b/,
  /top:\s*4700\b/,
  /"Creative",\s*"direction"/,
  /01 Cold Open/,
  /LaunchFlythroughWorld/,
  /ProductFlythroughWorld/,
  /YCFlythroughWorld/,
  /ShowcaseProductWorld/,
  /ZoneSnapViewport/,
  /from\s+["'].*LaunchFlythroughWorld/,
  /from\s+["'].*ShowcaseProductWorld/,
  /fontSize:\s*280\b/,
  /Array\.from\(\{length:\s*8\}\)/,
  /gallery card/i,
  /npx skills add remotionskill/,
  /EmphasisBeat/,
  /TransitionSeries/,
  /#0D0F14/,
  /#D9CCAC/,
  /StatCardGrid/,
];

const REMOTIONS_KILL = [
  /ShowcaseProductWorld/,
  /ZoneSnapViewport/,
  /StatCardGrid/,
];

const projectDir = resolve(process.argv[2] || "");
if (!projectDir || !existsSync(projectDir)) {
  console.error("Usage: node scripts/preflight-uniqueness.mjs <project-dir>");
  process.exit(1);
}

const errors = [];
const warnings = [];
const variationPath = join(projectDir, "design-variation.json");
let brief = null;

if (!existsSync(variationPath)) {
  errors.push("Missing design-variation.json");
} else {
  brief = JSON.parse(readFileSync(variationPath, "utf8"));
  const engine = brief.engine || (brief.beats?.length ? "series-bespoke" : "flythrough-invented");

  if (!brief.diffFromShowcase || brief.diffFromShowcase.length < 8) {
    errors.push(`diffFromShowcase needs ≥8 bullets (has ${brief.diffFromShowcase?.length ?? 0})`);
  }
  if ((brief.uniquenessScore ?? 0) < 92) {
    errors.push(`uniquenessScore must be ≥92 (has ${brief.uniquenessScore ?? 0})`);
  }
  if (!brief.designDNA?.oneLineShape) {
    errors.push("designDNA.oneLineShape missing — describe unique spatial journey");
  }

  if (engine === "series-bespoke") {
    const brandPath = join(projectDir, "brand-read.json");
    if (!existsSync(brandPath)) {
      errors.push("Missing brand-read.json (required for series-bespoke)");
    }
    if (!brief.beats || brief.beats.length < 3) {
      errors.push("series-bespoke needs ≥3 beats in design-variation.json");
    }
    const sketch = join(projectDir, "film-sketch.md");
    if (!existsSync(sketch)) {
      errors.push("Missing film-sketch.md — ASCII beat map required");
    }
  } else {
    if (!brief.roulette || Object.keys(brief.roulette).length < 12) {
      errors.push(`roulette needs 12 axes (has ${brief.roulette ? Object.keys(brief.roulette).length : 0})`);
    }
    const wh = brief.dimensions?.worldHeightPx;
    if (wh === 5200 || wh === 5000) {
      errors.push("worldHeightPx must not be 5000 or 5200");
    }
    if (!brief.zones || brief.zones.length < 4) {
      errors.push("Need ≥4 zones in design-variation.json");
    }
    const sketch = join(projectDir, "world-sketch.md");
    if (!existsSync(sketch)) {
      errors.push("Missing world-sketch.md — see references/world-sketch.md");
    }
  }
}

// Scan composition source if named in brief or default patterns
const compCandidates = [];
if (brief?.compositionFile) {
  compCandidates.push(resolve("src", brief.compositionFile));
}
const compositionsDir = resolve("src/compositions");
if (existsSync(compositionsDir)) {
  const slug = brief?.project || projectDir.split("/").pop();
  if (slug) {
    const guess = join(compositionsDir, `${slug.split("-").map((s) => s[0].toUpperCase() + s.slice(1)).join("")}Film.tsx`);
    compCandidates.push(guess);
    readdirSync(compositionsDir)
      .filter((f) => f.toLowerCase().includes(slug.replace(/-/g, "")) || f.toLowerCase().includes(slug.split("-")[0]))
      .forEach((f) => compCandidates.push(join(compositionsDir, f)));
  }
}

const worldCandidates = ["World.tsx", "world.tsx", "FlythroughWorld.tsx"];
let worldSrc = "";
for (const name of worldCandidates) {
  const p = join(projectDir, name);
  if (existsSync(p)) {
    worldSrc = readFileSync(p, "utf8");
    break;
  }
}

let compSrc = "";
for (const p of [...new Set(compCandidates)]) {
  if (existsSync(p)) {
    compSrc += readFileSync(p, "utf8");
  }
}

const engine = brief?.engine || (brief?.beats?.length ? "series-bespoke" : "flythrough-invented");

if (engine === "flythrough-invented" && !worldSrc && brief?.engine !== "invented") {
  errors.push("Missing World.tsx in project directory");
}

const scanSrc = worldSrc + compSrc;
if (scanSrc) {
  const hits = BANNED.filter((re) => re.test(scanSrc));
  if (hits.length >= 1) {
    errors.push(`Banned hardcode/template patterns: ${hits.length} hits`);
    hits.slice(0, 6).forEach((h) => errors.push(`  - ${h.source}`));
  }
  const killHits = REMOTIONS_KILL.filter((re) => re.test(scanSrc));
  if (killHits.length >= 1) {
    errors.push("Imports gallery template (ShowcaseProductWorld / ZoneSnap / StatCardGrid) — rebuild bespoke");
  }
  if (worldSrc) {
    const literalTops = worldSrc.match(/top:\s*\d+/g) || [];
    const fromBrief = worldSrc.includes("zone.y") || worldSrc.includes("zones.map") || worldSrc.includes("brief.zones");
    if (literalTops.length > 0 && !fromBrief) {
      errors.push(`Hardcoded top: values in World.tsx (${literalTops.length}) — use zone.y from brief`);
    }
  }
  if (compSrc && engine === "series-bespoke") {
    const hexLiterals = (compSrc.match(/#[0-9A-Fa-f]{6}/g) || []).length;
    const readsBrand = compSrc.includes("brand-read.json") || compSrc.includes("brand.colors") || compSrc.includes("BRAND.");
    if (hexLiterals > 12 && !readsBrand) {
      warnings.push(`${hexLiterals} hex literals in composition — prefer importing brand-read.json`);
    }
  }
}

const logPath = join(resolve("projects"), "DESIGN-LOG.md");
if (existsSync(logPath) && existsSync(variationPath) && brief) {
  const log = readFileSync(logPath, "utf8");
  const topo = brief.topology || brief.roulette?.topology;
  if (topo && log.includes(`| ${topo} `)) {
    warnings.push(`Topology "${topo}" may repeat DESIGN-LOG — verify ≥4 dimension diff`);
  }
}

if (warnings.length) {
  console.warn("\n⚠ Warnings:");
  warnings.forEach((w) => console.warn(" ", w));
}

if (errors.length) {
  console.error("\n✗ Pre-flight FAILED:\n");
  errors.forEach((e) => console.error(" ", e));
  console.error("\nFix files. See references/zero-hardcode.md + unique-every-time.md\n");
  process.exit(1);
}

console.log("✓ Pre-flight passed");
process.exit(0);
