#!/usr/bin/env node
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = fs.mkdtempSync(path.join(os.tmpdir(), "nik-auto-animation-bundle-"));
const input = path.join(root, "input.html");
const output = path.join(root, "output.html");
const helper = path.join(root, "helper.js");
const bundler = fileURLToPath(new URL("./bundle-html.mjs", import.meta.url));

try {
  fs.writeFileSync(helper, "window.__LOCAL_HELPER__ = true;\n", "utf8");
  fs.writeFileSync(input, `<!doctype html>
<html><head>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap" rel="stylesheet">
</head><body>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/echarts@6/dist/echarts.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
<script src="helper.js"></script>
</body></html>`, "utf8");

  const result = spawnSync(process.execPath, [bundler, input, output], {
    encoding: "utf8",
    windowsHide: true
  });
  if (result.status !== 0) throw new Error(result.stderr || result.stdout);

  const html = fs.readFileSync(output, "utf8");
  const checks = [
    [!/<script\s+src=/i.test(html), "仍有外部脚本"],
    [!/<link\b[^>]*href=["']https?:\/\//i.test(html), "仍有远程字体"],
    [/\bgsap\b/.test(html), "GSAP 未内联"],
    [/\becharts\b/.test(html), "ECharts 未内联"],
    [/\bChart\b/.test(html), "Chart.js 未内联"],
    [/__LOCAL_HELPER__/.test(html), "本地助手未内联"]
  ];
  const failed = checks.filter(([passed]) => !passed).map(([, message]) => message);
  if (failed.length) throw new Error(failed.join("；"));

  console.log("离线打包测试通过：GSAP、ECharts、Chart.js、本地助手和远程字体清理");
} finally {
  fs.rmSync(root, { recursive: true, force: true });
}
