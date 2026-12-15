#!/usr/bin/env bun

/**
 * Seedance Video Generation CLI
 *
 * Generate AI videos using ByteDance Seedance via fal.ai.
 * Supports text-to-video and image-to-video modes.
 *
 * Usage:
 *   bun run Generate.ts --prompt "A cat in a neon city" --duration 5 --output ~/Downloads/video.mp4
 *   bun run Generate.ts --image photo.png --prompt "Camera zooms in" --output ~/Downloads/animated.mp4
 */

import { fal } from "@fal-ai/client";
import { writeFile, readFile } from "node:fs/promises";
import { resolve, extname } from "node:path";

// ============================================================================
// Model Endpoints (swap these when v2.0 hits fal.ai)
// ============================================================================

const ENDPOINTS = {
  "1.5": {
    t2v: "fal-ai/bytedance/seedance/v1.5/pro/text-to-video",
    i2v: "fal-ai/bytedance/seedance/v1.5/pro/image-to-video",
  },
  // Uncomment when available:
  // "2.0": {
  //   t2v: "fal-ai/bytedance/seedance/v2/text-to-video",
  //   i2v: "fal-ai/bytedance/seedance/v2/image-to-video",
  // },
} as const;

const CURRENT_VERSION = "1.5";

// ============================================================================
// Environment Loading
// ============================================================================

async function loadEnv(): Promise<void> {
  const paiDir = process.env.PAI_DIR || resolve(process.env.HOME!, ".claude");
  const envPath = resolve(paiDir, ".env");
  try {
    const envContent = await readFile(envPath, "utf-8");
    for (const line of envContent.split("\n")) {
      const trimmed = line.trim();
      if (!trimmed || trimmed.startsWith("#")) continue;
      const eqIndex = trimmed.indexOf("=");
      if (eqIndex === -1) continue;
      const key = trimmed.slice(0, eqIndex).trim();
      let value = trimmed.slice(eqIndex + 1).trim();
      if (
        (value.startsWith('"') && value.endsWith('"')) ||
        (value.startsWith("'") && value.endsWith("'"))
      ) {
        value = value.slice(1, -1);
      }
      if (!process.env[key]) {
        process.env[key] = value;
      }
    }
  } catch {
    // Silently continue if .env doesn't exist
  }
}

// ============================================================================
// Types
// ============================================================================

type AspectRatio = "21:9" | "16:9" | "4:3" | "1:1" | "3:4" | "9:16";
type Resolution = "480p" | "720p" | "1080p";

interface CLIArgs {
  prompt: string;
  image?: string;
  endImage?: string;
  aspectRatio: AspectRatio;
  resolution: Resolution;
  duration: string;
  seed: number;
  audio: boolean;
  cameraFixed: boolean;
  output: string;
}

// ============================================================================
// Configuration
// ============================================================================

const VALID_ASPECT_RATIOS: AspectRatio[] = [
  "21:9",
  "16:9",
  "4:3",
  "1:1",
  "3:4",
  "9:16",
];
const VALID_RESOLUTIONS: Resolution[] = ["480p", "720p", "1080p"];
const VALID_DURATIONS = ["4", "5", "6", "7", "8", "9", "10", "11", "12"];

// ============================================================================
// Error Handling
// ============================================================================

class CLIError extends Error {
  constructor(
    message: string,
    public exitCode: number = 1
  ) {
    super(message);
    this.name = "CLIError";
  }
}

function handleError(error: unknown): never {
  if (error instanceof CLIError) {
    console.error(`\u274C Error: ${error.message}`);
    process.exit(error.exitCode);
  }
  if (error instanceof Error) {
    console.error(`\u274C Unexpected error: ${error.message}`);
    if (error.stack) console.error(error.stack);
    process.exit(1);
  }
  console.error(`\u274C Unknown error:`, error);
  process.exit(1);
}

// ============================================================================
// Help
// ============================================================================

