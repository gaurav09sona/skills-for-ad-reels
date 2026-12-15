---
name: magic-ui
description: Use when building expressive landing pages and product marketing interfaces with animated React and Tailwind components such as bento grids, beams, marquees, text effects, and visual callouts.
---

# Magic UI — Marketing Interface Components

## Upstream
- Repository: https://github.com/magicuidesign/magicui
- Documentation: https://magicui.design
- License: MIT

## When to activate
Use for selected high-impact visual sections: hero areas, feature highlights, logo clouds, bento grids, animated text, backgrounds, and product storytelling. It is not a default replacement for the application's entire component system.

## Workflow
1. Confirm the project uses a compatible React and styling setup; inspect Tailwind and existing shadcn/ui conventions.
2. Search the official Magic UI catalog for a component matching the section's purpose.
3. Review the component source, dependencies, responsive behavior, accessibility, and license before adding it.
4. Copy/install only the specific component needed; retain project ownership and adapt its tokens to the existing brand.
5. Verify reduced-motion behavior, mobile performance, contrast, focus order, and graceful behavior when animation is unavailable.
6. Keep the page hierarchy and primary conversion/action clear even if decorative effects fail.

## Guardrails
- Avoid stacking multiple competing effects or using animation as a substitute for content hierarchy.
- Do not add large dependencies for a small decorative effect.
- Check whether a component depends on Motion, icons, or other packages and install only necessary dependencies.
- Do not use paid Magic UI offerings or private features unless the user explicitly approves costs.
- Test on mobile and low-power devices; keep effects optional and lightweight.
