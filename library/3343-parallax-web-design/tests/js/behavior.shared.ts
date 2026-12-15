/**
 * Shared behavioral suite run against BOTH implementations:
 *   - templates/parallax-vanilla/lib (plain ES modules)
 *   - templates/parallax-react/lib (TypeScript)
 * The two starters must exhibit equivalent behavior (references/controller-contract.md).
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

/* eslint-disable @typescript-eslint/no-explicit-any */
export type Impl = {
  label: string;
  createScheduler: (opts: { frameCount: number; draw: (frame: number, progress: number) => boolean | void }) => any;
  createFrameCache: (opts: { maxBytes: number; bytesPerFrame: number }) => any;
  createFrameLoader: (opts: any) => any;
  validateManifest: (m: any) => string[];
  frameUrl: (base: string, manifest: any, profile: string, position: number) => string;
  joinUrl: (base: string, rel: string) => string;
  selectProfile: (manifest: any, opts?: any) => string;
  fallbackProfile: (manifest: any, name: string) => string | null;
};

export function makeManifest(overrides: Record<string, any> = {}) {
  return {
    schemaVersion: 1,
    generator: { name: "parallax-web-design", version: "0.2.0" },
    generatedAt: "2026-01-01T00:00:00Z",
    source: { filename: "v.mp4", sha256: "a".repeat(64), durationSeconds: 4, width: 640, height: 360 },
    polish: "quick",
    frameCount: 24,
    framePad: 4,
    startIndex: 1,
    poster: { path: "poster.webp", sourceFrame: 1, bytes: 1000 },
    extraction: { format: "webp", quality: 82, ffmpegVersion: "7.1" },
    profiles: {
      desktop: {
        viewportClass: "desktop", width: 100, height: 50, format: "webp", quality: 82,
        frameCount: 24, filenamePattern: "desktop/frame_{index}.webp", aspectRatio: "2:1",
        totalBytes: 24000, decodedBytesApprox: 24 * 100 * 50 * 4, fallbackProfile: "mobile",
      },
      mobile: {
        viewportClass: "mobile", width: 50, height: 100, format: "webp", quality: 82,
        frameCount: 24, filenamePattern: "mobile/frame_{index}.webp", aspectRatio: "1:2",
        totalBytes: 12000, decodedBytesApprox: 24 * 50 * 100 * 4, fallbackProfile: null,
      },
    },
    integrity: { algorithm: "sha256", framesHashed: true },
    totalBytes: 37000,
    ...overrides,
  };
}

/** Deterministic rAF harness. */
function installRafQueue() {
  const queue: Array<{ id: number; cb: FrameRequestCallback }> = [];
  let nextId = 1;
  vi.stubGlobal("requestAnimationFrame", (cb: FrameRequestCallback) => {
    const id = nextId++;
    queue.push({ id, cb });
    return id;
  });
  vi.stubGlobal("cancelAnimationFrame", (id: number) => {
    const i = queue.findIndex((e) => e.id === id);
    if (i !== -1) queue.splice(i, 1);
  });
  return {
    flush() {
      const batch = queue.splice(0);
      for (const { cb } of batch) cb(performance.now());
    },
    get pending() { return queue.length; },
  };
}

