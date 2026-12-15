// Build verification:
//  1. Bundle the vanilla starter (what a user would actually ship) and check
//     it against the compressed-JS performance budget.
//  2. Bundle the React starter (react external) to prove it builds.
// Outputs land in dist/ (gitignored).

import { gzipSync } from "node:zlib";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "esbuild";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const dist = join(root, "dist");
mkdirSync(dist, { recursive: true });

const budgets = JSON.parse(readFileSync(join(root, "budgets", "performance-budgets.json"), "utf-8"));

// 1. Vanilla starter bundle.
const vanilla = await build({
  entryPoints: [join(root, "templates", "parallax-vanilla", "parallax-splash.js")],
  bundle: true,
  minify: true,
  format: "esm",
  write: false,
  outfile: "parallax-vanilla.min.js",
});
const vanillaJs = vanilla.outputFiles[0].contents;
writeFileSync(join(dist, "parallax-vanilla.min.js"), vanillaJs);
const gzBytes = gzipSync(vanillaJs).length;
console.log(`vanilla starter: ${vanillaJs.length} bytes raw, ${gzBytes} bytes gzip (budget ${budgets.initialJsMaxCompressedBytes})`);
if (gzBytes > budgets.initialJsMaxCompressedBytes) {
  console.error("BUDGET FAIL: initial non-sequence JavaScript exceeds the compressed budget");
  process.exit(1);
}

// 2. React starter compiles + bundles (react stays external — it is the host
// app's dependency, not the starter's).
await build({
  entryPoints: [join(root, "templates", "parallax-react", "ParallaxSplash.tsx")],
  bundle: true,
  minify: true,
  format: "esm",
  external: ["react", "react/jsx-runtime", "react-dom", "*.css"],
  outfile: join(dist, "parallax-react.min.js"),
});
console.log("react starter: bundled OK");

console.log("build OK");
