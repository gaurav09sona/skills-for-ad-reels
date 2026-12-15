/**
 * GSAP 统一入口 —— 章节一律从这里 import，不要各自 registerPlugin。
 *
 * 两件事：
 * 1. 插件集中注册（GSAP 3.13 起全部免费，含 SplitText / MorphSVG / DrawSVG）
 * 2. 把 gsap 挂到 window —— 逐帧渲染器 / 质检脚本靠 window.gsap.globalTimeline
 *    做 pause + time(t) 定格。GSAP 不在 document.getAnimations() 里，
 *    不挂上去画面就不可复现。
 */
import gsap from "gsap";
import { useGSAP } from "@gsap/react";
import { DrawSVGPlugin } from "gsap/DrawSVGPlugin";
import { Flip } from "gsap/Flip";
import { MorphSVGPlugin } from "gsap/MorphSVGPlugin";
import { SplitText } from "gsap/SplitText";
import { CustomEase } from "gsap/CustomEase";

gsap.registerPlugin(useGSAP, DrawSVGPlugin, Flip, MorphSVGPlugin, SplitText, CustomEase);

if (typeof window !== "undefined") {
  (window as unknown as Record<string, unknown>).gsap = gsap;
}

export { gsap, useGSAP, DrawSVGPlugin, Flip, MorphSVGPlugin, SplitText, CustomEase };
