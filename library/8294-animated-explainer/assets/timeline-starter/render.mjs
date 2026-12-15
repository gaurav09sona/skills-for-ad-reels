import { chromium } from "playwright";
import { mkdir, stat, writeFile } from "node:fs/promises";
import { spawn } from "node:child_process";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const fps = Number(process.env.FPS ?? 60);
const start = Number(process.env.START ?? 0);
const force = process.env.FORCE === "1";
const encode = process.env.ENCODE !== "0";
const workers = Math.max(1, Number(process.env.WORKERS ?? 1));
const crf = process.env.CRF ?? "17";
const frameDir = path.join(root, "build", "frames");
const outDir = path.join(root, "out");
const audioPath = process.env.AUDIO ? path.resolve(root, process.env.AUDIO) : "";

const framePath = (i) => path.join(frameDir, `${String(i).padStart(5, "0")}.png`);

await mkdir(frameDir, { recursive: true });
await mkdir(outDir, { recursive: true });

const browser = await chromium.launch();
const context = await browser.newContext({
  viewport: { width: 1920, height: 1080 },
  deviceScaleFactor: 1
});
const probe = await context.newPage();
await probe.goto(pathToFileURL(path.join(root, "index.html")).href);
await probe.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
const end = process.env.END ? Number(process.env.END) : await probe.evaluate(() => window.END);
await probe.close();

const total = Math.max(1, Math.round((end - start) * fps));
const indices = Array.from({ length: total }, (_, i) => i);
const pending = [];
let existing = 0;

for (const i of indices) {
  if (!force) {
    try {
      const info = await stat(framePath(i));
      if (info.size > 100) {
        existing += 1;
        continue;
      }
    } catch {
      // not rendered yet
    }
  }
  pending.push(i);
}

let rendered = 0;

if (pending.length) {
  const count = Math.min(workers, pending.length);
  await Promise.all(
    Array.from({ length: count }, async (_, worker) => {
      const page = await context.newPage();
      await page.goto(pathToFileURL(path.join(root, "index.html")).href);
      await page.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
      const canvas = page.locator("#stage");
      for (let k = worker; k < pending.length; k += count) {
        const i = pending[k];
        await page.evaluate((t) => window.seek(t), start + i / fps);
        await canvas.screenshot({ path: framePath(i) });
        rendered += 1;
        if (rendered % 30 === 0) process.stdout.write(`rendered ${rendered}/${pending.length}\r`);
      }
      await page.close();
    })
  );
}

await browser.close();

const manifest = {
  start,
  end,
  fps,
  total,
  existing,
  rendered,
  frame_pattern: "build/frames/%05d.png",
  logical_times: { first: start, last: start + (total - 1) / fps }
};
await writeFile(path.join(outDir, "frames.json"), JSON.stringify(manifest, null, 2));

if (!encode) {
  process.stdout.write(`\nframes ready: ${total} total, ${existing} reused, ${rendered} rendered\n`);
  process.exit(0);
}

const missing = [];
for (const i of indices) {
  try {
    const info = await stat(framePath(i));
    if (info.size <= 100) missing.push(i);
  } catch {
    missing.push(i);
  }
}

if (missing.length) {
  console.error(`cannot encode: ${missing.length} frames missing (first ${missing[0]})`);
  process.exit(1);
}

const suffix = start === 0 ? "film" : `clip-${String(start).replace(".", "_")}`;
const output = path.join(outDir, `${suffix}.mp4`);
const args = ["-y", "-framerate", String(fps), "-i", path.join(frameDir, "%05d.png")];

if (audioPath) args.push("-i", audioPath);

args.push(
  "-c:v", "libx264",
  "-preset", "slow",
  "-crf", crf,
  "-pix_fmt", "yuv420p",
  "-colorspace", "bt709",
  "-color_primaries", "bt709",
  "-color_trc", "bt709"
);

if (audioPath) args.push("-c:a", "aac", "-b:a", "192k", "-shortest");

args.push("-movflags", "+faststart", output);

await new Promise((resolve, reject) => {
  const proc = spawn("ffmpeg", args, { stdio: "inherit" });
  proc.on("close", (code) => {
    if (code === 0) resolve();
    else reject(new Error(`ffmpeg exited with code ${code}`));
  });
});

process.stdout.write(`\nwrote ${output} (${total} frames @ ${fps} fps)\n`);
