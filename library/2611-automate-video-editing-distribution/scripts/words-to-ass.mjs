#!/usr/bin/env node

import { readFileSync, writeFileSync } from "node:fs";

const MAX_WORDS = 4;
const MAX_CHARACTERS = 20;
const MAX_CUE_SECONDS = 3.5;
const MAX_GAP_SECONDS = 0.65;
const PUNCTUATION_BOUNDARY = /[,.!?;:…\-–—]["'’”)]*$/u;

class InputError extends Error {
  constructor(message) {
    super(message);
    this.name = "InputError";
  }
}

function usage() {
  return "Usage: node words-to-ass.mjs <words.json> <captions.ass>";
}

function isRecord(value) {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function parseInput(path) {
  const value = JSON.parse(readFileSync(path, "utf8"));
  if (!isRecord(value)) throw new InputError("Input must be a JSON object.");
  if (typeof value.fps !== "number" || !Number.isFinite(value.fps) || value.fps <= 0) {
    throw new InputError("fps must be a positive finite number.");
  }
  if (!Array.isArray(value.words) || value.words.length === 0) {
    throw new InputError("words must be a non-empty array.");
  }

  let previousStart = -1;
  let previousEnd = -1;
  const words = value.words.map((raw, index) => {
    if (!isRecord(raw)) throw new InputError(`words[${index}] must be an object.`);
    const { s, e, text } = raw;
    if (!Number.isFinite(s) || !Number.isFinite(e) || e <= s || s < 0) {
      throw new InputError(`words[${index}] must have numeric frames with 0 <= s < e.`);
    }
    if (typeof text !== "string" || text.trim().length === 0) {
      throw new InputError(`words[${index}].text must be non-empty.`);
    }
    if (s < previousStart) throw new InputError("words must be ordered by start frame.");
    if (s < previousEnd) throw new InputError("words must not overlap.");
    previousStart = s;
    previousEnd = e;
    return { start: s, end: e, text: text.trim() };
  });

  return { fps: value.fps, words };
}

function cueWouldOverflow(cue, word, fps) {
  if (cue.length === 0) return false;
  const previous = cue.at(-1);
  const gapSeconds = (word.start - previous.end) / fps;
  const durationSeconds = (word.end - cue[0].start) / fps;
  const visibleCharacters = [...cue, word].reduce((sum, item) => sum + item.text.length, cue.length);
  return cue.length >= MAX_WORDS
    || visibleCharacters > MAX_CHARACTERS
    || durationSeconds > MAX_CUE_SECONDS
    || gapSeconds > MAX_GAP_SECONDS;
}

function buildCues(words, fps) {
  const cues = [];
  let current = [];
  for (const word of words) {
    if (cueWouldOverflow(current, word, fps)) {
      cues.push(current);
      current = [];
    }
    current.push(word);
    if (PUNCTUATION_BOUNDARY.test(word.text)) {
      cues.push(current);
      current = [];
    }
  }
  if (current.length > 0) cues.push(current);
  return cues;
}

function assTimestamp(centiseconds) {
  const hours = Math.floor(centiseconds / 360000);
  const minutes = Math.floor((centiseconds % 360000) / 6000);
  const seconds = Math.floor((centiseconds % 6000) / 100);
  const remainder = centiseconds % 100;
  return `${hours}:${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}.${String(remainder).padStart(2, "0")}`;
}

function escapeText(text) {
  return text
    .replaceAll("\\", "＼")
    .replaceAll("{", "(")
    .replaceAll("}", ")")
    .replaceAll(/\s+/gu, " ");
}

function cueText(cue, activeIndices) {
  const active = new Set(activeIndices);
  return cue.map((word, index) => {
    const text = escapeText(word.text);
    return active.has(index)
      ? `{\\c&H0000D4FF&}${text}{\\c&H00FFFFFF&}`
      : text;
  }).join(" ");
}

function dialogue(startCentiseconds, endCentiseconds, text) {
  return `Dialogue: 0,${assTimestamp(startCentiseconds)},${assTimestamp(endCentiseconds)},Karaoke,,0,0,0,,${text}`;
}

function renderCueEvents(cue) {
  const events = [];
  let cursor = cue[0].start;
  cue.forEach((word, index) => {
    if (word.start > cursor) {
      events.push({ start: cursor, end: word.start, cue, activeIndices: [] });
    }
    events.push({ start: word.start, end: word.end, cue, activeIndices: [index] });
    cursor = word.end;
  });
  return events;
}

function mergeEventState(target, source) {
  if (target.cue !== source.cue) {
    throw new InputError("Adjacent caption cues collide at ASS centisecond precision.");
  }
  target.activeIndices = [...new Set([...target.activeIndices, ...source.activeIndices])];
}

function quantizeEvents(events, fps) {
  const quantized = [];
  let pending = null;
  for (const event of events) {
    const rawStart = Math.max(0, Math.round((event.start / fps) * 100));
    const rawEnd = Math.max(0, Math.round((event.end / fps) * 100));
    const previous = quantized.at(-1);
    const start = Math.max(previous?.end ?? 0, rawStart);
    if (rawEnd <= start) {
      if (previous?.cue === event.cue) mergeEventState(previous, event);
      else if (pending) mergeEventState(pending, event);
      else pending = { ...event, activeIndices: [...event.activeIndices] };
      continue;
    }

    let current = {
      start,
      end: rawEnd,
      cue: event.cue,
      activeIndices: [...event.activeIndices],
    };
    if (pending) {
      mergeEventState(pending, current);
      current = { ...pending, start, end: rawEnd };
    }
    pending = null;
    quantized.push(current);
  }

  if (pending) {
    if (quantized.length > 0) {
      throw new InputError("A final caption cue cannot be represented at ASS centisecond precision.");
    }
    quantized.push({ start: 0, end: 1, ...pending });
  }
  return quantized.map((event) => dialogue(
    event.start,
    event.end,
    cueText(event.cue, event.activeIndices),
  ));
}

function renderAss(cues, fps) {
  const header = `[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Karaoke,Arial,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,10,0,2,60,60,290,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text`;

  const rawEvents = cues.flatMap((cue) => renderCueEvents(cue));
  const events = quantizeEvents(rawEvents, fps);
  return `${header}\n${events.join("\n")}\n`;
}

function main() {
  const [, , inputPath, outputPath] = process.argv;
  if (!inputPath || !outputPath) throw new InputError(usage());
  const { fps, words } = parseInput(inputPath);
  const cues = buildCues(words, fps);
  writeFileSync(outputPath, renderAss(cues, fps), { encoding: "utf8", flag: "wx" });
  process.stdout.write(`${JSON.stringify({ outputPath, fps, wordCount: words.length, cueCount: cues.length })}\n`);
}

try {
  main();
} catch (error) {
  const message = error instanceof Error ? error.message : String(error);
  process.stderr.write(`${message}\n`);
  process.exitCode = 1;
}
