/**
 * Fixture-based behavioral tests run against BOTH starters (vanilla + React).
 * Fixtures are generated locally by tools/make-fixtures.mjs — no external
 * sites, no ffmpeg, fully deterministic.
 */

import { expect, test, type Page } from "@playwright/test";

const FRAME_COUNT = 24;
const STARTERS = [
  { name: "vanilla", path: "/e2e/fixture-site/vanilla.html" },
  { name: "react", path: "/e2e/fixture-site/react.html" },
] as const;

// Mirror of tools/make-fixtures.mjs frameColor(i).
const frameColor = (i: number) => [(i * 10) % 256, (i * 7 + 40) % 256, (i * 13 + 90) % 256];

declare global {
  interface Window {
    __parallax: { getDebugState(): DebugState; setProgress(p: number): void; destroy(): void };
    __mounted?: boolean;
    __readyMode?: string;
    __profiles?: string[];
    __errors?: string[];
    __destroy?: () => void;
    __unmount?: () => void;
    __maxRafPending: number;
    __maxFrameFetch: number;
    __frameRequests: number;
    __cls: number;
    __maxLongTask: number;
  }
}

type DebugState = {
  mode: string;
  profileName: string | null;
  progress: number;
  currentFrame: number;
  renderedFrame: number;
  pendingRaf: boolean;
  loader: { cachedFrames: number; cachedBytes: number; budgetBytes: number; inflight: number; failedFrames: number } | null;
  canvasSize: { width: number; height: number; dpr: number } | null;
  offscreen: boolean;
};

const debug = (page: Page) => page.evaluate(() => window.__parallax.getDebugState());

async function gotoStarter(page: Page, path: string, query = "") {
  await page.goto(path + query);
  await page.waitForFunction(() => window.__mounted === true);
}

async function scrollToProgress(page: Page, p: number) {
  await page.evaluate((progress) => {
    const section = document.querySelector<HTMLElement>(".splash-sequence");
    if (!section) {
      window.scrollTo(0, document.body.scrollHeight * progress);
      return;
    }
    const top = section.offsetTop;
    const range = section.offsetHeight - innerHeight;
    window.scrollTo(0, top + range * progress);
  }, p);
}

async function waitForRenderedFrame(page: Page, expected: number) {
  await page.waitForFunction(
    (f) => window.__parallax.getDebugState().renderedFrame === f, expected, { timeout: 15_000 });
}

async function canvasCenterColor(page: Page): Promise<number[]> {
  return page.evaluate(() => {
    const canvas = document.querySelector<HTMLCanvasElement>(".sequence-canvas")!;
    const ctx = canvas.getContext("2d")!;
    const d = ctx.getImageData(Math.floor(canvas.width / 2), Math.floor(canvas.height / 2), 1, 1).data;
    return [d[0], d[1], d[2]];
  });
}

function expectColorClose(actual: number[], expected: number[], tolerance = 12) {
  for (let c = 0; c < 3; c++) {
    expect(Math.abs(actual[c] - expected[c]), `channel ${c}: ${actual} vs ${expected}`).toBeLessThanOrEqual(tolerance);
  }
}

