import dialogueData from "../assets/dialogue.json";
import storyboardData from "../assets/storyboard.json";

export type Segment = {
  idx: number;
  start: number;
  end: number;
  speaker_id: string;
  text_zh: string;
  text_en?: string;
};

// Sub-cut: scene-internal focus changes (zoom/highlight/insert) at relative seconds
export type SubCut = { at: number; kind?: "zoom" | "flash" | "reaction"; emoji?: string };
export type SfxCue = { at: number; name: "whoosh" | "ding" | "pop"; volume?: number };

// Common props shared across scenes
type Base = {
  start: number;
  end: number;
  chapter: string;
  cuts?: SubCut[];
  sfx?: SfxCue[];
  accent?: string;
};

export type Scene = Base & (
  // existing
  | { template: "title"; props: { title: string; subtitle: string; eyebrow?: string } }
  | { template: "bullets"; props: { title: string; items: Array<{ label: string; color: string; icon?: string }> } }
  | { template: "quote_highlight"; props: { highlight: string; sub: string } }
  | { template: "speaker_card"; props: { photo: string | null; name: string; role: string; tags: string[] } }
  | { template: "question"; props: { question: string; hint: string; keywords?: string[] } }
  | { template: "chat"; props: { title: string; messages: Array<{ who: "user" | "ai"; aiName?: string; text: string }> } }
  | { template: "timeline"; props: { title: string; items: Array<{ label: string; sub: string; color: string; icon?: string }> } }
  | { template: "bigquote"; props: { text: string; author: string; keywords?: string[] } }
  | { template: "code"; props: { title: string; filename: string; lines: Array<{ text: string; type?: "kw" | "str" | "cm" | "" }> } }
  // NEW v1.2
  | { template: "hook"; props: { punch: string; sub: string; flashes?: string[]; keywords?: string[]; bg_video?: string } }
  | { template: "logo_flash"; props: { title: string; logos: string[] } }
  | { template: "counter"; props: { title: string; value: number; suffix?: string; unit?: string; caption?: string } }
  | { template: "progress_bars"; props: { title: string; bars: Array<{ label: string; pct: number; color: string }> } }
  | { template: "donut"; props: { title: string; slices: Array<{ label: string; pct: number; color: string }> } }
  | { template: "arrow_flow"; props: { title: string; nodes: Array<{ label: string; emoji?: string; color: string }> } }
  | { template: "cta"; props: { title: string; lines: string[]; handles?: Array<{ label: string; value: string }> } }
  | { template: "reaction"; props: { emoji: string; caption: string } }
);

// Per-segment optional keyword tags (storyboard.json may add this)
export type KeywordMap = Record<number, string[]>;

export const SEGMENTS = dialogueData.segments as Segment[];
export const STORYBOARD = storyboardData.scenes as Scene[];
export const META = (storyboardData as any).meta || {};
export const KEYWORDS: KeywordMap = (storyboardData as any).keywords || {};

const lastSegEnd = SEGMENTS.length ? Math.max(...SEGMENTS.map(s => s.end)) : 0;
const lastSceneEnd = STORYBOARD.length ? Math.max(...STORYBOARD.map(s => Math.min(s.end, 9999))) : 0;
export const DURATION_SEC = Math.ceil(Math.max(
  dialogueData.end_sec - dialogueData.start_sec,
  lastSegEnd,
  lastSceneEnd > 9000 ? lastSegEnd : lastSceneEnd
));
export const FPS = 30;

// Preset → aspect mapping
export const PRESET_DIMS: Record<string, [number, number]> = {
  "youtube": [1920, 1080],
  "16:9": [1920, 1080],
  "tiktok": [1080, 1920],
  "shorts": [1080, 1920],
  "9:16": [1080, 1920],
  "square": [1080, 1080],
  "1:1": [1080, 1080],
};

export const getActive = (t: number): Segment | null => {
  for (const s of SEGMENTS) if (t >= s.start && t < s.end) return s;
  return null;
};

export const getScene = (t: number): Scene | null => {
  for (const s of STORYBOARD) if (t >= s.start && t < s.end) return s;
  return null;
};

// Scenes where the bottom caption duplicates the central text
export const SCENES_HIDING_CAPTION = new Set([
  "bigquote", "quote_highlight", "title", "question", "hook", "reaction", "cta"
]);

// Theme palette by chapter (rotates if not overridden)
const PALETTE = ["#a855f7", "#3b82f6", "#10b981", "#f59e0b", "#ec4899", "#22d3ee", "#ef4444"];
export const accentFor = (scene: Scene, idx: number) => scene.accent || PALETTE[idx % PALETTE.length];
