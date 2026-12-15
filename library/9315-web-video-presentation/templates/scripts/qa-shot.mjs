/**
 * qa-shot.mjs — 章节质检截图：把每一步定格在「动画播完」的终态截 1920×1080。
 *
 * 复用 render-video.mjs 的确定性手法：视口 2080×1280 时舞台 1:1，
 * 暂停全部动画后把 currentTime seek 到该步最大 end time，再截图。
 * 同时回报每步的真实动画时长 vs 真实音频时长（超时 = 会被截断）。
 *
 * 用法：
 *   node scripts/qa-shot.mjs                     全部已注册章节
 *   node scripts/qa-shot.mjs --chapter=<id>      单章
 *   node scripts/qa-shot.mjs --out=out/qa        指定输出目录
 * 前置：dev server 在 PORT（默认 5174）跑着。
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

const args = Object.fromEntries(
  process.argv.slice(2).map((a) => a.replace(/^--/, "").split("=")),
);
const ONLY = args.chapter;
const OUTDIR = path.resolve(ROOT, args.out ?? "out/qa");


function audioDur(file) {
  if (!fs.existsSync(file)) return null;
  return Number(
    execFileSync("ffprobe", [
      "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", file,
    ]).toString().trim(),
  );
}

fs.mkdirSync(OUTDIR, { recursive: true });

const browser = await puppeteer.launch(launchOptions());
const page = await browser.newPage();
await page.setViewport({ width: 2080, height: 1280, deviceScaleFactor: 1 });

// 先读注册表拿章节清单
await page.goto(URL_BASE, { waitUntil: "networkidle0" });
await syncCursorKey(page);
const chapters = await page.evaluate(() => window.__CHAPTERS_META ?? null);
if (!chapters) {
  console.error("✗ 页面没暴露 window.__CHAPTERS_META，请确认 App.tsx 已挂载");
  await browser.close();
  process.exit(1);
}

const report = [];
for (let ci = 0; ci < chapters.length; ci++) {
  const ch = chapters[ci];
  if (ONLY && ch.id !== ONLY) continue;
  for (let s = 0; s < ch.steps; s++) {
    await page.evaluate(
      (key, cur) => localStorage.setItem(key, JSON.stringify(cur)),
      STORAGE_KEY,
      { chapter: ci, step: s },
    );
    await page.reload({ waitUntil: "networkidle0" });
    await page.waitForSelector(".stage-frame");
    await page.evaluate(() => document.fonts.ready);

    // 双轨测时长：CSS/WAAPI + GSAP globalTimeline
    const maxEnd = await page.evaluate(() => {
      const a = document.getAnimations();
      const cssEnd = !a.length ? 0 : Math.max(
        ...a.map((x) => {
          const t = x.effect.getComputedTiming();
          const d = typeof t.duration === "number" ? t.duration : 0;
          const it = Number.isFinite(t.iterations) ? t.iterations : 1;
          return (t.delay || 0) + d * it;
        }),
      );
      const gsapEnd = window.gsap ? window.gsap.globalTimeline.duration() * 1000 : 0;
      return Math.max(cssEnd, gsapEnd);
    });
    // 定格到终态（两条轨都要 seek）
    await page.evaluate((ms) => {
      document.getAnimations().forEach((a) => {
        a.pause();
        a.currentTime = ms + 50;
      });
      if (window.gsap) {
        window.gsap.globalTimeline.pause();
        window.gsap.globalTimeline.time((ms + 50) / 1000, true);
      }
      return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    }, maxEnd);
    await new Promise((r) => setTimeout(r, 120));

    const box = await page.$eval(".stage-frame", (el) => {
      const r = el.getBoundingClientRect();
      return { x: r.x, y: r.y, width: r.width, height: r.height };
    });
    const file = path.join(OUTDIR, `${String(ci + 1).padStart(2, "0")}-${ch.id}_s${s}.png`);
    await page.screenshot({ path: file, clip: box });

    const aud = audioDur(path.join(ROOT, "public/audio", ch.id, `${s + 1}.mp3`));
    const over = aud != null && maxEnd > aud * 1000 + 50;
    report.push({ ch: ch.id, s, animMs: Math.round(maxEnd), audMs: aud ? Math.round(aud * 1000) : null, over });
    console.log(
      `${ch.id} s${s}: 动画 ${(maxEnd / 1000).toFixed(2)}s / 音频 ${aud ? aud.toFixed(2) : "?"}s${over ? "  ⚠️ 超时" : ""}`,
    );
  }
}
await browser.close();

const overs = report.filter((r) => r.over);
console.log(`\n截图 ${report.length} 张 → ${OUTDIR}`);
if (overs.length) {
  console.log(`⚠️ ${overs.length} 步动画超过音频时长（渲染时会被截断）：`);
  overs.forEach((o) => console.log(`   ${o.ch} s${o.s}: ${o.animMs}ms > ${o.audMs}ms`));
} else {
  console.log("✓ 全部步骤动画时长 ≤ 音频时长");
}
