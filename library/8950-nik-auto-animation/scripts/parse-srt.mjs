#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";

const [, , inputArg, outputArg] = process.argv;
if (!inputArg || !outputArg) {
  console.error("用法: node parse-srt.mjs <source.srt> <source.json>");
  process.exit(2);
}

const inputPath = path.resolve(inputArg);
const outputPath = path.resolve(outputArg);
const raw = fs.readFileSync(inputPath, "utf8").replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n").trim();

function timestampToMs(value) {
  const match = value.match(/^(\d{2}):(\d{2}):(\d{2})[,.](\d{3})$/);
  if (!match) throw new Error(`无法识别时间码: ${value}`);
  const [, hh, mm, ss, ms] = match.map(Number);
  return (((hh * 60 + mm) * 60 + ss) * 1000) + ms;
}

const blocks = raw ? raw.split(/\n{2,}/) : [];
const cues = blocks.map((block, index) => {
  const lines = block.split("\n");
  if (lines.length < 3) throw new Error(`第 ${index + 1} 个字幕块不完整`);
  const id = Number(lines[0].trim());
  if (!Number.isInteger(id)) throw new Error(`字幕序号无效: ${lines[0]}`);
  const timing = lines[1].trim().match(/^(.+?)\s*-->\s*(.+?)(?:\s+.*)?$/);
  if (!timing) throw new Error(`字幕 ${id} 缺少有效时间轴`);
  const startMs = timestampToMs(timing[1]);
  const endMs = timestampToMs(timing[2]);
  if (endMs <= startMs) throw new Error(`字幕 ${id} 的结束时间必须晚于开始时间`);
  return {
    id,
    startMs,
    endMs,
    text: lines.slice(2).join(" ").replace(/\s+/g, " ").trim()
  };
});

for (let i = 0; i < cues.length; i += 1) {
  const cue = cues[i];
  if (cue.id !== i + 1) throw new Error(`字幕序号必须从 1 连续递增；发现 ${cue.id}`);
  if (!cue.text) throw new Error(`字幕 ${cue.id} 没有文字`);
  if (i > 0 && cue.startMs < cues[i - 1].endMs) {
    throw new Error(`字幕 ${cue.id - 1} 与 ${cue.id} 时间重叠`);
  }
}

const result = {
  schemaVersion: 1,
  sourceFile: path.basename(inputPath),
  cueCount: cues.length,
  startMs: cues[0]?.startMs ?? 0,
  durationMs: cues.at(-1)?.endMs ?? 0,
  cues
};

fs.mkdirSync(path.dirname(outputPath), { recursive: true });
fs.writeFileSync(outputPath, `${JSON.stringify(result, null, 2)}\n`, "utf8");
console.log(`SRT校验通过：${result.cueCount} 条，时长 ${result.durationMs} ms`);
