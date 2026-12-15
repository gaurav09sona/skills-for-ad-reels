#!/usr/bin/env node
/**
 * Video to Cantonese Audio, Subtitle & Video Harness
 * 
 * Pipeline:
 * 1. Extract audio & duration from input video using ffprobe / ffmpeg
 * 2. Transcribe English & translate to colloquial spoken Cantonese using Gemini API
 *    - Keeps text concise and natural
 * 3. Synthesize Cantonese speech using MiniMax TTS API at consistent natural speed (NO 拉長 / NO slowing down)
 * 4. Generate synchronized subtitles (.srt & .vtt) based on actual speech duration
 * 5. Mux into MP4 video with exact input video duration (audio plays naturally without stretching)
 * 
 * Zero external npm dependencies. Works with Node 18+.
 */

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const DEFAULT_VOICE = "Cantonese_ProfessionalHost（F)";
const DEFAULT_MODEL = "speech-01-hd";
const DEFAULT_SPEED = 1.0;
const MINIMAX_TTS_URL = "https://api.minimax.io/v1/t2a_v2";

function resolveKeys() {
  let minimaxKey = process.env.MINIMAX_API_KEY?.trim();
  let geminiKey = (process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY)?.trim();

  if (!minimaxKey || !geminiKey) {
    try {
      const zshrc = fs.readFileSync(path.join(os.homedir(), ".zshrc"), "utf8");
      if (!minimaxKey) {
        const m = zshrc.match(/MINIMAX_API_KEY=["']?([^"'\s]+)/);
        if (m) minimaxKey = m[1].trim();
      }
      if (!geminiKey) {
        const g = zshrc.match(/(?:GOOGLE|GEMINI)_API_KEY=["']?(AIza[\w-]+)/);
        if (g) geminiKey = g[1].trim();
      }
    } catch {}
  }

  if (!minimaxKey) {
    console.error("Error: MINIMAX_API_KEY not found in environment or ~/.zshrc");
    process.exit(1);
  }
  if (!geminiKey) {
    console.error("Error: GEMINI_API_KEY or GOOGLE_API_KEY not found in environment or ~/.zshrc");
    process.exit(1);
  }

  return { minimaxKey, geminiKey };
}

function parseArgs(args) {
  const options = {
    voice: DEFAULT_VOICE,
    speed: DEFAULT_SPEED,
    model: DEFAULT_MODEL,
    out: null,
    video: true,
    files: [],
  };

  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    if (arg === "--voice" && i + 1 < args.length) {
      options.voice = args[++i];
    } else if (arg === "--speed" && i + 1 < args.length) {
      options.speed = parseFloat(args[++i]);
    } else if (arg === "--model" && i + 1 < args.length) {
      options.model = args[++i];
    } else if (arg === "--out" && i + 1 < args.length) {
      options.out = args[++i];
    } else if (arg === "--no-video") {
      options.video = false;
    } else if (arg === "--merge") {
      options.video = true;
    } else if (!arg.startsWith("-")) {
      options.files.push(arg);
    }
  }

  return options;
}

function getDuration(filePath) {
  try {
    const out = execFileSync(
      "ffprobe",
      ["-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", filePath],
      { encoding: "utf8" }
    ).trim();
    return parseFloat(out) || 0;
  } catch {
    return 0;
  }
}

function extractAudio(filePath, tempOut) {
  execFileSync(
    "ffmpeg",
    ["-y", "-i", filePath, "-vn", "-acodec", "libmp3lame", "-q:a", "2", tempOut],
    { stdio: "ignore" }
  );
}

function formatSrtTime(seconds) {
  const pad = (n, w = 2) => String(Math.floor(n)).padStart(w, "0");
  const h = pad(seconds / 3600);
  const m = pad((seconds % 3600) / 60);
  const s = pad(seconds % 60);
  const ms = String(Math.round((seconds % 1) * 1000)).padStart(3, "0");
  return `${h}:${m}:${s},${ms}`;
}

function formatVttTime(seconds) {
  const pad = (n, w = 2) => String(Math.floor(n)).padStart(w, "0");
  const h = pad(seconds / 3600);
  const m = pad((seconds % 3600) / 60);
  const s = pad(seconds % 60);
  const ms = String(Math.round((seconds % 1) * 1000)).padStart(3, "0");
  return `${h}:${m}:${s}.${ms}`;
}

function buildSrt(subtitles, totalDuration, offsetSec = 0) {
  const lines = Array.isArray(subtitles) && subtitles.length > 0 ? subtitles : [subtitles];

  const getWeight = (str) => {
    let w = 0;
    for (const char of str) {
      w += /[\u4e00-\u9fa5]/.test(char) ? 1.0 : 0.6;
    }
    if (/[，。！？；、]/.test(str)) w += 0.3;
    return Math.max(w, 1);
  };

  const weights = lines.map(getWeight);
  const totalWeight = weights.reduce((a, b) => a + b, 0);

  let currentStart = offsetSec;
  const blocks = [];

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    if (!line) continue;
    const dur = (weights[i] / totalWeight) * totalDuration;
    const end = Math.min(offsetSec + totalDuration, currentStart + dur);

    blocks.push(
      `${blocks.length + 1}\n${formatSrtTime(currentStart)} --> ${formatSrtTime(end)}\n${line}\n`
    );
    currentStart = end;
  }

  return blocks.join("\n");
}

function buildVtt(subtitles, totalDuration, offsetSec = 0) {
  const lines = Array.isArray(subtitles) && subtitles.length > 0 ? subtitles : [subtitles];

  const getWeight = (str) => {
    let w = 0;
    for (const char of str) {
      w += /[\u4e00-\u9fa5]/.test(char) ? 1.0 : 0.6;
    }
    if (/[，。！？；、]/.test(str)) w += 0.3;
    return Math.max(w, 1);
  };

  const weights = lines.map(getWeight);
  const totalWeight = weights.reduce((a, b) => a + b, 0);

  let currentStart = offsetSec;
  const entries = ["WEBVTT\n"];

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim();
    if (!line) continue;
    const dur = (weights[i] / totalWeight) * totalDuration;
    const end = Math.min(offsetSec + totalDuration, currentStart + dur);

    entries.push(
      `${i + 1}\n${formatVttTime(currentStart)} --> ${formatVttTime(end)}\n${line}\n`
    );
    currentStart = end;
  }

  return entries.join("\n");
}

async function transcribeAndTranslate(audioBase64, mimeType, duration, geminiKey) {
  const maxChars = duration > 0 ? Math.round(duration * 4.0) : 24;

  const prompt = `You are an expert bilingual audiovisual localization specialist.
1. Transcribe the spoken English in this audio verbatim.
2. Translate the speech into authentic, natural, colloquial Hong Kong Cantonese (粵語口語繁體字，例如：咪、唔好、嘅、呢個、傾偈、撳掣、買單、賺錢 等).
3. TIMING & LENGTH RULE:
   - Input video duration is ${duration.toFixed(2)}s.
   - Keep the translation natural, punchy and concise (around ${maxChars} Chinese characters).
   - Do NOT make it overly verbose so that the natural reading speed fits within the video.
4. Segment the Cantonese text into clean, short subtitle lines suitable for video editing (each line 6–12 characters, breaking at natural pauses).

Return strictly a JSON object with this structure:
{
  "english": "<verbatim English transcript>",
  "cantonese": "<concise colloquial spoken Cantonese translation>",
  "subtitles": [
    "<short subtitle line 1>",
    "<short subtitle line 2>"
  ]
}`;

  const res = await fetch(
    `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${geminiKey}`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        contents: [
          {
            role: "user",
            parts: [
              { inlineData: { mimeType, data: audioBase64 } },
              { text: prompt },
            ],
          },
        ],
        generationConfig: {
          responseMimeType: "application/json",
        },
      }),
    }
  );

  const json = await res.json();
  if (json.error) {
    throw new Error(`Gemini API error ${json.error.code}: ${json.error.message}`);
  }

  const rawText = json.candidates?.[0]?.content?.parts?.[0]?.text;
  if (!rawText) {
    throw new Error("No response from Gemini");
  }

  return JSON.parse(rawText);
}

