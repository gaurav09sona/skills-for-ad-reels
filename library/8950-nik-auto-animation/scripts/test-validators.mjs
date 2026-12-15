#!/usr/bin/env node
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const categories = [
  "stem", "map", "data-viz", "three-d", "hand-drawn", "text",
  "product-demo", "flowchart", "loading", "stick-figure", "interactive",
  "line-drawing", "mini-game"
];
const lieflatRefs = [
  ...Array.from({ length: 15 }, (_, index) => `lieflat:L${index + 1}`),
  ...Array.from({ length: 12 }, (_, index) => `lieflat:F${index + 1}`),
  ...Array.from({ length: 18 }, (_, index) => `lieflat:G${index + 1}`),
  ...Array.from({ length: 3 }, (_, index) => `lieflat:B${index + 1}`)
];
const root = fs.mkdtempSync(path.join(os.tmpdir(), "nik-auto-animation-validator-"));
const sourcePath = path.join(root, "source.json");
const boardPath = path.join(root, "storyboard.json");
const validator = fileURLToPath(new URL("./validate-storyboard.mjs", import.meta.url));

const source = {
  schemaVersion: 1,
  startMs: 0,
  durationMs: 1000,
  cues: [{ id: 1, startMs: 0, endMs: 1000, text: "测试" }]
};
fs.writeFileSync(sourcePath, JSON.stringify(source), "utf8");

function makeBoard(category, theme = "light") {
  return {
    schemaVersion: 2,
    project: { sourceType: "srt", durationMs: 1000 },
    output: {
      width: 2048, height: 1536, fps: 30, aspectRatio: "4:3",
      audio: false, captions: false, visualSystem: "nik-auto-animation-v2", theme
    },
    scenes: [{
      id: "scene-01", order: 1, startMs: 0, endMs: 1000,
      sourceCueIds: [1], meaning: "测试", visualMetaphor: "测试图形",
      visualCategory: category, pattern: "simulation", keywords: ["测试"],
      beats: [{ atMs: 0, action: "出现" }]
    }]
  };
}

function validate(board) {
  fs.writeFileSync(boardPath, JSON.stringify(board), "utf8");
  return spawnSync(process.execPath, [validator, sourcePath, boardPath], {
    encoding: "utf8",
    windowsHide: true
  });
}

try {
  for (const category of categories) {
    const result = validate(makeBoard(category));
    if (result.status !== 0) throw new Error(`${category} 应通过：${result.stderr}`);
  }

  const badCategory = validate(makeBoard("unknown"));
  if (badCategory.status === 0) throw new Error("未知类别没有被拒绝");

  const badTheme = validate(makeBoard("stem", "sepia"));
  if (badTheme.status === 0) throw new Error("未知主题没有被拒绝");

  for (const templateRef of lieflatRefs) {
    const board = makeBoard("data-viz");
    board.scenes[0].templateRef = templateRef;
    const result = validate(board);
    if (result.status !== 0) throw new Error(`${templateRef} 应通过：${result.stderr}`);
  }

  const badTemplate = makeBoard("data-viz");
  badTemplate.scenes[0].templateRef = "lieflat:G99";
  if (validate(badTemplate).status === 0) throw new Error("未知 Lieflat 模板没有被拒绝");

  const v1 = makeBoard("stem");
  v1.schemaVersion = 1;
  delete v1.output.visualSystem;
  delete v1.output.theme;
  v1.output.style = "dark-tech-infographic";
  delete v1.scenes[0].visualCategory;
  const legacy = validate(v1);
  if (legacy.status !== 0) throw new Error(`V1 兼容失败：${legacy.stderr}`);

  console.log(`校验器测试通过：13 个V2类别、48 个Lieflat模板、错误输入和V1兼容`);
} finally {
  fs.rmSync(root, { recursive: true, force: true });
}
