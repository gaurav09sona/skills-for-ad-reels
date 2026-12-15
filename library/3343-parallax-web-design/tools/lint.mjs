// Dependency-free lint for the starters:
//  1. Syntax-parse every template JS module (esbuild).
//  2. Enforce the no-runtime-animation-dependency rule (no GSAP / Lenis /
//     Framer Motion / analytics imports in generated starter code).
//  3. Run tsc --noEmit for the TypeScript starter.

import { execFileSync } from "node:child_process";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { transformSync } from "esbuild";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");

const BANNED = [/["'`]gsap/i, /["'`]lenis/i, /["'`]framer-motion/i, /google-analytics/i, /googletagmanager/i, /["'`]mixpanel/i, /["'`]segment/i];

function* walk(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) yield* walk(p);
    else yield p;
  }
}

let failures = 0;

for (const file of walk(join(root, "templates"))) {
  if (!/\.(js|mjs|ts|tsx)$/.test(file)) continue;
  const source = readFileSync(file, "utf-8");
  for (const pattern of BANNED) {
    if (pattern.test(source)) {
      console.error(`LINT: banned dependency reference in ${file}: ${pattern}`);
      failures++;
    }
  }
  if (/\.(js|mjs)$/.test(file)) {
    try {
      transformSync(source, { loader: "js" });
    } catch (err) {
      console.error(`LINT: syntax error in ${file}:\n${err.message}`);
      failures++;
    }
  }
}

try {
  execFileSync("npx", ["tsc", "--noEmit"], { cwd: root, stdio: "inherit", shell: process.platform === "win32" });
} catch {
  failures++;
}

if (failures > 0) {
  console.error(`\nlint failed with ${failures} problem(s)`);
  process.exit(1);
}
console.log("lint OK");
