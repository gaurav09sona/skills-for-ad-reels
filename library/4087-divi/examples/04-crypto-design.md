# design.md — AXIOM (Crypto / L2 network)

## Brand feel
Futuristic but credible. Dark, technical, precise. Restrained premium futurism —
explicitly NOT purple→blue web3 slop, no buzzword soup.

## Color tokens
```
--bg:           #07080A   /* near-black */
--bg-elevated:  #0E1014
--text:         #EDEFF2   /* off-white */
--text-muted:   #767B85
--accent:       #C6F432   /* acid lime (single precise accent) */
--accent-dim:   #8FB024
--line:         rgba(237,239,242,0.10)
--positive:     #4ED7A0
```
One accent only. Lime for data/CTAs. Glass panels used sparingly.

## Typography
- Display: "Space Grotesk" 500–700.
- Body: "Inter" 400–500.
- Data/figures: "JetBrains Mono".
- Scale: h1 clamp(2.8rem,8vw,7rem) · h2 clamp(1.8rem,4vw,3.4rem) · body 1.0625rem.
  Mono for all numerals/stats.

## Spacing & layout
- Section padding clamp(6rem,12vh,10rem). Precise grid; thin lines; data-dense but
  airy. Asymmetric, technical.
- Radius: 8–12px; subtle glass (backdrop-blur) on a few panels only.

## Components
Frosted nav, WebGL shader hero, cursor-reactive 3D token, pinned how-it-works
storyscroll, stat band with count-ups, feature grid (glass refraction, sparingly),
ecosystem marquee. Buttons: lime fill + glow, or ghost; magnetic.

## Motion signature
Kinetic but controlled (.3–.8s; cinematic 1.2s). Hero liquid shader (H1) + glyph-
resolve headline (T3). Signature = cursor-reactive 3D token (D8/D5) with scroll
camera (D2). Scroll-velocity ticker (S7). At most ONE heavy WebGL hero + token,
lazy-loaded. Reduced-motion: disable shaders/3D, static states.

## Imagery
Abstract shader gradients, node/network motifs, mono data. No clipart coins, no
neon-on-neon clichés.
