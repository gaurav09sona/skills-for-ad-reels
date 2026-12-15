// Generates deterministic local test fixtures (no network, no ffmpeg):
//   e2e/fixture-site/frames/{desktop,mobile}/frame_0001..0024.png
//   e2e/fixture-site/frames/poster.png
//   e2e/fixture-site/frames/sequence-manifest.json
// PNGs are minimal solid-color images whose color encodes the frame index,
// so canvas pixel checks can verify which frame was drawn.

import { deflateSync } from "node:zlib";
import { mkdirSync, writeFileSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const FRAME_COUNT = 24;

function crc32(buf) {
  let table = crc32.table;
  if (!table) {
    table = crc32.table = new Int32Array(256).map((_, n) => {
      let c = n;
      for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
      return c;
    });
  }
  let c = 0xffffffff;
  for (const b of buf) c = table[(c ^ b) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

function chunk(type, data) {
  const t = Buffer.from(type, "ascii");
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(Buffer.concat([t, data])));
  return Buffer.concat([len, t, data, crc]);
}

export function makePng(width, height, [r, g, b]) {
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8; ihdr[9] = 2; // 8-bit RGB
  const row = Buffer.concat([Buffer.from([0]), Buffer.alloc(width * 3)]);
  for (let x = 0; x < width; x++) {
    row[1 + x * 3] = r; row[2 + x * 3] = g; row[3 + x * 3] = b;
  }
  const raw = Buffer.concat(Array.from({ length: height }, () => row));
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk("IHDR", ihdr),
    chunk("IDAT", deflateSync(raw)),
    chunk("IEND", Buffer.alloc(0)),
  ]);
}

export function frameColor(i) {
  // Distinct, index-derived color per frame (position i is 0-based).
  return [(i * 10) % 256, (i * 7 + 40) % 256, (i * 13 + 90) % 256];
}

function writeProfile(dir, width, height) {
  mkdirSync(dir, { recursive: true });
  const frames = [];
  for (let i = 0; i < FRAME_COUNT; i++) {
    const name = `frame_${String(i + 1).padStart(4, "0")}.png`;
    const png = makePng(width, height, frameColor(i));
    writeFileSync(join(dir, name), png);
    frames.push({ file: name, bytes: png.length });
  }
  return frames;
}

const base = join(root, "e2e", "fixture-site", "frames");
const desktopFrames = writeProfile(join(base, "desktop"), 64, 36);
const mobileFrames = writeProfile(join(base, "mobile"), 36, 64);
const poster = makePng(64, 36, frameColor(0));
writeFileSync(join(base, "poster.png"), poster);

const profile = (frames, width, height, viewportClass, fallbackProfile, dir) => ({
  viewportClass,
  width,
  height,
  format: "png",
  quality: 82,
  frameCount: FRAME_COUNT,
  filenamePattern: `${dir}/frame_{index}.png`,
  aspectRatio: viewportClass === "desktop" ? "16:9" : "9:16",
  totalBytes: frames.reduce((a, f) => a + f.bytes, 0),
  decodedBytesApprox: FRAME_COUNT * width * height * 4,
  fallbackProfile,
  frames,
});

const manifest = {
  schemaVersion: 1,
  generator: { name: "parallax-web-design", version: "0.2.0" },
  generatedAt: "2026-01-01T00:00:00Z",
  source: { filename: "fixture.mp4", sha256: "0".repeat(64), durationSeconds: 3, width: 640, height: 360 },
  polish: "quick",
  frameCount: FRAME_COUNT,
  framePad: 4,
  startIndex: 1,
  poster: { path: "poster.png", sourceFrame: 1, bytes: poster.length },
  extraction: { format: "png", quality: 82, ffmpegVersion: "fixture" },
  profiles: {
    desktop: profile(desktopFrames, 64, 36, "desktop", "mobile", "desktop"),
    mobile: profile(mobileFrames, 36, 64, "mobile", null, "mobile"),
  },
  integrity: { algorithm: "sha256", framesHashed: false },
  totalBytes: desktopFrames.concat(mobileFrames).reduce((a, f) => a + f.bytes, 0) + poster.length,
};
writeFileSync(join(base, "sequence-manifest.json"), JSON.stringify(manifest, null, 2));

// A broken manifest whose desktop frames 404, for profile-fallback tests.
const broken = structuredClone(manifest);
broken.profiles.desktop.filenamePattern = "missing-desktop/frame_{index}.png";
writeFileSync(join(base, "manifest-broken-desktop.json"), JSON.stringify(broken, null, 2));

console.log(`fixtures OK -> ${base} (${FRAME_COUNT} frames x 2 profiles)`);
