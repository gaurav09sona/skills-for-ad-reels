import type { ChapterDef } from "../registry/types";

/**
 * Subtitle —— 舞台底部字幕带。
 *
 * ## 为什么这么简单
 *
 * 口播视频要做字幕通常得先拿到**字级时间轴**（TTS 返回时间戳，或 whisper 强制对齐）。
 * 这里一律不需要 —— 本项目的结构天生是「**一步 = 一句话 = 一个 mp3**」，
 * 所以某一步的字幕就是该步的 narration，在这一步的整个时长里显示。
 * 零对齐、零 ASR、零额外依赖。
 *
 * ## 它同时服务两个出口
 *
 * 字幕画在**舞台内**（跟着 stage 一起缩放），所以：
 * - 点击浏览的网页版直接就有字幕
 * - `scripts/render-video.mjs` 逐帧截的是舞台，字幕自动进成片，不需要任何额外处理
 *
 * ## 🔴 构图契约
 *
 * 舞台底部 `--stage-safe-bottom`（默认 132px）是**字幕带**，
 * 章节内容不得侵入。见 `references/CHAPTER-CRAFT.md` 的构图硬规则。
 * 老项目若已经把内容排到了底部，就别全局开字幕 —— 逐章确认或整体关掉。
 */

/** 字幕不显示标点 —— 逐字/整句字幕里标点是噪声，只保留文字本身 */
const PUNCT = /[。，、；：！？…—·「」『』《》（）()【】\[\],.;:!?]/g;

export function stripPunct(text: string): string {
  return text.replace(PUNCT, " ").replace(/\s+/g, " ").trim();
}

interface Props {
  chapter: ChapterDef;
  step: number;
  /** 全局开关；false 时整块不渲染 */
  enabled?: boolean;
}

export function Subtitle({ chapter, step, enabled = true }: Props) {
  // 三级关闭：全局 → 单章（chapter.subtitles === false）→ 单步（narration 为空串）
  if (!enabled || chapter.subtitles === false) return null;

  const raw = chapter.narrations[step] ?? "";
  if (!raw.trim()) return null;

  return (
    <div className="subtitle" aria-live="polite">
      <span className="subtitle-text">{stripPunct(raw)}</span>
    </div>
  );
}