for (const starter of STARTERS) {
  test.describe(starter.name, () => {
    test("renders first frame at 0%, last at 100%, correct intermediates; visual snapshots", async ({ page }, testInfo) => {
      await gotoStarter(page, starter.path);
      const checkpoints: Array<[number, number]> = [
        [0, 0],
        [0.25, Math.round(0.25 * (FRAME_COUNT - 1))],
        [0.5, Math.round(0.5 * (FRAME_COUNT - 1))],
        [0.75, Math.round(0.75 * (FRAME_COUNT - 1))],
        [1, FRAME_COUNT - 1],
      ];
      const rendered: number[] = [];
      for (const [progress, expectedFrame] of checkpoints) {
        await scrollToProgress(page, progress);
        await waitForRenderedFrame(page, expectedFrame);
        rendered.push(expectedFrame);
        expectColorClose(await canvasCenterColor(page), frameColor(expectedFrame));
        const shot = await page.screenshot();
        await testInfo.attach(`progress-${progress * 100}%`, { body: shot, contentType: "image/png" });
      }
      expect(rendered).toEqual([0, 6, 12, 17, 23]);
    });

    test("keeps at most one pending animation frame during rapid scrolling", async ({ page }) => {
      await gotoStarter(page, starter.path);
      await waitForRenderedFrame(page, 0);
      await page.evaluate(() => { window.__maxRafPending = 0; });
      for (let i = 0; i <= 20; i++) {
        await scrollToProgress(page, (i % 10) / 10);
      }
      await page.waitForTimeout(300);
      expect(await page.evaluate(() => window.__maxRafPending)).toBeLessThanOrEqual(1);
    });

    test("reduced motion: static mode, poster visible, ZERO sequence requests", async ({ page }) => {
      await page.emulateMedia({ reducedMotion: "reduce" });
      await gotoStarter(page, starter.path);
      await page.waitForFunction(() => window.__parallax.getDebugState().mode === "static");
      await scrollToProgress(page, 1).catch(() => undefined);
      await page.waitForTimeout(500);
      expect(await page.evaluate(() => window.__frameRequests)).toBe(0);
      await expect(page.locator(".sequence-poster")).toBeVisible();
      // No excessively tall pinned section.
      const heights = await page.evaluate(() => ({
        section: document.querySelector<HTMLElement>(".splash-sequence")!.offsetHeight,
        viewport: innerHeight,
      }));
      expect(heights.section).toBeLessThanOrEqual(heights.viewport * 1.1);
      // Text, CTA, and reading order survive.
      await expect(page.locator(".splash-title")).toBeVisible();
      await expect(page.locator(".splash-cta")).toBeVisible();
    });

    test("motionPreference=reduced API override behaves like the media query", async ({ page }) => {
      await gotoStarter(page, starter.path, "?motion=reduced");
      await page.waitForFunction(() => window.__parallax.getDebugState().mode === "static");
      expect(await page.evaluate(() => window.__frameRequests)).toBe(0);
    });

    test("poster remains visible when the manifest fails", async ({ page }) => {
      await gotoStarter(page, starter.path, "?manifest=./frames/does-not-exist.json");
      await page.waitForFunction(() => window.__parallax.getDebugState().mode === "static");
      await expect(page.locator(".sequence-poster")).toBeVisible();
      expect(await page.evaluate(() => window.__errors?.length ?? 0)).toBeGreaterThan(0);
      await expect(page.locator(".splash-title")).toBeVisible();
    });

    test("suspends offscreen and resumes without replaying frames", async ({ page }) => {
      await gotoStarter(page, starter.path);
      await waitForRenderedFrame(page, 0);
      // Scroll far past the splash.
      await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
      await page.waitForFunction(() => {
        const d = window.__parallax.getDebugState();
        return d.offscreen && (d.loader?.inflight ?? 0) === 0;
      });
      // Back to mid-progress: resumes and renders the target frame directly.
      await scrollToProgress(page, 0.5);
      await waitForRenderedFrame(page, 12);
      expect((await debug(page)).offscreen).toBe(false);
    });

    test("enforces the decoded-memory budget (bounded LRU)", async ({ page }) => {
      const bytesPerFrame = 64 * 36 * 4;
      await gotoStarter(page, starter.path, `?budget=${bytesPerFrame * 5}`);
      if (starter.name === "react") test.skip(); // budget knob is a controller option; exercised via vanilla + unit suites
      for (let i = 0; i <= 10; i++) {
        await scrollToProgress(page, i / 10);
        await page.waitForTimeout(120);
      }
      const d = await debug(page);
      expect(d.loader!.cachedBytes).toBeLessThanOrEqual(bytesPerFrame * 5);
    });

    test("bounded network queue on rapid direction changes", async ({ page }) => {
      await gotoStarter(page, starter.path);
      await waitForRenderedFrame(page, 0);
      // Reset after mount settles (React StrictMode's dev double-mount briefly
      // overlaps two controllers; the budget under test is per-controller).
      await page.waitForTimeout(200);
      await page.evaluate(() => { window.__maxFrameFetch = 0; });
      for (let i = 0; i < 12; i++) {
        await scrollToProgress(page, i % 2 === 0 ? 0.9 : 0.1);
        await page.waitForTimeout(60);
      }
      expect(await page.evaluate(() => window.__maxFrameFetch)).toBeLessThanOrEqual(4);
      const d = await debug(page);
      expect(d.loader!.inflight).toBeLessThanOrEqual(4);
    });

    test("falls back to the mobile profile after sustained desktop failures", async ({ page }) => {
      await gotoStarter(page, starter.path, "?manifest=./frames/manifest-broken-desktop.json");
      await page.waitForFunction(
        () => (window.__profiles ?? []).includes("mobile"), undefined, { timeout: 20_000 });
      await scrollToProgress(page, 0);
      await page.waitForFunction(() => window.__parallax.getDebugState().renderedFrame >= 0,
        undefined, { timeout: 15_000 });
      expect((await debug(page)).profileName).toBe("mobile");
    });

    test("resize and orientation changes update the canvas backing store", async ({ page }) => {
      await gotoStarter(page, starter.path);
      await waitForRenderedFrame(page, 0);
      const before = (await debug(page)).canvasSize!;
      await page.setViewportSize({ width: 500, height: 900 }); // portrait "rotation"
      await page.waitForFunction((prev) => {
        const size = window.__parallax.getDebugState().canvasSize;
        return size !== null && size.width !== prev;
      }, before.width);
      const after = (await debug(page)).canvasSize!;
      expect(after.width).not.toBe(before.width);
    });

    test("caps device-pixel ratio at 2 by default", async ({ browser }) => {
      const context = await browser.newContext({ deviceScaleFactor: 3, viewport: { width: 800, height: 600 } });
      const page = await context.newPage();
      await gotoStarter(page, starter.path);
      await waitForRenderedFrame(page, 0);
      expect((await debug(page)).canvasSize!.dpr).toBeLessThanOrEqual(2);
      await context.close();
    });

    test("keyboard navigation reaches the CTA", async ({ page }) => {
      await gotoStarter(page, starter.path);
      for (let i = 0; i < 5; i++) {
        await page.keyboard.press("Tab");
        const focused = await page.evaluate(() => document.activeElement?.className ?? "");
        if (focused.includes("splash-cta")) break;
      }
      const focused = await page.evaluate(() => document.activeElement?.className ?? "");
      expect(focused).toContain("splash-cta");
    });

    test("content remains readable at 200% zoom", async ({ page }) => {
      await gotoStarter(page, starter.path);
      await page.evaluate(() => { (document.body.style as CSSStyleDeclaration & { zoom: string }).zoom = "2"; });
      await page.waitForTimeout(300);
      await expect(page.locator(".splash-title")).toBeVisible();
      await expect(page.locator(".splash-cta")).toBeVisible();
      const overflow = await page.evaluate(() =>
        document.documentElement.scrollWidth - document.documentElement.clientWidth);
      expect(overflow).toBeLessThanOrEqual(1);
    });

    test("semantic structure: single h1 and accessibility snapshot", async ({ page }) => {
      await gotoStarter(page, starter.path);
      expect(await page.locator("h1").count()).toBe(1);
      await expect(page.locator(".splash-copy-layer")).toMatchAriaSnapshot(`
        - heading "Fixture headline" [level=1]
        - paragraph: Fixture supporting copy.
        - link "Get started"
      `);
    });

    test("teardown removes listeners and releases resources", async ({ page }) => {
      await gotoStarter(page, starter.path);
      await waitForRenderedFrame(page, 0);
      await page.evaluate(() =>
        window.__unmount ? window.__unmount() : window.__destroy!());
      await page.waitForTimeout(200);
      const requestsAfterDestroy = await page.evaluate(() => window.__frameRequests);
      await scrollToProgress(page, 1);
      await page.waitForTimeout(400);
      expect(await page.evaluate(() => window.__frameRequests)).toBe(requestsAfterDestroy);
      const d = await debug(page);
      expect(d.loader).toBeNull();
      expect(d.pendingRaf).toBe(false);
    });
  });
}