export function defineBehaviorSuite(impl: Impl) {
  const { label } = impl;

  describe(`${label} scheduler`, () => {
    let raf: ReturnType<typeof installRafQueue>;
    beforeEach(() => { raf = installRafQueue(); });
    afterEach(() => vi.unstubAllGlobals());

    it("keeps at most one rAF pending across many progress updates", () => {
      const draw = vi.fn(() => true);
      const s = impl.createScheduler({ frameCount: 100, draw });
      for (let i = 0; i <= 50; i++) s.setProgress(i / 50);
      expect(raf.pending).toBe(1);
      expect(s.hasPendingFrame).toBe(true);
      raf.flush();
      expect(draw).toHaveBeenCalledTimes(1);
      expect(draw).toHaveBeenCalledWith(99, 1);
    });

    it("clamps progress to [0, 1]", () => {
      const draw = vi.fn(() => true);
      const s = impl.createScheduler({ frameCount: 10, draw });
      s.setProgress(-5);
      raf.flush();
      expect(draw).toHaveBeenLastCalledWith(0, 0);
      s.setProgress(42);
      raf.flush();
      expect(draw).toHaveBeenLastCalledWith(9, 1);
    });

    it("skips drawing when the frame has not changed", () => {
      const draw = vi.fn(() => true);
      const s = impl.createScheduler({ frameCount: 2, draw });
      s.setProgress(0.0);
      raf.flush();
      s.setProgress(0.1); // same frame 0
      raf.flush();
      expect(draw).toHaveBeenCalledTimes(1);
    });

    it("suspends and resumes without replaying skipped frames", () => {
      const drawn: number[] = [];
      const s = impl.createScheduler({ frameCount: 100, draw: (f: number) => { drawn.push(f); return true; } });
      s.setProgress(0.1);
      raf.flush();
      s.suspend();
      s.setProgress(0.5);
      s.setProgress(0.9);
      raf.flush();
      expect(drawn).toEqual([10]);
      s.resume();
      raf.flush();
      expect(drawn).toEqual([10, 89]); // jumps straight to the target
    });

    it("destroy cancels the pending frame", () => {
      const draw = vi.fn(() => true);
      const s = impl.createScheduler({ frameCount: 10, draw });
      s.setProgress(0.5);
      s.destroy();
      raf.flush();
      expect(draw).not.toHaveBeenCalled();
    });

    it("re-draws after invalidate even when the frame index is unchanged", () => {
      const draw = vi.fn(() => true);
      const s = impl.createScheduler({ frameCount: 10, draw });
      s.setProgress(0.5);
      raf.flush();
      s.invalidate();
      raf.flush();
      expect(draw).toHaveBeenCalledTimes(2);
    });

    it("keeps renderedFrame stale when draw reports failure so a decode can trigger a redraw", () => {
      let ok = false;
      const draw = vi.fn(() => ok);
      const s = impl.createScheduler({ frameCount: 10, draw });
      s.setProgress(0.5);
      raf.flush();
      expect(s.renderedFrame).toBe(-1);
      ok = true;
      s.invalidate();
      raf.flush();
      expect(s.renderedFrame).toBe(5); // Math.round(0.5 * 9)
    });
  });

  describe(`${label} frame cache`, () => {
    it("enforces the byte budget with LRU eviction and closes bitmaps", () => {
      const cache = impl.createFrameCache({ maxBytes: 300, bytesPerFrame: 100 });
      const closed: number[] = [];
      const bmp = (i: number) => ({ width: 1, height: 1, close: () => closed.push(i) });
      for (let i = 0; i < 5; i++) cache.set(i, bmp(i));
      expect(cache.size).toBe(3);
      expect(cache.bytes).toBeLessThanOrEqual(300);
      expect(closed).toEqual([0, 1]); // oldest evicted + closed
      expect(cache.has(4)).toBe(true);
    });

    it("get() refreshes LRU order", () => {
      const cache = impl.createFrameCache({ maxBytes: 300, bytesPerFrame: 100 });
      const img = { width: 1, height: 1 };
      cache.set(0, img); cache.set(1, img); cache.set(2, img);
      cache.get(0);       // 0 becomes most recent
      cache.set(3, img);  // evicts 1, not 0
      expect(cache.has(0)).toBe(true);
      expect(cache.has(1)).toBe(false);
    });

    it("nearest() finds the closest decoded position", () => {
      const cache = impl.createFrameCache({ maxBytes: 10_000, bytesPerFrame: 1 });
      const img = { width: 1, height: 1 };
      cache.set(2, img); cache.set(10, img);
      expect(cache.nearest(4)).toBe(2);
      expect(cache.nearest(9)).toBe(10);
      expect(cache.nearest(2)).toBe(2);
    });

    it("clear() releases everything", () => {
      const cache = impl.createFrameCache({ maxBytes: 1000, bytesPerFrame: 100 });
      let closes = 0;
      cache.set(0, { width: 1, height: 1, close: () => closes++ });
      cache.clear();
      expect(cache.size).toBe(0);
      expect(cache.bytes).toBe(0);
      expect(closes).toBe(1);
    });
  });

  describe(`${label} frame loader`, () => {
    const manifest = makeManifest();
    let fetchCalls: string[];
    let aborted: string[];
    let resolvers: Map<string, { resolve: () => void; reject: (e: Error) => void }>;

    beforeEach(() => {
      fetchCalls = [];
      aborted = [];
      resolvers = new Map();
      vi.stubGlobal("createImageBitmap", async () => ({
        width: 100, height: 50, close: () => undefined,
      }));
      vi.stubGlobal("fetch", (url: string, opts: { signal?: AbortSignal } = {}) => {
        fetchCalls.push(url);
        return new Promise((resolve, reject) => {
          const fail = (e: Error) => reject(e);
          opts.signal?.addEventListener("abort", () => {
            aborted.push(url);
            const err = new DOMException("aborted", "AbortError");
            reject(err);
          });
          resolvers.set(url, {
            resolve: () => resolve({ ok: true, blob: async () => new Blob() } as Response),
            reject: fail,
          });
        });
      });
    });
    afterEach(() => vi.unstubAllGlobals());

    const settle = () => new Promise((r) => setTimeout(r, 0));

    it("fetches at most maxConcurrency frames at once, current frame first", async () => {
      const loader = impl.createFrameLoader({
        baseUrl: "/f/", manifest, profileName: "desktop", maxConcurrency: 4,
      });
      loader.setAnchor(0, 1);
      expect(fetchCalls.length).toBe(4);
      expect(fetchCalls[0]).toContain("frame_0001"); // startIndex 1 + position 0
      loader.destroy();
    });

    it("aborts out-of-window fetches on rapid direction change", async () => {
      const loader = impl.createFrameLoader({
        baseUrl: "/f/", manifest, profileName: "desktop",
        maxConcurrency: 4, preloadAhead: 3, preloadBehind: 1,
      });
      loader.setAnchor(0, 1);
      const before = [...fetchCalls];
      loader.setAnchor(20, -1); // jump far away, reverse direction
      await settle();
      // Everything from the old window should have been aborted.
      for (const url of before) expect(aborted).toContain(url);
      loader.destroy();
    });

    it("enforces the decoded-memory budget (bounded cache)", async () => {
      const bytesPerFrame = 100 * 50 * 4;
      const loader = impl.createFrameLoader({
        baseUrl: "/f/", manifest, profileName: "desktop",
        maxConcurrency: 24, preloadAhead: 23, preloadBehind: 0,
        memoryBudgetBytes: bytesPerFrame * 5, // room for only 5 frames
      });
      loader.setAnchor(0, 1);
      for (let round = 0; round < 30; round++) {
        for (const [url, r] of [...resolvers]) { resolvers.delete(url); r.resolve(); }
        await settle();
      }
      expect(loader.stats.cachedBytes).toBeLessThanOrEqual(bytesPerFrame * 5);
      expect(loader.stats.cachedFrames).toBeLessThanOrEqual(5);
      loader.destroy();
    });

    it("marks frames failed after retry limit and reports sustained failure", async () => {
      const onSustainedFailure = vi.fn();
      const loader = impl.createFrameLoader({
        baseUrl: "/f/", manifest, profileName: "desktop",
        maxConcurrency: 2, preloadAhead: 2, preloadBehind: 0,
        maxRetries: 1, sustainedFailureThreshold: 4,
        onSustainedFailure,
      });
      loader.setAnchor(0, 1);
      for (let round = 0; round < 8; round++) {
        for (const [url, r] of [...resolvers]) { resolvers.delete(url); r.reject(new Error("net")); }
        await settle();
      }
      expect(onSustainedFailure).toHaveBeenCalled();
      loader.destroy();
    });

    it("suspend aborts inflight and resume restarts", async () => {
      const loader = impl.createFrameLoader({
        baseUrl: "/f/", manifest, profileName: "desktop", maxConcurrency: 2,
      });
      loader.setAnchor(0, 1);
      expect(loader.stats.inflight).toBe(2);
      loader.suspend();
      await settle();
      expect(loader.stats.inflight).toBe(0);
      const callsBefore = fetchCalls.length;
      loader.resume();
      expect(fetchCalls.length).toBeGreaterThan(callsBefore);
      loader.destroy();
    });

    it("destroy aborts everything and empties the cache", async () => {
      const loader = impl.createFrameLoader({
        baseUrl: "/f/", manifest, profileName: "desktop", maxConcurrency: 4,
      });
      loader.setAnchor(0, 1);
      for (const [url, r] of [...resolvers]) { resolvers.delete(url); r.resolve(); }
      await settle();
      loader.destroy();
      expect(loader.stats.inflight).toBe(0);
      expect(loader.stats.cachedFrames).toBe(0);
      expect(loader.stats.cachedBytes).toBe(0);
    });

    it("never fetches beyond the sequence bounds", () => {
      const loader = impl.createFrameLoader({
        baseUrl: "/f/", manifest, profileName: "desktop",
        maxConcurrency: 24, preloadAhead: 12, preloadBehind: 4,
      });
      loader.setAnchor(23, 1); // last frame
      for (const url of fetchCalls) {
        const n = Number(url.match(/frame_(\d+)/)![1]);
        expect(n).toBeGreaterThanOrEqual(1);
        expect(n).toBeLessThanOrEqual(24);
      }
      loader.destroy();
    });
  });

  describe(`${label} manifest helpers`, () => {
    it("accepts a valid manifest and rejects broken ones", () => {
      expect(impl.validateManifest(makeManifest())).toEqual([]);
      expect(impl.validateManifest({})).not.toEqual([]);
      expect(impl.validateManifest(makeManifest({ schemaVersion: 2 }))).not.toEqual([]);
      const noProfiles = makeManifest();
      (noProfiles as any).profiles = {};
      expect(impl.validateManifest(noProfiles)).not.toEqual([]);
    });

    it("builds padded frame URLs", () => {
      const m = makeManifest();
      expect(impl.frameUrl("/frames/", m, "desktop", 0)).toBe("/frames/desktop/frame_0001.webp");
      expect(impl.frameUrl("/frames/", m, "desktop", 23)).toBe("/frames/desktop/frame_0024.webp");
    });

    it("joins URLs without doubling slashes", () => {
      expect(impl.joinUrl("/a/", "b.webp")).toBe("/a/b.webp");
      expect(impl.joinUrl("/a", "b.webp")).toBe("/a/b.webp");
      expect(impl.joinUrl("/a/", "/abs.webp")).toBe("/abs.webp");
      expect(impl.joinUrl("/a/", "https://cdn/x.webp")).toBe("https://cdn/x.webp");
    });
  });

  describe(`${label} profile selector`, () => {
    it("selects by viewport class with fallback chain", () => {
      const m = makeManifest();
      expect(impl.selectProfile(m, { viewportWidth: 1440 })).toBe("desktop");
      expect(impl.selectProfile(m, { viewportWidth: 390 })).toBe("mobile");
      expect(impl.fallbackProfile(m, "desktop")).toBe("mobile");
      expect(impl.fallbackProfile(m, "mobile")).toBeNull();
    });

    it("prefers the smaller profile under data-saver", () => {
      const m = makeManifest();
      expect(impl.selectProfile(m, { viewportWidth: 1440, saveData: true })).toBe("mobile");
    });
  });
}