async function synthesizeMiniMax(text, voiceId, speed, model, minimaxKey) {
  const res = await fetch(MINIMAX_TTS_URL, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${minimaxKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model,
      text,
      stream: false,
      language_boost: "Chinese,Yue",
      output_format: "hex",
      voice_setting: {
        voice_id: voiceId,
        speed,
        vol: 1,
        pitch: 0,
      },
      audio_setting: {
        sample_rate: 32000,
        bitrate: 128000,
        format: "mp3",
        channel: 1,
      },
    }),
  });

  const body = await res.json();
  if (body.base_resp?.status_code !== 0) {
    throw new Error(`MiniMax TTS error: ${body.base_resp?.status_msg || "Unknown error"}`);
  }

  const hex = body.data?.audio;
  if (!hex) {
    throw new Error("MiniMax returned empty audio data");
  }

  const audioBuffer = Buffer.from(hex, "hex");
  const audioLengthSec = (body.extra_info?.audio_length ?? 0) / 1000;
  return { audioBuffer, audioLengthSec };
}

async function processFile(file, options, keys) {
  const fullPath = path.resolve(file);
  if (!fs.existsSync(fullPath)) {
    console.error(`❌ File not found: ${fullPath}`);
    return;
  }

  console.log(`\n========================================`);
  console.log(`🎬 Processing: ${path.basename(fullPath)}`);
  console.log(`========================================`);

  const videoDuration = getDuration(fullPath);
  console.log(`⏱️ Input Video Duration: ${videoDuration > 0 ? videoDuration.toFixed(2) + "s" : "unknown"}`);

  const tempAudio = path.join(os.tmpdir(), `extract_${Date.now()}_${Math.random().toString(36).slice(2)}.mp3`);
  const rawTtsMp3 = path.join(os.tmpdir(), `tts_raw_${Date.now()}_${Math.random().toString(36).slice(2)}.mp3`);

  try {
    // 1. Extract audio from video
    console.log(`🎵 Extracting audio track...`);
    extractAudio(fullPath, tempAudio);
    const audioData = fs.readFileSync(tempAudio).toString("base64");

    // 2. Transcribe & Translate via Gemini
    console.log(`🤖 Transcribing English & translating to Cantonese (Gemini)...`);
    const { english, cantonese, subtitles } = await transcribeAndTranslate(audioData, "audio/mp3", videoDuration, keys.geminiKey);
    console.log(`   📝 English  : "${english}"`);
    console.log(`   🗣️ Cantonese: "${cantonese}" (${cantonese.length} chars)`);

    const subtitleList = (Array.isArray(subtitles) && subtitles.length > 0)
      ? subtitles
      : cantonese.split(/[。！？\n]/).map(s => s.trim()).filter(Boolean);

    // 3. Keep consistent natural reading speed (Default 1.0x, never artificially stretched)
    let speed = options.speed ?? DEFAULT_SPEED;
    console.log(`🎙️ MiniMax TTS: Voice=${options.voice}, Speed=${speed}x (Natural Pace)...`);

    // 4. Synthesize speech via MiniMax
    const { audioBuffer, audioLengthSec } = await synthesizeMiniMax(
      cantonese,
      options.voice,
      speed,
      options.model,
      keys.minimaxKey
    );
    fs.writeFileSync(rawTtsMp3, audioBuffer);
    console.log(`   Synthesized Audio Duration: ${audioLengthSec.toFixed(2)}s`);

    // 5. Output file paths
    const parsed = path.parse(fullPath);
    let baseOut;
    if (options.out && options.files.length === 1) {
      const parsedOut = path.parse(path.resolve(options.out));
      baseOut = path.join(parsedOut.dir, parsedOut.name);
    } else {
      baseOut = path.join(parsed.dir, `${parsed.name}_cantonese`);
    }

    const outMp3 = `${baseOut}.mp3`;
    const outSrt = `${baseOut}.srt`;
    const outVtt = `${baseOut}.vtt`;
    const outVideo = `${baseOut}${parsed.ext}`;

    // 6. Handle Audio Duration:
    // IMPORTANT: NEVER 拉長 (NEVER slow down / stretch audio).
    // If audio naturally finishes earlier than video, keep it at its natural reading speed.
    // Only if audio exceeds video duration (which would cause truncation), slightly speed up to fit.
    let finalAudioDuration = audioLengthSec;
    if (videoDuration > 0 && audioLengthSec > videoDuration) {
      const compressRatio = audioLengthSec / (videoDuration * 0.96);
      console.log(`⚡ Audio slightly exceeds video (${audioLengthSec.toFixed(2)}s > ${videoDuration.toFixed(2)}s); speeding up ${compressRatio.toFixed(2)}x to prevent truncation...`);
      execFileSync(
        "ffmpeg",
        ["-y", "-i", rawTtsMp3, "-filter:a", `atempo=${compressRatio.toFixed(4)}`, "-vn", outMp3],
        { stdio: "ignore" }
      );
      finalAudioDuration = getDuration(outMp3);
    } else {
      // Natural speed preserved 100%! No stretching!
      fs.copyFileSync(rawTtsMp3, outMp3);
    }

    console.log(`✅ Saved Cantonese MP3: ${outMp3} (${finalAudioDuration.toFixed(2)}s, Natural Speed preserved)`);

    // 7. Write Subtitles (.srt & .vtt) timed to the actual spoken audio
    const srtContent = buildSrt(subtitleList, finalAudioDuration);
    fs.writeFileSync(outSrt, srtContent, "utf8");
    console.log(`✅ Saved Subtitle (.srt): ${outSrt}`);

    const vttContent = buildVtt(subtitleList, finalAudioDuration);
    fs.writeFileSync(outVtt, vttContent, "utf8");
    console.log(`✅ Saved Subtitle (.vtt): ${outVtt}`);

    // 8. Generate Cantonese MP4 Video:
    // Output video duration is locked to input video duration.
    // Audio plays at natural speed and finishes naturally without being dragged out.
    if (options.video) {
      console.log(`🎞️ Generating Cantonese Video (matched to ${videoDuration.toFixed(2)}s)...`);
      execFileSync(
        "ffmpeg",
        [
          "-y",
          "-i", fullPath,
          "-i", outMp3,
          "-c:v", "copy",
          "-c:a", "aac",
          "-map", "0:v:0",
          "-map", "1:a:0",
          "-t", videoDuration.toFixed(6), // Strict video duration lock!
          outVideo
        ],
        { stdio: "ignore" }
      );
      const generatedVideoDur = getDuration(outVideo);
      console.log(`✅ Saved Cantonese MP4 : ${outVideo}`);
      console.log(`   Video Length: ${generatedVideoDur.toFixed(2)}s (Input: ${videoDuration.toFixed(2)}s)`);
    }

  } finally {
    if (fs.existsSync(tempAudio)) fs.unlinkSync(tempAudio);
    if (fs.existsSync(rawTtsMp3)) fs.unlinkSync(rawTtsMp3);
  }
}

