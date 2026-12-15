#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";

const [, , inputArg, outputArg = inputArg] = process.argv;
if (!inputArg) {
  console.error("用法: node bundle-html.mjs <animation.html> [output.html]");
  process.exit(2);
}

const inputPath = path.resolve(inputArg);
const outputPath = path.resolve(outputArg);
let html = fs.readFileSync(inputPath, "utf8");
const inputRoot = path.dirname(inputPath);
const supportedRemote = [
  {
    name: "GSAP",
    pattern: /^https:\/\/cdn\.jsdelivr\.net\/npm\/gsap@[^/]+\/dist\/gsap\.min\.js$/,
    verify: (source) => /\bgsap\b/.test(source) && source.length > 10000
  },
  {
    name: "ECharts",
    pattern: /^https:\/\/cdn\.jsdelivr\.net\/npm\/echarts@[^/]+\/dist\/echarts\.min\.js$/,
    verify: (source) => /\becharts\b/.test(source) && source.length > 100000
  },
  {
    name: "Chart.js",
    pattern: /^https:\/\/cdn\.jsdelivr\.net\/npm\/chart\.js@[^"']+$/,
    verify: (source) => /\bChart\b/.test(source) && source.length > 10000
  }
];

const scriptTags = [...html.matchAll(/<script\s+src=["']([^"']+)["']\s*><\/script>/gi)];
for (const match of scriptTags) {
  const sourceUrl = match[1];
  let source;
  if (/^https?:\/\//i.test(sourceUrl)) {
    const spec = supportedRemote.find((item) => item.pattern.test(sourceUrl));
    if (!spec) throw new Error(`不允许打包的远程脚本：${sourceUrl}`);
    const response = await fetch(sourceUrl);
    if (!response.ok) throw new Error(`${spec.name} 下载失败: HTTP ${response.status}`);
    source = await response.text();
    if (!spec.verify(source)) throw new Error(`下载到的 ${spec.name} 内容无效`);
  } else {
    const localPath = path.resolve(inputRoot, sourceUrl);
    const relative = path.relative(inputRoot, localPath);
    if (!relative || relative.startsWith("..") || path.isAbsolute(relative)) {
      throw new Error(`本地脚本必须位于项目目录内：${sourceUrl}`);
    }
    source = fs.readFileSync(localPath, "utf8");
  }
  html = html.replace(
    match[0],
    `<script data-bundled-source="${sourceUrl.replaceAll('"', "&quot;")}">\n${source}\n</script>`
  );
}

html = html
  .replace(/<link\b[^>]*\bhref=["']https:\/\/fonts\.googleapis\.com\/[^"']+["'][^>]*>\s*/gi, "")
  .replace(/<link\b[^>]*\bhref=["']https:\/\/fonts\.gstatic\.com\/?["'][^>]*>\s*/gi, "")
  .replace(/<link\b[^>]*\brel=["']preconnect["'][^>]*\bhref=["']https:\/\/fonts\.(?:googleapis|gstatic)\.com\/?["'][^>]*>\s*/gi, "");

if (/<script\s+src=/i.test(html)) throw new Error("HTML仍包含外部脚本，不能标记为独立文件");
if (/<link\b[^>]*\bhref=["']https?:\/\//i.test(html)) throw new Error("HTML仍包含远程样式或字体");

fs.mkdirSync(path.dirname(outputPath), { recursive: true });
fs.writeFileSync(outputPath, html, "utf8");
console.log(`独立HTML已生成：${outputPath}`);
