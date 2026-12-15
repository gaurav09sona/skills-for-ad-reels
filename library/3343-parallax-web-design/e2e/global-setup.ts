// Playwright global setup: generate deterministic fixtures and bundle the
// React harness. Everything is local — no network, no ffmpeg.

import { execFileSync } from "node:child_process";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export default async function globalSetup() {
  const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
  const shell = process.platform === "win32";
  execFileSync("node", ["tools/make-fixtures.mjs"], { cwd: root, stdio: "inherit" });
  execFileSync("npx", [
    "esbuild", "e2e/harness/react-harness.tsx",
    "--bundle", "--format=esm",
    "--loader:.css=empty",
    "--outfile=e2e/fixture-site/react-bundle.js",
  ], { cwd: root, stdio: "inherit", shell });
}
