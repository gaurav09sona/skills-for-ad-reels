#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";

const [, , sourceArg, storyboardArg] = process.argv;
if (!sourceArg || !storyboardArg) {
  console.error("用法: node validate-storyboard.mjs <source.json> <storyboard.json>");
  process.exit(2);
}

const source = JSON.parse(fs.readFileSync(path.resolve(sourceArg), "utf8"));
const board = JSON.parse(fs.readFileSync(path.resolve(storyboardArg), "utf8"));
const errors = [];
const allowedPatterns = new Set([
  "comparison", "container", "route", "network", "loop", "timeline",
  "transformation", "funnel", "dashboard", "process-flow", "scale-up", "focus-shift",
  "simulation", "spatial-depth", "interaction-loop", "unit-field", "rank-shift",
  "live-stream", "shape-morph"
]);
const allowedCategories = new Set([
  "stem", "map", "data-viz", "three-d", "hand-drawn", "text",
  "product-demo", "flowchart", "loading", "stick-figure", "interactive",
  "line-drawing", "mini-game"
]);
const commonOutput = {
  width: 2048, height: 1536, fps: 30, aspectRatio: "4:3",
  audio: false, captions: false
};

function check(condition, message) {
  if (!condition) errors.push(message);
}

check([1, 2].includes(board?.schemaVersion), "storyboard.schemaVersion 必须是 1 或 2");
check(board?.project?.sourceType === "srt", "project.sourceType 必须是 srt");
check(board?.project?.durationMs === source.durationMs, "项目时长必须等于SRT最终结束时间");
for (const [key, value] of Object.entries(commonOutput)) {
  check(board?.output?.[key] === value, `output.${key} 必须是 ${JSON.stringify(value)}`);
}
if (board?.schemaVersion === 1) {
  check(board?.output?.style === "dark-tech-infographic", "V1 的 output.style 必须是 dark-tech-infographic");
}
if (board?.schemaVersion === 2) {
  check(board?.output?.visualSystem === "nik-auto-animation-v2", "V2 的 output.visualSystem 必须是 nik-auto-animation-v2");
  check(["dark", "light"].includes(board?.output?.theme), "V2 的 output.theme 必须是 dark 或 light");
}

const scenes = board?.scenes;
check(Array.isArray(scenes) && scenes.length > 0, "scenes 必须是非空数组");
const seenCueIds = [];

if (Array.isArray(scenes)) {
  scenes.forEach((scene, index) => {
    const label = scene?.id || `第${index + 1}幕`;
    check(scene.id === `scene-${String(index + 1).padStart(2, "0")}`, `${label}: id 格式或顺序错误`);
    check(scene.order === index + 1, `${label}: order 必须连续递增`);
    check(Number.isInteger(scene.startMs) && Number.isInteger(scene.endMs) && scene.endMs > scene.startMs, `${label}: 起止时间无效`);
    if (index === 0) check(scene.startMs === source.startMs, `${label}: 第一幕必须从第一条字幕开始`);
    if (index > 0) check(scene.startMs === scenes[index - 1].endMs, `${label}: 场景之间不能有空隙或重叠`);
    check(typeof scene.meaning === "string" && scene.meaning.trim().length > 0, `${label}: meaning 不能为空`);
    check(typeof scene.visualMetaphor === "string" && scene.visualMetaphor.trim().length > 0, `${label}: visualMetaphor 不能为空`);
    check(allowedPatterns.has(scene.pattern), `${label}: pattern 不在允许列表`);
    if (board?.schemaVersion === 2) {
      check(allowedCategories.has(scene.visualCategory), `${label}: visualCategory 不在允许列表`);
      if (scene.templateRef !== undefined) {
        check(
          /^lieflat:(?:L(?:[1-9]|1[0-5])|F(?:[1-9]|1[0-2])|G(?:[1-9]|1[0-8])|B[1-3])$/.test(scene.templateRef),
          `${label}: templateRef 不是有效的 Lieflat 模板编号`
        );
      }
    }

    const ids = scene.sourceCueIds;
    check(Array.isArray(ids) && ids.length > 0, `${label}: sourceCueIds 必须是非空数组`);
    if (Array.isArray(ids) && ids.length) {
      for (let i = 1; i < ids.length; i += 1) {
        check(ids[i] === ids[i - 1] + 1, `${label}: 引用的字幕必须连续`);
      }
      const first = source.cues.find((cue) => cue.id === ids[0]);
      const last = source.cues.find((cue) => cue.id === ids.at(-1));
      check(Boolean(first && last), `${label}: 引用了不存在的字幕`);
      if (first) check(scene.startMs === first.startMs, `${label}: startMs 必须等于首条字幕开始时间`);
      if (last) check(scene.endMs === last.endMs, `${label}: endMs 必须等于末条字幕结束时间`);
      seenCueIds.push(...ids);
    }

    check(Array.isArray(scene.keywords) && scene.keywords.length <= 4, `${label}: keywords 只能有 0–4 个`);
    for (const keyword of scene.keywords || []) {
      check(typeof keyword === "string" && [...keyword.trim()].length > 0, `${label}: 关键词不能为空`);
      const trimmed = String(keyword).trim();
      const cjkCount = [...trimmed].filter((char) => /[\u3400-\u9fff]/u.test(char)).length;
      check(cjkCount <= 10 && [...trimmed].length <= 20, `${label}: 关键词“${keyword}”过长`);
    }
    const duration = scene.endMs - scene.startMs;
    check(Array.isArray(scene.beats), `${label}: beats 必须是数组`);
    for (const beat of scene.beats || []) {
      check(Number.isInteger(beat.atMs) && beat.atMs >= 0 && beat.atMs < duration, `${label}: beat ${beat.atMs}ms 超出场景`);
      check(typeof beat.action === "string" && beat.action.trim().length > 0, `${label}: beat action 不能为空`);
    }
  });
}

if (scenes?.length) check(scenes.at(-1).endMs === source.durationMs, "最后一幕必须在SRT最终时间结束");
const expectedIds = source.cues.map((cue) => cue.id);
check(JSON.stringify(seenCueIds) === JSON.stringify(expectedIds), "每条字幕必须按顺序且只出现一次");

if (errors.length) {
  console.error(`分镜校验失败（${errors.length}项）：\n- ${errors.join("\n- ")}`);
  process.exit(1);
}
console.log(`分镜校验通过：${scenes.length} 幕，${seenCueIds.length} 条字幕，${source.durationMs} ms`);