test("both starters render identical frames for the same progress fixture", async ({ page }) => {
  const results: Record<string, number[]> = {};
  for (const starter of STARTERS) {
    await gotoStarter(page, starter.path);
    const frames: number[] = [];
    for (const p of [0, 0.25, 0.5, 0.75, 1]) {
      const expected = Math.round(p * (FRAME_COUNT - 1));
      await scrollToProgress(page, p);
      await waitForRenderedFrame(page, expected);
      frames.push((await debug(page)).renderedFrame);
    }
    results[starter.name] = frames;
  }
  expect(results.react).toEqual(results.vanilla);
});

test("no sequence requests before the splash approaches the viewport", async ({ page }) => {
  await page.goto("/e2e/fixture-site/vanilla-belowfold.html");
  await page.waitForFunction(() => window.__mounted === true);
  await page.waitForTimeout(600);
  expect(await page.evaluate(() => window.__frameRequests)).toBe(0);
  // Scroll the splash into range — loading starts.
  await page.evaluate(() => {
    const section = document.querySelector<HTMLElement>(".splash-sequence")!;
    window.scrollTo(0, section.offsetTop - innerHeight / 2);
  });
  await page.waitForFunction(() => window.__frameRequests > 0);
});

test("performance budgets: CLS and renderer long tasks", async ({ page }) => {
  await page.goto("/e2e/fixture-site/vanilla.html");
  await page.waitForFunction(() => window.__mounted === true);
  for (let i = 0; i <= 10; i++) {
    await page.evaluate((p) => {
      const section = document.querySelector<HTMLElement>(".splash-sequence")!;
      window.scrollTo(0, (section.offsetHeight - innerHeight) * p);
    }, i / 10);
    await page.waitForTimeout(100);
  }
  const { cls, longTask } = await page.evaluate(() => ({
    cls: window.__cls, longTask: window.__maxLongTask,
  }));
  expect(cls).toBeLessThanOrEqual(0.05);
  expect(longTask).toBeLessThan(50);
});
