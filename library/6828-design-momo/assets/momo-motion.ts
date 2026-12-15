/** Reconstructed examples, not recovered MoMo source. Requires gsap + ScrollTrigger.
 * data-reveal; data-parallax="10"; data-float; path[data-draw][pathLength="1"];
 * video[data-ambient][muted][playsinline] with a real poster.
 * React: return initMomoMotion(root.current) from the component effect.
 */
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

export function initMomoMotion(root: HTMLElement): () => void {
  if (typeof window === "undefined" || !root) return () => {};
  gsap.registerPlugin(ScrollTrigger);
  let disposed = false;
  const mm = gsap.matchMedia();
  mm.add({
    all: "(min-width: 0px)",
    desktop: "(min-width: 1024px)",
    reduce: "(prefers-reduced-motion: reduce)"
  }, context => {
    const { desktop, reduce } = context.conditions as Record<string, boolean>;
    const reveals = Array.from(root.querySelectorAll<HTMLElement>("[data-reveal]"));
    const videos = Array.from(root.querySelectorAll<HTMLVideoElement>("video[data-ambient]"));
    const onScreen = new Set<HTMLVideoElement>();
    const syncVideos = () => videos.forEach(video => {
      if (!reduce && onScreen.has(video) && document.visibilityState === "visible") {
        void video.play().catch(() => { /* Poster remains when autoplay is denied. */ });
      } else video.pause();
    });
    let mediaObserver: IntersectionObserver | undefined;
    if (!reduce) {
      for (const element of reveals) {
        gsap.fromTo(element, { autoAlpha: 0, y: 24 }, {
          autoAlpha: 1, y: 0, duration: 0.55, ease: "power2.out",
          scrollTrigger: { trigger: element, start: "top 88%", once: true }
        });
      }
      if (desktop) {
        root.querySelectorAll<HTMLElement>("[data-parallax]").forEach(element => {
          const raw = Number(element.dataset.parallax ?? 10);
          const amount = Number.isFinite(raw) ? Math.max(-20, Math.min(20, raw)) : 10;
          gsap.to(element, {
            yPercent: amount, ease: "power1.inOut",
            scrollTrigger: { trigger: element, start: "top top", end: "bottom 0%", scrub: 1 }
          });
        });
      }
      root.querySelectorAll<HTMLElement>("[data-float]").forEach((element, index) => {
        gsap.to(element, { y: -8, duration: 2 + index * 0.15,
          ease: "sine.inOut", repeat: -1, yoyo: true });
      });
      root.querySelectorAll<SVGPathElement>('path[data-draw][pathLength="1"]').forEach(path => {
        gsap.fromTo(path, { strokeDasharray: 1, strokeDashoffset: 1 }, {
          strokeDashoffset: 0, duration: 0.8, ease: "power1.out",
          scrollTrigger: { trigger: path, start: "top 90%", once: true }
        });
      });
      if ("IntersectionObserver" in window) {
        mediaObserver = new IntersectionObserver(entries => {
          for (const entry of entries) {
            const video = entry.target as HTMLVideoElement;
            if (entry.isIntersecting) onScreen.add(video); else onScreen.delete(video);
          }
          syncVideos();
        }, { threshold: 0.1 });
        videos.forEach(video => mediaObserver!.observe(video));
      }
    } else {
      // No initial CSS hiding is needed, so reduced-motion content stays readable.
      gsap.set(reveals, { clearProps: "opacity,visibility,transform" });
      videos.forEach(video => video.pause());
    }
    document.addEventListener("visibilitychange", syncVideos);
    return () => {
      mediaObserver?.disconnect();
      document.removeEventListener("visibilitychange", syncVideos);
      videos.forEach(video => video.pause());
      // matchMedia automatically reverts only animations/ScrollTriggers it owns.
    };
  }, root);
  const refresh = () => { if (!disposed) ScrollTrigger.refresh(); };
  const images = Array.from(root.querySelectorAll<HTMLImageElement>("img"));
  images.filter(image => !image.complete).forEach(image => image.addEventListener("load", refresh));
  void document.fonts.ready.then(refresh);
  return () => {
    disposed = true;
    images.forEach(image => image.removeEventListener("load", refresh));
    mm.revert();
  };
}
