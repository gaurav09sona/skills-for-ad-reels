import { useEffect, useRef } from 'react';
import Lenis from 'lenis';
import gsap from 'gsap';
import ScrollTrigger from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

/**
 * Custom hook integrating Lenis inertial smooth scrolling directly with GSAP ScrollTrigger
 * animation tickers to guarantee jitter-free visual alignment and high-precision media scrubbing.
 */
export function useSmoothScroll() {
  const lenisRef = useRef<Lenis | null>(null);

  useEffect(() => {
    // Force manual scroll restoration to prevent anchor displacement on reload
    if ('scrollRestoration' in window.history) {
      window.history.scrollRestoration = 'manual';
    }
    window.scrollTo(0, 0);

    // Initialize Lenis smooth scroll engine
    const lenis = new Lenis({
      duration: 1.4,
      easing: (t: number) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true,
      lerp: 0.1,
    });
    lenisRef.current = lenis;

    // Synchronize ScrollTrigger coordinate calculations with Lenis RAF loop
    lenis.on('scroll', () => {
      ScrollTrigger.update();
    });

    // Slave Lenis runtime directly to GSAP Ticker for absolute frame sync
    const tick = (time: number) => {
      lenis.raf(time * 1000);
    };
    gsap.ticker.add(tick);

    // Turn off lag smoothing to prevent animation jumps during sustained GPU scrubbing loads
    gsap.ticker.lagSmoothing(0, 0);

    return () => {
      gsap.ticker.remove(tick);
      lenis.destroy();
    };
  }, []);

  return { lenisRef };
}
