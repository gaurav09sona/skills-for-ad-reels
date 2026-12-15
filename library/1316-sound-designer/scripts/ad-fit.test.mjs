import test from "node:test";
import assert from "node:assert/strict";
import { adFit, cueSeconds, parseSilence } from "./ad-fit.mjs";

test("a short cue fits its gap and a long one needs extended", () => {
  const gaps = [{ start: 3, end: 5.5 }];
  const r = adFit(gaps, [{ id: "a", start: 3.1, words: 4 },
    { id: "b", start: 3.1, words: 12 }]);
  assert.equal(r[0].verdict, "fits");
  assert.equal(r[1].verdict, "extended");
});

test("a cue outside every gap, bad input and log parsing", () => {
  assert.equal(adFit([{ start: 3, end: 5 }],
    [{ id: "c", start: 6, words: 3 }])[0].verdict, "no gap");
  assert.throws(() => cueSeconds(0));
  const log = "silence_start: 2.99996\nsilence_end: 5.50006 | x";
  assert.deepEqual(parseSilence(log), [{ start: 2.99996, end: 5.50006 }]);
});
