/** CSS scroll-driven layer template: progressive enhancement + fallbacks. */

import { expect, test } from "@playwright/test";

const PAGE = "/templates/parallax-css-layers/index.html";

test("semantic content is fully usable regardless of animation support", async ({ page }) => {
  await page.goto(PAGE);
  await expect(page.locator("h1")).toBeVisible();
  await expect(page.locator(".hero-cta")).toBeVisible();
  await expect(page.locator("nav[aria-label='Main']")).toBeVisible();
  const overflow = await page.evaluate(() =>
    document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(overflow).toBeLessThanOrEqual(1);
});

test("scroll-driven animations attach only when supported (no browser sniffing)", async ({ page }) => {
  await page.goto(PAGE);
  const { supported, animated } = await page.evaluate(() => ({
    supported: CSS.supports("animation-timeline: view()"),
    animated: document.getAnimations().length,
  }));
  if (supported) {
    expect(animated).toBeGreaterThan(0);
  } else {
    // Unsupported engines get the static fallback: zero animations, content intact.
    expect(animated).toBe(0);
  }
  await expect(page.locator("h1")).toBeVisible();
});

test("reduced motion disables every animation while content stays intact", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto(PAGE);
  const animated = await page.evaluate(() => {
    const anims = document.getAnimations();
    return anims.filter((a) => a.playState === "running").length;
  });
  expect(animated).toBe(0);
  await expect(page.locator("h1")).toBeVisible();
  await expect(page.locator(".hero-cta")).toBeVisible();
});

test("animates only transform and opacity", async ({ page }) => {
  await page.goto(PAGE);
  const cssText = await page.evaluate(async () => {
    const res = await fetch("/templates/parallax-css-layers/parallax-layers.css");
    return res.text();
  });
  const keyframeBlocks = cssText.match(/@keyframes[^{]+\{[\s\S]*?\n\}/g) ?? [];
  expect(keyframeBlocks.length).toBeGreaterThan(0);
  for (const block of keyframeBlocks) {
    const props = Array.from(block.matchAll(/([a-z-]+)\s*:/g)).map((m) => m[1]);
    for (const prop of props) {
      expect(["transform", "opacity", "from", "to"], `unexpected animated property ${prop}`)
        .toContain(prop);
    }
  }
});

test("hero accessibility snapshot", async ({ page }) => {
  await page.goto(PAGE);
  await expect(page.locator(".hero-copy")).toMatchAriaSnapshot(`
    - heading "Replace this headline." [level=1]
    - paragraph
    - link "See how it works"
  `);
});