function showHelp(): void {
  console.log(`
Seedance Video Generation CLI

Generate AI videos using ByteDance Seedance via fal.ai.

USAGE:
  bun run Generate.ts --prompt "<prompt>" [OPTIONS]

REQUIRED:
  --prompt <text>         Video description / prompt

MODES:
  Text-to-Video (default): Just provide --prompt
  Image-to-Video:          Provide --image <path> + --prompt

OPTIONS:
  --image <path>          Source image for image-to-video mode
  --end-image <path>      Optional ending frame (image-to-video only)
  --aspect-ratio <ratio>  21:9, 16:9 (default), 4:3, 1:1, 3:4, 9:16
  --resolution <res>      480p, 720p (default), 1080p
  --duration <seconds>    4-12 (default: 5) — NOTE: passed as string to API
  --seed <number>         Seed for reproducibility (-1 for random, default)
  --no-audio              Disable audio generation (audio ON by default)
  --camera-fixed          Lock camera position
  --output <path>         Output file path (default: ~/Downloads/seedance-video.mp4)
  --help, -h              Show this help

ENVIRONMENT:
  FAL_KEY                 Required. Get at https://fal.ai/dashboard/keys
                          Set in ~/.claude/.env

EXAMPLES:
  # Simple text-to-video
  bun run Generate.ts --prompt "A samurai walking through morning fog"

  # High-res cinematic
  bun run Generate.ts --prompt "Aerial shot of Tokyo at night" \\
    --resolution 1080p --duration 10 --aspect-ratio 21:9

  # Animate a still image
  bun run Generate.ts --image ~/Downloads/photo.png \\
    --prompt "Camera slowly zooms in, wind blows hair" \\
    --duration 5

  # Portrait mode for mobile
  bun run Generate.ts --prompt "Rain on a window" \\
    --aspect-ratio 9:16 --resolution 1080p

CURRENT MODEL: Seedance ${CURRENT_VERSION} Pro (fal.ai)
`);
  process.exit(0);
}

// ============================================================================
// Argument Parsing
// ============================================================================

function parseArgs(argv: string[]): CLIArgs {
  const args = argv.slice(2);

  if (args.includes("--help") || args.includes("-h") || args.length === 0) {
    showHelp();
  }

  const parsed: Partial<CLIArgs> = {
    aspectRatio: "16:9",
    resolution: "720p",
    duration: "5",
    seed: -1,
    audio: true,
    cameraFixed: false,
    output: `${process.env.HOME}/Downloads/seedance-video.mp4`,
  };

  for (let i = 0; i < args.length; i++) {
    const flag = args[i];

    // Boolean flags
    if (flag === "--no-audio") {
      parsed.audio = false;
      continue;
    }
    if (flag === "--camera-fixed") {
      parsed.cameraFixed = true;
      continue;
    }

    if (!flag.startsWith("--")) {
      throw new CLIError(`Invalid flag: ${flag}. Flags must start with --`);
    }

    const key = flag.slice(2);
    const value = args[i + 1];
    if (!value || value.startsWith("--")) {
      throw new CLIError(`Missing value for flag: ${flag}`);
    }

    switch (key) {
      case "prompt":
        parsed.prompt = value;
        i++;
        break;
      case "image":
        parsed.image = value;
        i++;
        break;
      case "end-image":
        parsed.endImage = value;
        i++;
        break;
      case "aspect-ratio":
        if (!VALID_ASPECT_RATIOS.includes(value as AspectRatio)) {
          throw new CLIError(
            `Invalid aspect-ratio: ${value}. Must be: ${VALID_ASPECT_RATIOS.join(", ")}`
          );
        }
        parsed.aspectRatio = value as AspectRatio;
        i++;
        break;
      case "resolution":
        if (!VALID_RESOLUTIONS.includes(value as Resolution)) {
          throw new CLIError(
            `Invalid resolution: ${value}. Must be: ${VALID_RESOLUTIONS.join(", ")}`
          );
        }
        parsed.resolution = value as Resolution;
        i++;
        break;
      case "duration":
        if (!VALID_DURATIONS.includes(value)) {
          throw new CLIError(
            `Invalid duration: ${value}. Must be 4-12.`
          );
        }
        parsed.duration = value;
        i++;
        break;
      case "seed":
        const seedVal = parseInt(value, 10);
        if (isNaN(seedVal)) {
          throw new CLIError(`Invalid seed: ${value}. Must be a number.`);
        }
        parsed.seed = seedVal;
        i++;
        break;
      case "output":
        parsed.output = value;
        i++;
        break;
      default:
        throw new CLIError(`Unknown flag: --${key}`);
    }
  }

  if (!parsed.prompt) {
    throw new CLIError("Missing required argument: --prompt");
  }

  return parsed as CLIArgs;
}

