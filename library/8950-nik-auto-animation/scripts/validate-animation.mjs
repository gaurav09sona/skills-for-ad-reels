#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";

const [, , htmlArg, storyboardArg] = process.argv;
if (!htmlArg || !storyboardArg) {
  console.error("用法: node validate-animation.mjs <animation.html> <storyboard.json>");
  process.exit(2);
}

const html = fs.readFileSync(path.resolve(htmlArg), "utf8");
const authoredHtml = html.replace(
  /<script\b[^>]*\bdata-bundled-source\s*=\s*["'][^"']+["'][^>]*>[\s\S]*?<\/script>/gi,
  ""
);
const board = JSON.parse(fs.readFileSync(path.resolve(storyboardArg), "utf8"));
const errors = [];
const check = (condition, message) => { if (!condition) errors.push(message); };

check(/<svg\b[^>]*\bviewBox\s*=\s*["']0 0 2048 1536["']/i.test(html), "SVG viewBox 必须是 0 0 2048 1536");
check(/\bgsap\b/i.test(html), "必须使用 GSAP 时间线");
check(/window\.__SVG_BROLL__\s*=/.test(html), "缺少 window.__SVG_BROLL__ 运行接口");
for (const method of ["durationMs", "seek", "play", "pause"]) {
  check(new RegExp(`\\b${method}\\b`).test(html), `运行接口缺少 ${method}`);
}
check(/frameMs/.test(html) && /capture/.test(html), "缺少按 frameMs 定格截图的逻辑");
check(!/<(?:audio|video|track)\b/i.test(authoredHtml), "动画HTML不得包含音频、视频或字幕轨");
check(!/\b(?:subtitle|caption|字幕条)\b/i.test(authoredHtml), "动画HTML疑似包含字幕逻辑");
check(!/\bgif\b/i.test(authoredHtml), "动画HTML不得包含GIF逻辑");
check(html.includes(String(board.project.durationMs)), "HTML中没有记录分镜总时长");
check(!/<script\b[^>]*\bsrc\s*=/i.test(html), "动画HTML仍引用外部脚本，必须先离线打包");
check(!/<link\b[^>]*\bhref\s*=\s*["']https?:\/\//i.test(html), "动画HTML仍引用远程样式或字体");

if (board.schemaVersion === 2) {
  const theme = String(board.output?.theme || "").replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  check(
    new RegExp(`<html\\b(?=[^>]*\\bdata-theme\\s*=\\s*["']${theme}["'])[^>]*>`, "i").test(html),
    `根HTML的 data-theme 必须是 ${board.output?.theme}`
  );
}

for (const scene of board.scenes) {
  const escaped = scene.id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  if (board.schemaVersion === 2) {
    const category = String(scene.visualCategory || "").replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const topGroup = new RegExp(
      `<g\\b(?=[^>]*\\bdata-scene-id\\s*=\\s*["']${escaped}["'])(?=[^>]*\\bdata-category\\s*=\\s*["']${category}["'])[^>]*>`,
      "i"
    );
    check(topGroup.test(html), `${scene.id} 顶层场景组缺少匹配的 data-category="${scene.visualCategory}"`);
    if (scene.templateRef) {
      const templateRef = String(scene.templateRef).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      const templateGroup = new RegExp(
        `<g\\b(?=[^>]*\\bdata-scene-id\\s*=\\s*["']${escaped}["'])(?=[^>]*\\bdata-template-ref\\s*=\\s*["']${templateRef}["'])[^>]*>`,
        "i"
      );
      check(templateGroup.test(html), `${scene.id} 顶层场景组缺少 data-template-ref="${scene.templateRef}"`);
    }
  } else {
    check(new RegExp(`data-scene-id\\s*=\\s*["']${escaped}["']`).test(html), `缺少 ${scene.id} 顶层场景组`);
  }
}

const textNodes = [...html.matchAll(/<text\b[^>]*>([\s\S]*?)<\/text>/gi)]
  .map((match) => match[1].replace(/<[^>]+>/g, "").replace(/\s+/g, "").trim())
  .filter(Boolean);
for (const value of textNodes) {
  check([...value].length <= 18, `屏幕文字疑似整句字幕：“${value.slice(0, 24)}”`);
}

if (errors.length) {
  console.error(`动画校验失败（${errors.length}项）：\n- ${errors.join("\n- ")}`);
  process.exit(1);
}
console.log(`动画结构校验通过：${board.scenes.length} 幕，时长 ${board.project.durationMs} ms`);
