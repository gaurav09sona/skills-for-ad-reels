import type { ComponentType } from "react";

export interface ChapterStepProps {
  step: number; // 0..(narrations.length - 1)
}

/**
 * One narration entry — the spoken text for that step.
 *
 * Empty string ("") means "no audio for this step" (e.g. silent transition
 * shot). Auto mode falls back to a short estimate when audio is missing or
 * the text is empty.
 */
export type Narration = string;

export interface ChapterDef {
  id: string;
  title: string;
  /**
   * Per-step narration text. **Length === total steps in this chapter.**
   * This is the single source of truth for step count and audio synthesis.
   */
  narrations: Narration[];
  Component: ComponentType<ChapterStepProps>;
  /**
   * 这一章要不要字幕。省略 = 跟随全局开关（默认开）。
   * 设成 false 用于「这一章的构图占满了底部、放不下字幕」的情况。
   * 单步不要字幕：把该步的 narration 写成空串即可（本来就代表这一步无音频）。
   */
  subtitles?: boolean;
}
