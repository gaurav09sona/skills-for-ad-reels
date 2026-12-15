// chrome.mjs: find a Chrome for the project's tools (capture, labelled contact sheets).
// Order: $CHROME, then the Chrome HyperFrames already manages for rendering (npx hyperframes browser path / ensure).
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

export function hfVersion() {
  try { return JSON.parse(fs.readFileSync(path.join(ROOT, "package.json"), "utf8")).config.hyperframes || "latest"; } catch (e) { return "latest"; }
}

export function chromePath({ quiet = false } = {}) {
  if (process.env.CHROME && fs.existsSync(process.env.CHROME)) return process.env.CHROME;
  const win = process.platform === "win32";
  for (const sub of [["browser", "path"], ["browser", "ensure"]]) {
    const r = spawnSync(win ? "npx.cmd" : "npx", ["--yes", `hyperframes@${hfVersion()}`, ...sub], { encoding: "utf8", shell: win });
    const out = ((r.stdout || "") + "\n" + (r.stderr || "")).replace(/\x1b\[[0-9;]*m/g, "");
    const lines = out.split(/\r?\n/).map((s) => s.trim()).filter(Boolean).reverse();
    for (const l of lines) { const c = l.replace(/^[^/A-Za-z]*(?=[/A-Za-z]:?[\\/])/, ""); if (fs.existsSync(c) && /chrom/i.test(c)) return c; }
  }
  if (!quiet) console.error("Chrome not found: run  npx hyperframes browser ensure  or set CHROME=/path/to/chrome");
  return null;
}

export async function launch() {
  let puppeteer;
  try { puppeteer = (await import("puppeteer-core")).default; }
  catch (e) { throw new Error("puppeteer-core is not installed in this project: run  npm install  once in the project folder"); }
  const exe = chromePath();
  if (!exe) throw new Error("no Chrome");
  return puppeteer.launch({ executablePath: exe, headless: true, args: ["--no-sandbox", "--hide-scrollbars", "--disable-gpu"] });
}