async function main() {
  const args = process.argv.slice(2);
  const options = parseArgs(args);

  if (options.files.length === 0) {
    console.log(`Video to Cantonese Audio, Subtitle & Video Harness

Usage:
  node harness.mjs <video-or-audio-file> [more-files...] [options]

Outputs per input:
  - <name>_cantonese.mp4   Localized video with Cantonese audio (matched to input duration)
  - <name>_cantonese.mp3   MiniMax Cantonese voiceover (natural reading speed, NO 拉長)
  - <name>_cantonese.srt   Standard SubRip subtitle file for Premiere, FCPX, DaVinci, CapCut
  - <name>_cantonese.vtt   WebVTT subtitle file

Options:
  --voice <voice_id>   MiniMax voice ID (default: "Cantonese_ProfessionalHost（F)")
                       Alternatives: "Cantonese_GentleLady"
  --speed <number>     Speech speed multiplier (default: 1.0 natural pace)
  --no-video           Skip generating the merged .mp4 file
  --model <model>      MiniMax TTS model (default: "speech-01-hd")
  --out <path>         Custom output base path (single file mode)

Environment Keys:
  MINIMAX_API_KEY      MiniMax API key (or auto-read from ~/.zshrc)
  GEMINI_API_KEY       Google AI Studio API key (or auto-read from ~/.zshrc)
`);
    process.exit(0);
  }

  const keys = resolveKeys();

  for (const file of options.files) {
    try {
      await processFile(file, options, keys);
    } catch (err) {
      console.error(`❌ Failed processing ${file}:`, err.message);
    }
  }
}

main().catch((err) => {
  console.error("Fatal error:", err);
  process.exit(1);
});
