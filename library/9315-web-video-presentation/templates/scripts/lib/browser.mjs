/**
 * browser.mjs —— puppeteer-core 与 Chrome 可执行文件的跨平台解析。
 *
 * 原版把这两件事写死成了作者本机的路径：
 *   createRequire("/Users/libin/hf-video-kit/package.json")   ← 借别人项目的 node_modules
 *   ~/.cache/puppeteer/chrome/<ver>/chrome-mac-arm64/...      ← 只认 macOS ARM
 * 换一台机器（或换个架构）就直接崩，且报错完全指不到真正原因。
 *
 * 这里改成：
 *   · puppeteer-core 走正常 import（脚手架已把它装进本项目 devDependencies）
 *   · Chrome 按「环境变量 → puppeteer 缓存(全平台) → 系统安装位置」逐级探测
 *   · 找不到时抛一条能照着做的错误，而不是 undefined 传给 puppeteer.launch
 */
import fs from "fs";
import os from "os";
import path from "path";

export { default as puppeteer } from "puppeteer-core";

/** puppeteer browsers install 的产物目录名 → 目录内的可执行文件相对路径 */
const CACHE_LAYOUTS = [
  ["chrome-mac-arm64", "Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"],
  ["chrome-mac-x64", "Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"],
  ["chrome-linux64", "chrome"],
  ["chrome-win64", "chrome.exe"],
  ["chrome-win32", "chrome.exe"],
];

/** 系统里已安装的 Chrome / Chromium / Edge —— 没跑过 puppeteer install 时的兜底 */
function systemCandidates() {
  const home = os.homedir();
  if (process.platform === "darwin") {
    return [
      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
      `${home}/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`,
      "/Applications/Chromium.app/Contents/MacOS/Chromium",
      "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ];
  }
  if (process.platform === "win32") {
    const pf = process.env["PROGRAMFILES"] ?? "C:\\Program Files";
    const pf86 = process.env["PROGRAMFILES(X86)"] ?? "C:\\Program Files (x86)";
    return [
      `${pf}\\Google\\Chrome\\Application\\chrome.exe`,
      `${pf86}\\Google\\Chrome\\Application\\chrome.exe`,
      `${pf}\\Microsoft\\Edge\\Application\\msedge.exe`,
    ];
  }
  return [
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/snap/bin/chromium",
  ];
}

function fromPuppeteerCache() {
  const roots = [
    process.env.PUPPETEER_CACHE_DIR,
    path.join(os.homedir(), ".cache", "puppeteer"),
  ].filter(Boolean);

  for (const root of roots) {
    const chromeDir = path.join(root, "chrome");
    if (!fs.existsSync(chromeDir)) continue;
    // 版本目录可能有多个，取字典序最后一个（≈ 最新）
    const versions = fs.readdirSync(chromeDir).sort();
    for (const v of versions.reverse()) {
      for (const [dir, exe] of CACHE_LAYOUTS) {
        const p = path.join(chromeDir, v, dir, exe);
        if (fs.existsSync(p)) return p;
      }
    }
  }
  return null;
}

/**
 * 解析出一个可用的 Chrome 可执行文件路径。
 * 优先级：PUPPETEER_EXECUTABLE_PATH → puppeteer 缓存 → 系统安装。
 */
export function resolveChrome() {
  const explicit = process.env.PUPPETEER_EXECUTABLE_PATH;
  if (explicit) {
    if (!fs.existsSync(explicit)) {
      throw new Error(
        `PUPPETEER_EXECUTABLE_PATH 指向的文件不存在：${explicit}`,
      );
    }
    return explicit;
  }

  const cached = fromPuppeteerCache();
  if (cached) return cached;

  const sys = systemCandidates().find((p) => fs.existsSync(p));
  if (sys) return sys;

  throw new Error(
    [
      "找不到可用的 Chrome。三选一：",
      "  1) npx puppeteer browsers install chrome     （推荐，装到 ~/.cache/puppeteer）",
      "  2) 装一个系统 Chrome，本脚本会自动探测常见位置",
      "  3) 手动指路：PUPPETEER_EXECUTABLE_PATH=/path/to/chrome node scripts/<脚本>.mjs",
    ].join("\n"),
  );
}

/**
 * 全脚本统一的 launch 参数。
 *
 * 🔴 那串 --run-all-compositor-stages-before-draw 之类的开关不是抄来的：
 *    动画被 pause + seek 之后，合成层可能不重新栅格化，导致整块内容在截图里
 *    凭空消失（实测约 1/3 概率）。这些参数强制每帧走完全部合成阶段。
 *    别删。
 */
export function launchOptions(extraArgs = []) {
  return {
    executablePath: resolveChrome(),
    headless: true,
    // 连跑 80+ step 时单次 evaluate 偶发超过默认 180s（字体 / SplitText 冷启动）
    protocolTimeout: 600_000,
    args: [
      "--force-device-scale-factor=1",
      "--hide-scrollbars",
      "--mute-audio",
      "--disable-gpu",
      "--disable-partial-raster",
      "--disable-checker-imaging",
      "--run-all-compositor-stages-before-draw",
      "--disable-new-content-rendering-timeout",
      ...extraArgs,
    ],
  };
}
