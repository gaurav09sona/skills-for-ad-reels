// 字符扰动(scramble):复刻 departuremono.com 封面效果——随机抽取字符短暂替换为
// 其他字形再还原。仅适合等宽字体(字形等宽,替换不引起布局抖动)。
import { useEffect, useState } from "react";

const GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&<>*+=/\\";

interface ScrambleTextProps {
  text: string;
  /** 每隔多少毫秒尝试一次扰动,默认 240 */
  tickMs?: number;
}

export function ScrambleText({ text, tickMs = 240 }: ScrambleTextProps) {
  const [chars, setChars] = useState(text.split(""));

  useEffect(() => {
    setChars(text.split(""));
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    // 进行中的扰动:字符下标 → 替换字形与还原时刻
    const active = new Map<number, { glyph: string; until: number }>();
    const id = setInterval(() => {
      const now = Date.now();
      let changed = false;
      for (const [i, g] of active) {
        if (g.until <= now) {
          active.delete(i);
          changed = true;
        }
      }
      // 约一半的概率新增 1 个扰动,小概率同时扰动 2 个
      if (Math.random() < 0.55) {
        const pool = text
          .split("")
          .map((c, i) => (/\S/.test(c) ? i : -1))
          .filter((i) => i >= 0 && !active.has(i));
        const n = Math.random() < 0.3 ? 2 : 1;
        for (let k = 0; k < n && pool.length > 0; k++) {
          const i = pool.splice(Math.floor(Math.random() * pool.length), 1)[0];
          active.set(i, {
            glyph: GLYPHS[Math.floor(Math.random() * GLYPHS.length)],
            until: now + 120 + Math.random() * 700,
          });
          changed = true;
        }
      }
      if (changed) setChars(text.split("").map((c, i) => active.get(i)?.glyph ?? c));
    }, tickMs);
    return () => clearInterval(id);
  }, [text, tickMs]);

  // aria-label 固定为原文,动画部分对读屏隐藏,避免读出乱码
  return (
    <span role="text" aria-label={text}>
      <span aria-hidden="true">{chars.join("")}</span>
    </span>
  );
}
