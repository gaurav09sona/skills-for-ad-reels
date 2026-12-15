// React hook around the framework-neutral parallax controller.
// SSR-safe: nothing browser-specific runs during render, so server markup
// (poster + copy) always matches the initial client render — the controller
// only enhances inside useEffect.

import { useEffect, useRef, useState } from "react";
import {
  createParallaxController,
  type ParallaxController,
  type ParallaxControllerOptions,
  type RenderMode,
} from "./lib/controller";

export type UseParallaxSequenceOptions = Omit<ParallaxControllerOptions, "onModeChange" | "onReady" | "onProgress"> & {
  onReady?: (mode: RenderMode) => void;
  onProgress?: (decoded: number, windowSize: number) => void;
  /** Receives the controller as soon as it is created (before mount resolves). */
  onController?: (controller: ParallaxController) => void;
};

export type UseParallaxSequenceReturn = {
  containerRef: React.RefObject<HTMLElement | null>;
  /** "loading" until the controller settles on canvas-sequence or static. */
  mode: RenderMode;
  ready: boolean;
  /** 0..1 fraction of the active preload window that is decoded. */
  loadProgress: number;
  controller: ParallaxController | null;
};

export function useParallaxSequence(options: UseParallaxSequenceOptions): UseParallaxSequenceReturn {
  const containerRef = useRef<HTMLElement | null>(null);
  const controllerRef = useRef<ParallaxController | null>(null);
  const [mode, setMode] = useState<RenderMode>("loading");
  const [ready, setReady] = useState(false);
  const [loadProgress, setLoadProgress] = useState(0);

  // Only remount the controller when the inputs that define the sequence change.
  const { manifestUrl, posterSrc, motionPreference } = options;
  const optionsRef = useRef(options);
  optionsRef.current = options;

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const opts = optionsRef.current;
    const controller = createParallaxController({
      ...opts,
      onModeChange: (m) => setMode(m),
      onReady: (m) => {
        setMode(m);
        setReady(true);
        opts.onReady?.(m);
      },
      onProgress: (decoded, windowSize) => {
        setLoadProgress(windowSize > 0 ? decoded / windowSize : 0);
        opts.onProgress?.(decoded, windowSize);
      },
    });
    controllerRef.current = controller;
    opts.onController?.(controller);
    void controller.mount(container);

    return () => {
      controller.destroy();
      controllerRef.current = null;
    };
  }, [manifestUrl, posterSrc, motionPreference]);

  return {
    containerRef,
    mode,
    ready,
    loadProgress,
    controller: controllerRef.current,
  };
}
