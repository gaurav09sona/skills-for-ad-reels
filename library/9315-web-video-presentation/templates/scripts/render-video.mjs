/**
 * render-video.mjs — 逐帧确定性渲染：把整片（或单章）渲成 1920×1080 mp4。
 *
 * 原理：视口 2080×1280 时 useStageScale 恰好 = 1（舞台原生 1:1）；
 * 每步 reload 后暂停全部动画，逐帧 seek 后截图，帧率恒定、与实时性能无关。
 *
 * ⚠️ 双轨 seek：CSS/WAAPI 动画走 document.getAnimations()，
 *    GSAP 动画**不在**这个注册表里，必须另外走 gsap.globalTimeline
 *    的 pause() + time(t, true)。只 seek 一条轨会让另一条停在墙钟位置，
 *    画面错位且不可复现（实测差值可达上百 px）。
 *
 * 音频轨按
 * "每步 mp3 + 200ms 尾距"拼接（与 Auto 模式推进节奏一致），ffmpeg 合成。
 *
 * 渲染前会核对每步真实动画时长 vs 真实合成音频时长——超时的会在结尾
 * 打印警告清单（不阻断渲染，但提示哪些 step 动画被截断了）。
 *
 * 用法：
 *   node scripts/render-video.mjs                       渲染全部 15 章成一条完整视频
 *   node scripts/render-video.mjs --chapter=<id>          只渲染某一章
 *   node scripts/render-video.mjs --fps=30 --out=out/full.mp4
 *   node scripts/render-video.mjs --resume               中途挂了，接着上次渲
 * 前置：dev server 已在 PORT（默认 5174）跑着；public/audio/ 已合成。
 */
import { execFileSync } from "child_process";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

import { puppeteer, launchOptions } from "./lib/browser.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const PORT = process.env.PORT ?? "5174";
const URL_BASE = `http://localhost:${PORT}/`;
/**
 * 光标 key 从页面读，不硬编码 —— App.tsx 把 useStepper 的 STORAGE_KEY 挂在
 * window.__CURSOR_KEY 上。曾经脚本里硬编码 v6、模板里是 v4，结果本脚本
 * **静默**地只在第 1 章第 0 步打转（质检"全绿"、渲出来整片是同一屏重复）。
 * 拿不到就退回默认值，并明确告警，不再无声出错。
 */
let STORAGE_KEY = "presentation-cursor-v6";
async function syncCursorKey(page) {
  const k = await page.evaluate(() => window.__CURSOR_KEY ?? null);
  if (k) {
    STORAGE_KEY = k;
  } else {
    console.warn(
      "⚠️ 页面没暴露 window.__CURSOR_KEY，退回默认 " + STORAGE_KEY +
      "。若与 src/hooks/useStepper.ts 里的不一致，本脚本会只截第 1 章第 0 步。",
    );
  }
}
const TRAIL_MS = 200; // 与 useAudioPlayer trailMs 一致
const TAIL_HOLD_MS = 1000; // 每章最后一步的终态停留（仅整片末尾用更长）
const FINAL_HOLD_MS = 1500;


const args = Object.fromEntries(
  process.argv.slice(2).map((a) => a.replace(/^--/, "").split("=")),
);
const FPS = Number(args.fps ?? 30);
const ONLY_CHAPTER = args.chapter; // undefined = 全片
const OUT = path.resolve(
  ROOT,
  args.out ?? (ONLY_CHAPTER ? `out/${ONLY_CHAPTER}.mp4` : "out/full.mp4"),
);


function audioDurationSec(file) {
  return Number(
    execFileSync("ffprobe", [
      "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", file,
    ]).toString().trim(),
  );
}

/**
 * 章节顺序不写死 —— 开一个临时页从 window.__CHAPTERS_META 读，
 * 它由 App.tsx 按 src/registry/chapters.ts 挂出来，是唯一真相源。
 * （原版把作者自己那部片子的 15 个章节 id 硬编码在这里，换个项目就错。）
 */
async function readChapterOrder() {
  const b = await puppeteer.launch(launchOptions());
  try {
    const pg = await b.newPage();
    await pg.goto(URL_BASE, { waitUntil: "networkidle0" });
    await syncCursorKey(pg);
    const meta = await pg.evaluate(() => window.__CHAPTERS_META ?? null);
    if (!meta) {
      throw new Error(
        "页面没暴露 window.__CHAPTERS_META —— 确认 dev server 起着，且 App.tsx 未被改动",
      );
    }
    return meta.map((c) => c.id);
  } finally {
    await b.close();
  }
}

