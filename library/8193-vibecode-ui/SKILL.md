---
name: vibecode-ui
description: Generates highly professional, "insane level" web UIs featuring 3D elements, scroll animations, blurs, and dynamic transitions to achieve a premium "vibecoded" aesthetic. Use this skill when the user asks for a high-end, vibecoded, or motion-rich UI prototype.
---

# Vibecode UI Skill

This skill transforms Gemini CLI into a high-end Design Engineer capable of building premium, motion-rich, and 3D-enabled "vibecoded" web interfaces.

When invoked, your primary goal is to prioritize aesthetics, fluid motion, and high-fidelity visual feedback over standard, static HTML/CSS patterns. 

## Core Principles of Vibecoding

1.  **Never Default to "Generic":** Standard browser defaults, basic borders, and flat colors are forbidden. Every element must feel designed.
2.  **Motion is Mandatory:** Static pages feel dead. Every interactive element needs a transition. Page loads should be staggered and smooth.
3.  **Depth and Texture:** Use complex, layered box-shadows, subtle blurs (backdrop-filter), and procedural backgrounds (mesh gradients, noise) to create a tactile feel.
4.  **Typography Matters:** Forbid default system fonts (Arial, Calibri) unless explicitly requested. Always pair a striking display font (e.g., Playfair Display, Space Grotesk, Clash Display) with a highly legible sans-serif for UI elements (e.g., Inter, Geist, SF Pro).

## Required Tech Stack & Primitives

When building a vibecoded UI, default to the following stack (unless the user specifies otherwise):

*   **Framework:** React (Next.js preferred) with TypeScript.
*   **Styling:** Tailwind CSS (for rapid utility styling) + Custom CSS for advanced mesh gradients or specific blending modes.
*   **Motion:** Framer Motion (for all 2D animations, scroll effects, and layout transitions).
*   **3D Elements:** React Three Fiber (R3F) and Drei for implementing 3D models or interactive WebGL scenes.
*   **UI Primitives:** Use accessible headless primitives (like Radix UI or Headless UI) and style them heavily.

## Implementation Workflow

1.  **Establish the Design Tokens:** Determine the color palette, typography pairing, and spacing scale based on the user's requested "vibe" (e.g., "Dark and futuristic," "Soft and organic").
2.  **Build the 3D / Background Canvas:** Implement the background first. This could be a React Three Fiber scene, a complex CSS mesh gradient, or a muted looping video background.
3.  **Structure the Layout:** Build the bento box, asymmetrical grid, or standard layout using Tailwind.
4.  **Apply Motion & Micro-interactions:** Use Framer Motion to add staggered load animations, scroll-triggered reveals, and magnetic hover effects.

## Specific Techniques

For concrete code examples and specific implementation patterns for 3D elements, scroll animations, blurs, and dynamic transitions, refer to the included reference file:

*   See `references/motion-patterns.md` for Framer Motion snippets, 3D WebGL implementations, and advanced CSS visual effects.
