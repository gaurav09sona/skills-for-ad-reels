import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
import test from "node:test";

const SCRIPT_PATH = join(dirname(fileURLToPath(import.meta.url)), "words-to-ass.mjs");

function runGenerator(words, fps = 10) {
  const testDirectory = mkdtempSync(join(tmpdir(), "words-to-ass-test-"));
  const inputPath = join(testDirectory, "words.json");
  const outputPath = join(testDirectory, "captions.ass");
  writeFileSync(inputPath, JSON.stringify({ fps, words }));

  try {
    const result = spawnSync(process.execPath, [SCRIPT_PATH, inputPath, outputPath], {
      encoding: "utf8",
    });
    assert.equal(result.status, 0, result.stderr);
    return {
      ass: readFileSync(outputPath, "utf8"),
      summary: JSON.parse(result.stdout),
    };
  } finally {
    rmSync(testDirectory, { recursive: true, force: true });
  }
}

function timestampToCentiseconds(timestamp) {
  const [hours, minutes, seconds] = timestamp.split(":");
  return Number(hours) * 360000 + Number(minutes) * 6000 + Number(seconds) * 100;
}

test("Given five continuous words, when captions are generated, then one cue contains at most four words", () => {
  const { summary } = runGenerator([
    { s: 0, e: 2, text: "one" },
    { s: 2, e: 4, text: "two" },
    { s: 4, e: 6, text: "three" },
    { s: 6, e: 8, text: "four" },
    { s: 8, e: 10, text: "five" },
  ]);

  assert.equal(summary.cueCount, 2);
});

test("Given punctuation inside four words, when captions are generated, then the next word starts a new cue", () => {
  const { summary } = runGenerator([
    { s: 0, e: 2, text: "one" },
    { s: 2, e: 4, text: "two," },
    { s: 4, e: 6, text: "three" },
    { s: 6, e: 8, text: "four" },
  ]);

  assert.equal(summary.cueCount, 2);
});

test("Given a long pause, when captions are generated, then the next word starts a new cue", () => {
  const { summary } = runGenerator([
    { s: 0, e: 2, text: "one" },
    { s: 9, e: 11, text: "two" },
  ]);

  assert.equal(summary.cueCount, 2);
});

test("Given four words that are too wide, when captions are generated, then they are split before clipping", () => {
  const { summary } = runGenerator([
    { s: 0, e: 2, text: "charger" },
    { s: 2, e: 4, text: "in" },
    { s: 4, e: 6, text: "your" },
    { s: 6, e: 8, text: "MacBook." },
  ]);

  assert.equal(summary.cueCount, 2);
});

test("Given two words with a short pause, when captions are generated, then only the spoken word is highlighted", () => {
  const { ass } = runGenerator([
    { s: 0, e: 2, text: "one" },
    { s: 5, e: 8, text: "two" },
  ]);

  assert.match(ass, /Style: Karaoke,Arial,96,/u);
  assert.match(ass, /Dialogue: 0,0:00:00\.00,0:00:00\.20,[^\n]*\{\\c&H0000D4FF&\}one\{\\c&H00FFFFFF&\} two/u);
  assert.match(ass, /Dialogue: 0,0:00:00\.20,0:00:00\.50,[^\n]*one two/u);
  assert.match(ass, /Dialogue: 0,0:00:00\.50,0:00:00\.80,[^\n]*one \{\\c&H0000D4FF&\}two\{\\c&H00FFFFFF&\}/u);
}
);

test("Given one-frame words at 120 fps, when captions are generated, then every event has positive non-overlapping duration", () => {
  const { ass } = runGenerator([
    { s: 0, e: 1, text: "one" },
    { s: 1, e: 2, text: "two" },
    { s: 2, e: 3, text: "three" },
    { s: 3, e: 4, text: "four" },
  ], 120);
  const events = [...ass.matchAll(/^Dialogue: \d,([^,]+),([^,]+),/gmu)];

  assert.ok(events.length > 0);
  let previousEnd = 0;
  for (const [, startTimestamp, endTimestamp] of events) {
    const start = timestampToCentiseconds(startTimestamp);
    const end = timestampToCentiseconds(endTimestamp);
    assert.ok(end > start, `${startTimestamp} must end before ${endTimestamp}`);
    assert.ok(start >= previousEnd, `${startTimestamp} overlaps the previous event`);
    previousEnd = end;
  }
});

test("Given ASS backslash controls, when captions are generated, then they remain literal single-line text", () => {
  const { ass } = runGenerator([{ s: 0, e: 2, text: "back\\Nline" }]);

  assert.doesNotMatch(ass, /\\N/u);
  assert.match(ass, /back＼Nline/u);
});

test("Given 120 adjacent one-frame words at 120 fps, when events collide at centisecond precision, then caption timing does not drift", () => {
  const words = Array.from({ length: 120 }, (_, index) => ({
    s: index,
    e: index + 1,
    text: `w${index}`,
  }));
  const { ass } = runGenerator(words, 120);
  const events = [...ass.matchAll(/^Dialogue: \d,([^,]+),([^,]+),/gmu)];
  const finalEnd = timestampToCentiseconds(events.at(-1)[2]);

  assert.ok(Math.abs(finalEnd - 100) <= 1, `expected 1.00s, got ${finalEnd / 100}s`);
  for (const word of words) {
    assert.ok(ass.includes(`{\\c&H0000D4FF&}${word.text}{\\c&H00FFFFFF&}`), `${word.text} was never highlighted`);
  }
});

test("Given a punctuation cue boundary at 120 fps, when states collide, then cue text is not mixed across boundaries", () => {
  const { ass } = runGenerator([
    { s: 0, e: 1, text: "w0" },
    { s: 1, e: 2, text: "w1" },
    { s: 2, e: 3, text: "w2," },
    { s: 3, e: 4, text: "w3" },
    { s: 4, e: 5, text: "w4" },
  ], 120);
  const visibleText = ass.replaceAll(/\{\\c&H[0-9A-F]+&\}/gu, "");

  assert.doesNotMatch(visibleText, /w2, w3/u);
  assert.match(visibleText, /w3 w4/u);
});
