"use client";

import { useParallaxSequence, type UseParallaxSequenceOptions } from "./useParallaxSequence";
import "./parallax-splash.css";

export type ParallaxSplashProps = {
  /** URL of the generated sequence-manifest.json (e.g. "/frames/sequence-manifest.json"). */
  manifestUrl: string;
  /** Optional explicit poster; defaults to the manifest's poster. */
  posterSrc?: string;
  headline: React.ReactNode;
  sub?: React.ReactNode;
  /** Call to action — kept as real DOM so it survives static/reduced-motion mode. */
  cta?: React.ReactNode;
  scrollHint?: React.ReactNode;
  motionPreference?: UseParallaxSequenceOptions["motionPreference"];
  dprCap?: number;
  className?: string;
  onReady?: UseParallaxSequenceOptions["onReady"];
  onError?: UseParallaxSequenceOptions["onError"];
  onProfileSelected?: UseParallaxSequenceOptions["onProfileSelected"];
  onController?: UseParallaxSequenceOptions["onController"];
};

export function ParallaxSplash({
  manifestUrl,
  posterSrc,
  headline,
  sub,
  cta,
  scrollHint = "Scroll",
  motionPreference = "auto",
  dprCap,
  className,
  onReady,
  onError,
  onProfileSelected,
  onController,
}: ParallaxSplashProps) {
  const { containerRef, mode } = useParallaxSequence({
    manifestUrl,
    posterSrc,
    motionPreference,
    dprCap,
    onReady,
    onError,
    onProfileSelected,
    onController,
  });

  return (
    <section
      ref={containerRef as React.RefObject<HTMLElement>}
      className={`splash-sequence ${className ?? ""}`.trim()}
    >
      <div className="sequence-background-wrapper">
        {/* Poster renders on the server and in the first client paint; the
            controller fades it once the canvas has a frame. */}
        <img className="sequence-poster" src={posterSrc} alt="" aria-hidden="true" />
        <canvas className="sequence-canvas" aria-hidden="true" />
      </div>
      <div className="splash-copy-layer">
        <h1 className="splash-title">{headline}</h1>
        {sub && <p className="splash-support">{sub}</p>}
        {cta && <div className="splash-cta-row">{cta}</div>}
      </div>
      {mode !== "static" && (
        <div className="scroll-indicator" aria-hidden="true">
          {scrollHint}
        </div>
      )}
    </section>
  );
}