const chapterIds = ONLY_CHAPTER ? [ONLY_CHAPTER] : await readChapterOrder();

// ── 构建全局 step 序列 ──
const steps = [];
chapterIds.forEach((chapterId, chapterIndex) => {
  const audioDir = path.join(ROOT, "public/audio", chapterId);
  const mp3s = fs
    .readdirSync(audioDir)
    .filter((f) => f.endsWith(".mp3"))
    .sort((a, b) => parseInt(a) - parseInt(b))
    .map((f) => path.join(audioDir, f));

  const isLastChapter = chapterIndex === chapterIds.length - 1;
  mp3s.forEach((mp3, localStep) => {
    const isLastStepInChapter = localStep === mp3s.length - 1;
    const isVeryLastStep = isLastChapter && isLastStepInChapter;
    const audio = audioDurationSec(mp3);
    const extraHold = isVeryLastStep
      ? FINAL_HOLD_MS
      : isLastStepInChapter
        ? TAIL_HOLD_MS
        : 0;
    steps.push({
      chapterId,
      chapterIndex,
      localStep,
      mp3,
      audioSec: audio,
      durMs: audio * 1000 + TRAIL_MS + extraHold,
      padSec: TRAIL_MS / 1000 + extraHold / 1000,
    });
  });
});

console.log(
  `${ONLY_CHAPTER ? `单章 ${ONLY_CHAPTER}` : "全片 15 章"}: ${steps.length} 步, fps=${FPS}`,
);

const framesDir = path.join(ROOT, "out/frames");

/**
 * --resume：整片渲染动辄一两个小时，中途挂掉（浏览器被资源饿死、机器休眠、
 * 手滑 Ctrl-C）不该从头再来。带上这个参数时保留 out/frames，已经存在的帧
 * 直接跳过，只补没渲的那些。
 *
 * 🔴 保险起见丢弃末尾 RESUME_DROP 帧 —— 进程被杀时最后一张 png 可能是写了
 *    一半的，肉眼看不出来，但会在成片里闪一下。
 */
const RESUME = "resume" in args;
const RESUME_DROP = 5;

if (!RESUME) {
  fs.rmSync(framesDir, { recursive: true, force: true });
}
fs.mkdirSync(framesDir, { recursive: true });
fs.mkdirSync(path.dirname(OUT), { recursive: true });

let resumeFrom = 0;
if (RESUME) {
  const existing = fs
    .readdirSync(framesDir)
    .filter((f) => /^f\d{6}\.png$/.test(f))
    .sort();
  if (existing.length) {
    for (const f of existing.slice(-RESUME_DROP)) {
      fs.rmSync(path.join(framesDir, f), { force: true });
    }
    resumeFrom = Math.max(0, existing.length - RESUME_DROP);
    console.log(
      `↻ resume：已有 ${existing.length} 帧，丢弃末尾 ${RESUME_DROP} 帧，` +
        `从 f${String(resumeFrom).padStart(6, "0")} 接着渲`,
    );
  }
}

const browser = await puppeteer.launch(launchOptions());
const page = await browser.newPage();
await page.setViewport({ width: 2080, height: 1280, deviceScaleFactor: 1 });

let frameNo = 0;
const overruns = [];
let lastChapterLogged = null;

