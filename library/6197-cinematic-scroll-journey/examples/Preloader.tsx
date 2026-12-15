import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import gsap from 'gsap';
import ScrollTrigger from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

interface PreloaderProps {
  onComplete?: () => void;
}

const STAGES = [
  'INITIALIZING INERTIAL ENGINE',
  'BUFFERING ALL-INTRA KEYFRAMES',
  'CALIBRATING SCROLL SCENE METRIC',
  'SYSTEM READY // LAUNCHING EXPERIENCE',
];

export const Preloader: React.FC<PreloaderProps> = ({ onComplete }) => {
  const [progress, setProgress] = useState(0);
  const [stageIndex, setStageIndex] = useState(0);
  const [isDone, setIsDone] = useState(false);

  // Use ref for callback to prevent interval recycling if inline props change
  const onCompleteRef = useRef(onComplete);
  onCompleteRef.current = onComplete;

  useEffect(() => {
    // Lock scroll overflow during boot sequence
    document.body.style.overflow = 'hidden';

    const interval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          setIsDone(true);
          return 100;
        }
        const step = Math.floor(Math.random() * 4) + 2;
        const next = Math.min(100, prev + step);
        
        if (next < 30) setStageIndex(0);
        else if (next < 70) setStageIndex(1);
        else if (next < 95) setStageIndex(2);
        else setStageIndex(3);

        return next;
      });
    }, 45);

    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (isDone) {
      document.body.style.overflow = 'auto';
      onCompleteRef.current?.();
      // Force GSAP layout recalculation after preloader unmounts
      setTimeout(() => {
        ScrollTrigger.refresh(true);
      }, 200);
    }
  }, [isDone]);

  return (
    <AnimatePresence>
      {!isDone && (
        <motion.div
          key="preloader-overlay"
          initial={{ opacity: 1 }}
          exit={{ y: '-100%', transition: { duration: 1.0, ease: [0.16, 1, 0.3, 1] } }}
          className="fixed inset-0 z-[100000] bg-[#050505] text-[#FAF9F6] flex flex-col justify-between p-8 md:p-16 font-mono selection:bg-[var(--accent)] selection:text-black"
        >
          {/* Header */}
          <div className="flex justify-between items-center text-xs tracking-widest uppercase text-white/50">
            <span>AETHER // SYSTEM TELEMETRY</span>
            <span>V26.8 // EDITION 01</span>
          </div>

          {/* Center Display */}
          <div className="flex flex-col items-start gap-4 my-auto max-w-2xl">
            <div className="flex items-center gap-3 text-[var(--accent)] text-sm md:text-base tracking-[0.25em] uppercase animate-pulse">
              <span className="w-2.5 h-2.5 rounded-full bg-[var(--accent)]" />
              <span>{STAGES[stageIndex]}</span>
            </div>
            
            <h2 className="text-5xl md:text-8xl font-headline font-light tracking-tighter uppercase text-white">
              {String(progress).padStart(3, '0')}<span className="text-3xl md:text-5xl font-mono text-[var(--accent)]">%</span>
            </h2>

            {/* Precision Loading Bar */}
            <div className="w-full h-[2px] bg-white/10 relative overflow-hidden mt-2">
              <motion.div
                className="absolute inset-y-0 left-0 bg-[var(--accent)]"
                style={{ width: `${progress}%` }}
                transition={{ ease: 'linear', duration: 0.1 }}
              />
            </div>
          </div>

          {/* Footer Warning */}
          <div className="flex flex-col md:flex-row justify-between md:items-center gap-2 text-white/40 text-[10px] sm:text-xs uppercase tracking-widest">
            <span>RECOMMENDED EXPERIENCE: FULLSCREEN + SOUND ON</span>
            <span>ZERO-LAG SCROLL INERTIA CALIBRATION IN PROGRESS</span>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