// ============================================================================
// Image Upload Helper
// ============================================================================

async function imageToDataUri(imagePath: string): Promise<string> {
  const absPath = resolve(imagePath);
  const buffer = await readFile(absPath);
  const ext = extname(absPath).toLowerCase();
  let mime: string;
  switch (ext) {
    case ".png":
      mime = "image/png";
      break;
    case ".jpg":
    case ".jpeg":
      mime = "image/jpeg";
      break;
    case ".webp":
      mime = "image/webp";
      break;
    default:
      throw new CLIError(
        `Unsupported image format: ${ext}. Use .png, .jpg, or .webp`
      );
  }
  return `data:${mime};base64,${buffer.toString("base64")}`;
}

// ============================================================================
// Video Generation
// ============================================================================

async function generateVideo(args: CLIArgs): Promise<void> {
  const isI2V = !!args.image;
  const endpoints = ENDPOINTS[CURRENT_VERSION];
  const endpoint = isI2V ? endpoints.i2v : endpoints.t2v;

  console.log(
    `\uD83C\uDFAC Seedance ${CURRENT_VERSION} Pro — ${isI2V ? "Image-to-Video" : "Text-to-Video"}`
  );
  console.log(`   Prompt: "${args.prompt.slice(0, 80)}${args.prompt.length > 80 ? "..." : ""}"`);
  console.log(
    `   Settings: ${args.resolution} | ${args.aspectRatio} | ${args.duration}s | audio: ${args.audio ? "on" : "off"}`
  );
  if (isI2V) {
    console.log(`   Source image: ${args.image}`);
  }
  console.log(`   Generating...\n`);

  // Build input
  const input: Record<string, unknown> = {
    prompt: args.prompt,
    aspect_ratio: args.aspectRatio,
    resolution: args.resolution,
    duration: args.duration,
    seed: args.seed,
    generate_audio: args.audio,
    camera_fixed: args.cameraFixed,
  };

  // Add image for I2V mode
  if (isI2V && args.image) {
    input.image_url = await imageToDataUri(args.image);
  }
  if (args.endImage) {
    input.end_image_url = await imageToDataUri(args.endImage);
  }

  // Call fal.ai
  const result = await fal.subscribe(endpoint, {
    input,
    logs: true,
    onQueueUpdate: (update) => {
      if (update.status === "IN_QUEUE") {
        console.log("\u23F3 Queued...");
      }
      if (update.status === "IN_PROGRESS") {
        const logs = (update as { logs?: { message: string }[] }).logs;
        if (logs) {
          logs.forEach((log) => console.log(`   ${log.message}`));
        }
      }
    },
  });

  // Extract video URL from response
  const data = result.data as { video?: { url: string }; seed?: number };
  if (!data?.video?.url) {
    throw new CLIError("No video URL returned from Seedance API");
  }

  console.log(`\n\u2B07\uFE0F  Downloading video...`);

  // Download the video
  const videoResponse = await fetch(data.video.url);
  if (!videoResponse.ok) {
    throw new CLIError(
      `Failed to download video: ${videoResponse.status} ${videoResponse.statusText}`
    );
  }

  const videoBuffer = Buffer.from(await videoResponse.arrayBuffer());
  const outputPath = resolve(
    args.output.replace("~", process.env.HOME || "")
  );
  await writeFile(outputPath, videoBuffer);

  const sizeMB = (videoBuffer.length / 1024 / 1024).toFixed(1);
  console.log(`\u2705 Video saved to ${outputPath} (${sizeMB} MB)`);
  if (data.seed) {
    console.log(`   Seed: ${data.seed}`);
  }
}

// ============================================================================
// Main
// ============================================================================

async function main(): Promise<void> {
  try {
    // Check for help before anything else
    const rawArgs = process.argv.slice(2);
    if (rawArgs.includes("--help") || rawArgs.includes("-h") || rawArgs.length === 0) {
      showHelp();
    }

    await loadEnv();

    const falKey = process.env.FAL_KEY;
    if (!falKey) {
      throw new CLIError(
        "Missing FAL_KEY. Set it in ~/.claude/.env or export FAL_KEY=your_key"
      );
    }

    fal.config({ credentials: falKey });

    const args = parseArgs(process.argv);
    await generateVideo(args);
  } catch (error) {
    handleError(error);
  }
}

main();
