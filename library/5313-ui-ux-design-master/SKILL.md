---
name: ui-ux-design-master
description: Expert UI/UX engineering, Tailwind CSS styling, micro-animations with Framer Motion, glassmorphism, responsive mobile layouts, and modern accessibility standards. Use when designing, styling, or polishing user interfaces.
---

# UI/UX & Tailwind Master Skill

This skill guides the design, implementation, and refinement of modern, high-performance user interfaces with a focus on cutting-edge aesthetics, smooth 60fps micro-animations, and responsive layouts.

## Core Design Principles

1. **Hierarchy & Contrast**:
   - Establish clear visual hierarchy using typography scales (Orbitron for headers, Inter/Geist for body, Monospace for telemetry/data).
   - Maintain minimum WCAG AA contrast ratio (4.5:1 for normal text, 3:1 for large headers).
   - Use subtle neon accent glow (`shadow-[0_0_20px_rgba(225,6,0,0.35)]`) to draw focus without visual fatigue.

2. **Glassmorphism & Surface Depth**:
   - Layer surfaces with `backdrop-blur-md`, semi-transparent black overlays (`bg-black/60`, `bg-white/[0.03]`), and razor-thin borders (`border border-white/10`).
   - Use ambient radial background gradients to create atmospheric depth.

3. **Motion & Interaction (Framer Motion)**:
   - Apply spring transitions with calibrated damping (`type: 'spring', stiffness: 300, damping: 25`).
   - Use `AnimatePresence` with `mode="wait"` for seamless route and tab transitions.
   - Respect `prefers-reduced-motion` media queries.

4. **Mobile Ergonomics**:
   - Ensure touch targets are at least `44x44px` on mobile screens.
   - Position primary actions in the thumb-reach zone (bottom half of viewport).
   - Support safe-area insets (`pt-[env(safe-area-inset-top)]`, `pb-[env(safe-area-inset-bottom)]`).

## Standard Color Palette (Motorsport Cyberpunk)
- **Background**: `#050508` (Obsidian Carbon), `#0a0a10` (Pitwall Dark)
- **Primary Accent**: `#E10600` (Scuderia Red)
- **Secondary Accent**: `#FFD700` (Pole Position Gold)
- **Telemetry Cyan**: `#00F0FF` (Petronas/Aero Cyan)
- **Status Green**: `#22C55E` (Green Flag Live)
