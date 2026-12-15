#!/usr/bin/env node
/**
 * Full director gate — uniqueness + sketch + adversarial (flythrough) + deliverables.
 * Usage: node scripts/preflight-all.mjs projects/acme-launch
 */
import {spawnSync} from "child_process";
import {existsSync, readFileSync} from "fs";
import {join, resolve} from "path";

const projectDir = resolve(process.argv[2] || "");
if (!projectDir) {
  console.error("Usage: node scripts/preflight-all.mjs <project-dir>");
  process.exit(1);
}

const errors = [];

if (!existsSync(join(projectDir, "design-variation.json"))) {
  errors.push("Missing design-variation.json");
  process.exit(1);
}

const brief = JSON.parse(readFileSync(join(projectDir, "design-variation.json"), "utf8"));
const engine = brief.engine || (brief.beats?.length ? "series-bespoke" : "flythrough-invented");

const required = ["design-variation.json"];

if (engine === "series-bespoke") {
  required.push("brand-read.json", "film-sketch.md");
} else {
  required.push("world-sketch.md", "adversarial-review.md");
  if (brief.engine !== "invented") {
    required.push("creative-brief.md");
  }
}

for (const f of required) {
  if (!existsSync(join(projectDir, f))) {
    errors.push(`Missing required file: ${f}`);
  }
}

if (engine === "flythrough-invented" && existsSync(join(projectDir, "adversarial-review.md"))) {
  const adv = readFileSync(join(projectDir, "adversarial-review.md"), "utf8");
  if (!/Status:\s*PASS/i.test(adv)) {
    errors.push("adversarial-review.md must end with Status: PASS");
  }
}

if ((brief.uniquenessScore ?? 0) < 92) {
  errors.push(`uniquenessScore must be ≥92 (has ${brief.uniquenessScore ?? 0})`);
}

if (engine === "flythrough-invented") {
  const ar = brief.adversarialReview;
  if (!ar || ar.status !== "PASS") {
    errors.push("design-variation.json adversarialReview.status must be PASS");
  }
}

const uniq = spawnSync("node", ["scripts/preflight-uniqueness.mjs", projectDir], {
  cwd: resolve("."),
  encoding: "utf8",
});

if (uniq.status !== 0) {
  console.error(uniq.stdout || uniq.stderr);
  errors.push("preflight-uniqueness.mjs failed");
}

if (errors.length) {
  console.error("\n✗ DIRECTOR GATE FAILED\n");
  errors.forEach((e) => console.error(" ", e));
  console.error("\nSee references/zero-hardcode.md + really-good-bar.md\n");
  process.exit(1);
}

console.log("✓ Director gate passed — ready to render");
process.exit(0);
