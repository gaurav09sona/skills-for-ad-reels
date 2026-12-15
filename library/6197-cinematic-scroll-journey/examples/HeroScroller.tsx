import React, { useRef, useState } from 'react';
import { motion, useScroll, useSpring, useMotionValueEvent } from 'framer-motion';
import { Compass, Sparkles, ArrowDown } from 'lucide-react';

interface HeroScrollerProps {
  onBeginJourney?: () => void;
  onExploreGallery?: () => void;
}

export const HeroScroller: React.FC<HeroScrollerProps> = ({
  onBeginJourney,
  onExploreGallery,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const [currentChapter, setCurrentChapter] = useState('01 · OPENING LAUNCH');

  // Track progress down the 380vh scrollable container
  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ['start start', 'end end'],
  });

  const smoothProgress = useSpring(scrollYProgress, {
    stiffness: 150,
    damping: 30,
    restDelta: 0.001,
  });

  // Direct programmatic binding of vertical scroll ratio to video playback timestamp
  useMotionValueEvent(smoothProgress, 'change', (latest) => {
    if (videoRef.current && videoRef.current.duration) {
      videoRef.current.currentTime = latest * videoRef.current.duration;
    }
    if (latest < 0.25) setCurrentChapter('01 · MICRO-SURFACE ARCHITECTURE');
    else if (latest < 0.5) setCurrentChapter('02 · INTERNAL PROPULSION DUCT');
    else if (latest < 0.75) setCurrentChapter('03 · OPTICAL SENSOR ARRAY');
    else setCurrentChapter('04 · STRATOSPHERIC DOMINANCE');
  });

  return (
    <div ref={containerRef} id="hero-scroller" className="relative h-[380vh] w-full bg-[#050505] text-[#FAF9F6]">
      {/* Sticky Inner Viewport Frame */}
      <div className="sticky top-0 h-screen w-full overflow-hidden flex flex-col justify-between p-6 md:p-12">
        {/* Background All-Intra Zero-Lag Video */}
        <div className="absolute inset-0 z-0">
          <video
            ref={videoRef}
            src="/video/scrub.mp4"
            poster="/video/poster.jpg"
            className="w-full h-full object-cover brightness-90 contrast-105"
            playsInline
            muted
            preload="auto"
          />
          <div className="absolute inset-0 bg-gradient-to-b from-[#050505]/70 via-transparent to-[#050505]/90 pointer-events-none" />
        </div>

        {/* Top Telemetry Bar */}
        <div className="relative z-10 flex items-center justify-between text-xs tracking-[0.2em] uppercase text-white/70 font-mono">
          <div className="flex items-center gap-2">
            <span className="inline-block w-2 h-2 rounded-full bg-[var(--accent)] animate-pulse" />
            <span>SYSTEM MONITOR // STATUS: ACTIVE</span>
          </div>
          <span>{currentChapter}</span>
        </div>

        {/* Center Brand Identity & Callouts */}
        <div className="relative z-10 my-auto grid grid-cols-1 md:grid-cols-12 gap-6 items-center pointer-events-none">
          <div className="md:col-span-8 pointer-events-auto">
            <h1 className="text-4xl sm:text-6xl md:text-8xl font-headline font-extralight tracking-tight uppercase">
              AETHER <span className="text-[var(--accent)] font-normal">·</span> MOTION
            </h1>
            <p className="mt-4 text-sm md:text-lg text-white/70 max-w-xl font-light leading-relaxed">
              Trans-stratospheric autonomous kinetic design. Experience zero-lag macro engineering journeys powered by real-time inertial scroll choreography.
            </p>
            
            <div className="mt-8 flex flex-wrap items-center gap-4">
              <button
                onClick={onBeginJourney}
                className="px-8 py-4 rounded-full bg-[var(--accent)] text-black font-semibold uppercase text-xs tracking-widest hover:shadow-[0_0_30px_rgba(212,175,55,0.6)] transition-all duration-300 flex items-center gap-2 pointer-events-auto cursor-pointer"
              >
                <Compass className="w-4 h-4 text-black" />
                <span>Begin Aerial Journey</span>
              </button>
              
              <button
                onClick={onExploreGallery}
                className="px-8 py-4 rounded-full border border-white/20 hover:border-white/60 text-white font-medium uppercase text-xs tracking-widest transition-colors flex items-center gap-2 pointer-events-auto cursor-pointer"
              >
                <Sparkles className="w-4 h-4 text-[var(--accent)]" />
                <span>Explore Specifications</span>
              </button>
            </div>
          </div>
        </div>

        {/* Bottom Scroll Prompt Indicator */}
        <div className="relative z-10 flex items-center justify-between text-xs font-mono uppercase text-white/60">
          <span>SCROLL TO DECODE MACRO JOURNEY</span>
          <div className="flex items-center gap-1 text-[var(--accent)] animate-bounce">
            <span>ENGAGE INERTIA</span>
            <ArrowDown className="w-4 h-4" />
          </div>
        </div>
      </div>
    </div>
  );
};
