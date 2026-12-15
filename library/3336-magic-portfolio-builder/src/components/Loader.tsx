"use client";

import React, { useEffect, useRef, useState } from "react";

export default function Loader() {
  const [visible, setVisible] = useState(true);
  const [progress, setProgress] = useState(6);
  const [finished, setFinished] = useState(false);
  const intervalRef = useRef<number | null>(null);
  const timeoutRef = useRef<number | null>(null);

  useEffect(() => {
    const step = () => {
      setProgress((p) => {
        if (p >= 98 || finished) return p;
        // advance a bit, random to feel organic
        const delta = Math.random() * 6 + 1;
        return Math.min(98, Math.round((p + delta) * 10) / 10);
      });
    };

    intervalRef.current = window.setInterval(step, 180);

    const onLoad = () => {
      setFinished(true);
      setProgress(100);
      // leave a small delay to let the bar reach 100 and animate
      timeoutRef.current = window.setTimeout(() => setVisible(false), 700);
    };

    if (document.readyState === "complete") {
      onLoad();
    } else {
      window.addEventListener("load", onLoad);
      // safety fallback
      timeoutRef.current = window.setTimeout(onLoad, 4000);
    }

    return () => {
      window.removeEventListener("load", onLoad);
      if (intervalRef.current) window.clearInterval(intervalRef.current);
      if (timeoutRef.current) window.clearTimeout(timeoutRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (!visible) return null;

  return (
    <div
      aria-hidden={!visible}
      className={`fixed inset-0 z-[9999] flex items-center justify-center bg-white/95 dark:bg-zinc-900/95 backdrop-blur-sm transition-opacity duration-700 ${
        finished ? "opacity-0 pointer-events-none" : "opacity-100"
      }`}
    >
      <div className="max-w-2xl w-full px-6">
        <div className="rounded-2xl bg-gradient-to-br from-white/90 to-white/70 dark:from-zinc-900/90 dark:to-zinc-900/75 p-8 shadow-2xl border border-zinc-100/60 dark:border-zinc-800/40 transform-gpu animate-float">
          <style jsx>{`\n            @keyframes shimmer-slide { from { transform: translateX(-50%);} to { transform: translateX(150%);} }\n            @keyframes float { 0% { transform: translateY(0);} 50% { transform: translateY(-6px);} 100% { transform: translateY(0);} }\n            .animate-float { animation: float 4s ease-in-out infinite; }\n          `}</style>

          <div className="mb-6 text-center">
            <div className="text-lg font-semibold text-zinc-800 dark:text-zinc-100">portfolio is loading</div>
            <div className="text-sm text-zinc-500 mt-1">Preparing the site — please wait</div>
          </div>

          {/* Circular progress */}
          <div className="flex items-center justify-center">
            <CircularProgress progress={progress} />
          </div>

          <div className="mt-6 text-sm text-zinc-500 dark:text-zinc-400 flex items-center gap-3 justify-center">
            <div className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
            <div>Loading assets</div>
            <div className="ml-auto hidden sm:block text-xs text-zinc-400">Sit tight — this is quick</div>
          </div>
        </div>
      </div>
    </div>
  );
}

function CircularProgress({ progress }: { progress: number }) {
  const [displayed, setDisplayed] = useState(progress);
  const rafRef = useRef<number | null>(null);

  useEffect(() => {
    // animate the number smoothly toward target progress
    const step = () => {
      setDisplayed((prev) => {
        const target = progress;
        if (Math.abs(target - prev) < 0.5) return target;
        const delta = Math.max(0.5, (target - prev) * 0.18);
        return Math.round((prev + delta) * 10) / 10;
      });
      rafRef.current = requestAnimationFrame(step);
    };
    rafRef.current = requestAnimationFrame(step);
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [progress]);

  const size = 140;
  const stroke = 12;
  const radius = (size - stroke) / 2;
  const circ = 2 * Math.PI * radius;
  const dash = Math.max(0, Math.min(100, displayed)) / 100 * circ;

  return (
    <div className="w-[160px] h-[160px] flex items-center justify-center">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <defs>
          <linearGradient id="g2" x1="0" x2="1">
            <stop offset="0%" stopColor="#34d399" />
            <stop offset="50%" stopColor="#10b981" />
            <stop offset="100%" stopColor="#059669" />
          </linearGradient>
        </defs>
        <g transform={`translate(${size / 2}, ${size / 2})`}>
          <circle r={radius} fill="none" stroke="rgba(15,23,42,0.06)" strokeWidth={stroke} />
          <circle
            r={radius}
            fill="none"
            stroke="url(#g2)"
            strokeWidth={stroke}
            strokeLinecap="round"
            strokeDasharray={`${circ}`}
            strokeDashoffset={`${Math.max(0, circ - dash)}`}
            style={{ transition: 'stroke-dashoffset 300ms linear' }}
            transform="rotate(-90)"
          />
        </g>
      </svg>

      <div className="absolute text-center">
        <div className="text-2xl md:text-3xl font-semibold text-zinc-900 dark:text-zinc-100">{Math.round(displayed)}%</div>
        <div className="text-xs text-zinc-500 dark:text-zinc-400">loading</div>
      </div>
    </div>
  );
}
