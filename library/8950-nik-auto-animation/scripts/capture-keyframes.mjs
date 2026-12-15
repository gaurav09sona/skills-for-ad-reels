#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { openAnimation } from "./lib/chrome-cdp.mjs";

const projectArg = process.argv[2];
if (!projectArg) {
  console.error("用法: node capture-keyframes.mjs <project-folder>");
  process.exit(2);
}

const root = path.resolve(projectArg);
const board = JSON.parse(fs.readFileSync(path.join(root, "storyboard.json"), "utf8"));
const htmlPath = path.join(root, "animation.html");
const qaRoot = path.join(root, "qa");
fs.mkdirSync(qaRoot, { recursive: true });

const browser = await openAnimation(htmlPath, { width: 2048, height: 1536 });
let count = 0;
try {
  for (const scene of board.scenes) {
    const oneFrame = 1000 / board.output.fps;
    const points = [
      ["start", Math.min(scene.endMs - 1, scene.startMs + oneFrame)],
      ["middle", (scene.startMs + scene.endMs) / 2],
      ["end", Math.max(scene.startMs, scene.endMs - oneFrame)]
    ];
    const used = new Set();
    for (const [label, rawMs] of points) {
      const ms = Math.round(rawMs);
      if (used.has(ms)) continue;
      used.add(ms);
      const output = path.join(qaRoot, `${scene.id}-${label}-${ms}ms.png`);
      await browser.capture(ms, output);
      count += 1;
    }
    console.log(`${scene.id}: 截图完成`);
  }
} finally {
  await browser.close();
}

console.log(`关键帧截图完成：${count} 张，位于 ${qaRoot}`);
