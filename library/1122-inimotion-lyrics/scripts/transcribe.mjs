import { registerMediabunnyServer } from "@mediabunny/server";
import {
  WHISPER_WEBGPU_SAMPLE_RATE,
  canUseWhisperWebGpu,
  downloadWhisperModel,
  loadWhisperModel,
  toCaptions,
  transcribe,
} from "@remotion/whisper-webgpu";
import {
  ALL_FORMATS,
  Conversion,
  FilePathSource,
  Input,
  NullTarget,
  Output,
  WavOutputFormat,
} from "mediabunny";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";

/**
 * Universal VO transcription script (Multi-Brand).
 *
 * Usage:
 *   node scripts/transcribe.mjs <brand>/<slug> [--audio vo.wav] [--model small] [--lang id]
 *
 * Examples:
 *   node scripts/transcribe.mjs jaditaukanlo/judul-baru
 *   node scripts/transcribe.mjs iniabdulloh/ai-motion-part-05
 *   node scripts/transcribe.mjs sudut-kebun/media-tanam
 */
const args = process.argv.slice(2);
const target = args.find((a) => !a.startsWith("--"));

const getFlag = (name, fallback) => {
  const idx = args.indexOf(`--${name}`);
  return idx >= 0 && args[idx + 1] ? args[idx + 1] : fallback;
};

if (!target || !target.includes("/")) {
  console.error(
    "Usage: node scripts/transcribe.mjs <brand>/<slug> [--audio vo.wav] [--model small] [--lang id]",
  );
  process.exit(1);
}

const audioFile = getFlag("audio", "vo.wav");
const model = getFlag("model", "small");
const language = getFlag("lang", "id");

const inputPath = path.join("public", target, audioFile);
const outputDir = path.join("src", "videos", target);
const outputPath = path.join(outputDir, "captions.ts");

registerMediabunnyServer();

const support = await canUseWhisperWebGpu();
if (!support.supported) {
  throw new Error(support.detailedReason);
}

const chunks = [];
const input = new Input({
  formats: ALL_FORMATS,
  source: new FilePathSource(inputPath),
});

const duration = await input.computeDuration();
const exactFrames = Math.ceil((duration + 1) * 30);
console.log("Input:", inputPath);
console.log("Audio duration (seconds):", duration);
console.log("Exact frames (Math.ceil((duration + 1) * 30)):", exactFrames);

const audioTrack = await input.getPrimaryAudioTrack();
const conversion = await Conversion.init({
  input,
  output: new Output({ format: new WavOutputFormat(), target: new NullTarget() }),
  video: { discard: true },
  audio: (track) => {
    if (track.id !== audioTrack.id) return { discard: true };
    return {
      codec: "pcm-f32",
      forceTranscode: true,
      numberOfChannels: 1,
      sampleFormat: "f32",
      sampleRate: WHISPER_WEBGPU_SAMPLE_RATE,
      process: (sample) => {
        const waveform = new Float32Array(
          sample.allocationSize({ format: "f32", planeIndex: 0 }) /
            Float32Array.BYTES_PER_ELEMENT,
        );
        sample.copyTo(waveform, { format: "f32", planeIndex: 0 });
        chunks.push({
          startFrame: Math.round(sample.timestamp * WHISPER_WEBGPU_SAMPLE_RATE),
          waveform,
        });
        return sample;
      },
    };
  },
});

if (!conversion.isValid) throw new Error("Cannot decode audio");
await conversion.execute();

const len = chunks.reduce(
  (m, c) => Math.max(m, c.startFrame + c.waveform.length),
  0,
);
const channelWaveform = new Float32Array(len);
for (const c of chunks) {
  const d = Math.max(0, c.startFrame);
  const s = Math.max(0, -c.startFrame);
  const n = Math.min(c.waveform.length - s, channelWaveform.length - d);
  if (n > 0) channelWaveform.set(c.waveform.subarray(s, s + n), d);
}

console.log(`Loading Whisper model (${model})...`);
await downloadWhisperModel({ model });
await loadWhisperModel({ model });

console.log(`Transcribing (${language})...`);
const transcription = await transcribe({
  channelWaveform,
  model,
  language,
});

const { captions } = toCaptions({ whisperWebGpuOutput: transcription });
await mkdir(outputDir, { recursive: true });

const captionsFileContent = `import type { Caption } from "@remotion/captions";

export const captions: Caption[] = ${JSON.stringify(captions, null, 2)};
`;

await writeFile(outputPath, captionsFileContent, "utf-8");
console.log("Written:", outputPath);
console.log("Captions count:", captions.length);