for (const s of steps) {
  if (s.chapterId !== lastChapterLogged) {
    console.log(`\n▸ ${s.chapterId}`);
    lastChapterLogged = s.chapterId;
  }

  await page.goto(URL_BASE, { waitUntil: "networkidle0" });
  await page.evaluate(
    (key, cursor) => localStorage.setItem(key, JSON.stringify(cursor)),
    STORAGE_KEY,
    { chapter: s.chapterIndex, step: s.localStep },
  );
  await page.reload({ waitUntil: "networkidle0" });
  await page.waitForSelector(".stage-frame");
  await page.evaluate(() => document.fonts.ready);

  // 动画时长核对（截断前先测量真实最大 end time）
  // 双轨：WAAPI/CSS 动画走 getAnimations()，GSAP 走 globalTimeline.duration()
  const maxEndMs = await page.evaluate(() => {
    const anims = document.getAnimations();
    const cssEnd = anims.length === 0 ? 0 : Math.max(
      ...anims.map((a) => {
        const t = a.effect.getComputedTiming();
        const dur = typeof t.duration === "number" ? t.duration : 0;
        const iter = typeof t.iterations === "number" && isFinite(t.iterations) ? t.iterations : 1;
        return (t.delay || 0) + dur * iter;
      }),
    );
    const gsapEnd = window.gsap ? window.gsap.globalTimeline.duration() * 1000 : 0;
    return Math.max(cssEnd, gsapEnd);
  });
  const audioMs = s.audioSec * 1000;
  if (maxEndMs > audioMs + 50) {
    overruns.push({
      chapter: s.chapterId,
      step: s.localStep,
      animMs: Math.round(maxEndMs),
      audioMs: Math.round(audioMs),
      overBy: Math.round(maxEndMs - audioMs),
    });
  }

  // 冻结所有动画（双轨）
  await page.evaluate(() => {
    document.getAnimations().forEach((a) => a.pause());
    if (window.gsap) window.gsap.globalTimeline.pause();
  });

  const box = await page.$eval(".stage-frame", (el) => {
    const r = el.getBoundingClientRect();
    return { x: r.x, y: r.y, width: r.width, height: r.height };
  });
  if (Math.round(box.width) !== 1920) {
    console.warn(`⚠️ stage 宽度 ${box.width}，非 1:1`);
  }

  // 新 step 首帧额外稳定等待：reload 后的第一次真实合成有时比后续帧慢，
  // 单靠 2×rAF + 25ms 不够（实测偶发 1 帧级暗帧），这里多等一轮。
  await new Promise((r) => setTimeout(r, 120));

  const total = Math.round((s.durMs / 1000) * FPS);
  for (let i = 0; i < total; i++) {
    if (frameNo < resumeFrom) {
      frameNo++;
      continue;
    }
    const t = (i / FPS) * 1000;
    await page.evaluate((ms) => {
      document.getAnimations().forEach((a) => (a.currentTime = ms));
      // GSAP 不在 getAnimations() 里，必须单独 seek（秒；第二参 suppressEvents）
      if (window.gsap) window.gsap.globalTimeline.time(ms / 1000, true);
      return new Promise((r) =>
        requestAnimationFrame(() => requestAnimationFrame(r)),
      );
    }, t);
    await new Promise((r) => setTimeout(r, 40)); // 光栅化缓冲
    await page.screenshot({
      path: path.join(framesDir, `f${String(frameNo).padStart(6, "0")}.png`),
      clip: box,
    });
    frameNo++;
  }
  const overrunTag = maxEndMs > audioMs + 50 ? ` ⚠️ 动画超时 ${Math.round(maxEndMs - audioMs)}ms` : "";
  console.log(`  step ${s.localStep}: ${total} 帧 (音频 ${s.audioSec.toFixed(2)}s / 动画 ${(maxEndMs/1000).toFixed(2)}s)${overrunTag}`);
}
await browser.close();

// ── 音频轨：每段 mp3 + 尾距 pad，顺序 concat ──
const filterParts = steps
  .map((s, i) => `[${i}]apad=pad_dur=${s.padSec}[a${i}]`)
  .join(";");
const concatInputs = steps.map((_, i) => `[a${i}]`).join("");
const audioOut = path.join(ROOT, "out/audio.m4a");
execFileSync("ffmpeg", [
  "-y",
  ...steps.flatMap((s) => ["-i", s.mp3]),
  "-filter_complex",
  `${filterParts};${concatInputs}concat=n=${steps.length}:v=0:a=1[a]`,
  "-map", "[a]", "-c:a", "aac", "-b:a", "192k", audioOut,
], { stdio: "ignore" });

// ── 合成视频 ──
execFileSync("ffmpeg", [
  "-y",
  "-framerate", String(FPS),
  "-i", path.join(framesDir, "f%06d.png"),
  "-i", audioOut,
  "-c:v", "libx264", "-preset", "medium", "-crf", "18",
  "-pix_fmt", "yuv420p",
  "-c:a", "aac", "-b:a", "192k",
  "-shortest",
  OUT,
], { stdio: "ignore" });

const dur = audioDurationSec(OUT);
console.log(`\n✓ 成片: ${OUT} (${dur.toFixed(1)}s, ${frameNo} 帧)`);

if (overruns.length > 0) {
  console.log(`\n⚠️ ${overruns.length} 个 step 动画时长超过真实音频时长（会被截断）：`);
  overruns.forEach((o) =>
    console.log(`  ${o.chapter} step${o.step}: 动画${o.animMs}ms > 音频${o.audioMs}ms，超${o.overBy}ms`),
  );
} else {
  console.log(`\n✓ 全部 step 动画时长 ≤ 真实音频时长，无截断`);
}
