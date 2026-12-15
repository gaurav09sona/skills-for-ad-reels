/**
 * qa-motion.mjs —— 中途帧探针：补上 qa-shot.mjs「只截终态」的盲区。
 *
 * 终态截图看不出的问题（实测都踩到过）：
 *   · Flip 在 StrictMode 下静默不播（getState 拿到的已是改完的布局）
 *   · drawSVG 零长度起笔 + round cap 留下的圆点
 *   · 飞行中的元素被祖先 clip-path / overflow 裁掉
 *   · morph 中途拧麻花
 *
 * 做法：每步按动画时长采样 5 个时刻（10% / 30% / 55% / 80% / 终态），
 * 逐帧截图并比较相邻帧的 md5。若某步「中段完全不动」（连续采样点像素全同），
 * 说明该步的动画很可能根本没播 —— 标 ⚠️ 静止 供人工复核。
 *
 * 用法：
 *   node scripts/qa-motion.mjs                    全部章节
 *   node scripts/qa-motion.mjs --chapter=wrap     单章
 *   node scripts/qa-motion.mjs --keep             保留采样 PNG（默认只留可疑步）
 * 前置：dev server 在 PORT（默认 5174）跑着。
 */
import crypto from "crypto";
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
const SAMPLES = [0.10, 0.30, 0.55, 0.80, 1.0];

const args = Object.fromEntries(
  process.argv.slice(2).map((a) => a.replace(/^--/, "").split("=")),
);
const ONLY = args.chapter;
const KEEP = "keep" in args;
const OUTDIR = path.resolve(ROOT, args.out ?? "out/qa-motion");


fs.rmSync(OUTDIR, { recursive: true, force: true });
fs.mkdirSync(OUTDIR, { recursive: true });

const browser = await puppeteer.launch(launchOptions());
const page = await browser.newPage();
await page.setViewport({ width: 2080, height: 1280, deviceScaleFactor: 1 });
await page.goto(URL_BASE, { waitUntil: "networkidle0" });

await syncCursorKey(page);
const chapters = await page.evaluate(() => window.__CHAPTERS_META ?? null);
if (!chapters) { console.error("✗ 页面没暴露 __CHAPTERS_META"); await browser.close(); process.exit(1); }

const md5 = (b) => crypto.createHash("md5").update(b).digest("hex");
const suspects = [];
let checked = 0;

for (let ci = 0; ci < chapters.length; ci++) {
  const ch = chapters[ci];
  if (ONLY && ch.id !== ONLY) continue;

  for (let s = 0; s < ch.steps; s++) {
    await page.evaluate((k, c) => localStorage.setItem(k, JSON.stringify(c)), STORAGE_KEY, { chapter: ci, step: s });
    await page.reload({ waitUntil: "networkidle0" });
    await page.waitForSelector(".stage-frame");
    await page.evaluate(() => document.fonts.ready);

    const maxEnd = await page.evaluate(() => {
      const a = document.getAnimations();
      const cssEnd = !a.length ? 0 : Math.max(...a.map((x) => {
        const t = x.effect.getComputedTiming();
        const d = typeof t.duration === "number" ? t.duration : 0;
        const it = Number.isFinite(t.iterations) ? t.iterations : 1;
        return (t.delay || 0) + d * it;
      }));
      const g = window.gsap ? window.gsap.globalTimeline.duration() * 1000 : 0;
      return Math.max(cssEnd, g);
    });
    if (maxEnd < 200) continue; // 几乎无动画的步，跳过

    await page.evaluate(() => {
      document.getAnimations().forEach((a) => a.pause());
      if (window.gsap) window.gsap.globalTimeline.pause();
    });
    const box = await page.$eval(".stage-frame", (el) => {
      const r = el.getBoundingClientRect();
      return { x: r.x, y: r.y, width: r.width, height: r.height };
    });

    const hashes = [];
    const bufs = [];
    for (const frac of SAMPLES) {
      const ms = maxEnd * frac;
      await page.evaluate((t) => {
        document.getAnimations().forEach((a) => (a.currentTime = t));
        if (window.gsap) window.gsap.globalTimeline.time(t / 1000, true);
        return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      }, ms);
      await new Promise((r) => setTimeout(r, 90));
      const buf = await page.screenshot({ clip: box });
      hashes.push(md5(buf));
      bufs.push(buf);
    }

    checked++;
    const uniq = new Set(hashes).size;
    const tag = `${String(ci + 1).padStart(2, "0")}-${ch.id}_s${s}`;
    // 5 个采样点里独立画面 < 3 个 = 中段基本不动，可疑
    const stalled = uniq < 3;
    if (stalled) suspects.push({ tag, uniq, maxEnd: Math.round(maxEnd) });
    if (stalled || KEEP) {
      bufs.forEach((b, i) =>
        fs.writeFileSync(path.join(OUTDIR, `${tag}_t${Math.round(SAMPLES[i] * 100)}.png`), b));
    }
    console.log(`${tag}: 动画 ${(maxEnd / 1000).toFixed(2)}s, 5 个采样点 ${uniq} 种画面${stalled ? "  ⚠️ 中段疑似静止" : ""}`);
  }
}
await browser.close();

console.log(`\n检查 ${checked} 步。`);
if (suspects.length) {
  console.log(`⚠️ ${suspects.length} 步中段疑似静止（采样图已存 ${OUTDIR}，需人工看）：`);
  suspects.forEach((x) => console.log(`   ${x.tag}  (${x.uniq}/5 种画面, 动画 ${x.maxEnd}ms)`));
} else {
  console.log("✓ 全部步骤在动画中段都有可见变化，未发现静默不播的动画");
}
