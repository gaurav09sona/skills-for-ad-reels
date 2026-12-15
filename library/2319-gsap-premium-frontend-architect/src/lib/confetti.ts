import { gsap } from "./gsap";
import { prefersReducedMotion } from "./motion";

const COLORS = ["#d9ff57", "#38bdf8", "#f472b6", "#fbbf24", "#a8f0a2"];

/* Confete minimalista sem dependências — usado uma vez ao completar o onboarding */
export function fireConfetti(origin: HTMLElement): void {
  if (prefersReducedMotion()) return;

  const rect = origin.getBoundingClientRect();
  const layer = document.createElement("div");
  layer.style.position = "fixed";
  layer.style.inset = "0";
  layer.style.pointerEvents = "none";
  layer.style.zIndex = "200";
  document.body.appendChild(layer);

  const pieces: HTMLElement[] = [];
  for (let i = 0; i < 28; i++) {
    const piece = document.createElement("span");
    const size = 6 + Math.random() * 6;
    piece.style.position = "absolute";
    piece.style.left = `${rect.left + rect.width / 2}px`;
    piece.style.top = `${rect.top + rect.height / 2}px`;
    piece.style.width = `${size}px`;
    piece.style.height = `${size * 0.4}px`;
    piece.style.background = COLORS[i % COLORS.length];
    piece.style.borderRadius = "1px";
    layer.appendChild(piece);
    pieces.push(piece);
  }

  pieces.forEach((piece) => {
    const angle = Math.random() * Math.PI * 2;
    const distance = 120 + Math.random() * 220;
    gsap.to(piece, {
      x: Math.cos(angle) * distance,
      y: Math.sin(angle) * distance - 60,
      rotation: Math.random() * 720 - 360,
      duration: 0.9 + Math.random() * 0.5,
      ease: "power2.out",
    });
    gsap.to(piece, {
      y: `+=${240 + Math.random() * 120}`,
      opacity: 0,
      duration: 0.9,
      delay: 0.5 + Math.random() * 0.3,
      ease: "power1.in",
    });
  });

  window.setTimeout(() => layer.remove(), 2200);
}
